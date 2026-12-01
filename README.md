# CPU Scheduling Simulator
Simulates **FCFS, SJF (non-preemptive), SRTF (preemptive), and Priority (non-preemptive and preemptive)** with a Python/Tkinter GUI.

## Files
| File | Purpose |
|---|---|
| `main.py` | GUI (run this) |
| `scheduler.py` | Algorithms and formulas (no GUI code) |
| `test_scheduler.py` | Test cases with expected vs. actual results |

## How to run
1. Install Python 3.8+ (Tkinter is included with the python.org installer; on Linux: `sudo apt install python3-tk`).
2. Put the three files in one folder, then run: `python main.py`
3. Tests: `python test_scheduler.py`

## How to use
1. Choose an algorithm in **Select Algorithm**.
2. Fill **Process Information**: Arrival Time (≥ 0), Burst Time (> 0), and Priority (only enabled for the Priority algorithms; **lower number = higher priority**). Use **+ Add Process / - Remove Last** (1–10 processes).
3. Click **▶ Run Simulation** (or press Enter).
4. **Compare Algorithms** runs all five algorithms on the same input and names the best for each average.

## Reading the output
- **Gantt chart**: colored blocks are CPU time; numbers underneath are time boundaries. If no process is ready, the chart simply skips that gap (no Idle block).
- **Details table**: AT, BT, Priority, CT (completion), TAT = CT − AT, WT = TAT − BT, RT = first start − AT.
- **Averages**: average waiting, turnaround, and response time.
- **Tie-break rule**: earlier arrival first, then lower process number. In preemptive modes the running process keeps the CPU on a tie.

## Test cases (see `test_scheduler.py`)
| # | Algorithm | Input (AT, BT[, Pr]) | Expected |
|---|---|---|---|
| 1 | FCFS | P1(0,24) P2(0,3) P3(0,3) | Avg WT 17.00, Avg TAT 27.00 |
| 2 | SJF | P1(0,7) P2(2,4) P3(4,1) P4(5,4) | Order P1,P3,P2,P4; Avg WT 4.00, TAT 8.00 |
| 3 | SRTF | same as #2 | Avg WT 3.00, TAT 7.00, RT 0.50 |
| 4 | Priority NP | all AT 0: P1(10,3) P2(1,1) P3(2,4) P4(1,5) P5(5,2) | Order P2,P5,P1,P3,P4; Avg WT 8.20 |
| 5 | Priority P | P1(0,4,2) P2(1,3,1) P3(2,1,3) | Avg WT 2.67, TAT 5.33 |
| 6 | FCFS late arrival | P1(2,3) | P1 2–5, CT 5 (no Idle block) |

## References / disclosure
Algorithms follow the standard definitions in Silberschatz, Galvin & Gagne, *Operating System Concepts*. Disclose any AI assistance used, as required by the course policy.
