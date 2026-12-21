import random
import tkinter as tk
from tkinter import filedialog, messagebox

from files import load_grid, save_grid
from grid import Grid, draw_grid
from patterns import PATTERNS
from settings import (
    CELL_SIZE,
    DELAY_MS,
    GRID_HEIGHT,
    GRID_WIDTH,
    MAX_DELAY_MS,
    MIN_DELAY_MS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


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
