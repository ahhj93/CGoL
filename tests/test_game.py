"""Tests of the rules, the grid and the files.

Run "python -m unittest discover tests" from the project folder.
"""

import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from cycles import LONGEST_CYCLE, CycleDetector
from files import load_grid, save_grid
from grid import Grid
from patterns import PATTERNS, centre_pattern, pattern_around
from rules import next_state
from settings import HISTORY_SIZE


def evolve_pattern(name: str, generations: int) -> tuple[Grid, set[tuple[int, int]]]:
    """Return a 25 x 25 grid after some generations, and its starting cells."""
    grid: Grid = Grid(500, 500, 20).load_pattern(name)
    start: set[tuple[int, int]] = set(grid.live_positions())
    for _ in range(generations):
        grid.evolve()
    return grid, start


def mouse_event(row: int, col: int) -> tk.Event:
    """Return a mouse event in the middle of a 20-pixel cell."""
    event: tk.Event = tk.Event()
    event.x = col * 20 + 10
    event.y = row * 20 + 10
    return event


class RulesTest(unittest.TestCase):
    def test_live_cell_survives_with_two_or_three_neighbours(self) -> None:
        survivors: list[int] = [n for n in range(9) if next_state(1, n) == 1]
        self.assertEqual(survivors, [2, 3])

    def test_dead_cell_is_born_with_three_neighbours(self) -> None:
        births: list[int] = [n for n in range(9) if next_state(0, n) == 1]
        self.assertEqual(births, [3])


class GridTest(unittest.TestCase):
    def test_still_lifes_and_oscillators_come_back(self) -> None:
        periods: dict[str, int] = {
            "Block": 1,
            "Beehive": 1,
            "Blinker": 2,
            "Toad": 2,
            "Beacon": 2,
            "Pulsar": 3,
            "Pentadecathlon": 15,
        }
        for name, period in periods.items():
            with self.subTest(pattern=name):
                grid, start = evolve_pattern(name, period)
                self.assertEqual(set(grid.live_positions()), start)

    def test_glider_moves_one_cell_diagonally(self) -> None:
        grid, start = evolve_pattern("Glider", 4)
        moved: set[tuple[int, int]] = {(row + 1, col + 1) for row, col in start}
        self.assertEqual(set(grid.live_positions()), moved)

    def test_cells_beyond_the_edges_are_dead(self) -> None:
        grid: Grid = Grid(60, 60, 20)
        grid.place_pattern([(0, 0), (0, 1), (0, 2)])
        self.assertEqual(grid.evolve().live_positions(), [(0, 1), (1, 1)])

    def test_pattern_larger_than_the_grid_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            centre_pattern(PATTERNS["Pulsar"], 5, 5)
        with self.assertRaises(ValueError):
            pattern_around(PATTERNS["Pulsar"], (2, 2), 5, 5)

    def test_pattern_is_placed_around_a_cell(self) -> None:
        self.assertEqual(
            pattern_around(PATTERNS["Blinker"], (4, 7), 25, 25), [(4, 6), (4, 7), (4, 8)]
        )

    def test_pattern_stays_whole_near_the_edges(self) -> None:
        glider: list[tuple[int, int]] = PATTERNS["Glider"]
        corner: list[tuple[int, int]] = [(row + 7, col + 7) for row, col in glider]
        self.assertEqual(pattern_around(glider, (-1, 0), 10, 10), glider)
        self.assertEqual(pattern_around(glider, (9, 10), 10, 10), corner)

    def test_added_cells_leave_the_others_unchanged(self) -> None:
        grid: Grid = Grid(100, 100, 20)
        grid.place_pattern([(0, 0), (1, 1)])
        grid.add_cells([(1, 1), (2, 2), (9, 9)])
        self.assertEqual(grid.live_positions(), [(0, 0), (1, 1), (2, 2)])

    def test_live_count_follows_the_grid(self) -> None:
        grid: Grid = Grid(500, 500, 20).load_pattern("Hexomino")
        for generation in range(6):
            with self.subTest(generation=generation):
                self.assertEqual(grid.live_count, len(grid.live_positions()))
            grid.evolve()
        grid.clear()
        self.assertEqual(grid.live_count, 0)

    def test_going_back_returns_to_each_generation(self) -> None:
        grid: Grid = Grid(500, 500, 20).load_pattern("Hexomino")
        generations: list[list[tuple[int, int]]] = []
        for _ in range(5):
            generations.append(grid.live_positions())
            grid.evolve()
        for expected in reversed(generations):
            self.assertTrue(grid.go_back())
            self.assertEqual(grid.live_positions(), expected)
        self.assertFalse(grid.go_back())

    def test_history_keeps_the_latest_generations(self) -> None:
        grid: Grid = Grid(60, 60, 20)
        for _ in range(HISTORY_SIZE + 5):
            grid.evolve()
        self.assertEqual(len(grid.history), HISTORY_SIZE)


class MouseTest(unittest.TestCase):
    def setUp(self) -> None:
        self.grid: Grid = Grid(100, 100, 20)

    def test_click_toggles_a_cell(self) -> None:
        self.grid.on_click(mouse_event(1, 2))
        self.assertEqual(self.grid.live_positions(), [(1, 2)])
        self.grid.on_click(mouse_event(1, 2))
        self.assertEqual(self.grid.live_positions(), [])

    def test_fast_drag_draws_a_line_without_gaps(self) -> None:
        self.grid.on_click(mouse_event(0, 0))
        self.grid.on_drag(mouse_event(4, 4))
        self.assertEqual(self.grid.live_positions(), [(n, n) for n in range(5)])

    def test_drag_from_a_live_cell_erases(self) -> None:
        self.grid.place_pattern([(2, 0), (2, 1), (2, 3)])
        self.grid.on_click(mouse_event(2, 0))
        self.grid.on_drag(mouse_event(2, 4))
        self.assertEqual(self.grid.live_positions(), [])

    def test_drag_can_leave_the_grid(self) -> None:
        self.grid.on_click(mouse_event(0, 1))
        self.grid.on_drag(mouse_event(-3, 1))
        self.grid.on_drag(mouse_event(0, 3))
        self.assertEqual(self.grid.live_positions(), [(0, 1), (0, 3)])

    def test_drag_after_release_does_nothing(self) -> None:
        self.grid.on_click(mouse_event(0, 0))
        self.grid.on_release(mouse_event(0, 0))
        self.grid.on_drag(mouse_event(0, 4))
        self.assertEqual(self.grid.live_positions(), [(0, 0)])


class CyclesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.detector: CycleDetector = CycleDetector()

    def evolve(self, grid: Grid, generations: int) -> list[int]:
        """Return what the detector answers for each generation."""
        answers: list[int] = []
        for _ in range(generations):
            before: bytes = grid.snapshot()
            grid.evolve()
            answers.append(self.detector.add_generation(before, grid.snapshot()))
        return answers

    def test_cycle_is_reported_once(self) -> None:
        periods: dict[str, int] = {"Block": 1, "Toad": 2, "Pentadecathlon": 15}
        for name, period in periods.items():
            with self.subTest(pattern=name):
                self.detector.clear()
                grid: Grid = Grid(500, 500, 20).load_pattern(name)
                expected: list[int] = [0] * (period - 1) + [period] + [0] * 20
                self.assertEqual(self.evolve(grid, period + 20), expected)

    def test_hexomino_becomes_stable(self) -> None:
        grid: Grid = Grid(500, 500, 20).load_pattern("Hexomino")
        self.assertEqual(self.evolve(grid, 6), [0, 0, 0, 0, 1, 0])

    def test_moving_glider_is_not_a_cycle(self) -> None:
        grid: Grid = Grid(500, 500, 20).load_pattern("Glider")
        self.assertEqual(self.evolve(grid, 30), [0] * 30)

    def test_change_made_by_hand_starts_the_search_again(self) -> None:
        grid: Grid = Grid(500, 500, 20).load_pattern("Block")
        self.assertEqual(self.evolve(grid, 2), [1, 0])
        grid.load_pattern("Blinker")
        self.assertEqual(self.evolve(grid, 3), [0, 2, 0])

    def test_number_of_states_is_limited(self) -> None:
        for number in range(LONGEST_CYCLE + 5):
            state: bytes = number.to_bytes(2, "big")
            self.detector.add_generation(state, (number + 1).to_bytes(2, "big"))
        self.assertEqual(len(self.detector.states), LONGEST_CYCLE)


class FilesTest(unittest.TestCase):
    def setUp(self) -> None:
        folder: tempfile.TemporaryDirectory[str] = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path: Path = Path(folder.name) / "grid.txt"

    def test_saved_grid_can_be_loaded(self) -> None:
        grid: Grid = Grid(200, 200, 20).load_pattern("Glider")
        save_grid(grid, str(self.path))
        loaded: Grid = load_grid(str(self.path))
        self.assertEqual(loaded.rows, 10)
        self.assertEqual(loaded.live_positions(), grid.live_positions())

    def test_invalid_files_are_refused(self) -> None:
        for content in ("", "a\n", "0\n", "501\n", "5 5\n", "5\n1\n", "5\n5 0\n"):
            with self.subTest(content=content):
                self.path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_grid(str(self.path))


if __name__ == "__main__":
    unittest.main()
