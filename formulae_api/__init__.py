"""Load and analyse Formula E timing data."""

from .api import Client, get_event, get_schedule, get_seasons, get_session, set_data_dir
from .errors import DataFormatError, DataNotFoundError, FormulaEError
from .models import Event, Laps, Session
from .sources import DataFile, LocalSource, Source

__version__ = "0.1.0"

__all__ = [
    "Client", "DataFile", "DataFormatError", "DataNotFoundError", "Event", "FormulaEError",
    "Laps", "LocalSource", "Session", "Source", "get_event", "get_schedule", "get_seasons",
    "get_session", "set_data_dir",
]
