"""Where the data files come from.

Only this module knows how files are stored. To read from somewhere else
(a server, a cache), subclass ``Source`` and pass it to ``Client``.
"""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from .errors import DataFormatError, DataNotFoundError

# Examples: "R01 Analysis_Race.CSV", "FP01 Weather.CSV",
#           "Q01 Classification_Qualifying Group A.CSV"
_FILENAME = re.compile(
    r"^(?P<code>FP|Q|R)(?P<number>\d+)\s+"
    r"(?P<kind>Analysis|Classification|Weather)"
    r"(?:_(?P<label>.*))?\.csv$",
    re.IGNORECASE,
)
_SESSION_WORDS = re.compile(r"^(free practice|practice|qualifying|race)\b", re.IGNORECASE)


@dataclass(frozen=True)
class DataFile:
    code: str  # "FP", "Q" or "R"
    number: int
    kind: str  # "analysis", "classification" or "weather"
    segment: Optional[str]  # e.g. "Group A", None if the session is not split
    ref: str  # identifier understood by the source that listed the file


def parse_filename(name: str, ref: str) -> Optional[DataFile]:
    """Describe a data file from its name, or return None if it is not one."""
    match = _FILENAME.match(name)
    if not match:
        return None
    segment = _SESSION_WORDS.sub("", (match["label"] or "").strip()).strip(" _-")
    return DataFile(
        code=match["code"].upper(),
        number=int(match["number"]),
        kind=match["kind"].lower(),
        segment=segment or None,
        ref=ref,
    )


class Source(ABC):
    @abstractmethod
    def seasons(self) -> List[int]:
        """Season numbers that have data."""

    @abstractmethod
    def rounds(self, season: int) -> List[int]:
        """Round numbers that have data in a season."""

    @abstractmethod
    def files(self, season: int, round_: int) -> List[DataFile]:
        """Data files of one event."""

    @abstractmethod
    def read(self, ref: str) -> str:
        """Text content of a file."""

    def event_metadata(self) -> Dict[str, Dict[str, dict]]:
        """``{season: {round: {"name", "country", "timezone"}}}``"""
        return {}

    def team_metadata(self) -> Dict[str, Dict[str, str]]:
        """``{season: {team name: colour code}}``"""
        return {}


class LocalSource(Source):
    """Files laid out as ``<root>/<season>/<round>/<file>.CSV``."""

    def __init__(self, root):
        self.root = Path(root).expanduser()

    def __repr__(self):
        return f"LocalSource({str(self.root)!r})"

    @staticmethod
    def _numbered_dirs(path: Path) -> List[int]:
        return sorted(int(p.name) for p in path.iterdir() if p.is_dir() and p.name.isdigit())

    def seasons(self):
        if not self.root.is_dir():
            raise DataNotFoundError(
                f"Data folder not found: {self.root.resolve()}. "
                "Use set_data_dir() or the FORMULAE_DATA environment variable."
            )
        return self._numbered_dirs(self.root)

    def rounds(self, season):
        if season not in self.seasons():
            raise DataNotFoundError(f"No data for season {season}. Available: {self.seasons()}")
        return self._numbered_dirs(self.root / str(season))

    def files(self, season, round_):
        if round_ not in self.rounds(season):
            raise DataNotFoundError(
                f"No data for season {season}, round {round_}. Available: {self.rounds(season)}"
            )
        folder = self.root / str(season) / str(round_)
        found = (parse_filename(p.name, str(p)) for p in sorted(folder.iterdir()) if p.is_file())
        return [f for f in found if f is not None]

    def read(self, ref):
        try:
            return Path(ref).read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as error:
            raise DataFormatError(f"{ref} is not UTF-8: {error}") from error

    def event_metadata(self):
        return self._read_json("events.json")

    def team_metadata(self):
        return self._read_json("teams.json")

    def _read_json(self, name: str) -> dict:
        path = self.root / name
        if not path.is_file():
            return {}
        try:
            return json.loads(path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as error:
            raise DataFormatError(f"{path} is not valid JSON: {error}") from error
