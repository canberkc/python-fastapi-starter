class InvalidPlayer(ValueError):
    """The supplied attributes cannot describe a player."""


class InvalidPagination(ValueError):
    """The requested page is outside the supported range."""


class PlayerNotFound(Exception):
    """The requested player does not exist."""
