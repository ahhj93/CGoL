"""Ready-made patterns and the functions that position them on a grid."""

# Starting patterns: (row, column) positions of the live cells
PATTERNS: dict[str, list[tuple[int, int]]] = {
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


def pattern_size(
    positions: list[tuple[int, int]], rows: int, columns: int
) -> tuple[int, int]:
    """Return the (height, width) of a pattern, after checking that it fits.

    Args:
        positions: (row, column) positions of the live cells, starting at 0.
        rows: Number of rows of the grid.
        columns: Number of columns of the grid.

    Returns:
        The number of rows and columns that the pattern covers.

    Raises:
        ValueError: If the pattern is larger than the grid.
    """
    height: int = max(row for row, _ in positions) + 1
    width: int = max(col for _, col in positions) + 1
    if height > rows or width > columns:
        raise ValueError("the pattern is too large for this grid")
    return height, width


def centre_pattern(
    positions: list[tuple[int, int]], rows: int, columns: int
) -> list[tuple[int, int]]:
    """Shift the positions of a pattern to place it in the centre of the grid.

    Args:
        positions: (row, column) positions of the live cells, starting at 0.
        rows: Number of rows of the grid.
        columns: Number of columns of the grid.

    Returns:
        The list of shifted (row, column) positions.

    Raises:
        ValueError: If the pattern is larger than the grid.
    """
    height, width = pattern_size(positions, rows, columns)
    top: int = (rows - height) // 2
    left: int = (columns - width) // 2
    return [(top + row, left + col) for row, col in positions]


def pattern_around(
    positions: list[tuple[int, int]], cell: tuple[int, int], rows: int, columns: int
) -> list[tuple[int, int]]:
    """Shift the positions of a pattern to place it around a cell.

    Near the edges, the pattern is moved so that it stays whole.

    Args:
        positions: (row, column) positions of the live cells, starting at 0.
        cell: (row, column) position of the cell, which may be off the grid.
        rows: Number of rows of the grid.
        columns: Number of columns of the grid.

    Returns:
        The list of shifted (row, column) positions.

    Raises:
        ValueError: If the pattern is larger than the grid.
    """
    height, width = pattern_size(positions, rows, columns)
    top: int = min(max(cell[0] - height // 2, 0), rows - height)
    left: int = min(max(cell[1] - width // 2, 0), columns - width)
    return [(top + row, left + col) for row, col in positions]
