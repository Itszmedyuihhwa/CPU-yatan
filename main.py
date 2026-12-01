"""
main.py - GUI 
(FCFS, SJF, SRTF, Priority).  Layout follows the sample UI in the guideline:

    [ Select Algorithm ]  [ Process Information ]  [ > Run Simulation ]
    [ Results: Gantt chart | Details table | averages ]
    [ Simulation Completed! ]

Run:  python main.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

from scheduler import (Process, simulate, compare_all, comparison_summary,
                       ALGORITHMS, PRIORITY_NP, PRIORITY_P)


BG = "#f4f5f7"
CARD = "#ffffff"
BORDER = "#cfd4da"
NAVY = "#1f3a5f"
BLUE = "#1a73e8"
BLUE_HOVER = "#1558b0"
GREEN_BG, GREEN_FG, GREEN_BORDER = "#d9f5dd", "#1b5e20", "#8fd19e"
RED_BG, RED_FG = "#fde2e2", "#9b1c1c"
GANTT_COLORS = ["#a9c9f5", "#b7ebb7", "#f9cba0", "#e5c3f0", "#f6e6a0",
                "#a8e6e0", "#f4b6b6", "#c8d3f5", "#d6e8a6", "#f0c4dd"]
MAX_PROCESSES = 10
FONT = ("Segoe UI", 10)
FONT_B = ("Segoe UI", 10, "bold")
FONT_H = ("Segoe UI", 11, "bold")


class SchedulerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CPU Scheduling Simulator - FCFS, SJF, SRTF, Priority")
        self.geometry("1080x760")
        self.minsize(960, 700)
        self.configure(bg=BG)

        self.rows = []          # one dict per process row (entries + variables)
        self.result = None      # last SimResult (used to redraw the Gantt chart)

        self._style()
        self._build_top()
        self._build_results()

        for at, bt, pr in (("0", "24", "2"), ("0", "3", "1"), ("0", "3", "3")):
            self.add_row(at, bt, pr)
        self.on_algorithm_change()
        self.bind("<Return>", lambda e: self.run_simulation())

    #UI
    def _style(self):
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure("Treeview", font=FONT, rowheight=26, background=CARD,
                     fieldbackground=CARD, bordercolor=BORDER)
        st.configure("Treeview.Heading", font=FONT_B, background="#eef0f3")
        st.configure("TCombobox", padding=4)

    def _card(self, parent):
        return tk.Frame(parent, bg=CARD, highlightbackground=BORDER,
                        highlightthickness=1, bd=0)

    def _build_top(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=14, pady=(14, 8))
        top.columnconfigure(1, weight=1)

        # ---- Select Algorithm card ----
        left = self._card(top)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(left, text="Select Algorithm:", font=FONT_H, bg=CARD,
                 anchor="w").pack(fill="x", padx=14, pady=(12, 6))
        self.algo_var = tk.StringVar(value=ALGORITHMS[0])
        self.algo_box = ttk.Combobox(left, textvariable=self.algo_var, values=ALGORITHMS,
                                     state="readonly", width=26, font=FONT)
        self.algo_box.pack(padx=14, pady=(0, 8), anchor="w")
        self.algo_box.bind("<<ComboboxSelected>>", lambda e: self.on_algorithm_change())
        self.hint = tk.Label(left, text="", font=("Segoe UI", 9), bg=CARD, fg="#555",
                             justify="left", wraplength=250, anchor="w")
        self.hint.pack(fill="x", padx=14, pady=(0, 12))

        # ---- Process Information card ----
        mid = self._card(top)
        mid.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        tk.Label(mid, text="Process Information:", font=FONT_H, bg=CARD,
                 anchor="w").pack(fill="x", padx=14, pady=(12, 4))

        head = tk.Frame(mid, bg=CARD)
        head.pack(fill="x", padx=14)
        for text, w in (("Process", 9), ("Arrival Time", 12), ("Burst Time", 12), ("Priority", 10)):
            tk.Label(head, text=text, font=("Segoe UI", 9, "bold"), bg=CARD, fg="#444",
                     width=w, anchor="w").pack(side="left")

        box = tk.Frame(mid, bg=CARD)
        box.pack(fill="x", padx=14, pady=2)
        self.row_canvas = tk.Canvas(box, height=118, bg=CARD, highlightthickness=0)
        sb = ttk.Scrollbar(box, orient="vertical", command=self.row_canvas.yview)
        self.row_frame = tk.Frame(self.row_canvas, bg=CARD)
        self.row_frame.bind("<Configure>", lambda e: self.row_canvas.configure(
            scrollregion=self.row_canvas.bbox("all")))
        self.row_canvas.create_window((0, 0), window=self.row_frame, anchor="nw")
        self.row_canvas.configure(yscrollcommand=sb.set)
        self.row_canvas.pack(side="left", fill="x", expand=True)
        sb.pack(side="right", fill="y")

        btns = tk.Frame(mid, bg=CARD)
        btns.pack(fill="x", padx=14, pady=(2, 10))
        ttk.Button(btns, text="+ Add Process", command=self.add_row).pack(side="left")
        ttk.Button(btns, text="- Remove Last", command=self.remove_row).pack(side="left", padx=6)
        ttk.Button(btns, text="Reset", command=self.reset_inputs).pack(side="left")

        # ---- Run buttons ----
        right = tk.Frame(top, bg=BG)
        right.grid(row=0, column=2, sticky="n", pady=(12, 0))
        self.run_btn = tk.Label(right, text="\u25B6  Run Simulation", bg=BLUE, fg="white",
                                font=("Segoe UI", 11, "bold"), padx=18, pady=9, cursor="hand2")
        self.run_btn.pack()
        self.run_btn.bind("<Button-1>", lambda e: self.run_simulation())
        self.run_btn.bind("<Enter>", lambda e: self.run_btn.config(bg=BLUE_HOVER))
        self.run_btn.bind("<Leave>", lambda e: self.run_btn.config(bg=BLUE))
        ttk.Button(right, text="Compare Algorithms", command=self.compare).pack(
            fill="x", pady=(10, 0), ipady=4)

    def _build_results(self):
        wrap = self._card(self)
        wrap.pack(fill="both", expand=True, padx=14, pady=(0, 6))
        tk.Label(wrap, text="Results", bg=NAVY, fg="white", font=FONT_H,
                 anchor="w", padx=12, pady=5).pack(fill="x")

        body = tk.Frame(wrap, bg=CARD)
        body.pack(fill="both", expand=True, padx=14, pady=10)
        body.columnconfigure(0, weight=3, uniform="c")
        body.columnconfigure(1, weight=4, uniform="c")
        body.rowconfigure(0, weight=1)

        # ---- Gantt chart + averages (left) ----
        g = tk.Frame(body, bg=CARD)
        g.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(g, text="Gantt Chart:", font=FONT_B, bg=CARD, anchor="w").pack(fill="x")
        self.gantt = tk.Canvas(g, height=110, bg=CARD, highlightthickness=0)
        self.gantt.pack(fill="x", pady=(6, 4))
        self.gantt.bind("<Configure>", lambda e: self.draw_gantt())

        self.order_lbl = tk.Label(g, text="", font=("Segoe UI", 9), bg=CARD, fg="#444",
                                  anchor="w", justify="left", wraplength=360)
        self.order_lbl.pack(fill="x", pady=(0, 6))
        self.avg_wt = self._avg_label(g, "Average Waiting Time:")
        self.avg_tat = self._avg_label(g, "Average Turnaround Time:")
        self.avg_rt = self._avg_label(g, "Average Response Time:")

        # ---- Details table (right) ----
        d = tk.Frame(body, bg=CARD)
        d.grid(row=0, column=1, sticky="nsew")
        tk.Label(d, text="Details:", font=FONT_B, bg=CARD, anchor="w").pack(fill="x")
        cols = ("Process", "AT", "BT", "Priority", "CT", "TAT", "WT", "RT")
        self.tree = ttk.Treeview(d, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=62, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True, pady=(6, 0))
        tsb = ttk.Scrollbar(d, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tsb.set)
        tsb.pack(side="right", fill="y", pady=(6, 0))

        # ---- status banner ----
        self.banner = tk.Label(self, text="", font=FONT_B, padx=16, pady=6)
        self.banner.pack(pady=(0, 12))

    def _avg_label(self, parent, text):
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x", pady=1)
        tk.Label(row, text=text, font=FONT, bg=CARD, anchor="w", width=24).pack(side="left")
        val = tk.Label(row, text="-", font=FONT_B, bg=CARD, anchor="w")
        val.pack(side="left")
        return val

    #input rows
    def add_row(self, at="0", bt="", pr="1"):
        if len(self.rows) >= MAX_PROCESSES:
            messagebox.showinfo("Limit reached", f"Maximum of {MAX_PROCESSES} processes.")
            return
        n = len(self.rows) + 1
        frame = tk.Frame(self.row_frame, bg=CARD)
        frame.pack(fill="x", pady=2)
        tk.Label(frame, text=f"P{n}", font=FONT_B, bg=CARD, width=9, anchor="w").pack(side="left")
        vars_, entries = [], []
        for val, w in ((at, 12), (bt, 12), (pr, 10)):
            v = tk.StringVar(value=val)
            e = tk.Entry(frame, textvariable=v, width=9, font=FONT, relief="solid", bd=1,
                         justify="center", disabledbackground="#ececec")
            e.pack(side="left", padx=(0, w - 9 + 2))
            vars_.append(v)
            entries.append(e)
        self.rows.append({"frame": frame, "at": vars_[0], "bt": vars_[1], "pr": vars_[2],
                          "pr_entry": entries[2]})
        self.on_algorithm_change()

    def remove_row(self):
        if len(self.rows) <= 1:
            messagebox.showinfo("Cannot remove", "At least one process is required.")
            return
        self.rows.pop()["frame"].destroy()

    def reset_inputs(self):
        while len(self.rows) > 3:
            self.rows.pop()["frame"].destroy()
        while len(self.rows) < 3:
            self.add_row()
        for row, (at, bt, pr) in zip(self.rows, (("0", "24", "2"), ("0", "3", "1"), ("0", "3", "3"))):
            row["at"].set(at); row["bt"].set(bt); row["pr"].set(pr)
        self.clear_results()

    def on_algorithm_change(self):
        algo = self.algo_var.get()
        uses_priority = algo in (PRIORITY_NP, PRIORITY_P)
        for row in self.rows:
            row["pr_entry"].config(state="normal" if uses_priority else "disabled")
        notes = {
            "FCFS": "Runs in order of arrival time.",
            "SJF": "Picks the shortest burst time among arrived processes.",
            "SRTF": "Preempts whenever a process with a shorter remaining time arrives.",
            PRIORITY_NP: "Lower number = higher priority. A running process is never interrupted.",
            PRIORITY_P: "Lower number = higher priority. A higher-priority arrival preempts.",
        }
        key = next(k for k in notes if algo.startswith(k))
        self.hint.config(text=notes[key] + "\nTie-break: earlier arrival, then lower process number.")

    #reading input
    def read_processes(self):
        procs = []
        for i, row in enumerate(self.rows, start=1):
            pid = f"P{i}"
            try:
                at = int(row["at"].get().strip())
            except ValueError:
                raise ValueError(f"{pid}: arrival time must be a whole number (0 or more).")
            try:
                bt = int(row["bt"].get().strip())
            except ValueError:
                raise ValueError(f"{pid}: burst time must be a whole number greater than 0.")
            try:
                pr = int(row["pr"].get().strip())
            except ValueError:
                raise ValueError(f"{pid}: priority must be a whole number.")
            procs.append(Process(pid, at, bt, pr))
        return procs

    #simulation
    def run_simulation(self):
        try:
            procs = self.read_processes()
            self.result = simulate(procs, self.algo_var.get())
        except ValueError as err:
            self.clear_results()
            self.show_banner(f"\u26A0  {err}", error=True)
            messagebox.showerror("Invalid input", str(err))
            return
        self.show_results(self.result)
        self.show_banner("\u2714  Simulation Completed!")

    def show_results(self, r):
        self.draw_gantt()
        self.tree.delete(*self.tree.get_children())
        for p in r.processes:
            self.tree.insert("", "end", values=(p.pid, p.at, p.bt, p.priority,
                                                p.ct, p.tat, p.wt, p.rt))
        self.avg_wt.config(text=f"{r.avg_wt:.2f}")
        self.avg_tat.config(text=f"{r.avg_tat:.2f}")
        self.avg_rt.config(text=f"{r.avg_rt:.2f}")
        self.order_lbl.config(text="Execution order: " + " \u2192 ".join(r.order))

    def clear_results(self):
        self.result = None
        self.gantt.delete("all")
        self.tree.delete(*self.tree.get_children())
        for lbl in (self.avg_wt, self.avg_tat, self.avg_rt):
            lbl.config(text="-")
        self.order_lbl.config(text="")
        self.banner.config(text="", bg=self.cget("bg"))

    def show_banner(self, text, error=False):
        if error:
            self.banner.config(text=text, bg=RED_BG, fg=RED_FG)
        else:
            self.banner.config(text=text, bg=GREEN_BG, fg=GREEN_FG,
                               highlightbackground=GREEN_BORDER, highlightthickness=1)

    #Gantt chart
    def draw_gantt(self):
        c = self.gantt
        c.delete("all")
        if not self.result or not self.result.timeline:
            return
        timeline = self.result.timeline
        origin = timeline[0][1]                  # chart starts at the first process start
        total = timeline[-1][2] - origin
        width = max(c.winfo_width(), 200)
        left, right, top, bottom = 12, 12, 12, 62
        scale = (width - left - right) / total

        colors, k = {}, 0
        for p in self.result.processes:
            colors[p.pid] = GANTT_COLORS[k % len(GANTT_COLORS)]
            k += 1

        last_label_x = -100
        def tick(x, value):
            nonlocal last_label_x
            c.create_line(x, bottom, x, bottom + 5, fill="#555")
            if x - last_label_x >= 22:                       # skip labels that would overlap
                c.create_text(x, bottom + 16, text=str(value), font=("Segoe UI", 9))
                last_label_x = x

        for n, (pid, start, end) in enumerate(timeline):
            x0, x1 = left + (start - origin) * scale, left + (end - origin) * scale
            fill = colors[pid]
            c.create_rectangle(x0, top, x1, bottom, fill=fill, outline="#7a8591")
            if x1 - x0 >= 18:
                c.create_text((x0 + x1) / 2, (top + bottom) / 2, text=pid,
                              font=("Segoe UI", 10, "bold"))
            tick(x0, start)
            # draw the end time at the last block or before a gap between blocks
            if n == len(timeline) - 1 or timeline[n + 1][1] != end:
                tick(x1, end)

    #comparison window
    def compare(self):
        try:
            results = compare_all(self.read_processes())
        except ValueError as err:
            messagebox.showerror("Invalid input", str(err))
            return
        win = tk.Toplevel(self)
        win.title("Comparison of Algorithms")
        win.configure(bg=CARD)
        win.geometry("640x340")
        tk.Label(win, text="Algorithm Comparison (same input)", font=FONT_H,
                 bg=CARD).pack(anchor="w", padx=14, pady=(12, 6))
        cols = ("Algorithm", "Avg TAT", "Avg WT", "Avg RT")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=5)
        for c, w in zip(cols, (240, 100, 100, 100)):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="w" if c == "Algorithm" else "center")
        for r in results:
            tree.insert("", "end", values=(r.algorithm, f"{r.avg_tat:.2f}",
                                           f"{r.avg_wt:.2f}", f"{r.avg_rt:.2f}"))
        tree.pack(fill="x", padx=14)
        tk.Label(win, text="\n".join(comparison_summary(results)), font=FONT, bg=CARD,
                 justify="left", anchor="w").pack(fill="x", padx=14, pady=10)
        tk.Label(win, text="Note: Priority rows use the priority values entered above "
                           "(lower number = higher priority).",
                 font=("Segoe UI", 9), fg="#555", bg=CARD, anchor="w").pack(fill="x", padx=14)


if __name__ == "__main__":
    SchedulerApp().mainloop()
