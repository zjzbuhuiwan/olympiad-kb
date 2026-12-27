"""Exact arithmetic for the boundary examples, plus floating regression checks."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import unittest


BASE = Path(__file__).resolve().parents[1] / "research" / "lecture-imports"
IDS = ("algebra100.096", "algebra100.097", "basic-ineq.168",
       "basic-ineq.172", "lingyu-ineq.079", "lingyu-ineq.088")


def load(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def linear_gap(xs, lam):
    # Scale a to one.
    n = len(xs)
    return (sum((1 + i*lam)*x for i, x in enumerate(xs))
            - (2 + (n-1)*lam)*sum(xs)**2/(2*n))


def quartic(c, u):
    return (c*u**4 + (2*c-4*c**2)*u**3 + (4*c**3-4*c**2+5*c+1)*u**2
            + 4*c*(1-c)*u + 4*(1+c)*(1+2*c-2*c**2))


def root_lower(q):
    scale = 10**14
    return F(math.isqrt((scale**2 * q.numerator) // q.denominator), scale)


class V234LectureTests(unittest.TestCase):
    def test_sources_proofs_and_learning_targets(self):
        cases = {c["id"]: c for c in load("lecture25/data/cases.json")}
        docs = {s["id"]: s for s in load("lecture25/data/sources.json")}
        records = {r["proof_ref"]: r for r in load("discovery/cases.json")}
        for cid in IDS:
            c, r = cases[cid], records[cid]
            self.assertEqual(c["status"], "reviewed_ai")
            self.assertEqual(c["source_pages_reviewed"],
                             list(range(c["page_start"], c["page_end"]+1)))
            self.assertEqual(r["source_ids"], [c["source_id"]])
            self.assertEqual(c["source"], docs[c["source_id"]]["filename"])
            self.assertEqual(r["proof_sha256"], sha256(c["proof"].encode()).hexdigest())
            self.assertEqual(r["statement_scope"], "as_stated")
            self.assertEqual(r["canonical_id"], c["canonical_candidate_id"])
            self.assertFalse(r["independent_expert_review"])
            layer = r["learning_layers"]
            self.assertIn("AI_proposed", layer["review_status"])
            self.assertTrue(layer["minimal_prerequisites"])
            self.assertEqual(c["prerequisites"], layer["minimal_prerequisites"])
            goals = {s["operation_id"] for s in layer["target_operations"]}
            self.assertTrue(goals)
            self.assertEqual(goals, {op["id"] for op in r["operations"]
                                     if op["role"] == "breakthrough"})
            self.assertEqual(len(r["operations"]), 3)

    def test_096_two_centers_and_variance(self):
        for xs in [(3,), (1, 1, 1), (1, 3), (1, 2, 2, 7), (3, 7, 11, 15, 100)]:
            n = len(xs)
            a = sum(xs)/n
            g = math.prod(xs)**(1/n)
            v = sum((x-a)**2 for x in xs)/n
            self.assertAlmostEqual(v, sum((x-y)**2 for x in xs for y in xs)/(2*n*n))
            self.assertLessEqual((v+(a-g)**2)/(2*max(xs)), a-g+1e-12)
            self.assertLessEqual(a*math.log(a/g), v/(2*min(xs))+1e-12)
            if min(xs) != max(xs):
                self.assertLess(v/(2*max(xs)), a-g)
                self.assertLess(a-g, v/(2*min(xs)))

    def test_097_weighted_angles_and_tangents(self):
        for weights in product((1, 2, 7), repeat=3):
            s = sum(weights)
            u = math.sqrt(math.prod(weights)/s)
            angles = [math.atan(w/u) for w in weights]
            self.assertAlmostEqual(sum(angles), math.pi)
            peak = sum(w*math.log(math.sin(t)) for w, t in zip(weights, angles))
            rhs = (s*math.log(s) + sum(w*math.log(w)-(s-w)*math.log(s-w)
                                        for w in weights))/2
            self.assertAlmostEqual(peak, rhs)
            for triple in [(60, 60, 60), (5, 90, 85), (130, 25, 25)]:
                L = sum(w*math.log(math.sin(math.radians(d)))
                        for w, d in zip(weights, triple))
                self.assertLessEqual(L, peak+1e-12)

    def test_168_sharp_bound_and_172_permuted_sum(self):
        for a, b, c in product((1, 2, 3, 10), repeat=3):
            pairs = ((a, b), (b, c), (c, a))
            values = [F(4*x*x+y*y, x*x+4*y*y) for x, y in pairs]
            self.assertLess(sum(values), F(33, 4))
            self.assertTrue(all(F(x, x+y) < f for (x, y), f in zip(pairs, values)))
            p, q, r = [F(4*y*y, x*x) for x, y in pairs]
            self.assertEqual(p*q*r, 64)
            self.assertEqual(F(33, 4)-sum(values),
                             F(15, 4)*(p*q+q*r+r*p+127)/((1+p)*(1+q)*(1+r)))
            triples = ((a, b, c), (b, c, a), (c, a, b))
            gap = sum(F(x*x*y*(y-z), x+y) for x, y, z in triples)
            T = a*b+b*c+c*a
            self.assertEqual(gap/(a*b*c), sum(F(x*y-x*z, T-x*y)
                                                for x, y, z in triples))
            self.assertGreaterEqual(gap, 0)
            self.assertEqual(gap == 0, a == b == c)

    def test_079_both_endpoints_and_outside_witnesses(self):
        for n in range(2, 7):
            left = F(-2, 2*n-1)
            for xs in product((F(1, 10), F(2, 3), F(1)), repeat=n):
                self.assertEqual((2*n-1)*linear_gap(xs, left), linear_gap(xs[::-1], 2))
                for lam in (left, F(0), F(2)):
                    gap = linear_gap(xs, lam)
                    self.assertGreaterEqual(gap, 0)
                    self.assertEqual(gap == 0, min(xs) == 1)
            xs = [F(1)] + [F(1, 10**6)]*(n-1)
            self.assertLess(linear_gap(xs, F(201, 100)), 0)
            self.assertLess(linear_gap(xs[::-1], left-F(1, 100)), 0)
        for lam in (-30, 30):
            self.assertEqual(linear_gap([F(1, 4)], lam), F(3, 16))

    def test_088_zero_components_and_deficit(self):
        for xs in [(1,), (1, 0), (1, 3, 0), (2, 2, 2), (1, 3, 10, 100)]:
            n = len(xs)
            ts = [math.sqrt(n*x/sum(xs)) for x in xs]
            m = sum(ts)/n
            for c in [0, 0.5, 1, 1.363]:
                mean = sum(math.sqrt((1+c)/(1+c*t*t)) for t in ts)/n
                self.assertGreaterEqual(1-m*mean, (1-m)**2-1e-12)

    def test_088_threshold_polynomial_exact(self):
        # The grid has more points in each variable than the identity's degree.
        for c, u in product([F(k, 10) for k in range(10, 16)],
                            [F(k, 3) for k in range(-3, 6)]):
            t = 1+u
            h = 1+u**2/2 - c*(t*t-1)/(2*(1+c))
            self.assertEqual(4*(1+c)**2*((1+c*t*t)*h*h-(1+c)), u*u*quartic(c, u))
        c, v = F(1363, 1000), F(1, 10)
        q = quartic(c, v)
        dq = (4*c*v**3 + 3*(2*c-4*c**2)*v*v
              + 2*(4*c**3-4*c*c+5*c+1)*v + 4*c*(1-c))
        self.assertEqual(q, F("0.00153525388"))
        self.assertEqual(dq, F("-0.0122801624"))
        self.assertGreater(q-dq*dq/9, 0)
        self.assertEqual(quartic(F(13631, 10000), v), F("-0.00177725282436"))

    def test_088_explicit_finite_counterexample_with_lower_bounds(self):
        n, t, c = 500, F(11, 10), F(13631, 10000)
        r2 = (n-t*t)/(n-1)
        squares = [r2, (1+c)/(1+c*t*t), (1+c)/(1+c*r2)]
        r, gt, gr = [root_lower(q) for q in squares]
        for z, q in zip((r, gt, gr), squares):
            self.assertLessEqual(z*z, q)
        self.assertGreater((t+(n-1)*r)*(gt+(n-1)*gr), n*n)
