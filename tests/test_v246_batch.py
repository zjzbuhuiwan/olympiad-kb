"""Exact coefficient certificates for 001 and 004, and independent batch checks."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb, factorial, sqrt, tan, pi, e
from pathlib import Path
import json
import runpy
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import lecture, study

L = ROOT / "research/lecture-imports"
BATCH = json.loads((L / "342-research-batch-10.json").read_bytes())


class Poly(dict):
    """Homogeneous integer coefficients in x,y,z, indexed by exponent triples."""
    def __add__(self, other):
        out = Poly(self)
        for key, value in other.items():
            out[key] = out.get(key, 0)+value
        return out

    def __rmul__(self, k):
        return Poly({i: k*v for i, v in self.items()})

    def __sub__(self, other):
        return self + (-1)*other

    def __mul__(self, other):
        out = Poly()
        for i, a in self.items():
            for j, b in other.items():
                k = tuple(u+v for u, v in zip(i, j))
                out[k] = out.get(k, 0) + a*b
        return out


def certificate(number, reverse):
    """Return all coefficients after positive denominators have been cleared."""
    x = Poly({(1, 0, 0): 1})
    y = Poly({(0, 1, 0): 1})
    z = Poly({(0, 0, 1): 1})
    a, b, c = x+y+z, x+y, x
    if reverse:
        b, c = c, b
    s = a+b+c
    terms = []
    for u, v in ((a, b), (b, c), (c, a)):
        if number == 1:
            A, B = 4*u, s+v
            terms.append((A*A+6*A*B+B*B, 4*B*(A+B)))
        elif number == 4:
            A, B = 27*u*v+s*s, 12*s*v
            terms.append((4*A*(A+B), A*A+6*A*B+B*B))
        else:
            raise ValueError(number)
    (p, q), (r, t), (v, w) = terms
    diff = 3*q*t*w-p*t*w-r*q*w-v*q*t
    return diff if number == 1 else (-1)*diff


class Batch(unittest.TestCase):
    def check_all_coefficients(self, number, d):
        for reverse in (False, True):
            table = certificate(number, reverse)
            self.assertTrue(all(sum(key) == d for key in table))
            for k in range(d+1):
                for j in range(k+1):
                    key = (d-k, k-j, j)
                    value = table.get(key, 0)
                    if k < 2:
                        self.assertEqual(value, 0, key)
                    else:
                        self.assertGreater(value, 0, key)

    def test_001(self):
        self.check_all_coefficients(1, 6)

    def test_004(self):
        self.check_all_coefficients(4, 12)

    def test_003(self):
        for a, b, c, x, y, z in product(range(-2, 3), repeat=6):
            u, v, w = a*y*z, b*z*x, c*x*y
            diff = (a*a+y*y+z*z)*(b*b+z*z+x*x)*(c*c+x*x+y*y)
            diff -= (x*x+y*y+z*z)*(a*x+b*y+c*z)**2
            rem = (a*b*c)**2+2*(x*y*z)**2-u*v-v*w-w*u
            sq = (x*x+y*y)*(a*b-x*y)**2+(y*y+z*z)*(b*c-y*z)**2+(z*z+x*x)*(c*a-z*x)**2
            self.assertEqual(2*diff-(u-v)**2-(v-w)**2-(w-u)**2, 2*(sq+rem))
            self.assertGreaterEqual(sq+rem, 0)

    def test_012(self):
        self.assertEqual(2*F(1, 4), F(1, 2))
        for a, b in product(map(F, [1, 2, 3, 4]), repeat=2):
            c = 1/(a*b)
            p, q, r = (x*x+x+1 for x in (a, b, c))
            self.assertEqual(a*a*q*r+b*b*r*p+c*c*p*q-p*q*r,
                             1/a**2+1/b**2+1/c**2-a-b-c)
        self.assertLess(F(7, 10), 3*F(13, 20)**3)
        self.assertGreater(8*F(4, 5)**2*F(1, 5), 1)

    def test_013(self):
        for a in product(range(1, 5), repeat=4):
            b = [u+v for u, v in zip(a, a[1:]+a[:1])]
            t = [F(u, v) for u, v in zip(b, b[1:]+b[:1])]
            r = [F(u, v) for u, v in zip(a, b)]
            self.assertEqual([(1-x)*y for x, y in zip(r, t)], r[1:]+r[:1])
            self.assertEqual(2*sum(x*y for x, y in zip(r, t))+sum(r),
                             sum((1+x)*y for x, y in zip(r, t)))
        lo = 2*(F(1, 3)+F(1, 81))
        self.assertGreater(lo, F(69, 100))
        self.assertLess(lo+2*F(9, 8)*F(1, 5*3**5), F(7, 10))
        self.assertGreater(F(707, 500)*F(269, 200)-1, F(9, 10))
        self.assertGreater(F(707, 500)*F(13, 20), F(9, 10))

    def test_031(self):
        for n in range(2, 13):
            m = n+1
            def total(sign):
                return sum(sqrt(sqrt(2*m)+sign*sqrt(m+sqrt(k))) for k in range(1, m*m))
            self.assertAlmostEqual(tan(pi/16)*total(1)/total(-1), 1)
            d = sum((-1)**i*(factorial(n)//factorial(i)) for i in range(n+1))
            self.assertEqual(round(factorial(n)/e), d)
            if n == 4:
                self.assertEqual(d, 9)
            if n >= 3:
                self.assertEqual(d % (n-1), 0)
                self.assertNotEqual(d % n, 0)
                self.assertNotEqual(n % d, 0)

    def test_035(self):
        a, b = 0, 1
        for m in range(1, 51):
            self.assertEqual(b, m)
            a, b = b, 2*b-a

    def test_041(self):
        for a, b in product(range(1, 5), repeat=2):
            p, q = 3, F(3, 2)
            B = b*b
            C, D, E = a*b**3-B, B*a**p-a, a**p*b**3-1
            for t in (F(1, b), F(a)):
                self.assertEqual(C*t*t+D/t, E)
            self.assertEqual((C == 0, D == 0), (a == b == 1,)*2)

    def test_044(self):
        ways = Counter({"": 1})
        for n in range(1, 19):
            for symbol in "xy":
                nxt = ways.copy()
                for word, count in ways.items():
                    nxt[word[:-1] if word.endswith(symbol) else word+symbol] += count
                ways = nxt
            self.assertEqual(ways[""], comb(2*n, n)//2)

    def test_074(self):
        for k, a, b in product(range(3, 9), range(5), range(5)):
            self.assertEqual(a**k*b**(k-2)+b**k*a**(k-2)-2*(a*b)**(k-1),
                             (a*b)**(k-2)*(a-b)**2)

    def test_086(self):
        for n in range(2, 18):
            r = (n-1)**(-1/n)
            self.assertAlmostEqual((1+r**n)/(n*r), (n-1)**(-(n-1)/n))

    def test_sources_and_gates(self):
        data = runpy.run_path(str(ROOT/"tools/research_lecture.py"))
        rows = {r["id"]: r for r in data["assets"]()[0]}
        self.assertEqual(data["verify_batch_10"](ROOT, rows), [])
        pending = {x["occurrence_id"] for x in study.gaps("pending")}
        self.assertEqual(len(BATCH["records"]), 11)
        for item in BATCH["records"]:
            cid = item["case_id"]
            self.assertNotIn(cid, pending)
            r = rows[item["discovery_id"]]
            self.assertFalse(r["independent_expert_review"])
            self.assertEqual(len(r["operations"]), 3)
            self.assertEqual(r["learning_layers"]["student_evidence"], "none")
            case = lecture.get_case(cid, research=True)["case"]
            restricted = int(cid[-3:]) in (12, 31, 35, 41, 44)
            self.assertEqual(bool(case["approved_proofs"]), not restricted)
            if restricted:
                self.assertNotEqual(item["statement_scope"], "as_stated")
                with self.assertRaises(ValueError):
                    lecture.get_case(cid, research=False)
        rows[BATCH["records"][0]["discovery_id"]]["statement_sha256"] = "corrupted"
        self.assertTrue(data["verify_batch_10"](ROOT, rows))
