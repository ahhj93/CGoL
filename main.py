import random
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

# Alive = 1 / red
# Dead = 0 / white

ROWS = 25
COLUMNS = 25
CELL_SIZE = 20
GRID_WIDTH = COLUMNS * CELL_SIZE
GRID_HEIGHT = ROWS * CELL_SIZE
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
ALIVE_COLOUR = "red"
DEAD_COLOUR = "white"
DELAY_MS = 500
MIN_DELAY_MS = 100
MAX_DELAY_MS = 2000

# Starting patterns: (row, column) positions of the live cells
PATTERNS = {
    # Still lifes
    "Block": [(0, 0), (0, 1), (1, 0), (1, 1)],
    "Beehive": [(0, 1), (0, 2), (1, 0), (1, 3), (2, 1), (2, 2)],
    # Oscillators
    "Blinker": [(0, 0), (0, 1), (0, 2)],
    "Toad": [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)],
    "Beacon": [(0, 0), (0, 1), (1, 0), (2, 3), (3, 2), (3, 3)],
    "Pulsar": (
        [(r, c) for r in (0, 5, 7, 12) for c in (2, 3, 4, 8, 9, 10)]
        + [(r, c) for r in (2, 3, 4, 8, 9, 10) for c in (0, 5, 7, 12)]
    ),
    "Pentadecathlon": (
        [(0, 2), (0, 7), (2, 2), (2, 7)]
        + [(1, c) for c in (0, 1, 3, 4, 5, 6, 8, 9)]
    ),
    # Spaceships
    "Glider": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "Lightweight spaceship": [
        (0, 1), (0, 4), (1, 0), (2, 0), (2, 4), (3, 0), (3, 1), (3, 2), (3, 3)
    ],
    # Six cells that settle into a block after four generations
    "Hexomino": [(0, 1), (1, 0), (1, 1), (1, 2), (1, 3), (1, 4)],
}


def centre_pattern(positions, rows, columns):
    """Shift the positions of a pattern to place it in the centre of the grid."""
    height = max(row for row, _ in positions) + 1
    width = max(col for _, col in positions) + 1
    if height > rows or width > columns:
        raise ValueError("the pattern is too large for this grid")
    top = (rows - height) // 2
    left = (columns - width) // 2
    return [(top + row, left + col) for row, col in positions]


def next_state(state, neighbours):
    """Return the next state of a cell from its number of live neighbours."""
    if state == 1:
        return 1 if neighbours in (2, 3) else 0
    return 1 if neighbours == 3 else 0


# ---------------------------------------------------------------------------
# Console version, without the graphical interface
# The grid is a two-dimensional table of 0s and 1s.
# ---------------------------------------------------------------------------

# Key: (row, column) position; value: number of live neighbours
neighbour_counts = {}


def create_empty_grid():
    return [[0 for _ in range(COLUMNS)] for _ in range(ROWS)]


def count_live_neighbours(grid, x, y):
    """Count the live neighbours of the cell at row x and column y."""
    count = 0
    for row in range(x - 1, x + 2):
        for col in range(y - 1, y + 2):
            if (
                0 <= row < len(grid)
                and 0 <= col < len(grid[row])
                and (row, col) != (x, y)
                and grid[row][col] == 1
            ):
                count += 1
    return count


def apply_rules(grid):
    """Update the grid with the rules, based on neighbour_counts (see evolve)."""
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            neighbours = neighbour_counts[(row, col)]
            grid[row][col] = next_state(grid[row][col], neighbours)


def evolve(grid):
    """Fill neighbour_counts, move the grid one generation on and return it."""
    neighbour_counts.clear()
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            neighbour_counts[(row, col)] = count_live_neighbours(grid, row, col)
    apply_rules(grid)
    return grid


def print_grid(grid):
    for row in grid:
        print(row)


def main_console(generations=4):
    grid = create_empty_grid()
    for row, col in centre_pattern(PATTERNS["Blinker"], ROWS, COLUMNS):
        grid[row][col] = 1
    print("Generation: 0")
    print_grid(grid)
    for generation in range(1, generations + 1):
        grid = evolve(grid)
        print(f"Generation: {generation}")
        print_grid(grid)


# ---------------------------------------------------------------------------
# Graphical version
# ---------------------------------------------------------------------------


class Cell:
    def __init__(self, position, size, state=0):
        self.state = state  # 1: alive, 0: dead
        self.position = position  # (x, y) coordinates of the top-left corner
        self.size = size
        self.rectangle = None  # id of the square drawn on the canvas

    def colour(self):
        return ALIVE_COLOUR if self.state == 1 else DEAD_COLOUR

    def draw(self, canvas):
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
    def __init__(self, width, height, cell_size):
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
        for row in range(self.rows):
            for col in range(self.columns):
                self.set_state(row, col, 0)

    def load_pattern(self, name="Blinker"):
        self.place_pattern(centre_pattern(PATTERNS[name], self.rows, self.columns))
        return self

    def display(self):
        print_grid([[cell.state for cell in row] for row in self.cells])

    def place_pattern(self, positions):
        self.clear()
        for row, col in positions:
            if 0 <= row < self.rows and 0 <= col < self.columns:
                self.set_state(row, col, 1)

    def live_positions(self):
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
    """Draw the whole grid on the canvas and attach the grid to it."""
    canvas.delete("all")
    # + 1 pixel to show the lines of the right and bottom edges
    canvas.config(width=grid.width + 1, height=grid.height + 1)
    grid.canvas = canvas
    for row in grid.cells:
        for cell in row:
            cell.rectangle = None
            cell.draw(canvas)


# ---------------------------------------------------------------------------
# Loading and saving grids as text files
# First line: size N; then one "row column" line per live cell
# ---------------------------------------------------------------------------


def load_grid(filename):
    """Return the square grid described in the file."""
    try:
        with open(filename, encoding="utf-8-sig") as file:
            numbers = [
                [int(word) for word in line.split()] for line in file if line.strip()
            ]
    except ValueError:
        raise ValueError("the file must contain only whole numbers")
    if not numbers or len(numbers[0]) != 1:
        raise ValueError("the first line must contain the size of the grid")
    size = numbers[0][0]
    if not 1 <= size <= GRID_WIDTH:
        raise ValueError(f"the size must be between 1 and {GRID_WIDTH}")
    positions = numbers[1:]
    for position in positions:
        if len(position) != 2 or not all(0 <= n < size for n in position):
            raise ValueError(
                f"invalid position: {' '.join(map(str, position))} "
                f"(expected a row and a column between 0 and {size - 1})"
            )

    # Cells keep their normal size, or shrink if the grid does not fit
    cell_size = min(CELL_SIZE, GRID_WIDTH // size)
    grid = Grid(size * cell_size, size * cell_size, cell_size)
    grid.place_pattern(positions)
    return grid


def save_grid(grid, filename):
    if grid.rows != grid.columns:
        raise ValueError("only square grids can be saved")
    with open(filename, "w", encoding="utf-8") as file:
        file.write(f"{grid.rows}\n")
        for row, col in grid.live_positions():
            file.write(f"{row} {col}\n")


# ---------------------------------------------------------------------------
# Main program
# ---------------------------------------------------------------------------


def main():
    window = tk.Tk()
    window.title("Game of Life")
    window.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

    controls = tk.Frame(window)
    controls.pack(side=tk.TOP, pady=6)

    btn_start = tk.Button(controls, text="Start", width=8)
    btn_start.pack(side=tk.LEFT, padx=4)

    btn_stop = tk.Button(controls, text="Stop", width=8)
    btn_stop.pack(side=tk.LEFT, padx=4)

    btn_step = tk.Button(controls, text="Step", width=8)
    btn_step.pack(side=tk.LEFT, padx=4)

    btn_reset = tk.Button(controls, text="Reset", width=8)
    btn_reset.pack(side=tk.LEFT, padx=4)

    btn_random = tk.Button(controls, text="Random", width=8)
    btn_random.pack(side=tk.LEFT, padx=4)

    btn_clear = tk.Button(controls, text="Clear", width=8)
    btn_clear.pack(side=tk.LEFT, padx=4)

    btn_quit = tk.Button(controls, text="Quit", width=8, command=window.destroy)
    btn_quit.pack(side=tk.LEFT, padx=4)

    info = tk.Frame(window)
    info.pack(side=tk.TOP)

    label_generation = tk.Label(info, text="Generation: 0", width=18)
    label_generation.pack(side=tk.LEFT, padx=8)

    tk.Label(info, text="Delay (ms)").pack(side=tk.LEFT)
    delay_scale = tk.Scale(
        info,
        from_=MIN_DELAY_MS,
        to=MAX_DELAY_MS,
        orient=tk.HORIZONTAL,
        length=140,
    )
    delay_scale.set(DELAY_MS)
    delay_scale.pack(side=tk.LEFT, padx=6)

    canvas = tk.Canvas(window, highlightthickness=0)
    canvas.pack(pady=4)

    grid = Grid(GRID_WIDTH, GRID_HEIGHT, CELL_SIZE)
    starting_cells = []  # live cells at generation 0, for "Reset"
    generation = 0
    delay_ms = DELAY_MS
    next_loop = None  # id of the next scheduled call to loop, None when stopped

    def set_generation(number):
        nonlocal generation
        generation = number
        label_generation.config(text=f"Generation: {generation}")

    def advance():
        nonlocal starting_cells
        if generation == 0:
            starting_cells = grid.live_positions()
        grid.evolve()
        set_generation(generation + 1)

    def loop():
        nonlocal next_loop
        advance()
        next_loop = window.after(delay_ms, loop)

    def start():
        if next_loop is None:
            loop()

    def stop():
        nonlocal next_loop
        if next_loop is not None:
            window.after_cancel(next_loop)
            next_loop = None

    def step():
        stop()
        advance()

    def reset_grid():
        stop()
        if generation > 0:
            grid.place_pattern(starting_cells)
            set_generation(0)

    def randomize_grid():
        stop()
        for row in range(grid.rows):
            for col in range(grid.columns):
                grid.set_state(row, col, random.randint(0, 1))
        set_generation(0)

    def clear_grid():
        stop()
        grid.clear()
        set_generation(0)

    def choose_pattern(name):
        stop()
        try:
            grid.load_pattern(name)
        except ValueError as error:
            messagebox.showerror("Cannot place pattern", f"{name}: {error}.")
            return
        set_generation(0)

    def load():
        nonlocal grid
        stop()
        filename = filedialog.askopenfilename(
            title="Load a grid", filetypes=[("Text file", "*.txt")]
        )
        if not filename:
            return
        try:
            grid = load_grid(filename)
        except (OSError, ValueError) as error:
            messagebox.showerror("Cannot load grid", str(error))
            return
        draw_grid(canvas, grid)
        set_generation(0)

    def save():
        stop()
        filename = filedialog.asksaveasfilename(
            title="Save the grid",
            initialfile="final_grid.txt",
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt")],
        )
        if not filename:
            return
        try:
            save_grid(grid, filename)
        except (OSError, ValueError) as error:
            messagebox.showerror("Cannot save grid", str(error))

    def update_delay(_=None):
        nonlocal delay_ms
        delay_ms = delay_scale.get()

    def click(event):
        stop()
        grid.on_click(event)

    menu_bar = tk.Menu(window)
    file_menu = tk.Menu(menu_bar, tearoff=False)
    file_menu.add_command(label="Load...", command=load)
    file_menu.add_command(label="Save...", command=save)
    menu_bar.add_cascade(label="File", menu=file_menu)
    patterns_menu = tk.Menu(menu_bar, tearoff=False)
    for name in PATTERNS:
        patterns_menu.add_command(
            label=name, command=lambda name=name: choose_pattern(name)
        )
    menu_bar.add_cascade(label="Patterns", menu=patterns_menu)
    window.config(menu=menu_bar)

    canvas.bind("<Button-1>", click)
    btn_start.config(command=start)
    btn_stop.config(command=stop)
    btn_step.config(command=step)
    btn_reset.config(command=reset_grid)
    btn_random.config(command=randomize_grid)
    btn_clear.config(command=clear_grid)
    delay_scale.config(command=update_delay)

    draw_grid(canvas, grid)
    window.mainloop()


if __name__ == "__main__":
    # "python main.py console" runs the console version
    if "console" in sys.argv[1:]:
        main_console()
    else:
        main()
