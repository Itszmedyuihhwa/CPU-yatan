"""
test_scheduler.py - testing evidence 
Run with:   python test_scheduler.py
Every expected value below was computed by hand (see the comments).
"""
import unittest
from scheduler import (Process, simulate, FCFS, SJF, SRTF, PRIORITY_NP, PRIORITY_P)


def by_pid(result):
    return {p.pid: p for p in result.processes}


class TestScheduler(unittest.TestCase):

    def test1_fcfs_sample_from_guideline(self):
        # P1=24, P2=3, P3=3 all arrive at 0.  Gantt: P1 0-24 | P2 24-27 | P3 27-30
        r = simulate([Process("P1", 0, 24), Process("P2", 0, 3), Process("P3", 0, 3)], FCFS)
        self.assertEqual(r.timeline, [("P1", 0, 24), ("P2", 24, 27), ("P3", 27, 30)])
        d = by_pid(r)
        self.assertEqual([d[k].wt for k in ("P1", "P2", "P3")], [0, 24, 27])
        self.assertEqual([d[k].tat for k in ("P1", "P2", "P3")], [24, 27, 30])
        self.assertAlmostEqual(r.avg_wt, 17.00)
        self.assertAlmostEqual(r.avg_tat, 27.00)   # (24+27+30)/3 = 27.00

    def test2_sjf_non_preemptive(self):
        # P1(0,7) P2(2,4) P3(4,1) P4(5,4): P1 0-7 | P3 7-8 | P2 8-12 | P4 12-16
        procs = [Process("P1", 0, 7), Process("P2", 2, 4), Process("P3", 4, 1), Process("P4", 5, 4)]
        r = simulate(procs, SJF)
        self.assertEqual(r.order, ["P1", "P3", "P2", "P4"])
        d = by_pid(r)
        self.assertEqual([d[k].ct for k in ("P1", "P2", "P3", "P4")], [7, 12, 8, 16])
        self.assertAlmostEqual(r.avg_tat, 8.0)
        self.assertAlmostEqual(r.avg_wt, 4.0)
        self.assertAlmostEqual(r.avg_rt, 4.0)

    def test3_srtf_preemptive(self):
        # same input: P1 0-2 | P2 2-4 | P3 4-5 | P2 5-7 | P4 7-11 | P1 11-16
        procs = [Process("P1", 0, 7), Process("P2", 2, 4), Process("P3", 4, 1), Process("P4", 5, 4)]
        r = simulate(procs, SRTF)
        self.assertEqual(r.timeline, [("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 5),
                                      ("P2", 5, 7), ("P4", 7, 11), ("P1", 11, 16)])
        self.assertAlmostEqual(r.avg_tat, 7.0)
        self.assertAlmostEqual(r.avg_wt, 3.0)
        self.assertAlmostEqual(r.avg_rt, 0.5)

    def test4_priority_non_preemptive(self):
        # P1(bt10,pr3) P2(1,1) P3(2,4) P4(1,5) P5(5,2), all AT 0
        # order P2, P5, P1, P3, P4
        procs = [Process("P1", 0, 10, 3), Process("P2", 0, 1, 1), Process("P3", 0, 2, 4),
                 Process("P4", 0, 1, 5), Process("P5", 0, 5, 2)]
        r = simulate(procs, PRIORITY_NP)
        self.assertEqual(r.order, ["P2", "P5", "P1", "P3", "P4"])
        self.assertAlmostEqual(r.avg_wt, 8.2)     # (6+0+16+18+1)/5
        self.assertAlmostEqual(r.avg_tat, 12.0)   # (16+1+18+19+6)/5

    def test5_priority_preemptive(self):
        # P1(0,4,pr2) P2(1,3,pr1) P3(2,1,pr3): P1 0-1 | P2 1-4 | P1 4-7 | P3 7-8
        procs = [Process("P1", 0, 4, 2), Process("P2", 1, 3, 1), Process("P3", 2, 1, 3)]
        r = simulate(procs, PRIORITY_P)
        self.assertEqual(r.timeline, [("P1", 0, 1), ("P2", 1, 4), ("P1", 4, 7), ("P3", 7, 8)])
        self.assertAlmostEqual(r.avg_tat, 16 / 3)
        self.assertAlmostEqual(r.avg_wt, 8 / 3)

    def test6_late_arrival(self):
        # first process arrives at 2: no Idle block is created, chart starts at 2
        r = simulate([Process("P1", 2, 3)], FCFS)
        self.assertEqual(r.timeline, [("P1", 2, 5)])
        p = r.processes[0]
        self.assertEqual((p.ct, p.tat, p.wt, p.rt), (5, 3, 0, 0))

    def test7_validation(self):
        with self.assertRaises(ValueError):
            simulate([Process("P1", 0, 0)], FCFS)       # burst must be > 0
        with self.assertRaises(ValueError):
            simulate([Process("P1", -1, 3)], FCFS)      # arrival cannot be negative
        with self.assertRaises(ValueError):
            simulate([Process("P1", 0, 3), Process("P1", 1, 2)], FCFS)  # duplicate id


if __name__ == "__main__":
    unittest.main(verbosity=2)
