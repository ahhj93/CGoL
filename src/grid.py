"""Cells and grid of the game."""

import tkinter as tk
from collections import deque

from patterns import PATTERNS, centre_pattern
from rules import next_state
from settings import ALIVE_COLOUR, DEAD_COLOUR, HISTORY_SIZE


class Cell:
    """One cell of the grid.

    Attributes:
        state: 1 if the cell is alive, 0 if it is dead.
        position: (x, y) coordinates of the top-left corner, in pixels.
        size: Length of a side, in pixels.
        rectangle: Id of the square drawn on the canvas, None before drawing.
    """

    def __init__(
        self, position: tuple[int, int], size: int, state: int = 0
    ) -> None:
        """Create a cell, dead by default and not drawn yet."""
        self.state: int = state  # 1: alive, 0: dead
        self.position: tuple[int, int] = position  # (x, y) of the top-left corner
        self.size: int = size
        self.rectangle: int | None = None  # id of the square drawn on the canvas

    def colour(self) -> str:
        """Return the colour that matches the state of the cell."""
        return ALIVE_COLOUR if self.state == 1 else DEAD_COLOUR

    def draw(self, canvas: tk.Canvas) -> None:
        """Draw the cell on the canvas, or update its square if it already exists."""
        colour: str = self.colour()
        # On very small cells, a gray outline would hide the colour
        outline: str = "gray" if self.size > 3 else colour
        if self.rectangle is None:
            x, y = self.position
            self.rectangle = canvas.create_rectangle(
                x,
                y,
                x + self.size,
                y + self.size,
                fill=colour,
                outline=outline,
            )
        else:
            canvas.itemconfig(self.rectangle, fill=colour, outline=outline)

    def count_live_neighbours(self, grid: "Grid") -> int:
        """Return the number of live neighbours of the cell in the given Grid."""
        x, y = self.position
        cell_row: int = y // self.size
        cell_col: int = x // self.size
        count: int = 0
        for row in range(cell_row - 1, cell_row + 2):
            for col in range(cell_col - 1, cell_col + 2):
                if (
                    0 <= row < grid.rows
                    and 0 <= col < grid.columns
                    and (row, col) != (cell_row, cell_col)
                    and grid.cells[row][col].state == 1
                ):
                    count += 1
        return count


class Grid:
    """The whole grid: its cells, their evolution and mouse clicks.

    Attributes:
        width: Width of the grid, in pixels.
        height: Height of the grid, in pixels.
        cell_size: Length of a side of a cell, in pixels.
        rows: Number of rows.
        columns: Number of columns.
        canvas: Canvas showing the grid, None until draw_grid is called.
        cells: Table of Cell objects, indexed by row then column.
        neighbour_counts: Number of live neighbours of each (row, column).
        colours: Colour of each (row, column).
        live_count: Number of live cells.
        last_drawn: (row, column) of the last cell drawn with the mouse, None
            when the button is not pressed.
        drawn_state: State given to the cells drawn with the mouse.
        history: Snapshots of the previous generations, the latest one last.
    """

    def __init__(self, width: int, height: int, cell_size: int) -> None:
        """Create a grid of dead cells from its dimensions in pixels."""
        self.width: int = width
        self.height: int = height
        self.cell_size: int = cell_size
        self.rows: int = height // cell_size
        self.columns: int = width // cell_size
        self.canvas: tk.Canvas | None = None  # set by draw_grid
        self.cells: list[list[Cell]] = [
            [
                Cell((col * cell_size, row * cell_size), cell_size)
                for col in range(self.columns)
            ]
            for row in range(self.rows)
        ]
        # Key of both dictionaries: (row, column) position of the cell
        self.neighbour_counts: dict[tuple[int, int], int] = {}
        self.colours: dict[tuple[int, int], str] = {}
        for row in range(self.rows):
            for col in range(self.columns):
                self.neighbour_counts[(row, col)] = 0
                self.colours[(row, col)] = self.cells[row][col].colour()
        self.live_count: int = 0
        self.last_drawn: tuple[int, int] | None = None
        self.drawn_state: int = 1
        # When it is full, the oldest snapshot is dropped
        self.history: deque[bytes] = deque(maxlen=HISTORY_SIZE)

    def set_state(self, row: int, col: int, state: int) -> None:
        """Change the state of a cell, update its colour and redraw it."""
        cell: Cell = self.cells[row][col]
        if cell.state != state:
            cell.state = state
            self.live_count += 1 if state == 1 else -1
            self.colours[(row, col)] = cell.colour()
            if self.canvas is not None:
                cell.draw(self.canvas)

    def clear(self) -> None:
        """Kill all the cells."""
        for row in range(self.rows):
            for col in range(self.columns):
                self.set_state(row, col, 0)

    def load_pattern(self, name: str = "Blinker") -> "Grid":
        """Replace the grid with a ready-made pattern, placed in the centre.

        Args:
            name: Name of the pattern, a key of PATTERNS.

        Returns:
            The grid itself.

        Raises:
            ValueError: If the pattern is larger than the grid.
        """
        self.place_pattern(centre_pattern(PATTERNS[name], self.rows, self.columns))
        return self

    def place_pattern(self, positions: list[tuple[int, int]]) -> None:
        """Replace the live cells of the grid.

        Args:
            positions: (row, column) positions of the live cells. Positions
                outside the grid are ignored.
        """
        self.clear()
        self.add_cells(positions)

    def add_cells(self, positions: list[tuple[int, int]]) -> None:
        """Bring cells to life and leave the others unchanged.

        Args:
            positions: (row, column) positions of the cells. Positions
                outside the grid are ignored.
        """
        for row, col in positions:
            if 0 <= row < self.rows and 0 <= col < self.columns:
                self.set_state(row, col, 1)

    def live_positions(self) -> list[tuple[int, int]]:
        """Return the (row, column) positions of the live cells."""
        return [
            (row, col)
            for row in range(self.rows)
            for col in range(self.columns)
            if self.cells[row][col].state == 1
        ]

    def snapshot(self) -> bytes:
        """Return the state of every cell, row by row, in a compact form."""
        return bytes(cell.state for row in self.cells for cell in row)

    def apply_rules(self) -> None:
        """Apply the rules based on neighbour_counts and redraw the cells."""
        for row in range(self.rows):
            for col in range(self.columns):
                neighbours: int = self.neighbour_counts[(row, col)]
                self.set_state(
                    row, col, next_state(self.cells[row][col].state, neighbours)
                )

    def evolve(self) -> "Grid":
        """Move the grid one generation on and return it."""
        self.history.append(self.snapshot())
        for row in range(self.rows):
            for col in range(self.columns):
                cell: Cell = self.cells[row][col]
                self.neighbour_counts[(row, col)] = cell.count_live_neighbours(self)
        self.apply_rules()
        return self

    def go_back(self) -> bool:
        """Return to the previous generation.

        Returns:
            False if there is no earlier generation in the history.
        """
        if not self.history:
            return False
        previous: bytes = self.history.pop()
        for index, state in enumerate(previous):
            self.set_state(index // self.columns, index % self.columns, state)
        return True

    def on_click(self, event: tk.Event) -> None:
        """Toggle the state of the clicked cell."""
        row: int = event.y // self.cell_size
        col: int = event.x // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.columns:
            self.drawn_state = 1 - self.cells[row][col].state
            self.set_state(row, col, self.drawn_state)
            self.last_drawn = (row, col)

    def on_drag(self, event: tk.Event) -> None:
        """Give the new state of the clicked cell to the cells under the mouse."""
        if self.last_drawn is None:
            return
        last_row, last_col = self.last_drawn
        row: int = event.y // self.cell_size
        col: int = event.x // self.cell_size
        # A fast mouse skips cells: draw the whole line since the last one
        steps: int = max(abs(row - last_row), abs(col - last_col))
        for i in range(1, steps + 1):
            line_row: int = last_row + round((row - last_row) * i / steps)
            line_col: int = last_col + round((col - last_col) * i / steps)
            if 0 <= line_row < self.rows and 0 <= line_col < self.columns:
                self.set_state(line_row, line_col, self.drawn_state)
        self.last_drawn = (row, col)

    def on_release(self, _: tk.Event) -> None:
        """Stop drawing when the mouse button is released."""
        self.last_drawn = None


def draw_grid(canvas: tk.Canvas, grid: Grid) -> None:
    """Draw the whole grid on the canvas and attach the canvas to it."""
    canvas.delete("all")
    # + 1 pixel to show the lines of the right and bottom edges
    canvas.config(width=grid.width + 1, height=grid.height + 1)
    grid.canvas = canvas
    for row in grid.cells:
        for cell in row:
            cell.rectangle = None
            cell.draw(canvas)
