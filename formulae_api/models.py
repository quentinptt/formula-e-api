"""Events, sessions and laps."""

from __future__ import annotations

import unicodedata
import warnings
from functools import cached_property
from typing import List, Optional
from zoneinfo import ZoneInfo

import pandas as pd

from . import parsers
from .errors import DataNotFoundError, FormulaEError
from .sources import DataFile, Source

SESSION_NAMES = {"FP": "Free Practice", "Q": "Qualifying", "R": "Race"}
_SESSION_ORDER = {"FP": 0, "Q": 1, "R": 2}
# Line style of the first, second, third... driver of a team, in car number order.
DRIVER_LINESTYLES = ("-", ":", "--", "-.")
UNKNOWN_TEAM_COLOR = "#808080"


def normalise(text: str) -> str:
    """Lower case without accents, so that "Sao Paulo" matches "São Paulo"."""
    decomposed = unicodedata.normalize("NFKD", str(text))
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold().strip()


class Laps(pd.DataFrame):
    """A DataFrame of laps with filters that can be chained."""

    _metadata = ["session"]

    @property
    def _constructor(self):
        return Laps

    def pick_drivers(self, *drivers) -> "Laps":
        """Filter by car number (27), driver code ("DEN") or name ("Dennis")."""
        mask = pd.Series(False, index=self.index)
        for driver in drivers:
            if isinstance(driver, str) and not driver.strip().isdigit():
                wanted = normalise(driver)
                found = pd.Series(False, index=self.index)
                for column in ("driver_code", "last_name", "driver_name"):
                    found |= self[column].map(
                        lambda v: pd.notna(v) and normalise(v) == wanted
                    ).astype(bool)
            else:
                found = (self["car_number"] == int(driver)).fillna(False).astype(bool)
            mask |= found
        return self[mask]

    def pick_driver(self, driver) -> "Laps":
        return self.pick_drivers(driver)

    def pick_team(self, team: str) -> "Laps":
        """Filter by any part of the team name, ignoring case and accents."""
        wanted = normalise(team)
        return self[self["team"].map(lambda v: pd.notna(v) and wanted in normalise(v)).astype(bool)]

    def pick_segment(self, segment: str) -> "Laps":
        """Filter by session segment, e.g. "Group A"."""
        wanted = normalise(segment)
        return self[
            self["segment"].map(lambda v: pd.notna(v) and normalise(v) == wanted).astype(bool)
        ]

    def pick_clean(self) -> "Laps":
        """Remove in laps, out laps, race lap 0, deleted laps and incomplete laps.

        Slow laps behind a safety car are kept; use ``pick_quicklaps`` for those.
        """
        complete = self[["lap_time", "s1", "s2", "s3"]].notna().all(axis=1)
        counted = (self["lap_number"] > 0).fillna(False).astype(bool)
        return self[complete & counted & ~self["pit_in"] & ~self["pit_out"] & ~self["deleted"]]

    def pick_quicklaps(self, threshold: float = 1.07) -> "Laps":
        """Keep laps within ``threshold`` times the fastest lap of this selection."""
        valid = self[~self["deleted"]]["lap_time"].dropna()
        if valid.empty:
            return self.iloc[0:0]
        return self[(self["lap_time"] <= valid.min() * threshold) & ~self["deleted"]]

    def pick_fastest(self) -> Optional[pd.Series]:
        """The fastest lap that was not deleted, or None."""
        valid = self[~self["deleted"] & self["lap_time"].notna()]
        if valid.empty:
            return None
        return valid.loc[valid["lap_time"].idxmin()]

    def with_weather(self) -> "Laps":
        """Add the weather sample closest to the end of each lap."""
        if self["time_utc"].isna().all() and len(self):
            raise FormulaEError(
                "Lap times cannot be matched to the weather: add a 'timezone' for this "
                "event in events.json."
            )
        weather = self.session.weather.drop(columns="segment").rename(
            columns={"time_utc": "weather_time_utc"}
        )
        left = pd.DataFrame(self).assign(_order=range(len(self)), _index=self.index)
        timed = left[left["time_utc"].notna()].sort_values("time_utc")
        merged = pd.merge_asof(
            timed,
            weather.astype({"weather_time_utc": timed["time_utc"].dtype}),
            left_on="time_utc",
            right_on="weather_time_utc",
            direction="nearest",
        )
        merged = pd.concat([merged, left[left["time_utc"].isna()]]).sort_values("_order")
        merged = merged.set_index("_index").drop(columns="_order")
        merged.index.name = self.index.name
        result = Laps(merged)
        result.session = self.session
        return result


class Session:
    """One practice, qualifying or race session. Files are read on first use."""

    def __init__(self, event: "Event", code: str, number: int, files: List[DataFile]):
        self.event = event
        self.code = code
        self.number = number
        self._files = files

    def __repr__(self):
        return (
            f"<Session season {self.event.season} {self.event.name}: "
            f"{self.name} ({self.code}{self.number})>"
        )

    @property
    def name(self) -> str:
        return SESSION_NAMES[self.code]

    @property
    def segments(self) -> List[str]:
        return sorted({f.segment for f in self._files if f.segment})

    def _load(self, kind: str, parser) -> pd.DataFrame:
        files = sorted(
            (f for f in self._files if f.kind == kind), key=lambda f: f.segment or ""
        )
        if not files:
            raise DataNotFoundError(f"No {kind} file for {self!r}")
        tables = []
        for file in files:
            table = parser(self.event.source.read(file.ref), file.ref)
            table.insert(0, "segment", pd.Series(file.segment, index=table.index, dtype="string"))
            tables.append(table)
        return pd.concat(tables, ignore_index=True)

    @cached_property
    def _results(self) -> pd.DataFrame:
        return self._load("classification", parsers.parse_classification)

    @cached_property
    def _weather(self) -> pd.DataFrame:
        return self._load("weather", parsers.parse_weather)

    @cached_property
    def _laps(self) -> pd.DataFrame:
        laps = self._load("analysis", parsers.parse_analysis)
        laps = laps.sort_values(["segment", "car_number", "lap_number"], ignore_index=True)
        keys = ["segment", "car_number"]
        grouped = laps.groupby(keys, dropna=False)

        # A lap starts in the pits if it has a pit time, follows an in lap,
        # or is the first lap of a practice or qualifying run.
        after_pit = grouped["pit_in"].shift(fill_value=False).astype(bool)
        first = (grouped.cumcount() == 0) & (self.code != "R")
        laps["pit_out"] = laps["pit_time"].notna() | after_pit | first

        laps = self._add_driver_details(laps)
        laps["deleted"] = self._deleted_laps(laps)
        if self.code == "R":
            # Order in which cars completed each lap (before any penalty).
            order = laps.groupby("lap_number")["elapsed"].rank(method="first")
            laps["position"] = order.astype("Int64")
        else:
            laps["position"] = pd.Series(pd.NA, index=laps.index, dtype="Int64")
        laps["time_utc"] = self._utc_times(laps["time_of_day"])
        return laps

    def _optional_results(self) -> Optional[pd.DataFrame]:
        try:
            return self._results
        except DataNotFoundError:
            return None

    def _add_driver_details(self, laps):
        details = ["driver_code", "first_name", "last_name"]
        results = self._optional_results()
        if results is None:
            for column in details:
                laps[column] = pd.Series(pd.NA, index=laps.index, dtype="string")
            return laps
        drivers = results[["car_number", *details]].drop_duplicates("car_number")
        return laps.merge(drivers, on="car_number", how="left")

    def _deleted_laps(self, laps) -> pd.Series:
        """Laps faster than the driver's official best lap in the same segment.

        The files have no "deleted" flag, so this is inferred from the results.
        """
        results = self._optional_results()
        if results is None:
            return pd.Series(False, index=laps.index)
        best = {
            (None if pd.isna(r.segment) else r.segment, r.car_number): r.best_lap_time
            for r in results.itertuples()
        }
        flags = []
        for lap in laps.itertuples():
            key = (None if pd.isna(lap.segment) else lap.segment, lap.car_number)
            official = best.get(key, pd.NaT)
            flags.append(bool(pd.notna(official) and lap.lap_time < official))
        return pd.Series(flags, index=laps.index, dtype=bool)

    def _utc_times(self, time_of_day: pd.Series) -> pd.Series:
        """Convert the local time of day of each lap to a UTC timestamp."""
        empty = pd.Series(pd.NaT, index=time_of_day.index, dtype="datetime64[ns, UTC]")
        if self.event.timezone is None:
            return empty
        try:
            start = self._weather["time_utc"].min()
        except DataNotFoundError:
            return empty
        zone = ZoneInfo(self.event.timezone)
        local_start = start.tz_convert(zone).tz_localize(None)
        local = local_start.normalize() + time_of_day
        # Handle sessions that run past midnight.
        local = local.mask(local - local_start < pd.Timedelta(hours=-12), local + pd.Timedelta(days=1))
        local = local.mask(local - local_start > pd.Timedelta(hours=12), local - pd.Timedelta(days=1))
        return local.dt.tz_localize(zone).dt.tz_convert("UTC").astype(empty.dtype)

    # Copies are returned so that changing a result does not change the cache.

    @property
    def results(self) -> pd.DataFrame:
        """Official classification. Split sessions have one ranking per segment."""
        return self._results.copy()

    @property
    def weather(self) -> pd.DataFrame:
        return self._weather.copy()

    @property
    def laps(self) -> Laps:
        laps = Laps(self._laps.copy())
        laps.session = self
        return laps

    def team_color(self, team: str) -> str:
        """Colour code of a team in this season, from ``teams.json``.

        ``team`` is the full name or a part that matches only one team.
        Unknown teams are grey, with a warning.
        """
        colors = {normalise(n): c for n, c in self.event.team_colors.items()}
        wanted = normalise(team)
        if wanted in colors:
            return colors[wanted]
        matches = [name for name in colors if wanted and wanted in name]
        if len(matches) == 1:
            return colors[matches[0]]
        warnings.warn(
            f"No single colour for team {team!r} in season {self.event.season}: "
            "check teams.json",
            stacklevel=2,
        )
        return UNKNOWN_TEAM_COLOR

    def driver_style(self, driver) -> dict:
        """Plot style of a driver: ``ax.plot(x, y, **session.driver_style("DEN"))``.

        The colour is the team's. The first driver of a team (lowest car number
        in this session) has a solid line and the second a dotted line.
        """
        drivers = self._results.drop_duplicates("car_number")
        if isinstance(driver, str) and not driver.strip().isdigit():
            wanted = normalise(driver)
            found = pd.Series(False, index=drivers.index)
            for column in ("driver_code", "last_name", "full_name"):
                found |= drivers[column].map(
                    lambda v: pd.notna(v) and normalise(v) == wanted
                ).astype(bool)
        else:
            found = (drivers["car_number"] == int(driver)).fillna(False).astype(bool)
        if found.sum() != 1:
            raise DataNotFoundError(f"No single driver {driver!r} in {self!r}")
        row = drivers[found].iloc[0]
        team = normalise(row["team"])
        same_team = drivers["team"].map(lambda v: pd.notna(v) and normalise(v) == team)
        cars = sorted(drivers[same_team.astype(bool)]["car_number"])
        position = cars.index(row["car_number"])
        return {
            "color": self.team_color(row["team"]),
            "linestyle": DRIVER_LINESTYLES[position % len(DRIVER_LINESTYLES)],
        }

    @property
    def date(self):
        """Calendar date of the session (local if the timezone is known)."""
        start = self._weather["time_utc"].min()
        if self.event.timezone:
            start = start.tz_convert(ZoneInfo(self.event.timezone))
        return start.date()


class Event:
    """One round of a season."""

    def __init__(self, source: Source, season: int, round_: int, metadata: dict):
        self.source = source
        self.season = season
        self.round = round_
        self.name: str = metadata.get("name", f"Round {round_}")
        self.country: Optional[str] = metadata.get("country")
        self.timezone: Optional[str] = metadata.get("timezone")

    @property
    def team_colors(self) -> dict:
        """``{team name: colour code}`` for the season of this event."""
        return dict(self.source.team_metadata().get(str(self.season), {}))

    def __repr__(self):
        return f"<Event season {self.season} round {self.round}: {self.name}>"

    @cached_property
    def sessions(self) -> List[Session]:
        grouped = {}
        for file in self.source.files(self.season, self.round):
            grouped.setdefault((file.code, file.number), []).append(file)
        keys = sorted(grouped, key=lambda k: (_SESSION_ORDER[k[0]], k[1]))
        return [Session(self, code, number, grouped[code, number]) for code, number in keys]

    def get_session(self, identifier: str) -> Session:
        """Find a session: "R", "Q", "FP", "FP2", "Race", "Qualifying"..."""
        wanted = str(identifier).strip().upper().replace(" ", "")
        aliases = {"RACE": "R", "QUALIFYING": "Q", "PRACTICE": "FP", "FREEPRACTICE": "FP"}
        for alias, code in sorted(aliases.items(), key=lambda a: -len(a[0])):
            if wanted.startswith(alias):
                wanted = code + wanted[len(alias):]
                break
        code = wanted.rstrip("0123456789")
        number = wanted[len(code):]
        matches = [
            s for s in self.sessions
            if s.code == code and (not number or s.number == int(number))
        ]
        if len(matches) == 1:
            return matches[0]
        available = ", ".join(f"{s.code}{s.number}" for s in self.sessions) or "none"
        problem = "is ambiguous" if matches else "was not found"
        raise DataNotFoundError(
            f"Session {identifier!r} {problem} for {self!r}. Available: {available}"
        )
