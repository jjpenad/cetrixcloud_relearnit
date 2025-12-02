"""
Main entry point using MVC architecture.
"""

import tkinter as tk
from pathlib import Path
import sys

# Add the parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from mvc.controllers.main_controller import MainController


def main():
    """Main entry point."""
    root = tk.Tk()
    controller = MainController(root)
    root.mainloop()


if __name__ == "__main__":
    main()

