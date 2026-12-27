"""Eight staged AI derivations, plus small independent checks of their bounds."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb, cos, pi, prod, sin
from pathlib import Path
import unittest

COL = Path(__file__).resolve().parents[1] / "research/collections/wang-inequalities-400"
PAGES = {22: 13, 24: 14, 28: 16, 38: 21, 45: 24, 62: 33, 69: 35, 87: 43}


class WangResearch234(unittest.TestCase):
    def test_provenance_and_route_layers(self):
        cases = json.loads((COL / "cases.json").read_text(encoding="utf8"))
        rows = json.loads((COL / "research.json").read_text(encoding="utf8"))
        for n, pg in PAGES.items():
            cid = f"wang400.v1.{n:03}"
            c, = [item for item in cases if item["id"] == cid]
            p, = [item for item in c["approved_proofs"] if item["id"] == cid+".proof.01"]
            r, = [item for item in rows if item["proof_ref"] == p["id"]]
            self.assertEqual(c["locator"]["page_start"], pg)
            self.assertEqual(c["retrieval_scope"], "research_only")
            self.assertEqual(c["review_status"], "AI_rederived_complete")
            self.assertEqual(p["variant"], "as_stated")
            self.assertEqual(r["source_ids"], [c["source_id"]])
            self.assertEqual(p["source_ids"], r["source_ids"])
            self.assertIsNone(r["canonical_id"])
            self.assertFalse(p["independent_expert_review"] or r["independent_expert_review"])
            self.assertIn("no student evidence", r["teaching_status"])
            for key in ("statement", "proof"):
                self.assertEqual(sha256(p[key].encode()).hexdigest(), r[key+"_sha256"])
            layer = r["learning_layers"]
            self.assertEqual(layer["minimal_prerequisites"], p["prerequisites"])
            self.assertTrue(layer["minimal_prerequisites"])
            self.assertTrue(set(p["prerequisites"]).isdisjoint(layer["optional_theory"]))
            self.assertEqual([op["id"] for op in r["operations"]],
                             [op["operation_id"] for op in layer["target_operations"]])
            self.assertEqual(len(r["operations"]), 2)
            self.assertTrue(all(r[k] for k in ("transfer", "boundary", "exploration")))

    def test_022_sine_weights_and_equality(self):
        for n in range(1, 16):
            theta = pi/(n+2)
            c = 2*cos(theta)
            s = [0] + [sin(i*theta) for i in range(1, n+2)] + [0]
            for v in (s, [0] + [1 + i*i % 7 for i in range(n+1)] + [0]):
                x = [v[i+1]/v[i] for i in range(1, n+1)]
                e = [x[0]] + [1/a+b for a, b in zip(x, x[1:])] + [1/x[-1]]
                self.assertAlmostEqual(sum(s[i]*v[i]*(t-c) for i, t in enumerate(e, 1)), 0)
                if v is s:
                    self.assertLess(max(abs(t-c) for t in e), 1e-12)

    def test_024_many_factors(self):
        for n in range(1, 10):
            for aa in combinations_with_replacement(range(1, n+1), 3):
                d = sum(aa)
                u = [prod(comb(k, a) for a in aa) for k in range(n+1)]
                value = F(sum(u[:-1]), n*u[-1])*(d+1)
                self.assertGreaterEqual(value, F(n-max(aa), n)**(d+1))
                upper = F((2*n-1)**(d+1)-1, (2*n)**(d+1))
                self.assertLessEqual(value, upper)
                self.assertLess(upper, 1)

    def test_028_nonnegative_convolution_equality(self):
        seq = [[0]*7, [1]+[0]*6]
        for ratios in combinations_with_replacement((1, 2, 3), 6):
            seq.append([prod(ratios[:i]) for i in range(7)])
        for a, b in product(seq, repeat=2):
            c = [sum(comb(k, i)*a[i]*b[k-i] for i in range(k+1)) for k in range(7)]
            for k in range(1, 6):
                def gap(v, i):
                    return v[i-1]*v[i+1] - v[i]**2
                self.assertGreaterEqual(gap(c, k), 0)
                if a[1] and b[1]:
                    self.assertEqual(gap(c, k)==0, all(gap(v, j)==0
                                     for v in (a, b) for j in range(1, k+1)))
                else:
                    self.assertEqual(gap(c, k), a[0]**2*gap(b, k) if not a[1]
                                     else b[0]**2*gap(a, k))

    def test_038_weighted_identity(self):
        for x in product((-2, 0, 1), repeat=5):
            w = (2, 1, 3, 4, 2)
            def stats(idx):
                total = sum(w[i] for i in idx)
                mean = F(sum(w[i]*x[i] for i in idx), total)
                gap = sum(w[i]*w[j]*(x[i]-x[j])**2 for i, j in combinations(idx, 2))
                return total, mean, gap
            W, _, D = stats(range(5))
            for k in (2, 3, 4):
                a, u, da = stats(range(k))
                b, v, db = stats(range(k, 5))
                self.assertEqual(D - F(W, a)*da, F(W, b)*db + a*b*(u-v)**2)
                self.assertEqual(D*a == W*da, all(z == u for z in x[k:]))

    def test_045_centered_bound_and_extremizers(self):
        for n in range(3, 9):
            h = n//2
            u = [-1]*h + [0]*(n%2) + [1]*h
            for x in combinations_with_replacement(range(-2, 3), n):
                mu = F(sum(x), n)
                m = F(x[h]+x[n-h-1], 2)
                value = sum(abs(t-m) for t in x)
                q = sum((t-mu)**2 for t in x)
                self.assertLessEqual(value**2, 2*h*q)
                self.assertEqual(value**2 == 2*h*q,
                                 all(t-mu == s*(x[-1]-mu) for t,s in zip(x,u)))

    def test_062_truncated_rows_and_uniqueness(self):
        def distributions(n, m):
            if not m:
                yield (n,)
            else:
                for j in range(n+1):
                    for rest in distributions(n-j, m-1):
                        yield (j,) + rest
        for m in range(5):
            q = 2**(m+1)
            for n in range(1, 12):
                costs = [sum((1<<i)*t*t for i,t in enumerate(v)) for v in distributions(n,m)]
                expected = n*(n+1)//2 + sum(j//(q-1) for j in range(n))
                self.assertEqual((min(costs), costs.count(expected)), (expected, 1))

    def test_069_prescribed_imaginary_sum(self):
        # Half-integer grid, including both regimes and their shared endpoints.
        for n in range(1, 6):
            best = {}
            for y in combinations_with_replacement(range(-6, 7), n):
                t = F(sum(y), 2)
                value = F(sum(abs(4-v*v) for v in y), 4)
                best[t] = min(value, best.get(t, value))
            for t, cost in best.items():
                if abs(t) <= n:
                    want = 1 - min((t-m)**2 for m in range(1-n,n,2))
                    self.assertEqual(cost, want)
                else:
                    want = t*t/n-n
                    self.assertGreaterEqual(cost, want)
                    if (2*t/n).denominator == 1:
                        self.assertEqual(cost, want)
            self.assertEqual(best[0], n%2)

    def test_087_circle_square_gap(self):
        for n in range(1, 7):
            for raw in combinations(range(1, 10), n):
                x = [F(i, 10) for i in raw]
                d = [t-F(i, n) for i,t in enumerate(x)]
                diffs = [(a-b)%1 for a, b in product(x, repeat=2)]
                for k in (1, 2, 3):
                    gap = sum(t**k for t in diffs) - n*sum(F(i, n)**k for i in range(n))
                    self.assertGreaterEqual(gap, 0)
                    self.assertEqual(gap == 0, k == 1 or len(set(d)) == 1)
                    if k == 2:
                        self.assertEqual(gap, 2*n*sum((t-sum(d)/n)**2 for t in d))
