"""Constants shared by the whole program."""

# Alive = 1 / red
# Dead = 0 / white

# Number of cells
ROWS: int = 25
COLUMNS: int = 25
# Sizes in pixels
CELL_SIZE: int = 20
GRID_WIDTH: int = COLUMNS * CELL_SIZE
GRID_HEIGHT: int = ROWS * CELL_SIZE
WINDOW_WIDTH: int = 600
WINDOW_HEIGHT: int = 600
# Colours of the cells
ALIVE_COLOUR: str = "red"
DEAD_COLOUR: str = "white"
# Colour of a pattern that is not placed yet
PREVIEW_COLOUR: str = "orange"
# Delay between two generations, in milliseconds
DELAY_MS: int = 500
MIN_DELAY_MS: int = 100
MAX_DELAY_MS: int = 2000
# Number of generations that you can go back
HISTORY_SIZE: int = 200
