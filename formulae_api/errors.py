class FormulaEError(Exception):
    """Base class for all errors raised by this library."""


class DataNotFoundError(FormulaEError):
    """The requested season, event, session or file does not exist."""


class DataFormatError(FormulaEError):
    """A file exists but its content is not in the expected format."""
