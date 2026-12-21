"""Entry point of the Game of Life.

Run "python src/main.py" for the graphical version, or
"python src/main.py console" for the console version.
"""

import sys

from console import main_console
from gui import main

if __name__ == "__main__":
    if "console" in sys.argv[1:]:
        main_console()
    else:
        main()
