"""Algebraic and finite checks for Lingyu 083/087/090/091 and the mock contest 004."""
from fractions import Fraction as F
from itertools import product
import math
import unittest


def prefix_product(xs, s=1):
    ans = F(1)
    for x in xs:
        s += x
        ans *= F(s*s, x)
    return ans


def dyadic(values, k):
    out = []
    for x in values:
        value = F(values[k])
        while value < x:
            value *= 2
        while value >= 2*x:
            value /= 2
        out.append(value)
    return out


class Lingyu235(unittest.TestCase):
    def test_prefix_real_sharpness(self):
        for n in range(1, 15):
            for s in (1, F(3, 7), 11):
                xs = [(n+1)*s*F(1, m*(m+1)) for m in range(n,0,-1)]
                best = (n+1)**(n+1)*s**n
                self.assertEqual(prefix_product(xs,s),best)
                for k in range(n):
                    perturbed = xs.copy()
                    perturbed[k] *= F(11,10)
                    self.assertGreater(prefix_product(perturbed,s),best)
        for n in range(1,6):
            for xs in product(range(1,5),repeat=n):
                self.assertEqual(prefix_product(xs) <= (n+1)**(n+1), xs == (1,))

    def test_shifted_pairing(self):
        for z in (F(3,2), F(22,15)):
            a = z*z-1
            b = a/(1+a)
            lower = (z*z-1)*(2/z-1)
            self.assertGreaterEqual(lower,F(5,12))
            for n in range(1,5):
                for xs in product((1,3,11),repeat=n):
                    raw, split, ratios = 0, 0, 1
                    for i in range(n):
                        x,y,t = xs[i],xs[(i+1)%n],xs[(i+2)%n]
                        raw += F(x,y+t)
                        split += (x+b*y)/(y+t)+a*(b*x+y)/(x+y)
                        self.assertEqual((x+b*y)*(b*x+y)-b*(x+y)**2,(1-b)**2*x*y)
                        ratios *= F(x+y,y+t)
                    self.assertEqual(ratios,1)
                    self.assertEqual(raw+a*n,split)
                    self.assertGreater(raw,n*lower)

    def test_two_probability_distributions(self):
        for values in product((1,2,7),repeat=6):
            p,q = ([x/sum(v) for x in v] for v in (values[:3],values[3:]))
            d = 2-sum(math.hypot(x,y) for x,y in zip(p,q))
            a = sum(x*x/y for x,y in zip(p,q))
            b = sum(x*math.hypot(x,y)/y for x,y in zip(p,q))
            self.assertGreaterEqual(d+1e-12,2/(a+1+b))
            self.assertLessEqual(b-a,math.sqrt(2)-1+1e-12)
            self.assertEqual(math.isclose(d,1/(a+math.sqrt(2)/2),abs_tol=1e-12),
                             p == q)

    def test_dyadic_rounding_costs(self):
        for n in range(1,5):
            for xs in product((1,3,4,9,17),repeat=n):
                rows = [dyadic(xs,k) for k in range(n)]
                for i in range(n):
                    for j in range(i,n):
                        self.assertIn(rows[i][j]*rows[j][i]/(xs[i]*xs[j]),(1,2))
                best = min(rows,key=math.prod)
                self.assertTrue(all(b>=x for b,x in zip(best,xs)))
                self.assertTrue(all((max(u,v)/min(u,v)).denominator==1
                                    for u in best for v in best))
                self.assertLessEqual(math.prod(best)**2,2**(n-1)*math.prod(xs)**2)
        # Sharpness inputs. Compute exact upward integer nth roots by bisection.
        for n in range(2,10):
            M = 10000
            xs = []
            for i in range(n):
                lo,hi = 0,2*M
                while lo+1<hi:
                    mid=(lo+hi)//2
                    if mid**n >= M**n*2**i:
                        hi=mid
                    else:
                        lo=mid
                xs.append(hi)
            for k in range(n):
                self.assertGreaterEqual(math.prod(dyadic(xs,k)),M**n*2**(n-1))


class Mock235(unittest.TestCase):
    def test_stopping_times_via_divisors(self):
        for initial in range(1,110):
            p = initial
            m = 2
            jumps = []
            while p>m:
                self.assertLess(m,100000)
                q,rem=divmod(p-1,m)
                if rem==0:
                    jumps.append((m,q))
                    p+=m-1
                else:
                    p-=1
                m+=1
            for j,(step,q) in enumerate(jumps):
                a=(q+2)*step
                divisor = next((t for t in range(step+1,a//2+1) if a%t==0),None)
                if j+1<len(jumps):
                    t,r=jumps[j+1]
                    self.assertEqual((r+1)*t,a)
                    self.assertLessEqual(r,q)
                    self.assertEqual(t,divisor)
                else:
                    self.assertIsNone(divisor)
                    self.assertEqual((m,p),(a//2+1,(a+1)//2))
