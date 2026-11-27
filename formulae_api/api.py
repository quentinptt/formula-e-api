"""Public entry points."""

from __future__ import annotations

import os
from typing import List, Optional, Union

import pandas as pd

from .errors import DataNotFoundError
from .models import Event, Session, normalise
from .sources import LocalSource, Source


class Client:
    """Access to the data of one source."""

    def __init__(self, source: Union[Source, str, os.PathLike, None] = None):
        if source is None:
            source = os.environ.get("FORMULAE_DATA", "data")
        self.source = source if isinstance(source, Source) else LocalSource(source)

    def seasons(self) -> List[int]:
        return self.source.seasons()

    def events(self, season: int) -> List[Event]:
        metadata = self.source.event_metadata().get(str(season), {})
        return [
            Event(self.source, season, r, metadata.get(str(r), {}))
            for r in self.source.rounds(season)
        ]

    def get_event(self, season: int, event: Union[int, str]) -> Event:
        """Find an event by round number or by name (accents and case ignored)."""
        events = self.events(season)
        if isinstance(event, str) and not event.strip().isdigit():
            wanted = normalise(event)
            matches = [e for e in events if normalise(e.name) == wanted]
            if not matches and wanted:
                matches = [e for e in events if wanted in normalise(e.name)]
        else:
            matches = [e for e in events if e.round == int(event)]
        if len(matches) == 1:
            return matches[0]
        available = ", ".join(f"{e.round}: {e.name}" for e in events) or "none"
        problem = "matches several events" if matches else "was not found"
        raise DataNotFoundError(
            f"Event {event!r} {problem} in season {season}. Available: {available}"
        )

    def get_session(self, season: int, event: Union[int, str], session: str) -> Session:
        return self.get_event(season, event).get_session(session)

    def get_schedule(self, season: int) -> pd.DataFrame:
        """The events of a season that have data."""
        return pd.DataFrame(
            [
                {
                    "round": e.round,
                    "name": e.name,
                    "country": e.country,
                    "sessions": [f"{s.code}{s.number}" for s in e.sessions],
                }
                for e in self.events(season)
            ],
            columns=["round", "name", "country", "sessions"],
        )


_default: Optional[Client] = None


def _client() -> Client:
    return _default if _default is not None else Client()


def set_data_dir(path: Union[str, os.PathLike]) -> None:
    """Choose the data folder used by the module level functions."""
    global _default
    _default = Client(path)


def get_seasons() -> List[int]:
    return _client().seasons()


def get_schedule(season: int) -> pd.DataFrame:
    return _client().get_schedule(season)


def get_event(season: int, event: Union[int, str]) -> Event:
    return _client().get_event(season, event)


def get_session(season: int, event: Union[int, str], session: str) -> Session:
    return _client().get_session(season, event, session)
