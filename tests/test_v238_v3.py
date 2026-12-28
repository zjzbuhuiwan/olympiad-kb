"""Independent finite checks and extremal examples for Wang volume 3."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement as tuples, product
from math import prod, gcd, lcm, sqrt, factorial
import unittest


class WangThree238(unittest.TestCase):
    def test_215(self):
        for a,b in product(tuples(range(1,5),4), repeat=2):
            gap=sum(x*y for x,y in zip(a,b))*max(a[-1]*sum(b),b[-1]*sum(a))-sum(x*x for x in a)*sum(y*y for y in b)
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,len(set(a))==len(set(b))==1)

    def test_220(self):
        for x in range(1,41):
            s=0
            for n in range(1,120):
                s+=x*(n//x)-(x+1)*(n//(x+1))
                self.assertLessEqual(s,n)
                self.assertEqual(s==n,n==x)

    def test_223(self):
        for a in product(range(3),repeat=6):
            if any(a):
                p=sum(2**k*x*x for k,x in enumerate(a))
                q=sum(2**(5-k)*x*x for k,x in enumerate(a))
                self.assertGreater(36*p*q,32*sum(a)**4)

    def test_225(self):
        for v in combinations(range(2,14),6):
            for k in range(1,6):
                if sum(v[:k])>=sum(v[k:]):
                    self.assertGreater(prod(v[:k]),prod(v[k:]))

    def test_228(self):
        def ratio(a,r):
            def sigma(k):
                return sum(prod(v) for v in combinations(a,k))
            return F(sigma(r),sigma(r-1))
        for a,b in product(product(range(1,4),repeat=3),repeat=2):
            for r in (1,2,3):
                gap=ratio([x+y for x,y in zip(a,b)],r)-ratio(a,r)-ratio(b,r)
                self.assertGreaterEqual(gap,0)
                self.assertEqual(gap==0,r==1 or len({F(x,y) for x,y in zip(a,b)})==1)

    def test_232(self):
        for a in [list(v)*25 for v in product(range(-1,3),repeat=4)]:
            twice=sum(sum(sorted((a+a)[i:i+4])[1:3]) for i in range(100))
            gap=1600*sum(x*x for x in a)-3*max(0,twice)**2
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,sorted(a[:4])==[0]+[max(a)]*3)

    def test_234(self):
        for n in range(2,7):
            for a in product(range(1,4),repeat=n):
                s=sum(max(a[:i+1])*min(a[i:]) for i in range(n))
                self.assertLessEqual(4*(n-1)*s*s,(n*sum(x*x for x in a))**2)
            a=[sqrt(n-1)]+[1]*(n-1)
            self.assertAlmostEqual(sum(max(a[:i+1])*min(a[i:]) for i in range(n)),n*sum(x*x for x in a)/(2*sqrt(n-1)))

    def test_235(self):
        for a in tuples(range(4),4):
            for b in product(range(4),repeat=4):
                self.assertLessEqual(4*(sum(a[i] for i in b)-sum(a)),3*sum(b))

    def test_250(self):
        for n in range(1,6):
            best=max(F(prod(a),sum(a)**n) for a in tuples(range(8),n) if sum(a)
                     and all(a[i-1]+a[k-i-1]<=a[k-1] for k in range(2,n+1) for i in range(1,k)))
            self.assertEqual(best,factorial(n)*F(2,n*(n+1))**n)

    def test_261(self):
        for a in tuples(range(6),4):
            gap=16*25-2*sum(abs(x*x-5*y) for x,y in product(a,repeat=2))
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,a==(0,0,5,5))

    def test_262(self):
        a=list(range(1,6711))
        def score(b,c):
            return sum(min(x,2*y,3*z) for x,y,z in zip(a,b,c))
        lo=score(a[-3660:]+a[:-3660],a[1220:]+a[:1220])
        self.assertEqual((lo,score(a,a),score(a,a)-lo),(12284790,22515405,10230615))

    def test_264(self):
        for m in (1,2,5,20,100):
            v=[(a,b) for a in range(1,m+1) for b in range(1,m+2-a)]
            p=prod(map(sum,zip(*v)))
            self.assertGreater(9*p,2*len(v)**3)
            self.assertEqual(F(p,len(v)**3),F(2*(m+2)**2,9*m*(m+1)))

    def test_270(self):
        for n in (3,5,7):
            def ratio(a):
                u=sum((x-sorted((a[i-1],x,a[(i+1)%n]))[1])**4 for i,x in enumerate(a))
                v=sum((x-a[i-1])**4 for i,x in enumerate(a))
                return F(u,v or 1)
            self.assertEqual(max(map(ratio,product(range(3),repeat=n))),F(n-2,n-1))

    def test_273(self):
        for y,r in product(tuples(range(1,4),4),repeat=2):
            x=[a*b for a,b in zip(y,r)]
            s=sum(F(sum(x[i] for i in v),sum(y[i] for i in v)) for k in range(1,5) for v in combinations(range(4),k))
            gap=15*sum(x)-sum(y)*s
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,len(set(y))==1 or len(set(r))==1)

    def test_283(self):
        z=[v/sqrt(2022) for v in (1,complex(-.5,sqrt(3)/2),complex(-.5,-sqrt(3)/2))]
        self.assertAlmostEqual(abs(sum(z)*674),0)
        self.assertAlmostEqual(sum(abs(x)**2 for x in z)*674,1)
        self.assertAlmostEqual(max(abs(x-y) for x,y in combinations(z,2)),1/sqrt(674))

    def test_286(self):
        for n in range(2,6):
            for m in range(1,n):
                def score(a):
                    return F(sum(x-gcd(*(a+a)[i:i+m+1]) for i,x in enumerate(a)),lcm(*a)-gcd(*a) or 1)
                self.assertEqual(max(map(score,product(range(1,5),repeat=n))),m*n//(m+1))

    def test_289(self):
        for n in range(2,10):
            b=2021*(n-1)
            lo=b-(n-1)*((n-1)//2)
            for t in range(n):
                a=[F(2021-t)+F(t,n)]+[F(t,n)]*(n-1)
                s=sum((x+y)//1 for x,y in combinations(a,2))
                self.assertTrue(lo<=s<=b)
                if t in (0,(n-1)//2):
                    self.assertEqual(s,b if t==0 else lo)

    def test_296(self):
        for a in product(range(-2,3),repeat=5):
            s=t=0
            for k,x in enumerate(a,1):
                t=2*t+(x-sqrt(s))**2
                s+=x*x
                self.assertLessEqual(s,k*t+1e-9)
        self.assertGreater(2**199,200*F(19,10)**199)
