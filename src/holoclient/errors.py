"""Exceptions raised by holoclient."""


class HolodexError(Exception):
    """Base class for every error this package raises."""


class HolodexParseError(HolodexError):
    """A video record from the API is missing a field we need."""


class MissingAPIKeyError(HolodexError):
    """The API key environment variable is not set."""
