"""v2.34 teaching references and exact checks of the additional extrema argument."""
import json
import unittest
from fractions import Fraction as F
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/lecture-imports"


def read(path):
    return json.loads((BASE / path).read_text(encoding="utf8"))


class TeachingTests(unittest.TestCase):
    def test_all_four_batches_keep_their_operations_and_links(self):
        methods = {m["id"]: m for m in read("discovery/methods.json")}
        rows = {r["proof_ref"]: r for r in read("discovery/cases.json")}
        refs = {r.get("proof_ref") or r["case_id"]
                for b in range(1, 5)
                for r in read(f"342-research-batch-{b:02d}.json")["records"]}
        self.assertEqual(len(refs), 19)
        doc = (ROOT / "docs/v234-teaching.md").read_text(encoding="utf8")
        for ref in refs:
            with self.subTest(ref=ref):
                row = rows[ref]
                layer = row["learning_layers"]
                self.assertEqual(layer["student_evidence"], "none")
                self.assertIn("NOT human-verified", layer["review_status"])
                self.assertIn(ref, doc)
                self.assertIn(layer["classroom_prompt"], doc)
                for field in ("minimal_prerequisites", "optional_theory", "teacher_check",
                              "advanced_extensions", "method_refs", "classroom_prompt"):
                    self.assertTrue(layer[field])
                self.assertFalse(set(layer["minimal_prerequisites"]) & set(layer["optional_theory"]))
                expected = [{"operation_id": o["id"],
                             "operation": o["four_dimensions"]["operation"],
                             "discovery": o["four_dimensions"]["discovery"]}
                            for o in row["operations"]]
                self.assertEqual(layer["target_operations"], expected)
                self.assertTrue(any(set(methods[m]["case_refs"]) - refs for m in layer["method_refs"]))
                for mid in layer["method_refs"]:
                    method = methods[mid]
                    self.assertIn(ref, method["case_refs"])
                    self.assertTrue(set(method["case_refs"]) <= rows.keys())
                    for key in ("procedure", "boundary", "mechanism", "distinctions"):
                        self.assertTrue(method[key])

    def test_two_routes_retain_distinct_prerequisites(self):
        row = next(r for r in read("discovery/cases.json")
                   if r["proof_ref"] == "algebra-four-202611.003")
        layer = row["learning_layers"]
        simple, advanced = layer["alternative_routes"]
        self.assertIn(simple["proof_ref"], {a["id"] for a in row["review_additions"]})
        self.assertEqual(layer["minimal_prerequisites"], simple["minimal_prerequisites"])
        self.assertNotIn("商环", "".join(simple["minimal_prerequisites"]))
        self.assertIn("商环", "".join(advanced["minimal_prerequisites"]))
        self.assertEqual(advanced["proof_ref"], row["proof_ref"])


def extended(x, c):
    return sum(prod(x[:i] + x[i+1:]) for i in range(len(x))) + (c-len(x))*prod(x)


def partitions(total, n, start=0):
    if n == 1:
        yield [total]
    else:
        for a in range(start, total//n + 1):
            for rest in partitions(total-a, n-1, a):
                yield [a] + rest


class ThresholdChecks(unittest.TestCase):
    def test_boundary_and_interior(self):
        for n in range(2, 11):
            r = F(n, n-1)
            threshold = r**(n-1)
            for c in (threshold-1, threshold, threshold+1):
                self.assertEqual(extended([0] + [r]*(n-1), c), threshold)
                self.assertEqual(extended([1]*n, c), c)
            eps = F(1, 10000)
            self.assertGreater(extended([eps]+[(n-eps)/(n-1)]*(n-1), threshold-1),
                               threshold-1)

    def test_exact_symmetric_grid_including_flat_directions(self):
        for n in range(2, 7):
            threshold = F(n, n-1)**(n-1)
            for parts in partitions(3*n, n):
                x = [F(u, 3) for u in parts]
                for c in (threshold-1, threshold, threshold+1):
                    v = extended(x, c)
                    self.assertLessEqual(v, max(c, threshold))
                    if x[0] > 0:
                        self.assertEqual(v == max(c, threshold),
                                         (c >= threshold and x[0] == x[-1])
                                         or (n == 2 and c == threshold))
                        a, b, rest = x[0], x[-1], x[1:-1]
                        slope = prod(rest)*(sum(1/u for u in rest)-n+c)
                        self.assertEqual(v - extended([0, a+b]+rest, c), a*b*slope)

class CubeRootChecks(unittest.TestCase):
    def test_lattice_directions_and_constructions(self):
        def norm(a, b):
            return a*a - a*b + b*b

        for a in range(-12, 13):
            for b in range(-12, 13):
                self.assertEqual((norm(a, b)-(a+b)**2) % 3, 0)
                if norm(a, b) == 1 and (a+b) % 3 == 2:
                    self.assertIn((a, b), ((-1, 0), (0, -1), (1, 1)))
                if norm(a, b) == 3:
                    # Re((a+b*omega)^3) = 0, with x=2Re and y^2=4Im^2.
                    x = 2*a - b
                    self.assertEqual(x*(x*x-9*b*b), 0)
        for q in range(8):
            for k in range(3):
                omega = complex(-0.5, 3**0.5/2)
                points = [1, omega, omega.conjugate()]*q + [0]*k
                self.assertAlmostEqual(abs(sum(points)), 0)
                self.assertAlmostEqual(sum(abs(z**3-1) for z in points), k)

    def test_sector_inequalities_on_rational_grid(self):
        for i in range(1, 30):
            r = F(i, 30)
            y = r**3
            for j in range(-60, 31):
                u = F(j, 60)
                cost2 = 1 + y*y - 2*y*(4*u**3-3*u)
                self.assertEqual(cost2, (1-y)**2 + 2*y*(1-u)*(1+2*u)**2)
                if 1+2*r*u > 0 and cost2 < (1+2*r*u)**2:
                    self.assertGreater(u, 0)
                    self.assertGreater(cost2, max(1, 3*y-1)**2)
                    if 4*y*y > 3:
                        self.assertGreater(4*(1-y*y), 9*(1-y)**2)

    def test_radial_second_variation(self):
        for z in (0.3+0.1j, -0.2+0.8j, -0.8-0.45j, 0.73j):
            def cost(w):
                return abs(w**3-1)
            c, r = cost(z), abs(z)
            eta = z.conjugate()**2 * (z**3-1) / (r*r*c)
            self.assertAlmostEqual(abs(eta), 1)
            h = 0.0001
            actual = (cost(z+h*eta) + cost(z-h*eta) - 2*c)/(h*h)
            self.assertAlmostEqual(actual, 3/(r*r)*(c-(1-r**6)/c), places=5)

    def test_all_minimizing_pair_directions(self):
        import cmath
        for k in range(12):
            for radius in (0, 0.25, 0.7, 1, 1.1):
                a = radius * cmath.exp(1j*k*cmath.pi/6)
                cost = abs(1-a**3) + abs(1+a**3)
                if radius == 0 or (radius <= 1 and k%2 == 0):
                    self.assertAlmostEqual(cost,2)
                else:
                    self.assertGreater(cost,2)
