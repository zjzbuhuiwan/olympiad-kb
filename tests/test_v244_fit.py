"""Check finite best approximations by evaluating both optimality certificates."""
from fractions import Fraction as Q
from itertools import product
from math import comb
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb.algebra_fit import fit


class FiniteApproximation(unittest.TestCase):
    def check_result(self, nodes, values, d):
        result = fit(nodes, values, d)
        self.assertEqual(result, json.loads(json.dumps(result, allow_nan=False)))
        xs, ys = list(map(Q, nodes)), list(map(Q, values))
        self.assertEqual(result["nodes"], list(map(str, xs)))
        self.assertEqual(result["values"], list(map(str, ys)))
        self.assertEqual(result["degree"], d)
        self.assertEqual(result["subsets_checked"], comb(len(nodes), d+2))
        c = list(map(Q, result["coefficients"]))
        self.assertEqual(len(c), d+1)
        rs = [y - sum(a*x**k for k, a in enumerate(c)) for x, y in zip(xs, ys)]
        self.assertEqual(result["residuals"], list(map(str, rs)))
        error = max(map(abs, rs))
        self.assertEqual(result["error"], str(error))
        self.assertEqual(result["worst_nodes"], [str(x) for x,r in zip(xs,rs) if abs(r) == error])
        indices = result["active_indices"]
        self.assertEqual(len(indices), d+2)
        self.assertEqual(indices, sorted(set(indices)))
        self.assertTrue(all(0 <= i < len(xs) for i in indices))
        self.assertEqual(result["active_nodes"], [str(xs[i]) for i in indices])
        w = list(map(Q, result["signed_weights"]))
        self.assertEqual(len(w), d+2)
        self.assertTrue(all(a*b < 0 for a,b in zip(w,w[1:])))
        self.assertEqual(sum(map(abs, w)), 1)
        self.assertEqual(result["signed_moments"], ["0"]*(d+1))
        q = list(map(Q, result["quadratic_weights"]))
        self.assertEqual(q, list(map(abs,w)))
        for k in range(d+1):
            self.assertEqual(sum(a*xs[i]**k for a,i in zip(w,indices)), 0)
            self.assertEqual(sum(a*rs[i]*xs[i]**k for a,i in zip(q,indices)), 0)
        self.assertEqual(sum(a*ys[i] for a,i in zip(w,indices)), error)
        self.assertEqual(result["weighted_value"], str(error))
        self.assertEqual(sum(a*rs[i]**2 for a,i in zip(q,indices)), error**2)
        self.assertEqual(result["quadratic_error"], str(error**2))
        return result

    def test_uneven_cubic_from_exercise_H(self):
        r = self.check_result([0,1,3,4], [0,1,27,64], 2)
        self.assertEqual(r["coefficients"], ["2","-9","6"])
        self.assertEqual(r["residuals"], ["-2","2","-2","2"])
        self.assertEqual(r["signed_weights"], ["-1/6","1/3","-1/3","1/6"])
        self.assertEqual(r["quadratic_error"], "4")

    def test_only_selected_points_are_extremal(self):
        r = self.check_result([-2,-1,0,1,2], [4,1,0,1,4], 1)
        self.assertEqual(r["active_nodes"], ["-2","0","2"])
        self.assertEqual(r["quadratic_weights"], ["1/4","1/2","1/4"])
        self.assertEqual(r["coefficients"], ["2","0"])
        # Uniform least squares on the three selected nodes would use 8/3, not 2.
        self.assertNotEqual(Q(r["coefficients"][0]), Q(8,3))

    def test_asymmetric_grid_and_non_extremal_endpoint(self):
        r = self.check_result([-4,-1,0,1,2], [7,1,-1,3,1], 1)
        self.assertEqual(r["error"], "12/5")
        self.assertEqual(r["active_indices"], [0,2,3])
        self.assertEqual(r["coefficients"], ["7/5","-4/5"])

    def test_zero_error(self):
        xs = ["-3/2","-1/3",0,"2/3","3.00","5/1"]
        r = self.check_result(xs, [str(Q(1,7)-Q(x)**2) for x in xs], 3)
        self.assertEqual(r["error"], "0")
        self.assertEqual(r["coefficients"], ["1/7","0","-1","0"])
        self.assertEqual(r["active_indices"], [0,1,2,3,4])
        self.assertEqual(r["worst_nodes"], r["nodes"])

    def test_ties_and_negative_orientation(self):
        r = self.check_result(["-.5",0,"1/2",1], ["1/2","-0.5","1/2","-1/2"], 1)
        self.assertEqual(r["active_indices"], [0,1,2])
        self.assertEqual(r["worst_nodes"], r["nodes"])
        self.assertEqual(r["signed_weights"], ["1/4","-1/2","1/4"])
        self.assertEqual(r["error"], "1/2")

    def test_constant_fit(self):
        r = self.check_result([1,2,3,4], [1,5,-6,2], 0)
        self.assertEqual(r["coefficients"], ["-1/2"])
        self.assertEqual(r["error"], "11/2")
        self.assertEqual(r["active_indices"], [1,2])

    def test_exact_small_gaps_and_high_degree(self):
        xs = [str(i)+"/999999999989" for i in range(8)]
        ys = [str((-1)**i)+"/999999999959" for i in range(8)]
        r = self.check_result(xs, ys, 6)
        self.assertEqual(r["coefficients"], ["0"]*7)
        self.assertEqual(r["error"], "1/999999999959")
        self.assertEqual(list(map(Q,r["quadratic_weights"])), [Q(comb(7,i),128) for i in range(8)])

    def test_exhaustive_small_tables(self):
        for ys in product((-2,0,3), repeat=4):
            for degree in range(3):
                self.check_result([-3,-2,1,5], ys, degree)

    def test_scale_and_polynomial_shift(self):
        xs = [-7,-3,-1,0,1,3,5,8]
        ys = [1,2,-4,6,9,0,-1,4]
        r = self.check_result(xs, ys, 3)
        shifted = self.check_result(xs, [x**3-3*x+1-2*y for x,y in zip(xs,ys)], 3)
        self.assertEqual(Q(shifted["error"]), 2*Q(r["error"]))
        self.assertEqual(shifted["active_indices"], r["active_indices"])
        self.assertEqual(shifted["quadratic_weights"], r["quadratic_weights"])
        self.assertEqual(list(map(Q,shifted["signed_weights"])), [-Q(v) for v in r["signed_weights"]])

    def test_shape_and_size_checks(self):
        for nodes,values,d in [
                ("01",[0,1],0), ([0,1],None,0), ([0,1],[0],0), ([],[],0),
                ([0,1],[0,1],1), ([1,0],[0,1],0), (["1/2",".5"],[2,3],0),
                ([0,1],[0,1],-1), ([0,1],[0,1],False), ([0,1],[0,1],"0"),
                (list(range(9)),[0]*9,7), (list(range(17)),[0]*17,1)]:
            with self.subTest(nodes=nodes, values=values, degree=d):
                with self.assertRaises(ValueError):
                    fit(nodes,values,d)

    def test_invalid_coordinates(self):
        for token in [True, None, 0.1, "1/0", "1/-2", "3//5", "1_000", "1e99",
                      "nan", "inf", "0x8", "", ".", 10**12, "1/1000000000000",
                      "-1.000000000000", "9"*10000]:
            with self.subTest(token=str(token)[:30]):
                with self.assertRaises(ValueError):
                    fit([0,1],[1,token],0)
                with self.assertRaises(ValueError):
                    fit([0,token],[0,1],0)
