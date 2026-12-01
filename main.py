"""
AlgoSched
This program simulates varius CPU scheduling algorithms such as determine which process will use the CPU
first. FCFS (First Come, First Served ) executes processes based on their arrival order,
while SJF (Shortest Job First - Non-preemptive) selects the process with the shortest Burst Time and 
allows it to finish without interruption. SRTF (Shortest Remaining Time First - preemptive) executes the 
process with the shortest remaining time and allows interruption when a shorter process arrives. Lastly, 
Preemptive Priority Scheduling (- preemptive) executes the process with the highest priority and interrupts
the current process when a higher-priority process arrives. This program validate data; simulate each algorithm;
create a Gantt chart/timeline; calculate CT, TAT=CT-AT, WT=TAT-BT, RT=first start-AT; compute averages.

Developed by Group 3: (Bezalel Urim O. Siglos, Jolo Majhid C. Mercado, Christian Gerald R. Chavez, Furto, Benhar R.)

Files:
    main.py     - menu, input, and result display (run this file)
    fcfs.py     - First Come First Served
    sjf.py      - Shortest Job First (non-preemptive)
    srtf.py     - Shortest Remaining Time First (preemptive)
    priority.py - Priority Scheduling (preemptive)
"""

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
