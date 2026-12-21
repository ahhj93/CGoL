"""Loading and saving grids as text files.

The first line is the size N of the grid. Each following line gives the
"row column" position of one live cell, numbered from 0 to N - 1.
"""

from grid import Grid
from settings import CELL_SIZE, GRID_WIDTH


def load_grid(filename: str) -> Grid:
    """Read a square grid from a text file.

    Args:
        filename: Path of the file to read.

    Returns:
        A new Grid containing the live cells of the file.

    Raises:
        OSError: If the file cannot be read.
        ValueError: If the content of the file is not valid.
    """
    try:
        with open(filename, encoding="utf-8-sig") as file:
            numbers: list[list[int]] = [
                [int(word) for word in line.split()] for line in file if line.strip()
            ]
    except ValueError:
        raise ValueError("the file must contain only whole numbers")
    if not numbers or len(numbers[0]) != 1:
        raise ValueError("the first line must contain the size of the grid")
    size: int = numbers[0][0]
    if not 1 <= size <= GRID_WIDTH:
        raise ValueError(f"the size must be between 1 and {GRID_WIDTH}")
    for position in numbers[1:]:
        if len(position) != 2 or not all(0 <= n < size for n in position):
            raise ValueError(
                f"invalid position: {' '.join(map(str, position))} "
                f"(expected a row and a column between 0 and {size - 1})"
            )

    # Cells keep their normal size, or shrink if the grid does not fit
    cell_size: int = min(CELL_SIZE, GRID_WIDTH // size)
    grid: Grid = Grid(size * cell_size, size * cell_size, cell_size)
    grid.place_pattern([(row, col) for row, col in numbers[1:]])
    return grid


def save_grid(grid: Grid, filename: str) -> None:
    """Write a square grid to a text file.

    Args:
        grid: Grid to save.
        filename: Path of the file to write, replaced if it exists.

    Raises:
        OSError: If the file cannot be written.
        ValueError: If the grid is not square.
    """
    if grid.rows != grid.columns:
        raise ValueError("only square grids can be saved")
    with open(filename, "w", encoding="utf-8") as file:
        file.write(f"{grid.rows}\n")
        for row, col in grid.live_positions():
            file.write(f"{row} {col}\n")
