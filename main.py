"""Launch the AlgoSched CPU scheduling simulator."""

import sys
import tkinter as tk
from pathlib import Path


GUI_DIRECTORY = Path(__file__).resolve().parent / "algosched_gui"
sys.path.insert(0, str(GUI_DIRECTORY))

from gui import CPUSchedulingGUI


def main():
    root = tk.Tk()
    CPUSchedulingGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
