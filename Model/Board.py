"""The Board: a 2D grid of Cells plus the rules for revealing them."""
import random
from collections import deque
from Model.Cell import Cell, MineCell, SafeCell


class Board:
    """Holds the grid and handles mine placement, flood fill and chording.

    Mines are placed lazily on the first reveal so the first click is
    always safe (and is never next to a mine, so it opens an area).
    """

    def __init__(self, rows: int, cols: int, mine_count: int, rng: random.Random | None = None):
        if rows <= 0 or cols <= 0:
            raise ValueError("rows and cols must be positive")
        if not 0 < mine_count <= rows * cols - 9:
            raise ValueError("too many mines for this board size")
        self._rows = rows
        self._cols = cols
        self._mine_count = mine_count
        self._rng = rng or random.Random()
        self._mines_placed = False
        # Until mines are placed, every cell is a SafeCell.
        self._grid: list[list[Cell]] = [
            [SafeCell(r, c) for c in range(cols)] for r in range(rows)
        ]

    # --- properties ---
    @property
    def rows(self) -> int:
        return self._rows

    @property
    def cols(self) -> int:
        return self._cols

    @property
    def mine_count(self) -> int:
        return self._mine_count

    @property
    def mines_placed(self) -> bool:
        return self._mines_placed

    def cell(self, row: int, col: int) -> Cell:
        self._check_bounds(row, col)
        return self._grid[row][col]

    def cells(self):
        """Yield every cell, row by row."""
        for row in self._grid:
            yield from row

    def flag_count(self) -> int:
        return sum(1 for c in self.cells() if c.flagged)

    # --- setup ---
    def place_mines(self, safe_row: int, safe_col: int) -> None:
        """Randomly place mines, keeping (safe_row, safe_col) and its
        neighbours mine-free, then count adjacent mines for each safe cell."""
        self._check_bounds(safe_row, safe_col)
        protected = {(safe_row, safe_col)} | {
            (c.row, c.col) for c in self.neighbors(safe_row, safe_col)
        }
        candidates = [
            (r, c) for r in range(self._rows) for c in range(self._cols)
            if (r, c) not in protected
        ]
        for r, c in self._rng.sample(candidates, self._mine_count):
            self._grid[r][c] = MineCell(r, c)
        self._count_adjacent_mines()
        self._mines_placed = True

    def _count_adjacent_mines(self) -> None:
        for cell in self.cells():
            if isinstance(cell, SafeCell):
                cell.adjacent_mines = sum(
                    1 for n in self.neighbors(cell.row, cell.col) if n.is_mine()
                )

    # --- queries ---
    def neighbors(self, row: int, col: int) -> list[Cell]:
        """The up-to-8 cells touching (row, col)."""
        result = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                r, c = row + dr, col + dc
                if 0 <= r < self._rows and 0 <= c < self._cols:
                    result.append(self._grid[r][c])
        return result

    def all_safe_revealed(self) -> bool:
        """True when every non-mine cell is revealed (the win condition)."""
        return all(c.revealed for c in self.cells() if not c.is_mine())

    # --- actions ---
    def reveal(self, row: int, col: int) -> list[Cell]:
        """Reveal a cell. If it has 0 adjacent mines, flood-fill outward
        (breadth-first with a deque). Returns the cells that changed."""
        if not self._mines_placed:
            self.place_mines(row, col)
        start = self.cell(row, col)
        if start.revealed or start.flagged:
            return []

        changed: list[Cell] = []
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            if cell.revealed or cell.flagged:
                continue
            cell.reveal()
            changed.append(cell)
            if isinstance(cell, SafeCell) and cell.adjacent_mines == 0:
                queue.extend(n for n in self.neighbors(cell.row, cell.col) if not n.revealed)
        return changed

    def chord(self, row: int, col: int) -> list[Cell]:
        """On a revealed number whose flag count matches it, reveal all
        unflagged neighbours. Returns the cells that changed."""
        cell = self.cell(row, col)
        if not (cell.revealed and isinstance(cell, SafeCell)):
            return []
        around = self.neighbors(row, col)
        if sum(1 for n in around if n.flagged) != cell.adjacent_mines:
            return []
        changed: list[Cell] = []
        for n in around:
            if not n.flagged and not n.revealed:
                changed.extend(self.reveal(n.row, n.col))
        return changed

    def toggle_flag(self, row: int, col: int) -> Cell:
        cell = self.cell(row, col)
        cell.toggle_flag()
        return cell

    def reveal_all_mines(self) -> list[Cell]:
        """Used when the game is lost so the GUI can show every mine."""
        changed = []
        for c in self.cells():
            if c.is_mine() and not c.revealed and not c.flagged:
                c.reveal()
                changed.append(c)
        return changed

    # --- helpers ---
    def _check_bounds(self, row: int, col: int) -> None:
        if not (0 <= row < self._rows and 0 <= col < self._cols):
            raise IndexError(f"({row}, {col}) is outside the board")

    def __str__(self) -> str:
        """Text view for debugging: '#' hidden, 'F' flag."""
        lines = []
        for row in self._grid:
            chars = []
            for c in row:
                if c.flagged:
                    chars.append("F")
                elif not c.revealed:
                    chars.append("#")
                else:
                    chars.append(c.display_text() or ".")
            lines.append(" ".join(chars))
        return "\n".join(lines)