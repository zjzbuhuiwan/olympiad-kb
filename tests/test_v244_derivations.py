"""Cross-check derivations independently of the article and its two calculators."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement
import json
from math import comb, sqrt
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import algebra
from olympiad_kb.algebra_moments import moments


def cli(*args):
    return json.loads(subprocess.check_output([sys.executable, str(ROOT / "kb.py"), "algebra", *args]))


class DerivationTests(unittest.TestCase):
    def test_references(self):
        self.assertEqual(algebra.verify_derivations(), dict(pairs=10, references=23, source_cases=18))
        rows = algebra.derive(evidence=True)["items"]
        for entry in rows:
            self.assertTrue(entry["limit"])
            self.assertIn("**推导**", entry["text"])
            self.assertEqual(set(entry["cases"]), {r["case"] for r in entry["evidence"]})
        meta, sections = algebra._relations(ROOT)
        meta["relations"][0]["sources"][0]["digest"] = "changed"
        with patch.object(algebra, "_relations", return_value=(meta, sections)):
            with self.assertRaises(ValueError):
                algebra.verify_derivations()

    def test_search(self):
        self.assertEqual(algebra.derive("tc"), algebra.derive("CT"))
        self.assertEqual(cli("derive", "--method", "插值")["count"], 4)
        self.assertEqual(algebra.derive(case="wang400.v4.075")["items"][0]["id"], "PD")
        self.assertEqual(algebra.derive("CT", "差分")["count"], 0)
        with self.assertRaises(ValueError):
            algebra.derive("CC")
        with self.assertRaises(ValueError):
            algebra.derive(method="all")

    def test_moment_extrema(self):
        m = cli("moments", "3", "7", "27")
        self.assertEqual([m[k]["reciprocal_upper"] for k in ("real_bound", "integer_bound")],
                         ["53/34", "31/20"])
        self.assertEqual(m["real_exact"]["reciprocal_max"], "28/19")
        self.assertEqual(m["integer_exact"]["reciprocal_max"], "7/6")
        m = moments(10, 12, 18)
        self.assertEqual(m["real_exact"]["reciprocal_max"], "26/5")
        self.assertEqual(m["integer_exact"]["reciprocal_max"], "5")
        self.assertEqual(moments(3, 0, 0, 2)["real_exact"]["reciprocal_max"], "3/2")
        self.assertEqual(moments(3, 5, 25)["real_exact"]["reciprocal_max"], "13/6")
        self.assertEqual(moments(1, 2, 3)["real_exact"]["status"], "infeasible")

    def test_radical_witness(self):
        for s in range(2, 13):
            n, t = 8, 3
            for q in range((s*s+n-1)//n, s*s):
                result = moments(n, s, q, t)
                exact = result["real_exact"]
                form = exact["form"]
                m = n-exact["zeros_max"]
                d = sqrt(F(form["radicand"]))
                xs = [(s+d)/m]*(m-1)+[(s-(m-1)*d)/m]+[0]*(n-m)
                self.assertGreater(xs[m-1], 0)
                self.assertAlmostEqual(sum(xs), s)
                self.assertAlmostEqual(sum(x*x for x in xs), q)
                f = F(form["constant"])+F(form["coefficient"])*d
                self.assertAlmostEqual(sum(1/(t+x) for x in xs), f)
                self.assertLessEqual(f, float(F(result["real_bound"]["reciprocal_upper"]))+1e-10)

    def test_two_remainders(self):
        for xs in combinations_with_replacement(range(6), 4):
            s, q = sum(xs), sum(x*x for x in xs)
            if not s:
                continue
            t, r, k = 2, F(q, s), q//s
            f = sum(F(1, t+x) for x in xs)
            res = moments(4, s, q, t)
            a, b = (F(res[u+"_bound"]["reciprocal_upper"]) for u in ("real", "integer"))
            self.assertEqual(a-f, sum(x*(x-r)**2/(t*(t+r)**2*(t+x)) for x in xs))
            self.assertEqual(b-f, sum(F(x*(x-k)*(x-k-1), t*(t+x)*(t+k)*(t+k+1)) for x in xs))
            self.assertEqual(a-b, s*(r-k)*(k+1-r)/(t*(t+k)*(t+k+1)*(t+r)))

    def test_change_of_optimum(self):
        rows = [x for x in combinations_with_replacement(range(13), 5)
                if sum(x) == 20 and sum(v*v for v in x) == 148]
        self.assertEqual(rows, [(0, 3, 3, 3, 11), (1, 1, 1, 8, 9), (1, 1, 3, 4, 11)])
        for t, i in [(1, 0), (2, 1)]:
            values = [sum(F(1, t+x) for x in row) for row in rows]
            self.assertEqual(values.index(max(values)), i)
            self.assertEqual(moments(5, 20, 148, t)["integer_exact"]["reciprocal_max"], str(max(values)))

    def test_signed_weights(self):
        r = cli("fit", "2", "--nodes", "0", "1", "2", "3", "4", "--values", "0", "1", "8", "27", "64")
        self.assertEqual(r["active_indices"], [0, 1, 3, 4])
        self.assertEqual(r["coefficients"], ["2", "-9", "6"])
        self.assertEqual(r["full_quadratic_weights"], ["1/6", "1/3", "0", "1/3", "1/6"])
        self.assertEqual(cli("fit", "0", "--nodes", "-1/2", "1/2", "--values", "-2", "2")["error"], "2")

    def test_deleted_center(self):
        for n in range(1, 9):
            indices = [i for i in range(2*n+1) if i != n]
            self.assertEqual((-1)**indices[n-1], (-1)**indices[n])
            term = sum((-1)**i*comb(2*n, i)*(-1)**i for i in indices)
            self.assertEqual(F(term, comb(2*n, n)), F(4**n, comb(2*n, n))-1)

    def test_error_norm_exception(self):
        for m in range(1, 7):
            b = [(-1)**(m-i)*comb(m, i) for i in range(m+1)]
            for d in (0, 6):
                loss = sum(abs(F(d*w, comb(2*m, m))) for w in b)
                self.assertEqual(loss == F(d, max(map(abs, b))), d == 0 or m == 1)

    def test_rectangle_and_cycle(self):
        a = [[1, -1, 0], [0, 1, -1], [-1, 0, 1]]
        pairs = list(combinations(range(3), 2))
        rectangles = [abs(a[i][j]-a[i][l]-a[k][j]+a[k][l]) for i, k in pairs for j, l in pairs]
        self.assertEqual(max(rectangles), 3)
        self.assertEqual(sum(a[i][i]-a[i][(i+1)%3] for i in range(3)), 6)
        self.assertEqual(max(abs(x) for row in a for x in row), 1)
