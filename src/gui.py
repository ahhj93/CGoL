"""The window, its buttons and its menus."""

import random
import tkinter as tk
from functools import partial
from tkinter import filedialog, messagebox

from cycles import CycleDetector
from files import load_grid, save_grid
from grid import Grid, draw_grid
from patterns import PATTERNS, centre_pattern, pattern_around
from settings import (
    CELL_SIZE,
    DELAY_MS,
    GRID_HEIGHT,
    GRID_WIDTH,
    MAX_DELAY_MS,
    MIN_DELAY_MS,
    PREVIEW_COLOUR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


def main() -> None:
    """Build the window, connect its controls and run the program."""
    window: tk.Tk = tk.Tk()
    window.title("Game of Life")
    window.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

    # Buttons
    controls: tk.Frame = tk.Frame(window)
    controls.pack(side=tk.TOP, pady=6)

    btn_start: tk.Button = tk.Button(controls, text="Start", width=7)
    btn_start.pack(side=tk.LEFT, padx=2)

    btn_stop: tk.Button = tk.Button(controls, text="Stop", width=7)
    btn_stop.pack(side=tk.LEFT, padx=2)

    btn_back: tk.Button = tk.Button(controls, text="Back", width=7)
    btn_back.pack(side=tk.LEFT, padx=2)

    btn_step: tk.Button = tk.Button(controls, text="Step", width=7)
    btn_step.pack(side=tk.LEFT, padx=2)

    btn_reset: tk.Button = tk.Button(controls, text="Reset", width=7)
    btn_reset.pack(side=tk.LEFT, padx=2)

    btn_random: tk.Button = tk.Button(controls, text="Random", width=7)
    btn_random.pack(side=tk.LEFT, padx=2)

    btn_clear: tk.Button = tk.Button(controls, text="Clear", width=7)
    btn_clear.pack(side=tk.LEFT, padx=2)

    btn_quit: tk.Button = tk.Button(
        controls, text="Quit", width=7, command=window.destroy
    )
    btn_quit.pack(side=tk.LEFT, padx=2)

    # Generation number and delay slider
    info: tk.Frame = tk.Frame(window)
    info.pack(side=tk.TOP)

    label_generation: tk.Label = tk.Label(info, text="Generation: 0", width=18)
    label_generation.pack(side=tk.LEFT, padx=8)

    label_live: tk.Label = tk.Label(info, text="Live cells: 0", width=16)
    label_live.pack(side=tk.LEFT, padx=8)

    tk.Label(info, text="Delay (ms)").pack(side=tk.LEFT)
    delay_scale: tk.Scale = tk.Scale(
        info,
        from_=MIN_DELAY_MS,
        to=MAX_DELAY_MS,
        orient=tk.HORIZONTAL,
        length=140,
    )
    delay_scale.set(DELAY_MS)
    delay_scale.pack(side=tk.LEFT, padx=6)

    # Drawing area
    canvas: tk.Canvas = tk.Canvas(window, highlightthickness=0)
    canvas.pack(pady=4)

    # State of the simulation, shared by the functions below
    grid: Grid = Grid(GRID_WIDTH, GRID_HEIGHT, CELL_SIZE)
    # Live cells at generation 0, for "Reset"
    starting_cells: list[tuple[int, int]] = []
    # Finds out when the grid is stable or repeats itself
    detector: CycleDetector = CycleDetector()
    generation: int = 0
    delay_ms: int = DELAY_MS
    # Id of the next scheduled call to loop, None when stopped
    next_loop: str | None = None
    # Pattern waiting to be placed with a click, None if there is none
    chosen_pattern: list[tuple[int, int]] | None = None

    def show_live_count() -> None:
        """Show the number of live cells."""
        label_live.config(text=f"Live cells: {grid.live_count}")

    def set_generation(number: int) -> None:
        """Change the generation number and update both labels."""
        nonlocal generation
        generation = number
        label_generation.config(text=f"Generation: {generation}")
        show_live_count()

    def advance() -> bool:
        """Move one generation on, saving the starting grid if needed.

        Returns:
            True if the grid has just become stable or started a cycle.
        """
        nonlocal starting_cells
        if generation == 0:
            starting_cells = grid.live_positions()
            detector.clear()
        before: bytes = grid.snapshot()
        grid.evolve()
        set_generation(generation + 1)
        cycle: int = detector.add_generation(before, grid.snapshot())
        if cycle == 0:
            return False
        message: str = "Stable" if cycle == 1 else f"Cycle of {cycle}"
        # The next change of the grid erases this message
        label_live.config(text=f"Live cells: {grid.live_count}\n{message}")
        return True

    def loop() -> None:
        """Advance, then schedule the next generation unless a cycle is found."""
        nonlocal next_loop
        if advance():
            next_loop = None
        else:
            next_loop = window.after(delay_ms, loop)

    def start() -> None:
        """Start the simulation unless it is already running."""
        if next_loop is None:
            loop()

    def stop() -> None:
        """Stop the simulation if it is running."""
        nonlocal next_loop
        if next_loop is not None:
            window.after_cancel(next_loop)
            next_loop = None

    def step() -> None:
        """Stop the simulation and advance by one generation."""
        stop()
        advance()

    def step_back() -> None:
        """Stop the simulation and go back by one generation, if possible."""
        stop()
        if generation > 0 and grid.go_back():
            set_generation(generation - 1)

    def press_space(event: tk.Event) -> None:
        """Start the simulation, or stop it if it is running."""
        # The space bar already presses the button that has the focus
        if isinstance(event.widget, tk.Button):
            return
        if next_loop is None:
            start()
        else:
            stop()

    def press_right(event: tk.Event) -> None:
        """Advance by one generation."""
        # The arrow keys already move the slider when it has the focus
        if event.widget is not delay_scale:
            step()

    def press_left(event: tk.Event) -> None:
        """Go back by one generation."""
        if event.widget is not delay_scale:
            step_back()

    def reset_grid() -> None:
        """Go back to the starting grid (generation 0)."""
        stop()
        if generation > 0:
            grid.place_pattern(starting_cells)
            set_generation(0)

    def randomize_grid() -> None:
        """Give each cell a random state."""
        stop()
        for row in range(grid.rows):
            for col in range(grid.columns):
                grid.set_state(row, col, random.randint(0, 1))
        set_generation(0)

    def clear_grid() -> None:
        """Kill all the cells and go back to generation 0."""
        stop()
        grid.clear()
        set_generation(0)

    def show_preview(positions: list[tuple[int, int]]) -> None:
        """Show where the chosen pattern would be placed."""
        canvas.delete("preview")
        size: int = grid.cell_size
        # On very small cells, a gray outline would hide the colour
        outline: str = "gray" if size > 3 else PREVIEW_COLOUR
        for row, col in positions:
            canvas.create_rectangle(
                col * size,
                row * size,
                (col + 1) * size,
                (row + 1) * size,
                fill=PREVIEW_COLOUR,
                outline=outline,
                tags="preview",
            )

    def choose_pattern(name: str) -> None:
        """Get a pattern ready to place, or show an error if it is too large."""
        nonlocal chosen_pattern
        stop()
        try:
            positions: list[tuple[int, int]] = centre_pattern(
                PATTERNS[name], grid.rows, grid.columns
            )
        except ValueError as error:
            messagebox.showerror("Cannot place pattern", f"{name}: {error}.")
            return
        chosen_pattern = PATTERNS[name]
        show_preview(positions)

    def forget_pattern(_: tk.Event | None = None) -> None:
        """Give up placing the chosen pattern."""
        nonlocal chosen_pattern
        chosen_pattern = None
        canvas.delete("preview")

    def pattern_under(event: tk.Event) -> list[tuple[int, int]]:
        """Return the positions of the chosen pattern, if any, around the mouse."""
        if chosen_pattern is None:
            return []
        cell: tuple[int, int] = (event.y // grid.cell_size, event.x // grid.cell_size)
        return pattern_around(chosen_pattern, cell, grid.rows, grid.columns)

    def load() -> None:
        """Ask for a file and show the grid it contains."""
        nonlocal grid
        stop()
        filename: str | tuple[()] = filedialog.askopenfilename(
            title="Load a grid", filetypes=[("Text file", "*.txt")]
        )
        if not filename:
            return
        try:
            grid = load_grid(filename)
        except (OSError, ValueError) as error:
            messagebox.showerror("Cannot load grid", str(error))
            return
        forget_pattern()
        draw_grid(canvas, grid)
        set_generation(0)

    def save() -> None:
        """Ask for a file and save the grid in it."""
        stop()
        filename: str | tuple[()] = filedialog.asksaveasfilename(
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

    def update_delay(_: str | None = None) -> None:
        """Read the delay chosen on the slider."""
        nonlocal delay_ms
        delay_ms = int(delay_scale.get())

    def click(event: tk.Event) -> None:
        """Stop the simulation, then place the chosen pattern or toggle a cell."""
        stop()
        if chosen_pattern is None:
            grid.on_click(event)
        else:
            grid.add_cells(pattern_under(event))
            forget_pattern()
        show_live_count()

    def move(event: tk.Event) -> None:
        """Make the preview of the chosen pattern follow the mouse."""
        positions: list[tuple[int, int]] = pattern_under(event)
        if positions:
            show_preview(positions)

    def drag(event: tk.Event) -> None:
        """Stop the simulation and draw the cells under the mouse."""
        stop()
        grid.on_drag(event)
        show_live_count()

    def release(event: tk.Event) -> None:
        """Stop drawing."""
        grid.on_release(event)

    # Menus
    menu_bar: tk.Menu = tk.Menu(window)
    file_menu: tk.Menu = tk.Menu(menu_bar, tearoff=False)
    file_menu.add_command(label="Load...", command=load)
    file_menu.add_command(label="Save...", command=save)
    menu_bar.add_cascade(label="File", menu=file_menu)
    patterns_menu: tk.Menu = tk.Menu(menu_bar, tearoff=False)
    for name in PATTERNS:
        # partial prepares the call choose_pattern(name) for each entry
        patterns_menu.add_command(label=name, command=partial(choose_pattern, name))
    menu_bar.add_cascade(label="Patterns", menu=patterns_menu)
    window.config(menu=menu_bar)

    # Connect the controls to the functions above
    canvas.bind("<Motion>", move)
    window.bind("<Escape>", forget_pattern)
    canvas.bind("<Button-1>", click)
    canvas.bind("<B1-Motion>", drag)
    canvas.bind("<ButtonRelease-1>", release)
    btn_start.config(command=start)
    btn_stop.config(command=stop)
    btn_back.config(command=step_back)
    btn_step.config(command=step)
    btn_reset.config(command=reset_grid)
    btn_random.config(command=randomize_grid)
    btn_clear.config(command=clear_grid)
    delay_scale.config(command=update_delay)
    window.bind("<space>", press_space)
    window.bind("<Right>", press_right)
    window.bind("<Left>", press_left)

    draw_grid(canvas, grid)
    window.mainloop()
