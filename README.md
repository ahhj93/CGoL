# Game of Life

A Python implementation of John Conway's Game of Life with a Tkinter interface, written as a school project for the French NSI (computer science) course, final year.

## Rules

The game is played on a grid of cells that are either alive or dead. At each generation, every cell looks at its eight neighbours:

- A **live** cell survives if it has two or three live neighbours. Otherwise it dies.
- A **dead** cell becomes alive if it has exactly three live neighbours.

The grid does not wrap around: anything beyond the edges counts as dead.

## Getting started

You need Python 3 with Tkinter. There is nothing else to install. Tkinter comes with the standard Python installer on Windows and macOS; on Debian or Ubuntu, install it with `sudo apt install python3-tk`.

```
git clone https://github.com/ahhj93/CGoL.git
cd CGoL
python main.py
```

The window opens on an empty 25 × 25 grid. Click a few cells, or pick a pattern from the `Motifs` menu, then click `Evoluer`.

There is also a console version, without the graphical interface. It prints the first generations of a blinker as 0s and 1s:

```
python main.py console
```

## Controls

The interface is in French.

| Control           | Effect                                                              |
|-------------------|---------------------------------------------------------------------|
| Click on a cell   | Switches it between alive (red) and dead (white)                    |
| `Evoluer`         | Runs the simulation until you stop it                               |
| `Stop`            | Stops the simulation                                                |
| `Étape`           | Advances by one generation                                          |
| `Réinitialiser`   | Goes back to the starting grid (generation 0)                       |
| `Aléatoire`       | Fills the grid at random, with about half the cells alive           |
| `Vider`           | Clears the grid                                                     |
| `Quitter`         | Closes the window                                                   |
| `Délai (ms)`      | Sets the time between generations, from 100 to 2000 ms              |
| `Motifs` menu     | Replaces the grid with a ready-made pattern, placed in the centre   |
| `Fichier` menu    | Loads a grid from a file (`Charger...`) or saves it (`Sauvegarder...`) |

Everything except `Evoluer` and the delay slider also stops the simulation.

### Patterns

| Type        | Patterns in the `Motifs` menu                                                                       |
|-------------|-----------------------------------------------------------------------------------------------------|
| Still lifes | `Bloc` (block), `Ruche` (beehive)                                                                   |
| Oscillators | `Clignotant` (blinker), `Crapaud` (toad), `Phare` (beacon), `Pulsar`, `Pentadécathlon`               |
| Spaceships  | `Planeur` (glider), `Vaisseau léger` (lightweight spaceship)                                        |
| Other       | `Figure de l'énoncé` (the figure shown in the assignment)                                           |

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

The main settings are constants at the top of [main.py](main.py):

| Constant                             | Default          | Meaning                                  |
|--------------------------------------|------------------|------------------------------------------|
| `MaxLig`, `MaxCol`                   | 25, 25           | Number of rows and columns               |
| `TAILLE_CELLULE`                     | 20               | Cell size in pixels                      |
| `LARGEUR_FENETRE`, `HAUTEUR_FENETRE` | 600, 600         | Window size in pixels                    |
| `COULEUR_VIVANTE`, `COULEUR_MORTE`   | `red`, `white`   | Colours of live and dead cells           |
| `DELAI_MS`                           | 500              | Default delay between generations, in ms |

The window does not grow with the grid: if you make the grid bigger, increase the window size too. Only square grids can be saved to a file.

## Code overview

Everything is in `main.py`, which follows the three exercises of the assignment:

1. **Console version**: functions working on a table of 0s and 1s, such as `nombreVoisinsVivants`, `evolution` and `afficherGrille`.
2. **Graphical version**: the `Cellule` class (one cell: its state, position and drawing) and the `Grille` class (the whole grid: its evolution and mouse clicks).
3. **Files**: `chargerGrille` and `sauvegarderGrille`.

`main` builds the window and connects the buttons and menus.

## Contributing

Commits follow Conventional Commits, in English. See [CONTRIBUTING.md](CONTRIBUTING.md).
