"""Check staged teaching material, its source anchors and worked examples."""
from fractions import Fraction as F
from itertools import combinations, product
import json
from math import sqrt
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import algebra_five as guide
from olympiad_kb.algebra_fit import fit
from olympiad_kb.algebra_moments import moments


def cli(*args):
    return subprocess.run([sys.executable, str(ROOT / "kb.py"), "algebra", "five", *args],
                          cwd=ROOT.parent, capture_output=True, encoding="utf-8")


def rows(n, total):
    if n == 1:
        yield (total,)
    else:
        for first in range(total+1):
            for row in rows(n-1, total-first):
                yield (first, *row)


class FiveGuide(unittest.TestCase):
    def test_links(self):
        self.assertEqual(guide.verify_five(), dict(methods=5, questions=10, references=23, source_cases=14))
        result = guide.five(stage="evidence")
        self.assertEqual(result["student_evidence"], "none")
        self.assertEqual(len(result["main_evidence"]), 4)
        for row in result["items"]:
            self.assertEqual(row["sources"], [op["operation"] for op in row["evidence"]])

    def test_changed_reference(self):
        data = guide._load(ROOT)
        data[0]["cards"][1]["sources"][0]["digest"] = "stale"
        with patch.object(guide, "_load", return_value=data):
            with self.assertRaises(ValueError):
                guide.verify_five()

    def test_stages(self):
        for n in range(1, 11):
            basic, hint, solved = [guide.five(n, stage=k)["items"][0]
                                   for k in ("question", "hint", "solution")]
            self.assertEqual(set(basic), {"id", "question"})
            self.assertEqual(set(hint), set(basic) | {"hint"})
            self.assertEqual(set(solved), set(hint) | {"first_line", "solution", "follow_up"})
            self.assertEqual(hint["hint"], solved["hint"])
            self.assertEqual(basic["question"], solved["question"])

    def test_worksheet(self):
        result = cli("--paper")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("\n## "), 10)
        for row in guide.five(stage="solution")["items"]:
            self.assertIn(row["question"], result.stdout)
            for k in ("hint", "first_line", "solution", "follow_up"):
                self.assertNotIn(row[k], result.stdout)
        self.assertNotIn("**", result.stdout)
        self.assertEqual(json.loads(cli("3", "--hint").stdout), guide.five("03", stage="hint"))

    def test_methods(self):
        for method in guide.METHODS:
            selected = guide.five(method=method, stage="teacher")
            self.assertGreaterEqual(selected["count"], 2)
            sheet = guide.five(method=method, stage="paper")
            self.assertEqual(sheet.count("\n## "), selected["count"])
            for row in selected["items"]:
                self.assertIn(method, row["methods"])
                self.assertIn("## " + row["id"], sheet)

    def test_errors(self):
        for kwargs in [dict(key=11), dict(method="unknown"), dict(key="04", method="调整")]:
            with self.assertRaises(ValueError):
                guide.five(**kwargs)
        self.assertNotEqual(cli("--paper", "--solution").returncode, 0)


class Examples(unittest.TestCase):
    def test_cyclic_identity_and_schur(self):
        for x, y, z in rows(3, 12):
            lhs = x*x*y+y*y*z+z*z*x
            self.assertEqual(lhs-x*x*z-z*z*y-y*y*x, (x-y)*(y-z)*(x-z))
            self.assertLessEqual(27*lhs, 4*12**3)
            if z == min(x, y, z):
                u, v = x-z, y-z
                self.assertEqual(4*12**3-27*lhs, (u-2*v)**2*(4*u+v)+9*z*(u+v)**2+27*z*z*(u+v)+27*z**3)
            a, b, c = sorted((F(x, 12), F(y, 12), F(z, 12)), reverse=True)
            diff = a**3+b**3+c**3-F(1, 9)-F(5, 6)*(a*a+b*b+c*c-F(1, 3))
            self.assertEqual(3*diff, (a-b)**2*(a+b-c)+c*(a-c)*(b-c))
            self.assertEqual(diff == 0, (x, y, z) == (4, 4, 4) or sorted([x, y, z]) == [0, 6, 6])

    def test_graph_powers(self):
        edges = list(combinations(range(4), 2))
        grid = list(rows(4, 12))
        # Every graph on four labelled vertices with an edge. Denominator 12
        # realizes uniform cliques of sizes 2, 3 and 4.
        for mask in range(1, 64):
            graph = [e for k, e in enumerate(edges) if mask >> k & 1]
            omega = max(k for k in (2, 3, 4) if any(all(e in graph for e in combinations(c, 2))
                                                    for c in combinations(range(4), k)))
            best = [0]*5
            for a in grid:
                for s in (1, 1.5, 2, 3, 4):
                    val = sum(a[i]**s*a[j]+a[j]**s*a[i] for i, j in graph)
                    if s == 1.5:
                        self.assertLessEqual(val, max((k-1)/k**s for k in range(2, omega+1))*12**(s+1)+1e-8)
                        continue
                    best[s] = max(best[s], val)
                    if s in (2, 3) and val*2**s == 12**(s+1):
                        self.assertEqual(sorted(a), [0, 0, 6, 6])
            self.assertEqual(omega*best[1], (omega-1)*12**2)
            self.assertEqual(4*best[2], 12**3)
            self.assertEqual(8*best[3], 12**4)
            self.assertLessEqual(12*best[4], 12**5)
        r = 2+sqrt(3)
        self.assertAlmostEqual((r**4+r)/(1+r)**5, 1/12)

    def test_merge_and_counterexample(self):
        def objective(xs):
            return sum(a*b*(a*a+b*b) for a, b in combinations(xs, 2))
        self.assertLess(objective([18, 0, 2]), objective([9, 9, 2]))
        for a, b, c, d in rows(4, 20):
            diff = objective([a+b, c, d])-objective([a, b, c, d])
            self.assertEqual(diff, a*b*(3*(a+b)*(c+d)-a*a-b*b))
            if min(a, b) > 0 and c+d >= max(a, b):
                self.assertGreater(diff, 0)

    def test_cycle_equality(self):
        for x in rows(5, 12):
            p = sum(a*b for a, b in zip(x, x[1:]+x[:1]))
            self.assertLessEqual(p, 36)
            self.assertEqual(p == 36, any(x[i] == 6 and x[i-1]+x[(i+1)%5] == 6 for i in range(5)))

    def test_moments_and_fit(self):
        m = moments(20, 24, 36)
        self.assertEqual([m[k]["zeros_max"] for k in ("real_exact", "integer_exact")], [4, 2])
        f = fit([0, 1, 2, 4], [0, 1, 8, 64], 2)
        self.assertEqual(f["error"], "4/3")
        self.assertEqual(f["coefficients"], ["4/3", "-22/3", "17/3"])

    def test_recurrence(self):
        a = [F(1), F(-1, 8)]
        for _ in range(25):
            a.append(a[-1]/2+a[-2]/4)
        r = [F(3, 2)-sum(a[:i]) for i in range(len(a)+1)]
        self.assertGreater(min(r), 0)
        for i in range(2, len(r)):
            self.assertEqual(r[i], r[i-1]/2+r[i-2]/4)

    def test_integer_problems(self):
        for n in range(1, 8):
            for x in combinations(range(1, 10), n):
                gap = sum(a**3 for a in x)-sum(x)**2
                self.assertGreaterEqual(gap, 0)
                self.assertEqual(gap == 0, x[-1] == n)
        for a, b in product(range(24), repeat=2):
            if a >= b+2:
                self.assertEqual(a**3+b**3-(a-1)**3-(b+1)**3, 3*(a+b)*(a-b-1))
        self.assertEqual(2*4**3+5*3**3, 263)
