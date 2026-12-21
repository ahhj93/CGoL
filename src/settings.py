"""Constants shared by the whole program."""

# Alive = 1 / red
# Dead = 0 / white

# Number of cells
ROWS = 25
COLUMNS = 25
# Sizes in pixels
CELL_SIZE = 20
GRID_WIDTH = COLUMNS * CELL_SIZE
GRID_HEIGHT = ROWS * CELL_SIZE
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
# Colours of the cells
ALIVE_COLOUR = "red"
DEAD_COLOUR = "white"
# Delay between two generations, in milliseconds
DELAY_MS = 500
MIN_DELAY_MS = 100
MAX_DELAY_MS = 2000
