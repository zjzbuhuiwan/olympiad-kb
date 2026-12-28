"""Small certificates and equality cases for Wang I, 56–76 in the current increment."""
from fractions import Fraction as F
from itertools import product, combinations
from math import prod, sqrt
import unittest


class Wang238Middle(unittest.TestCase):
    def test_056(self):
        for a,b in product(range(1,101),repeat=2):
            self.assertLessEqual(b-a+1,50*(b//a))
        x=list(range(100,50,-1))*40+list(range(100,76,-1))
        self.assertEqual(len(x),2024)
        self.assertEqual(sum(b//a for a,b in zip(x,x[1:]+x[:1])),41)
        self.assertEqual((len(x)+49)//50,41)

    def test_057(self):
        for x in product((0.5,1,1.25,2),repeat=4):
            xy=list(zip(x,x[1:]+x[:1]))
            if sum(x)<max(4,sum(a*b for a,b in xy)):
                continue
            for a,b in xy:
                self.assertGreaterEqual(a**(-b),1-b*(a-1))
            d=sum(a**(-b) for a,b in xy)-16/sum(a*a for a in x)
            self.assertGreaterEqual(d,0)
            self.assertEqual(d==0,set(x)=={1})

    def test_058(self):
        def lhs(x):
            return sum(a*b for y in (x[::2],x[1::2]) for a,b in combinations(y,2))
        for n in range(2,5):
            for x in combinations(range(-5,6),2*n):
                s,d=sum(x),sum(x[1::2])-sum(x[::2])
                self.assertEqual(4*lhs(x),s*s+d*d-2*sum(a*a for a in x))
                self.assertLess(4*n*lhs(x),(n-1)*s*s)
            bounds=[]
            for k in (1,100,10**6):
                x=list(range(k+1,k+2*n+1))
                bounds.append(F(lhs(x),sum(x)**2))
            self.assertTrue(bounds[0]<bounds[1]<bounds[2]<F(n-1,4*n))
            self.assertLess(F(n-1,4*n)-bounds[2],F(1,10**10))

    def test_059(self):
        for a,b in product([1013,1200,1500,2025,2026],repeat=2):
            gap=85*a**3*b-8*b**4-42*a**4
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,{a,b}=={1013,2026})
        pairs=[(1013,2026),(2026,1013)]*1013
        s=sum(a**3 for a,b in pairs)
        self.assertEqual(s,sum(b**3 for a,b in pairs))
        self.assertEqual(sum(F(a**4,b) for a,b in pairs)/s,F(11,6))

    def test_064(self):
        for n in range(2,7):
            for r in [F(1),F(-1),F(1,2),F(-2,3)]:
                k=r-1/r
                for a in product((-1,0,1),repeat=n+1):
                    if a[1] or a[n-1]:
                        continue
                    d=[a[i]-k*a[i+1]-a[i+2] for i in range(n-1)]
                    parts=[r**i*t for i,t in enumerate(d)]+[r**(n-2)*a[n]]
                    self.assertEqual(sum(parts),a[0])
                    gap=sum(map(abs,d))+abs(a[n])-abs(a[0])
                    self.assertGreaterEqual(gap,0)
                    same=min(parts)>=0 or max(parts)<=0
                    lossless=sum(map(abs,parts))==sum(map(abs,d))+abs(a[n])
                    self.assertEqual(gap==0,same and lossless)

    def test_066(self):
        for delta in [F(1,10),F(1,3),F(9,10)]:
            for m in range(1,7):
                for x in product((1,1+delta/2,1+delta),repeat=m-1):
                    a=x+(F(1,prod(x)),)
                    p=sum(t-1 for t in a if t>1)
                    q=sum(1-t for t in a if t<1)
                    self.assertLessEqual(q,p)
                    self.assertLessEqual(prod(abs(t-1) for t in a),(2*(m-1)*delta/m)**m)
                    self.assertLess(prod(abs(t-1) for t in a),(2*delta)**m)

    def test_075(self):
        def objective(x):
            return sum(t**3*(x[i-1]-x[(i+1)%len(x)]) for i,t in enumerate(x))
        for a,b in product((F(i,10) for i in range(-10,11)),repeat=2):
            self.assertLessEqual(27*(a*b*(b*b-a*a))**2,4)
        t=1/sqrt(3)
        x=[t,1,-t,-1]*15
        self.assertAlmostEqual(objective(x),40/sqrt(3))
        self.assertAlmostEqual(objective(x[::-1]),-40/sqrt(3))
        for a,b in zip(x,x[1:]+x[:1]):
            self.assertAlmostEqual(a*b*(b*b-a*a),2/(3*sqrt(3)))

    def test_076(self):
        for x in list(product((-1,0,1),repeat=6))+[(-1,1,0)*20]:
            f=sum(t*t*(x[(i+1)%len(x)]-x[i-1]) for i,t in enumerate(x))
            d=[b-a for a,b in zip(x,x[1:]+x[:1])]
            self.assertEqual(sum(t**3 for t in d),3*f)
            self.assertEqual(2*len(x)-3*f,sum((2-t)*(1+t)**2 for t in d))
            self.assertEqual(3*f==2*len(x),set(d)=={-1,2})
            if len(x)==60:
                self.assertEqual(f,40)
