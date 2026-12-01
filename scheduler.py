"""
scheduler.py - CPU scheduling logic

Algorithms implemented (all computed, nothing hard-coded):
    1. FCFS     (non-preemptive)
    2. SJF      (non-preemptive, shortest burst first)
    3. SRTF     (preemptive SJF, shortest remaining time first)
    4. Priority (Non-Preemptive)
    5. Priority (Preemptive)

Formulas (from the project guideline):
    CT  = completion time
    TAT = CT - AT
    WT  = TAT - BT
    RT  = first start time - AT

Priority rule : a LOWER number means a HIGHER priority (1 is the highest).
Tie-breaking  : (1) the process that is already running keeps the CPU (preemptive only),
                (2) earlier arrival time, (3) lower input order (P1 before P2).
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

FCFS = "FCFS"
SJF = "SJF (Non-Preemptive)"
SRTF = "SRTF (Preemptive SJF)"
PRIORITY_NP = "Priority (Non-Preemptive)"
PRIORITY_P = "Priority (Preemptive)"

ALGORITHMS = [FCFS, SJF, SRTF, PRIORITY_NP, PRIORITY_P]


@dataclass
class Process:
    pid: str
    at: int            # arrival time
    bt: int            # burst time
    priority: int = 0  # lower number = higher priority
    # ---- filled in by simulate() ----
    first_start: Optional[int] = None
    ct: int = 0
    tat: int = 0
    wt: int = 0
    rt: int = 0


@dataclass
class SimResult:
    algorithm: str
    processes: List[Process]                 # in original input order
    timeline: List[Tuple[str, int, int]]     # (pid, start, end) - no Idle blocks
    avg_tat: float = 0.0
    avg_wt: float = 0.0
    avg_rt: float = 0.0
    order: List[str] = field(default_factory=list)  # execution order (no repeats)


# VALIDATION

def validate_processes(procs: List[Process]) -> None:
    """Raise ValueError with a friendly message if the data is invalid."""
    if not procs:
        raise ValueError("Please enter at least one process.")
    seen = set()
    for p in procs:
        if p.pid in seen:
            raise ValueError(f"Duplicate process ID: {p.pid}")
        seen.add(p.pid)
        if p.at < 0:
            raise ValueError(f"{p.pid}: arrival time cannot be negative.")
        if p.bt <= 0:
            raise ValueError(f"{p.pid}: burst time must be greater than 0.")


# Helpers
def _add_segment(timeline, pid, start, end):
    """Append a Gantt segment, merging it with the previous one if same pid."""
    if end <= start:
        return
    if timeline and timeline[-1][0] == pid and timeline[-1][2] == start:
        timeline[-1] = (pid, timeline[-1][1], end)
    else:
        timeline.append((pid, start, end))


def _finish(algorithm, plist, timeline) -> SimResult:
    for p in plist:
        p.tat = p.ct - p.at
        p.wt = p.tat - p.bt
        p.rt = p.first_start - p.at
    n = len(plist)
    order = []
    for pid, _, _ in timeline:
        if not order or order[-1] != pid:
            order.append(pid)
    return SimResult(
        algorithm=algorithm,
        processes=plist,
        timeline=timeline,
        avg_tat=sum(p.tat for p in plist) / n,
        avg_wt=sum(p.wt for p in plist) / n,
        avg_rt=sum(p.rt for p in plist) / n,
        order=order,
    )


# Non-preemptive algorithms: FCFS, SJF, Priority (NP)
def _non_preemptive(algorithm, plist):
    def key(item):
        idx, p = item
        if algorithm == FCFS:
            return (p.at, idx)
        if algorithm == SJF:
            return (p.bt, p.at, idx)
        return (p.priority, p.at, idx)  # Priority (NP)

    timeline = []
    time, done = 0, 0
    finished = [False] * len(plist)

    while done < len(plist):
        ready = [(i, p) for i, p in enumerate(plist) if not finished[i] and p.at <= time]
        if not ready:                                   # CPU waits (not drawn) until next arrival
            time = min(p.at for i, p in enumerate(plist) if not finished[i])
            continue
        i, p = min(ready, key=key)
        p.first_start = time
        _add_segment(timeline, p.pid, time, time + p.bt)
        time += p.bt
        p.ct = time
        finished[i] = True
        done += 1
    return timeline


# Preemptive algorithms: SRTF, Priority (P)  - decision made every time unit
def _preemptive(algorithm, plist):
    remaining = [p.bt for p in plist]
    timeline = []
    time, done, current = 0, 0, None

    while done < len(plist):
        ready = [i for i, p in enumerate(plist) if remaining[i] > 0 and p.at <= time]
        if not ready:                                   # CPU waits (not drawn) until next arrival
            time = min(p.at for i, p in enumerate(plist) if remaining[i] > 0)
            current = None
            continue

        def key(i):
            p = plist[i]
            main = remaining[i] if algorithm == SRTF else p.priority
            # on a tie the running process keeps the CPU (avoids useless switching)
            return (main, 0 if i == current else 1, p.at, i)

        i = min(ready, key=key)
        p = plist[i]
        if p.first_start is None:
            p.first_start = time
        _add_segment(timeline, p.pid, time, time + 1)
        remaining[i] -= 1
        time += 1
        current = i
        if remaining[i] == 0:
            p.ct = time
            done += 1
            current = None
    return timeline


# Public API
def simulate(processes: List[Process], algorithm: str) -> SimResult:
    """Run one algorithm on a list of processes and return a SimResult."""
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    validate_processes(processes)

    # work on copies so the caller's list is never modified
    plist = [Process(p.pid, p.at, p.bt, p.priority) for p in processes]

    if algorithm in (SRTF, PRIORITY_P):
        timeline = _preemptive(algorithm, plist)
    else:
        timeline = _non_preemptive(algorithm, plist)
    return _finish(algorithm, plist, timeline)


def compare_all(processes: List[Process]) -> List[SimResult]:
    """Run every algorithm on the same input (used for the short comparison)."""
    return [simulate(processes, a) for a in ALGORITHMS]


def comparison_summary(results: List[SimResult]) -> List[str]:
    """Return short sentences naming the best algorithm(s) for each average."""
    lines = []
    for label, attr in (("average waiting time", "avg_wt"),
                        ("average turnaround time", "avg_tat"),
                        ("average response time", "avg_rt")):
        best = min(getattr(r, attr) for r in results)
        names = [r.algorithm for r in results if abs(getattr(r, attr) - best) < 1e-9]
        lines.append(f"Lowest {label}: {', '.join(names)} ({best:.2f})")
    return lines
