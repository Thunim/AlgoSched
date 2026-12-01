"""
AlgoSched - CPU Scheduling Simulator
"""

import tkinter as tk
from tkinter import ttk, messagebox

from fcfs import fcfs
from sjf import sjf
from srtf import srtf
from priority import priority_scheduling


class CPUSchedulingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AlgoSched | CPU Scheduling Simulator")
        self.root.geometry("1100x760")
        self.root.minsize(900, 650)
        self.root.configure(bg="#eef2f7")

        self.processes = []
        self.algorithms = {
            "FCFS - First Come First Served": fcfs,
            "SJF - Shortest Job First": sjf,
            "SRTF - Shortest Remaining Time First": srtf,
            "Priority Scheduling (Preemptive)": priority_scheduling,
        }

        self.setup_style()
        self.create_widgets()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=28, font=("Arial", 10))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("TCombobox", padding=6)

    def create_widgets(self):
        # Header (Fixed at top)
        header = tk.Frame(self.root, bg="#183153", pady=18)
        header.pack(fill="x")
        tk.Label(header, text="AlgoSched", font=("Arial", 24, "bold"),
                 fg="white", bg="#183153").pack()
        tk.Label(header, text="CPU Scheduling Simulator",
                 font=("Arial", 11), fg="#dce6f2", bg="#183153").pack(pady=(3, 0))

        # Main Container for Scrollable Area
        main_container = tk.Frame(self.root, bg="#eef2f7")
        main_container.pack(fill="both", expand=True)

        # Main Vertical Canvas and Scrollbar
        canvas = tk.Canvas(main_container, bg="#eef2f7", highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        
        # Scrollable Frame inside the Canvas
        body = tk.Frame(canvas, bg="#eef2f7", padx=18, pady=14)
        
        body.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas_window = canvas.create_window((0, 0), window=body, anchor="nw")
        
        # Ensure frame fills canvas width on window resize
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfig(canvas_window, width=e.width)
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Enable Mousewheel Scrolling across OS platform
        def _on_mousewheel(event):
            if event.delta:
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            elif event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", _on_mousewheel)
        canvas.bind_all("<Button-5>", _on_mousewheel)

        # 1. Process Input Fields
        input_card = tk.LabelFrame(body, text=" Process Information ",
                                   font=("Arial", 11, "bold"),
                                   bg="white", padx=12, pady=10)
        input_card.pack(fill="x", pady=(0, 12))

        fields = tk.Frame(input_card, bg="white")
        fields.pack(fill="x")

        self.entries = {}
        labels = [("Process ID", "pid"), ("Arrival Time", "at"),
                  ("Burst Time", "bt"), ("Priority", "priority")]
        for col, (label, key) in enumerate(labels):
            tk.Label(fields, text=label, bg="white", fg="#344054",
                     font=("Arial", 10, "bold")).grid(row=0, column=col, sticky="w", padx=6)
            entry = ttk.Entry(fields, width=18)
            entry.grid(row=1, column=col, sticky="ew", padx=6, pady=(5, 8))
            self.entries[key] = entry
            fields.grid_columnconfigure(col, weight=1)

        controls = tk.Frame(input_card, bg="white")
        controls.pack(fill="x", pady=(2, 0))
        self.make_button(
            controls, "Add Process", self.add_process, "#2563eb",
            outline_color="#000000", 
        ).pack(side="left", padx=5)
        self.make_button(
            controls, "Remove Selected", self.remove_process, "#64748b",
            outline_color="#000000"
        ).pack(side="left", padx=5)
        self.make_button(
            controls, "Clear All", self.clear_all, "#dc2626",
            outline_color="#000000"
        ).pack(side="left", padx=5)

        # 2. Process Table
        process_frame = tk.LabelFrame(body, text=" Process List ",
                                      font=("Arial", 11, "bold"),
                                      bg="white", padx=10, pady=8)
        process_frame.pack(fill="x", pady=(0, 12))

        columns = ("pid", "at", "bt", "priority")
        self.process_table = ttk.Treeview(process_frame, columns=columns,
                                          show="headings", height=5)
        headings = {"pid": "Process ID", "at": "Arrival Time",
                    "bt": "Burst Time", "priority": "Priority"}
        widths = {"pid": 220, "at": 180, "bt": 180, "priority": 180}
        for col in columns:
            self.process_table.heading(col, text=headings[col])
            self.process_table.column(col, width=widths[col], anchor="center")
        self.process_table.pack(fill="x")

        # 3. Scheduling Algorithm Selection
        run_frame = tk.Frame(body, bg="#eef2f7")
        run_frame.pack(fill="x", pady=(0, 12))
        tk.Label(run_frame, text="Scheduling Algorithm:",
                 bg="#eef2f7", font=("Arial", 10, "bold")).pack(side="left", padx=(2, 8))
        self.algorithm_var = tk.StringVar(value=list(self.algorithms.keys())[0])
        self.algorithm_box = ttk.Combobox(
            run_frame, textvariable=self.algorithm_var,
            values=list(self.algorithms.keys()), state="readonly", width=38
        )
        self.algorithm_box.pack(side="left", padx=5)
        self.make_button(run_frame, "Run Simulation", self.run_simulation, "#15803d").pack(side="left", padx=10)

        # 4. Results Card (Gantt Chart, Process Results Table, Averages)
        result_card = tk.LabelFrame(body, text=" Simulation Results ",
                                    font=("Arial", 11, "bold"),
                                    bg="white", padx=10, pady=8)
        result_card.pack(fill="x", pady=(0, 12))

        # Gantt Chart
        tk.Label(result_card, text="Gantt Chart",
                 bg="white", font=("Arial", 10, "bold")).pack(anchor="w")
        gantt_wrap = tk.Frame(result_card, bg="white")
        gantt_wrap.pack(fill="x", pady=(5, 12))
        self.gantt_canvas = tk.Canvas(gantt_wrap, height=105, bg="white",
                                      highlightthickness=0)
        self.gantt_canvas.pack(side="top", fill="x", expand=True)
        self.gantt_scroll = ttk.Scrollbar(gantt_wrap, orient="horizontal",
                                          command=self.gantt_canvas.xview)
        self.gantt_scroll.pack(fill="x")
        self.gantt_canvas.configure(xscrollcommand=self.gantt_scroll.set)

        # Results Table
        tk.Label(result_card, text="Process Results",
                 bg="white", font=("Arial", 10, "bold")).pack(anchor="w")
        result_columns = ("pid", "at", "bt", "priority", "ct", "tat", "wt", "rt")
        self.result_table = ttk.Treeview(result_card, columns=result_columns,
                                         show="headings", height=6)
        result_headings = {
            "pid": "PID", "at": "AT", "bt": "BT", "priority": "Priority",
            "ct": "CT", "tat": "TAT", "wt": "WT", "rt": "RT"
        }
        for col in result_columns:
            self.result_table.heading(col, text=result_headings[col])
            self.result_table.column(col, width=90, anchor="center")
        self.result_table.pack(fill="x", pady=(5, 8))

        # Average Metrics Display
        self.average_label = tk.Label(
            result_card,
            text="Average CT: --    Average TAT: --    Average WT: --    Average RT: --",
            bg="white", fg="#000000", font=("Arial", 10, "bold")
        )
        self.average_label.pack(anchor="w", pady=(2, 4))

        # Footer
        footer = tk.Label(body, text="Lower priority number = higher priority | Burst Time must be greater than 0",
                          bg="#eef2f7", fg="#667085", font=("Arial", 9), pady=6)
        footer.pack(fill="x")

    def make_button(self, parent, text, command, color, outline_color=None):
        return tk.Button(parent, text=text, command=command,
                         bg=color, fg="white", activebackground=color,
                         activeforeground="white", relief="flat",
                         padx=13, pady=7, font=("Arial", 9, "bold"),
                         cursor="hand2",
                         highlightthickness=2 if outline_color else 0,
                         highlightbackground=outline_color or color,
                         highlightcolor=outline_color or color)

    def add_process(self):
        pid = self.entries["pid"].get().strip()
        at_text = self.entries["at"].get().strip()
        bt_text = self.entries["bt"].get().strip()
        priority_text = self.entries["priority"].get().strip()

        if not pid or not at_text or not bt_text or not priority_text:
            messagebox.showwarning("Missing Information", "Please fill in all four fields.")
            return
        if any(p["pid"] == pid for p in self.processes):
            messagebox.showerror("Duplicate Process ID", "Please enter a unique Process ID.")
            return

        try:
            at = int(at_text)
            bt = int(bt_text)
            priority = int(priority_text)
            if at < 0 or priority < 0 or bt < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Arrival Time and Priority must be 0 or greater.\nBurst Time must be 1 or greater.\nUse whole numbers only."
            )
            return

        self.processes.append({
            "pid": pid, "at": at, "bt": bt, "priority": priority
        })
        self.process_table.insert("", "end", values=(pid, at, bt, priority))
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.entries["pid"].focus()
        self.clear_results()

    def remove_process(self):
        selected = self.process_table.selection()
        if not selected:
            messagebox.showinfo("Select a Process", "Please select a process to remove.")
            return
        selected_ids = {self.process_table.item(item, "values")[0] for item in selected}
        self.processes = [p for p in self.processes if p["pid"] not in selected_ids]
        for item in selected:
            self.process_table.delete(item)
        self.clear_results()

    def clear_all(self):
        self.processes.clear()
        for item in self.process_table.get_children():
            self.process_table.delete(item)
        self.clear_results()

    def clear_results(self):
        for item in self.result_table.get_children():
            self.result_table.delete(item)
        self.gantt_canvas.delete("all")
        self.gantt_canvas.configure(scrollregion=(0, 0, 0, 0))
        self.average_label.config(
            text="Average CT: --    Average TAT: --    Average WT: --    Average RT: --"
        )

    def run_simulation(self):
        if not self.processes:
            messagebox.showwarning("No Processes", "Please add at least one process first.")
            return

        algorithm_name = self.algorithm_var.get()
        algorithm = self.algorithms[algorithm_name]
        data, timeline = algorithm(self.processes)

        total_ct = total_tat = total_wt = total_rt = 0
        for item in self.result_table.get_children():
            self.result_table.delete(item)

        for p in sorted(data, key=lambda x: x["pid"]):
            tat = p["ct"] - p["at"]
            wt = tat - p["bt"]
            rt = p["rt"] - p["at"]
            total_ct += p["ct"]
            total_tat += tat
            total_wt += wt
            total_rt += rt
            self.result_table.insert(
                "", "end",
                values=(p["pid"], p["at"], p["bt"], p["priority"],
                        p["ct"], tat, wt, rt)
            )

        count = len(data)
        self.average_label.config(
            text=(f"Average CT: {total_ct / count:.2f}    "
                  f"Average TAT: {total_tat / count:.2f}    "
                  f"Average WT: {total_wt / count:.2f}    "
                  f"Average RT: {total_rt / count:.2f}")
        )
        self.draw_gantt_chart(timeline)

    def draw_gantt_chart(self, timeline):
        self.gantt_canvas.delete("all")
        if not timeline:
            return

        block_width = 60
        left = 15
        top = 15
        block_height = 38
        colors = ["#bfdbfe", "#56ff91", "#fde68a", "#a321ff",
                  "#39bfbd", "#00a6ff", "#005991"]
        x = left

        for index, (pid, start, end) in enumerate(timeline):
            width = max(block_width, (end - start) * 35)
            color = "#e5e7eb" if pid == "IDLE" else colors[index % len(colors)]
            self.gantt_canvas.create_rectangle(
                x, top, x + width, top + block_height,
                fill=color, outline="#475467", width=1
            )
            self.gantt_canvas.create_text(
                x + width / 2, top + block_height / 2,
                text=pid, font=("Arial", 10, "bold"), fill="#1f2937"
            )
            self.gantt_canvas.create_text(
                x, top + block_height + 17, text=str(start),
                anchor="n", font=("Arial", 9), fill="#344054"
            )
            x += width

        self.gantt_canvas.create_text(
            x, top + block_height + 17, text=str(timeline[-1][2]),
            anchor="n", font=("Arial", 9), fill="#344054"
        )
        self.gantt_canvas.configure(scrollregion=(0, 0, x + 20, 90))


if __name__ == "__main__":
    root = tk.Tk()
    app = CPUSchedulingGUI(root)
    root.mainloop()