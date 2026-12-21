"""Console version, without the graphical interface.

The grid is a two-dimensional table of 0s (dead) and 1s (alive).
"""

from patterns import PATTERNS, centre_pattern
from rules import next_state
from settings import COLUMNS, ROWS

# Key: (row, column) position; value: number of live neighbours
neighbour_counts = {}


def create_empty_grid():
    """Return a table of ROWS x COLUMNS dead cells."""
    return [[0 for _ in range(COLUMNS)] for _ in range(ROWS)]


def count_live_neighbours(grid, x, y):
    """Count the live neighbours of a cell.

    Args:
        grid: Table of 0s and 1s.
        x: Row of the cell.
        y: Column of the cell.

    Returns:
        The number of live neighbours, from 0 to 8.
    """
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
    """Update the grid in place with the rules of the game.

    The neighbours must already be counted in neighbour_counts (see evolve).

    Args:
        grid: Table of 0s and 1s, modified in place.
    """
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            neighbours = neighbour_counts[(row, col)]
            grid[row][col] = next_state(grid[row][col], neighbours)


def evolve(grid):
    """Move the grid one generation on.

    Args:
        grid: Table of 0s and 1s, modified in place.

    Returns:
        The same grid, after the update.
    """
    # Count every neighbour first: changing cells on the way would skew the counts
    neighbour_counts.clear()
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            neighbour_counts[(row, col)] = count_live_neighbours(grid, row, col)
    apply_rules(grid)
    return grid


def print_grid(grid):
    """Print the grid, one row per line."""
    for row in grid:
        print(row)


def main_console(generations=4):
    """Print the first generations of a blinker.

    Args:
        generations: Number of generations to compute after the first one.
    """
    grid = create_empty_grid()
    for row, col in centre_pattern(PATTERNS["Blinker"], ROWS, COLUMNS):
        grid[row][col] = 1
    print("Generation: 0")
    print_grid(grid)
    for generation in range(1, generations + 1):
        grid = evolve(grid)
        print(f"Generation: {generation}")
        print_grid(grid)
