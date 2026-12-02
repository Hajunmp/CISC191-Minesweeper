"""Custom exceptions."""


class InvalidMoveError(Exception):
    """Raised when the player tries a move the rules don't allow,
    e.g. revealing a flagged cell or clicking after the game is over."""