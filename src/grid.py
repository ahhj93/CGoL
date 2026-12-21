"""Cells and grid of the graphical version."""

from console import print_grid
from patterns import PATTERNS, centre_pattern
from rules import next_state
from settings import ALIVE_COLOUR, DEAD_COLOUR


class Cell:
    """One cell of the grid.

    Attributes:
        state: 1 if the cell is alive, 0 if it is dead.
        position: (x, y) coordinates of the top-left corner, in pixels.
        size: Length of a side, in pixels.
        rectangle: Id of the square drawn on the canvas, None before drawing.
    """

    def __init__(self, position, size, state=0):
        """Create a cell, dead by default and not drawn yet."""
        self.state = state  # 1: alive, 0: dead
        self.position = position  # (x, y) coordinates of the top-left corner
        self.size = size
        self.rectangle = None  # id of the square drawn on the canvas

    def colour(self):
        """Return the colour that matches the state of the cell."""
        return ALIVE_COLOUR if self.state == 1 else DEAD_COLOUR

    def draw(self, canvas):
        """Draw the cell on the canvas, or update its square if it already exists."""
        colour = self.colour()
        # On very small cells, a gray outline would hide the colour
        outline = "gray" if self.size > 3 else colour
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

    def count_live_neighbours(self, grid):
        """Return the number of live neighbours of the cell in the given Grid."""
        x, y = self.position
        cell_row = y // self.size
        cell_col = x // self.size
        count = 0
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
    """

    def __init__(self, width, height, cell_size):
        """Create a grid of dead cells from its dimensions in pixels."""
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.rows = height // cell_size
        self.columns = width // cell_size
        self.canvas = None  # set by draw_grid
        self.cells = [
            [
                Cell((col * cell_size, row * cell_size), cell_size)
                for col in range(self.columns)
            ]
            for row in range(self.rows)
        ]
        # Key of both dictionaries: (row, column) position of the cell
        self.neighbour_counts = {}
        self.colours = {}
        for row in range(self.rows):
            for col in range(self.columns):
                self.neighbour_counts[(row, col)] = 0
                self.colours[(row, col)] = self.cells[row][col].colour()

    def set_state(self, row, col, state):
        """Change the state of a cell, update its colour and redraw it."""
        cell = self.cells[row][col]
        if cell.state != state:
            cell.state = state
            self.colours[(row, col)] = cell.colour()
            if self.canvas is not None:
                cell.draw(self.canvas)

    def clear(self):
        """Kill all the cells."""
        for row in range(self.rows):
            for col in range(self.columns):
                self.set_state(row, col, 0)

    def load_pattern(self, name="Blinker"):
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

    def display(self):
        """Print the grid in the console as 0s and 1s."""
        print_grid([[cell.state for cell in row] for row in self.cells])

    def place_pattern(self, positions):
        """Replace the live cells of the grid.

        Args:
            positions: (row, column) positions of the live cells. Positions
                outside the grid are ignored.
        """
        self.clear()
        for row, col in positions:
            if 0 <= row < self.rows and 0 <= col < self.columns:
                self.set_state(row, col, 1)

    def live_positions(self):
        """Return the (row, column) positions of the live cells."""
        return [
            (row, col)
            for row in range(self.rows)
            for col in range(self.columns)
            if self.cells[row][col].state == 1
        ]

    def apply_rules(self):
        """Apply the rules based on neighbour_counts and redraw the cells."""
        for row in range(self.rows):
            for col in range(self.columns):
                neighbours = self.neighbour_counts[(row, col)]
                self.set_state(
                    row, col, next_state(self.cells[row][col].state, neighbours)
                )

    def evolve(self):
        """Move the grid one generation on and return it."""
        for row in range(self.rows):
            for col in range(self.columns):
                cell = self.cells[row][col]
                self.neighbour_counts[(row, col)] = cell.count_live_neighbours(self)
        self.apply_rules()
        return self

    def on_click(self, event):
        """Toggle the state of the clicked cell."""
        row = event.y // self.cell_size
        col = event.x // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.columns:
            self.set_state(row, col, 1 - self.cells[row][col].state)


def draw_grid(canvas, grid):
    """Draw the whole grid on the canvas and attach the canvas to it."""
    canvas.delete("all")
    # + 1 pixel to show the lines of the right and bottom edges
    canvas.config(width=grid.width + 1, height=grid.height + 1)
    grid.canvas = canvas
    for row in grid.cells:
        for cell in row:
            cell.rectangle = None
            cell.draw(canvas)
