# Loading and saving grids as text files
# First line: size N; then one "row column" line per live cell

from grid import Grid
from settings import CELL_SIZE, GRID_WIDTH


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
