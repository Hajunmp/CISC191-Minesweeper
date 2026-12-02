"""Game: ties a Board to the rules of winning/losing and notifies listeners."""
import time
from abc import ABC, abstractmethod
from Model.Board import Board
from Model.Cell import Cell
from Model.Enums import Difficulty, GameState
from Model.Errors import InvalidMoveError


class GameListener(ABC):
    """Interface for anything that wants to hear about game changes
    (the GUI window implements this - observer pattern)."""

    @abstractmethod
    def on_board_changed(self, cells: list[Cell]) -> None:
        ...

    @abstractmethod
    def on_game_over(self, won: bool) -> None:
        ...


class Game:
    """One round of Minesweeper."""

    def __init__(self, difficulty: Difficulty = Difficulty.BEGINNER, board: Board | None = None):
        self._difficulty = difficulty
        self._board = board or Board(difficulty.rows, difficulty.cols, difficulty.mines)
        self._state = GameState.READY
        self._start_time: float | None = None
        self._end_time: float | None = None
        self._listeners: list[GameListener] = []

    # --- properties ---
    @property
    def board(self) -> Board:
        return self._board

    @property
    def difficulty(self) -> Difficulty:
        return self._difficulty

    @property
    def state(self) -> GameState:
        return self._state

    def is_over(self) -> bool:
        return self._state in (GameState.WON, GameState.LOST)

    def elapsed_seconds(self) -> int:
        if self._start_time is None:
            return 0
        end = self._end_time if self._end_time is not None else time.monotonic()
        return int(end - self._start_time)

    def mines_remaining(self) -> int:
        """Mine counter shown in the GUI (can go negative if over-flagged)."""
        return self._board.mine_count - self._board.flag_count()

    # --- listeners ---
    def add_listener(self, listener: GameListener) -> None:
        self._listeners.append(listener)

    def remove_listener(self, listener: GameListener) -> None:
        self._listeners.remove(listener)

    # --- player actions ---
    def left_click(self, row: int, col: int) -> None:
        self._check_playable()
        cell = self._board.cell(row, col)
        if cell.flagged:
            raise InvalidMoveError("Can't reveal a flagged cell - unflag it first.")
        if cell.revealed:
            return  # clicking an open cell does nothing
        self._start_if_needed()
        changed = self._board.reveal(row, col)
        self._after_reveal(changed)

    def right_click(self, row: int, col: int) -> None:
        self._check_playable()
        cell = self._board.cell(row, col)
        if cell.revealed:
            raise InvalidMoveError("Can't flag a revealed cell.")
        self._board.toggle_flag(row, col)
        self._notify_changed([cell])

    def chord(self, row: int, col: int) -> None:
        self._check_playable()
        if not self._board.cell(row, col).revealed:
            raise InvalidMoveError("Chording only works on a revealed number.")
        changed = self._board.chord(row, col)
        self._after_reveal(changed)

    # --- internals ---
    def _check_playable(self) -> None:
        if self.is_over():
            raise InvalidMoveError("The game is over - start a new game.")

    def _start_if_needed(self) -> None:
        if self._state is GameState.READY:
            self._state = GameState.PLAYING
            self._start_time = time.monotonic()

    def _after_reveal(self, changed: list[Cell]) -> None:
        if not changed:
            return
        if any(c.is_mine() for c in changed):
            changed += self._board.reveal_all_mines()
            self._finish(won=False, changed=changed)
        elif self._board.all_safe_revealed():
            self._finish(won=True, changed=changed)
        else:
            self._notify_changed(changed)

    def _finish(self, won: bool, changed: list[Cell]) -> None:
        self._state = GameState.WON if won else GameState.LOST
        self._end_time = time.monotonic()
        self._notify_changed(changed)
        for listener in list(self._listeners):
            listener.on_game_over(won)

    def _notify_changed(self, cells: list[Cell]) -> None:
        for listener in list(self._listeners):
            listener.on_board_changed(cells)