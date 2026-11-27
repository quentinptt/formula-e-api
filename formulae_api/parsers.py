"""Turn the raw CSV files into DataFrames with clean names and types."""

from __future__ import annotations

import csv
import io
import re
from typing import Iterable, List, Optional

import pandas as pd

from .errors import DataFormatError

_LAPS_BEHIND = re.compile(r"^\+?\s*(\d+)\s*laps?$", re.IGNORECASE)


def read_table(text: str, required: Iterable[str], name: str) -> pd.DataFrame:
    """Read a ``;`` separated file as strings, with stripped headers and values."""
    rows = [r for r in csv.reader(io.StringIO(text), delimiter=";") if any(c.strip() for c in r)]
    if not rows:
        raise DataFormatError(f"{name} is empty")
    header = [h.strip() for h in rows[0]]
    missing = [c for c in required if c not in header]
    if missing:
        raise DataFormatError(f"{name} is missing columns: {', '.join(missing)}")
    records = []
    for row in rows[1:]:
        row = [c.strip() for c in row] + [""] * (len(header) - len(row))
        records.append({h: row[i] for i, h in enumerate(header) if h})
    return pd.DataFrame(records, columns=[h for h in header if h], dtype=object)


def parse_duration(value: str) -> pd.Timedelta:
    """Parse ``25.217``, ``1:23.494``, ``1:00:14.674`` or ``+1.349``."""
    value = (value or "").strip().lstrip("+")
    if value in ("", "-"):
        return pd.NaT
    try:
        parts = [float(p) for p in value.split(":")]
    except ValueError:
        raise DataFormatError(f"Not a duration: {value!r}") from None
    seconds = 0.0
    for part in parts:
        seconds = seconds * 60 + part
    return pd.Timedelta(milliseconds=round(seconds * 1000))


def parse_gap(value: str):
    """Return ``(time gap, laps behind)``. The leader's ``-`` means no gap."""
    value = (value or "").strip()
    if value == "":
        return pd.NaT, pd.NA
    if value == "-":
        return pd.Timedelta(0), 0
    laps = _LAPS_BEHIND.match(value)
    if laps:
        return pd.NaT, int(laps[1])
    return parse_duration(value), 0


def _column(table: pd.DataFrame, name: str) -> pd.Series:
    """A column by name, or empty strings if this file does not have it."""
    if name in table:
        return table[name]
    return pd.Series("", index=table.index, dtype=object)


def _text(table, name) -> pd.Series:
    return _column(table, name).replace("", pd.NA).astype("string")


def _integer(table, name) -> pd.Series:
    return pd.to_numeric(_column(table, name).replace("", None)).astype("Int64")


def _number(table, name) -> pd.Series:
    values = _column(table, name).str.replace(",", ".", regex=False)
    return pd.to_numeric(values.replace("", None)).astype("float64")


def _duration(table, name) -> pd.Series:
    return pd.Series(
        [parse_duration(v) for v in _column(table, name)],
        index=table.index,
        dtype="timedelta64[ns]",
    )


def _boolean(table, name) -> pd.Series:
    values = _column(table, name).str.lower()
    return values.map({"true": True, "false": False}).astype("boolean")


def parse_analysis(text: str, name: str = "analysis file") -> pd.DataFrame:
    """One row per car and lap."""
    t = read_table(text, ["NUMBER", "LAP_NUMBER", "LAP_TIME", "ELAPSED"], name)
    return pd.DataFrame(
        {
            "car_number": _integer(t, "NUMBER"),
            "driver_name": _text(t, "DRIVER_NAME"),
            "team": _text(t, "TEAM"),
            "manufacturer": _text(t, "MANUFACTURER"),
            "group": _text(t, "GROUP"),
            "lap_number": _integer(t, "LAP_NUMBER"),
            "lap_time": _duration(t, "LAP_TIME"),
            "s1": _duration(t, "S1"),
            "s2": _duration(t, "S2"),
            "s3": _duration(t, "S3"),
            "avg_speed_kph": _number(t, "KPH"),
            "top_speed_kph": _number(t, "TOP_SPEED"),
            "elapsed": _duration(t, "ELAPSED"),
            "time_of_day": _duration(t, "HOUR"),
            "pit_in": _column(t, "CROSSING_FINISH_LINE_IN_PIT").str.upper() == "B",
            "pit_time": _duration(t, "PIT_TIME"),
            "attack_mode": _boolean(t, "ATTACK_MODE"),
            "lap_improvement": _integer(t, "LAP_IMPROVEMENT"),
            "s1_improvement": _integer(t, "S1_IMPROVEMENT"),
            "s2_improvement": _integer(t, "S2_IMPROVEMENT"),
            "s3_improvement": _integer(t, "S3_IMPROVEMENT"),
        }
    )


def parse_classification(text: str, name: str = "classification file") -> pd.DataFrame:
    """One row per driver, in finishing order.

    Race files and practice/qualifying files use different column names;
    both are mapped to the same output columns.
    """
    t = read_table(text, ["NUMBER"], name)
    is_race = "POSITION" in t
    if not is_race and "POS" not in t:
        raise DataFormatError(f"{name} has neither a POSITION nor a POS column")

    gaps = [parse_gap(v) for v in _column(t, "GAP_FIRST")]
    intervals = [parse_gap(v) for v in _column(t, "GAP_PREVIOUS")]

    def times(pairs):
        return pd.Series([p[0] for p in pairs], index=t.index, dtype="timedelta64[ns]")

    def laps(pairs):
        return pd.Series([p[1] for p in pairs], index=t.index, dtype="Int64")

    first = _text(t, "DRIVER_FIRSTNAME")
    last = _text(t, "DRIVER_SECONDNAME")
    return pd.DataFrame(
        {
            "position": _integer(t, "POSITION" if is_race else "POS"),
            "car_number": _integer(t, "NUMBER"),
            "driver_code": _text(t, "DRIVER_SHORTNAME"),
            "first_name": first,
            "last_name": last,
            "full_name": first.str.cat(last, sep=" "),
            "country": _text(t, "DRIVER_COUNTRY"),
            "team": _text(t, "TEAM"),
            "vehicle": _text(t, "VEHICLE"),
            "tyres": _text(t, "TIRES"),
            "group": _text(t, "GROUP"),
            "status": _text(t, "STATUS"),
            "laps": _integer(t, "LAPS"),
            "total_time": _duration(t, "TOTAL_TIME"),
            "gap_to_leader": times(gaps),
            "laps_behind_leader": laps(gaps),
            "gap_to_previous": times(intervals),
            "laps_behind_previous": laps(intervals),
            "best_lap_time": _duration(t, "FL_TIME" if is_race else "TIME"),
            "best_lap_number": _integer(t, "FL_LAPNUM" if is_race else "LAP"),
            "best_lap_kph": _number(t, "FL_KPH" if is_race else "KPH"),
        }
    )


def parse_weather(text: str, name: str = "weather file") -> pd.DataFrame:
    """One row per weather sample. ``-999`` means no value."""
    t = read_table(text, ["TIME_UTC_SECONDS"], name)
    columns = {
        "air_temp": "AIR_TEMP",
        "track_temp": "TRACK_TEMP",
        "humidity": "HUMIDITY",
        "pressure": "PRESSURE",
        "wind_speed": "WIND_SPEED",
        "wind_direction": "WIND_DIRECTION",
        "rain": "RAIN",
    }
    data = {"time_utc": pd.to_datetime(_integer(t, "TIME_UTC_SECONDS"), unit="s", utc=True)}
    for new, old in columns.items():
        values = _number(t, old)
        data[new] = values.mask(values == -999)
    return pd.DataFrame(data).sort_values("time_utc", ignore_index=True)
