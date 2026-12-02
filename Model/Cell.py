"""Cell hierarchy: an abstract Cell with MineCell and SafeCell subclasses.

Design decision: a flag is a *state* of a cell (it can be toggled on and
off), so it is a field. Being a mine never changes, so it is a subclass.
"""
from abc import ABC, abstractmethod


class Cell(ABC):
    """One square on the board."""

    def __init__(self, row: int, col: int):
        self._row = row
        self._col = col
        self._revealed = False
        self._flagged = False

    # --- read-only properties (encapsulation) ---
    @property
    def row(self) -> int:
        return self._row

    @property
    def col(self) -> int:
        return self._col

    @property
    def revealed(self) -> bool:
        return self._revealed

    @property
    def flagged(self) -> bool:
        return self._flagged

    # --- behaviour shared by every cell ---
    def reveal(self) -> None:
        """Uncover this cell. Flagged cells can't be revealed."""
        if not self._flagged:
            self._revealed = True

    def toggle_flag(self) -> None:
        """Flag or unflag this cell. Revealed cells can't be flagged."""
        if not self._revealed:
            self._flagged = not self._flagged

    # --- behaviour each subclass defines (polymorphism) ---
    @abstractmethod
    def is_mine(self) -> bool:
        ...

    @abstractmethod
    def display_text(self) -> str:
        """Text the GUI shows once the cell is revealed."""
        ...

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self._row}, {self._col})"


class MineCell(Cell):
    """A cell that holds a mine."""

    def is_mine(self) -> bool:
        return True

    def display_text(self) -> str:
        return "*"


class SafeCell(Cell):
    """A cell without a mine; knows how many neighbours are mines."""

    def __init__(self, row: int, col: int, adjacent_mines: int = 0):
        super().__init__(row, col)
        self._adjacent_mines = adjacent_mines

    @property
    def adjacent_mines(self) -> int:
        return self._adjacent_mines

    @adjacent_mines.setter
    def adjacent_mines(self, value: int) -> None:
        if not 0 <= value <= 8:
            raise ValueError("adjacent_mines must be between 0 and 8")
        self._adjacent_mines = value

    def is_mine(self) -> bool:
        return False

    def display_text(self) -> str:
        return str(self._adjacent_mines) if self._adjacent_mines else ""