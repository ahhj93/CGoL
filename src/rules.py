"""Rules of the Game of Life, shared by the console and graphical versions."""

def next_state(state, neighbours):
    """Return the next state of a cell from its number of live neighbours.

    Args:
        state: Current state of the cell, 1 if alive or 0 if dead.
        neighbours: Number of live neighbours, from 0 to 8.

    Returns:
        1 if the cell is alive in the next generation, 0 otherwise.
    """
    if state == 1:
        return 1 if neighbours in (2, 3) else 0
    return 1 if neighbours == 3 else 0
