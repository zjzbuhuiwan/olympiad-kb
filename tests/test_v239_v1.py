"""Exact checks for Wang I and the distinctions between variants."""
from fractions import Fraction as F
from itertools import combinations, product, permutations
from math import comb, prod, gcd, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from olympiad_kb import collection_stage as stage, study


class VolumeOne239(unittest.TestCase):
    def test_volume_complete_and_scoped(self):
        a = study.coverage()["wang400"]["groups"]["v1"]
        self.assertEqual((a["positions_with_proof"], a["resolved_references"],
                          a["pending_without_record"], a["default_visible"]), (100, 3, 0, 0))
        for i in (23, 32, 42, 81, 89):
            key = f"wang400.v1.{i:03}"
            hit = next(c for c in stage.search(key)["items"] if c["id"] == key)
            self.assertTrue(hit["review_notes"])
            self.assertEqual(hit["statement_scope"], {
                23: "clarified_domain", 42: "clarified_domain",
                32: "counterexample_and_corrected_statement"
            }.get(i, "as_stated"))

    def test_023(self):
        for n in range(1, 6):
            for a in product(range(3), repeat=n):
                if sum(a) and all(a[i-1]+a[j-1] <= i+j for i in range(1,n) for j in range(1,n-i+1)):
                    self.assertLessEqual(prod(a)*n**n, sum(a)**n)
                    self.assertEqual(prod(a)*n**n == sum(a)**n, len(set(a)) == 1)

    def test_032(self):
        def gap(x, indices):
            return sum(1/(1-t) for t in x)-(1+sum(x)/len(x))*sum(
                1/(1-x[i]*x[j]) for i,j in enumerate(indices))
        self.assertEqual(gap([F(1,2), F(2,5)], [0,0]), -F(19,240))
        for x in product((F(1,5), F(2,5), F(1,2)), repeat=3):
            for p in permutations(range(3)):
                self.assertGreaterEqual(gap(x,p), 0)

    def test_033(self):
        for n in range(2, 8):
            x = [F(n+1)**(1-n)]+[F(n+1)]*(n-1)
            for r in range(-3, n+1):
                self.assertEqual(sum(1/t for t in x) <= sum(t**r for t in x), r <= -1 or r >= n-1)

    def test_037(self):
        for x in product((F(1,4), F(1), F(2)), repeat=3):
            s = sum(k*t**(k+1) for k,t in enumerate(x,1))
            v = sum((k+1)*t**k for k,t in enumerate(x,1))-s
            self.assertTrue(v < 0 or v*v < 4*s)

    def test_039(self):
        self.assertEqual(max(4*(m-F(m**3,(10-m)**2)) for m in range(6)), F(480,49))

    def test_041(self):
        for n in range(2, 10):
            u = F(1,n)
            self.assertEqual(1-u, n*(n-1)*u*u)

    def test_042(self):
        for y in product(range(6), repeat=5):
            if sum(y) != 6:
                continue
            z = [F(min(t,6-t),6-t) for t in y]
            val = sum(a*b for a,b in zip(z,z[1:]+z[:1]))
            self.assertLessEqual(val, 1)
            self.assertEqual(val == 1, any(y[i] == y[i-1] == 3 for i in range(5)))

    def test_051(self):
        for m,x,y in product(range(3,7),range(-5,6),range(-5,6)):
            self.assertEqual(F(x,m+x*x)-F(y,m+y*y),
                             F((x-y)*(m-x*y),m*(x-y)**2+(m+x*y)**2))

    def test_054(self):
        for a in product(range(1,6),repeat=3):
            s = sum(t**3 for t in a)
            self.assertLessEqual(sum(a)**3*sum(F(1,s+t**3) for t in a), F(81,4))

    def test_060(self):
        for a,b in product([F(i,4) for i in range(1,10)], repeat=2):
            xs = a,b,1/(a*b)
            u = [(1-t)/(1+t) for t in xs]
            self.assertEqual(sum(u), -prod(u))
            self.assertGreaterEqual(sum((x+3)/(x+1)**2 for x in xs), 3)

    def test_061(self):
        primes = [p for p in range(2,161) if all(p%i for i in range(2,p))]
        for a,b in product(range(1,81),repeat=2):
            self.assertTrue(any((a+b)//p-a//p-b//p == 1 for p in primes))

    def test_065(self):
        for p,q in product(range(2,31),repeat=2):
            if gcd(p,q) == 1:
                self.assertTrue(any(abs(p*u-q*v)==1 for u in range(1,q//2+1)
                                    for v in range(1,p//2+1)))

    def test_070(self):
        self.assertEqual(sum(i**4 for i in (1,1,2)), 2*3**2)
        self.assertLess(10**2, 4*3**3)

    def test_071(self):
        for k,u,v in product(range(2,16),range(1,10),range(10)):
            d = (u-v)**2-F(u*u+v*v,k)+F(2*u*u,k-1)
            self.assertEqual(d, F(((k-1)*v-k*u)**2+u*u,k*(k-1)))

    def test_079(self):
        for n in range(2,13):
            for m in range(1,n):
                self.assertEqual(2*(n-m-1)+2*m, 2*(n-1))
                self.assertEqual((m-1)+(n-m-1)+n, 2*(n-1))

    def test_081_tail_identity(self):
        optimum = [1+min(48,i//2) for i in range(2018)]+[99]
        def check(a):
            f = sum(t*t for t in a)-sum(x*y for x,y in zip(a,a[2:]))
            u,w,v = a[1],a[-3],a[-2]
            h = v-w
            d = [b-c for b,c in zip(a[2:-1],a)]
            self.assertEqual(sum(d),w+v-1-u)
            self.assertEqual(2*f-14800, u*(u-1)+2*(v-49)**2+h*(2*(99-v)+h-1)+sum(t*(t-1) for t in d))
            return f
        self.assertEqual(check(optimum),7400)
        for w,v in combinations(range(1,100,7),2):
            self.assertGreater(check([1]*2016+[w,v,99]),7400)
        for n in range(5,14):
            self.assertEqual(sum(all(b-a>1 for a,b in zip(x,x[1:])) for x in combinations(range(n),3)),comb(n-2,3))

    def test_082(self):
        self.assertEqual(sum(i*i for i in (80,81,82,96))-4*85**2,1)
        for k in range(80,85):
            for a in combinations([i for i in range(80,100) if i!=k],4):
                self.assertNotEqual(sum(t*t for t in a)-4*k*k,1)

    def test_086(self):
        for bits in product(range(2),repeat=5):
            self.assertTrue(any(bits[i]==bits[i-2] for i in range(5)))
        self.assertGreater((2+sqrt(2))/4,5/6)

    def test_089(self):
        for a in product([F(i,4) for i in range(1,14) if i%4],repeat=3):
            m = sum(a)
            if m.denominator==1 and m>=3:
                y = sum((x%1)/x for x in a)
                self.assertTrue(1/(m-2) < y < 2+1/(m-1))

    def test_090(self):
        for n in range(2,120):
            self.assertLess(n**(n-1),3*(n-1)**(n-1))
        for a in product(range(1,6),repeat=4):
            if sum(a)==12:
                self.assertLessEqual(prod(a)*(sum(F(3,x) for x in a)-1),3**5)

    def test_094(self):
        for x,y,z in product(range(1,10),repeat=3):
            h = F((x-y)**2,4)
            q = x*x+y*y+z*z
            self.assertEqual((x*y+h)*(q-2*h)-x*y*q,h*(2*h+z*z))

    def test_374_zero_weight(self):
        for q, expected in [((0,1,1),False), ((1,2,2),True)]:
            a = (0,1,1)
            mean = F(sum(x*w for x,w in zip(a,q)),sum(q))
            geo = 0 if q[0] else 1
            self.assertEqual((mean-geo)/2 == F(max(q),sum(q)), expected)


    def test_review_ids_never_point_to_two_positions(self):
        seen = {}
        for row in stage.load("issues.json"):
            seen[row["id"]] = row["occurrence_id"]
        import json
        register = Path(__file__).resolve().parents[1]/"wang400-classification"/"issue_register.json"
        for row in json.loads(register.read_text(encoding="utf-8"))["issues"]:
            self.assertEqual(seen.get(row["id"],row["occurrence_id"]),row["occurrence_id"])
