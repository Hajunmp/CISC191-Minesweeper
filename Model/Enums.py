"""Enums for difficulty levels and game states."""
from enum import Enum


class Difficulty(Enum):
    """Board size and mine count for each difficulty level."""
    BEGINNER = (9, 9, 10)
    INTERMEDIATE = (16, 16, 40)
    EXPERT = (16, 30, 99)

    def __init__(self, rows: int, cols: int, mines: int):
        self.rows = rows
        self.cols = cols
        self.mines = mines

    @property
    def label(self) -> str:
        return self.name.capitalize()


class GameState(Enum):
    """Where the game is in its lifecycle."""
    READY = "ready"      # board shown, no click yet (mines not placed)
    PLAYING = "playing"  # timer running
    WON = "won"
    LOST = "lost"