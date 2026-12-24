"""Detection of the grids that stop changing or repeat themselves."""

from collections import deque

# Longest cycle that can be found, in generations
LONGEST_CYCLE: int = 60


class CycleDetector:
    """Finds out when a grid comes back to a state it was already in.

    Attributes:
        states: Latest states of the grid, the most recent one last. Each one
            leads to the next by the rules, without any change made by hand.
        found: True if a cycle was already reported.
    """

    def __init__(self) -> None:
        """Create a detector that has not seen any state yet."""
        self.states: deque[bytes] = deque(maxlen=LONGEST_CYCLE)
        self.found: bool = False

    def clear(self) -> None:
        """Forget all the states."""
        self.states.clear()
        self.found = False

    def add_generation(self, before: bytes, after: bytes) -> int:
        """Record a generation and look for a cycle.

        Args:
            before: State of the grid before the generation.
            after: State of the grid after the generation.

        Returns:
            The length of the cycle, 1 if the grid is stable, or 0 if there is
            no cycle or if it was already reported.
        """
        if not self.states or self.states[-1] != before:
            # First generation, or the grid was changed by hand since the last one
            self.clear()
            self.states.append(before)
        length: int = 0
        if not self.found:
            for age, state in enumerate(reversed(self.states), start=1):
                if state == after:
                    length = age
                    self.found = True
                    break
        self.states.append(after)
        return length
