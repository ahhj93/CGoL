import sys

from console import main_console
from gui import main

if __name__ == "__main__":
    # "python src/main.py console" runs the console version
    if "console" in sys.argv[1:]:
        main_console()
    else:
        main()
