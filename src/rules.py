def next_state(state, neighbours):
    """Return the next state of a cell from its number of live neighbours."""
    if state == 1:
        return 1 if neighbours in (2, 3) else 0
    return 1 if neighbours == 3 else 0
