# Game of Life

A Python implementation of John Conway's Game of Life with a Tkinter interface, written as a school project for the French NSI (computer science) course, final year.

## Rules

The game is played on a grid of cells that are either alive or dead. At each generation, every cell looks at its eight neighbours:

- A **live** cell survives if it has two or three live neighbours. Otherwise it dies.
- A **dead** cell becomes alive if it has exactly three live neighbours.

The grid does not wrap around: anything beyond the edges counts as dead.

## Getting started

You need Python 3.10 or newer with Tkinter. There is nothing else to install. Tkinter comes with the standard Python installer on Windows and macOS; on Debian or Ubuntu, install it with `sudo apt install python3-tk`.

```
git clone https://github.com/ahhj93/CGoL.git
cd CGoL
python src/main.py
```

The window opens on an empty 25 × 25 grid. Click a few cells or drag the mouse to draw, or pick a pattern from the `Patterns` menu and click where you want it, then click `Start`.

## Controls

| Control         | Effect                                                            |
|-----------------|-------------------------------------------------------------------|
| Click on a cell | Switches it between alive (red) and dead (white)                  |
| Drag the mouse  | Draws live cells, or erases them if you start on a live cell      |
| `Start`         | Runs the simulation until you stop it or the grid repeats itself  |
| `Stop`          | Stops the simulation                                              |
| `Back`          | Goes back by one generation, up to 200 times                      |
| `Step`          | Advances by one generation                                        |
| `Reset`         | Goes back to the starting grid (generation 0)                     |
| `Random`        | Fills the grid at random, with about half the cells alive         |
| `Clear`         | Clears the grid                                                   |
| `Quit`          | Closes the window                                                 |
| `Delay (ms)`    | Sets the time between generations, from 100 to 2000 ms            |
| `Patterns` menu | Picks a ready-made pattern: the next click on the grid places it  |
| `File` menu     | Loads a grid from a file (`Load...`) or saves it (`Save...`)      |
| Space bar       | Starts the simulation, or stops it if it is running               |
| Escape          | Gives up placing the pattern you picked                           |
| Right arrow     | Does the same as `Step`                                           |
| Left arrow      | Does the same as `Back`                                           |

Everything except `Start` and the delay slider also stops the simulation.

The window also shows the generation number and the number of live cells.

The simulation stops by itself when the grid no longer changes (`Stable`) or repeats itself (for example `Cycle of 2`), for cycles of up to 60 generations. Click `Start` again to keep watching it.

### Patterns

The pattern you pick shows in orange and follows the mouse. The click adds it to the live cells already there, so you can place several, for example to make two gliders collide. Near the edges, it moves to stay whole.

| Type        | Patterns in the `Patterns` menu                                         |
|-------------|-------------------------------------------------------------------------|
| Still lifes | `Block`, `Beehive`                                                      |
| Oscillators | `Blinker`, `Toad`, `Beacon`, `Pulsar`, `Pentadecathlon`                 |
| Spaceships  | `Glider`, `Lightweight spaceship`                                       |
| Other       | `Hexomino` (six cells that settle into a block after four generations)  |

## File format

Grids are square and stored as plain text. The first line is the size N of the grid, from 1 to 500. Each following line gives the row and column of one live cell, numbered from 0 to N-1.

For example, a glider in the top-left corner of a 10 × 10 grid:

```
10
0 1
1 2
2 0
2 1
2 2
```

Cells shrink when a loaded grid is larger than 25 × 25, so that it still fits in the window. Very large grids take several seconds to appear.

## Configuration

The main settings are constants at the top of [src/settings.py](src/settings.py):

| Constant                        | Default        | Meaning                                  |
|---------------------------------|----------------|------------------------------------------|
| `ROWS`, `COLUMNS`               | 25, 25         | Number of rows and columns               |
| `CELL_SIZE`                     | 20             | Cell size in pixels                      |
| `WINDOW_WIDTH`, `WINDOW_HEIGHT` | 600, 600       | Window size in pixels                    |
| `ALIVE_COLOUR`, `DEAD_COLOUR`   | `red`, `white` | Colours of live and dead cells           |
| `PREVIEW_COLOUR`                | `orange`       | Colour of a pattern not placed yet       |
| `DELAY_MS`                      | 500            | Default delay between generations, in ms |
| `HISTORY_SIZE`                  | 200            | Number of generations you can go back    |

The window does not grow with the grid: if you make the grid bigger, increase the window size too. Only square grids can be saved to a file.

## Code overview

The code is in the `src` folder:

| File          | Contents                                                |
|---------------|---------------------------------------------------------|
| `main.py`     | Entry point: opens the window                           |
| `settings.py` | Constants: grid size, colours, delays                   |
| `patterns.py` | Ready-made patterns, and functions to position them     |
| `rules.py`    | `next_state`: the rules of the game                     |
| `grid.py`     | The `Cell` and `Grid` classes, and `draw_grid`          |
| `cycles.py`   | `CycleDetector`: finds stable grids and cycles          |
| `files.py`    | `load_grid` and `save_grid`                             |
| `gui.py`      | The window, its buttons and its menus                   |

## Checks

The [Checks](.github/workflows/checks.yml) workflow runs after each push. It checks the types with mypy, runs the tests in the `tests` folder and makes sure that the window opens. To run the tests yourself:

```
python -m unittest discover tests
```

## Building the executables

The [Build executables](.github/workflows/build.yml) workflow builds the game for the platforms below. The result runs without Python.

| System  | Processors                              |
|---------|-----------------------------------------|
| Windows | 64-bit (x64), 32-bit (x86), ARM (arm64) |
| Linux   | 64-bit (x64), 32-bit (x86), ARM (arm64) |
| macOS   | Apple silicon (arm64), Intel (x64)      |

- **To test a build**: start the workflow from the `Actions` tab on GitHub, then download the files at the bottom of the run page.
- **To publish a version**: push a tag starting with `v`. The files are added to a new release.

```
git tag v1.0.0
git push origin v1.0.0
```

The executables are not signed, so Windows and macOS may show a warning the first time you open them.

## Contributing

Commits follow Conventional Commits, in English. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

This project is released under the [MIT License](LICENSE).
