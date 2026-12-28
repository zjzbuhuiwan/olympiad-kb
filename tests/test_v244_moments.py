"""Independent finite checks for the two relaxations and integer optimization."""
import itertools
import json
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb.algebra_moments import MAX_DP_TOTAL, moments


def reciprocal(a, t):
    return sum(F(1, t+x) for x in a)


def witness(histogram):
    return tuple(int(x) for x, count in histogram.items() for _ in range(count))


class MomentBounds(unittest.TestCase):
    def test_real_vs_grid(self):
        data = moments(10, 12, 18)
        self.assertEqual(json.loads(json.dumps(data)), data)
        real, grid, exact = (data[k] for k in ("real_bound", "integer_bound", "integer_exact"))
        self.assertEqual((real["reciprocal_upper"], real["zeros_upper"]), ("26/5", "2"))
        self.assertEqual(real["candidate_counts"], {"0": "2", "3/2": "8"})
        self.assertEqual((grid["k"], grid["theta"]), (1, "1/2"))
        self.assertEqual((grid["reciprocal_upper"], grid["zeros_upper"]), ("5", "1"))
        self.assertTrue(real["attainable"] and grid["attainable"])
        self.assertEqual(exact["method"], "equality")
        self.assertEqual(exact["reciprocal_witness"], {"0": 1, "1": 6, "2": 3})

    def test_integer_grid_gap(self):
        data = moments(3, 7, 27)
        grid, exact = data["integer_bound"], data["integer_exact"]
        self.assertFalse(grid["attainable"])
        self.assertFalse(data["real_bound"]["attainable"])
        self.assertEqual(grid["candidate_counts"], {"0": "7/6", "3": "1/3", "4": "3/2"})
        self.assertEqual(grid["reciprocal_upper"], "31/20")
        self.assertEqual(exact["method"], "partition_dp")
        self.assertEqual((exact["reciprocal_max"], exact["zeros_max"]), ("7/6", 0))
        self.assertEqual(witness(exact["reciprocal_witness"]), (1, 1, 5))

    def test_shift_switches_optimal_partition(self):
        options = [a for a in itertools.combinations_with_replacement(range(8), 5)
                   if sum(a) == 13 and sum(x*x for x in a) == 53]
        self.assertEqual(options, [(0, 2, 2, 3, 6), (1, 1, 1, 5, 5)])
        for t, i in [(1, 0), (11, 0), (12, 1), (99, 1)]:
            exact = moments(5, 13, 53, t)["integer_exact"]
            self.assertGreater(reciprocal(options[i], t), reciprocal(options[1-i], t))
            self.assertEqual(witness(exact["reciprocal_witness"]), options[i])
            self.assertEqual(witness(exact["zeros_witness"]), options[0])
            self.assertEqual(exact["zeros_max"], 1)

    def test_impossible(self):
        for n, s, q in [(1, 2, 3), (2, 7, 24), (2, 1, 2), (10, 0, 1)]:
            result = moments(n, s, q)
            for key in ("real_bound", "integer_bound", "integer_exact"):
                self.assertEqual(result[key]["status"], "infeasible")
        # Below balanced integer minimum, parity obstruction, then a genuine hole.
        for n, s, q in [(4, 2, 1), (3, 2, 3), (2, 4, 12)]:
            result = moments(n, s, q)
            self.assertEqual(result["real_bound"]["status"], "bound")
            self.assertEqual(result["integer_exact"]["status"], "infeasible")
            self.assertNotIn("reciprocal_max", result["integer_exact"])

    def test_all_zero(self):
        data = moments(5, 0, 0, 3)
        self.assertEqual(data["integer_bound"]["status"], "all_zero")
        self.assertEqual(data["real_bound"]["reciprocal_upper"], "5/3")
        self.assertEqual(data["integer_exact"]["zeros_witness"], {"0": 5})
        self.assertEqual(data["integer_exact"]["reciprocal_max"], "5/3")

    def test_input_checks(self):
        for args in [(0, 2, 3), (True, 1, 1), (3, -1, 0), (3, 2, -1),
                     (3, 2.0, 2), (3, 2, 2, 0), (3, 2, 2, False)]:
            with self.assertRaises(ValueError):
                moments(*args)

    def test_bound_limit_and_large_certificates(self):
        s = MAX_DP_TOTAL + 1
        # q = s + 2 makes one entry 2 and all other positive entries 1.
        self.assertEqual(moments(s, s, s+2)["integer_exact"]["status"], "optimal")
        unknown = moments(3, s, (s-2)**2+2)["integer_exact"]
        self.assertEqual(unknown["status"], "not_computed")
        self.assertNotIn("zeros_max", unknown)
        big = 10**19
        exact = moments(big, 2, 2, big)["integer_exact"]
        self.assertEqual(exact["zeros_max"], big-2)
        self.assertEqual(F(exact["reciprocal_max"]), F(big-2, big)+F(2, big+1))

    def test_small_integer_domain_exhaustively(self):
        for n in range(1, 6):
            # Enumerate weak compositions, independently of the partition recurrence.
            by_moments = {}
            for s in range(10):
                for bars in itertools.combinations(range(1, n+s), n-1):
                    a = tuple(y-x-1 for x,y in zip((0,)+bars, bars+(s+n,)))
                    by_moments.setdefault((s, sum(x*x for x in a)), []).append(a)
            for (s, q), feasible in by_moments.items():
                for t in (1, 3):
                    data = moments(n, s, q, t)
                    exact = data["integer_exact"]
                    best = max(reciprocal(a,t) for a in feasible)
                    zeros = max(a.count(0) for a in feasible)
                    self.assertEqual(F(exact["reciprocal_max"]), best)
                    self.assertEqual(exact["zeros_max"], zeros)
                    u, v = (witness(exact[key]) for key in ("reciprocal_witness", "zeros_witness"))
                    self.assertIn(u, feasible)
                    self.assertIn(v, feasible)
                    self.assertEqual(reciprocal(u,t), best)
                    self.assertEqual(v.count(0), zeros)
                    grid, real = data["integer_bound"], data["real_bound"]
                    self.assertEqual(grid["attainable"], best == F(grid["reciprocal_upper"]))
                    self.assertEqual(grid["attainable"], zeros == F(grid["zeros_upper"]))
                    self.assertLessEqual(best, F(grid["reciprocal_upper"]))
                    self.assertLessEqual(zeros, F(grid["zeros_upper"]))
                    self.assertLessEqual(F(grid["reciprocal_upper"]), F(real["reciprocal_upper"]))
                    self.assertLessEqual(F(grid["zeros_upper"]), F(real["zeros_upper"]))
                    if s:
                        self.assertEqual(F(real["reciprocal_upper"]), F(n, t)-F(s*s, t*(t*s+q)))
                        self.assertEqual(F(real["zeros_upper"]), n-F(s*s, q))
                        self.assertEqual(real["attainable"], s*s % q == 0)
                        k, theta = q//s, F(q,s)-q//s
                        for h, field in [(0, "zeros_upper"), (t,"reciprocal_upper")]:
                            cost = s*((1-theta)/(k+h)+theta/(k+h+1))
                            self.assertEqual(F(grid[field]), (n-cost)/(h or 1))
            for s in range(10):
                for q in range(s*s+1):
                    if (s,q) not in by_moments:
                        self.assertEqual(moments(n,s,q)["integer_exact"]["status"], "infeasible")
