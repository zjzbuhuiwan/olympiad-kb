"""v2.25 mathematical certificates and staged archive gates."""
import json, math, random, unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COL = ROOT / "research" / "collections" / "wang-inequalities-400"

class V225Research(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((COL / "cases.json").read_text(encoding="utf-8"))
        cls.research = json.loads((COL / "research.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads((COL / "manifest.json").read_text(encoding="utf-8"))

    def test_seven_new_cases_are_staged(self):
        for n in (3, 5, 8, 11, 17, 18, 21):
            c = next(x for x in self.cases if x["id"] == f"wang400.v1.{n:03}")
            self.assertEqual(c["retrieval_scope"], "research_only")
            self.assertEqual(len(c["approved_proofs"]), 1)
            self.assertFalse(c["approved_proofs"][0]["independent_expert_review"])
        self.assertEqual(self.manifest["counts"]["reviewed_staged_proofs"], 122)
        self.assertEqual(self.manifest["counts"]["research_records"], 122)
        self.assertEqual(self.manifest["counts"]["operations"], 251)
        self.assertEqual(self.manifest["counts"]["pending_occurrences"], 275)

    def test_diophantine_extremal_construction(self):
        for n in range(1, 30):
            x, y, z = 1, n + 1, n * (n + 2)
            self.assertEqual(x*y*z, n*(x+y+z))
            self.assertEqual(x+y+z, (n+1)*(n+2))

    def test_concavity_threshold_identity(self):
        q = lambda t: 1 + t - 2*t*t
        for t in [0.1, 0.25, 0.5, 0.75, 0.99]:
            self.assertGreater(q(t), 0)
        for t in [0.5, 0.6, 0.8, 0.99]:
            self.assertLess(1 - 4*t, 0)
        self.assertAlmostEqual(q(0.5), 1.0)

    def test_log_convex_product_minimizer(self):
        for n in range(2, 13):
            lo, hi = 0.0, 2.0
            m = n - 2
            for _ in range(120):
                eps = (lo + hi)/2
                val = math.log(eps) + sum(math.log(j+eps) for j in range(1,m+1)) - (m+1)*math.log(2-eps)
                if val > 0:
                    hi = eps
                else:
                    lo = eps
            eps = (lo+hi)/2
            lam = 2-eps
            aa = [lam/(k-lam) for k in range(2,n+1)]
            self.assertAlmostEqual(math.prod(aa), 1.0, places=6)
            for k, a in zip(range(2,n+1), aa):
                self.assertAlmostEqual(k*a/(1+a), lam, places=6)
            log_m = sum(k*(math.log(k)-math.log(k-lam)) for k in range(2,n+1))
            log_l = n*math.log(n)+(n-1)*math.log(n-1)-(n-1)*math.log(4)
            self.assertGreater(log_m, log_l)

    def test_bilinear_kernel_bound(self):
        rng = random.Random(225)
        for n in range(2, 9):
            for _ in range(30):
                a = [F(rng.randrange(5)) for _ in range(n)]
                b = [F(rng.randrange(5)) for _ in range(n)]
                A, B = sum(a), sum(b)
                C = sum((a[i]+a[(i+1)%n])*b[i] for i in range(n))
                self.assertLessEqual(C, A*B)
                U = sum(max(x,y) for x,y in zip(a,b))
                V = sum(min(x,y) for x,y in zip(a,b))
                if C:
                    self.assertGreaterEqual(U*U+V*V, 2*C)

    def test_projection_constant_and_equality(self):
        for n in range(2, 30):
            t = F(3, 2*n+1)
            u = [1-t*i for i in range(1,n+1)]
            self.assertEqual(sum(F(i)*u[i-1] for i in range(1,n+1)), 0)
            lam = F(n*(n-1), 2*(2*n+1))
            self.assertEqual(sum(u)**2, lam*sum(x*x for x in u))

    def test_spherical_chord_metric(self):
        rng = random.Random(218)
        def d(x,y):
            return abs(x-y)/math.sqrt((1+abs(x)**2)*(1+abs(y)**2))
        def phi(z):
            den = 1+abs(z)**2
            return (2*z.real/den, 2*z.imag/den, (abs(z)**2-1)/den)
        def dist(u,v):
            return math.sqrt(sum((x-y)**2 for x,y in zip(u,v)))
        for _ in range(100):
            x = complex(rng.uniform(-3,3),rng.uniform(-3,3))
            y = complex(rng.uniform(-3,3),rng.uniform(-3,3))
            z = complex(rng.uniform(-3,3),rng.uniform(-3,3))
            self.assertLessEqual(d(x,y),d(x,z)+d(z,y)+1e-12)
            self.assertAlmostEqual(dist(phi(x),phi(y)),2*d(x,y),places=12)

    def test_p_adic_kernel_and_uniform_sharpness(self):
        def vp(n,p):
            r=0
            while n%p==0:
                n//=p; r+=1
            return r
        for p in (2,3):
            for alpha in (1,2):
                C = F(p**alpha*(p-1),2*(p**(alpha+1)-1))
                for n in range(2,13):
                    vals = [F(i%4) for i in range(1,n+1)]
                    s = sum(vals[i]*vals[j]/(p**(alpha*vp(j-i,p))) for i in range(n) for j in range(i+1,n))
                    self.assertLessEqual(s,C*sum(vals)**2)
                T=F(0)
                for m in range(1,7):
                    T = F(p*(p-1),2)*p**(2*m-2) + F(1,p**(alpha-1))*T
                    R = T/F(p**(2*m))
                    self.assertLessEqual(R,C)
                self.assertLess(C-R,F(1,1000))

if __name__ == "__main__":
    unittest.main()
