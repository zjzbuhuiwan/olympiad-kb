"""Finite checks of the eight late entries in volume one."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement as tuples, product
from math import factorial, floor, isqrt, lcm, prod, sqrt
import unittest


class WangEnd238(unittest.TestCase):
    def test_083(self):
        # No value above 13 can be balanced by 19 copies of -5.
        # Retain the best linear sum for each cubic sum and all ties.
        states={0:(0,{()})}
        for j in range(20):
            nxt={}
            for c,(s,ways) in states.items():
                for t in range(-5,14):
                    u=c+t**3
                    if u>125*(19-j):
                        break
                    if u not in nxt or s+t>nxt[u][0]:
                        nxt[u]=(s+t,set())
                    if nxt[u][0]==s+t:
                        nxt[u][1].update(tuple(sorted(w+(t,))) for w in ways)
            states=nxt
        expected=set()
        for k in (2,3):
            expected.add(tuple([-5]*k+[0]+[2]*(27-8*k)+[3]*(7*k-8)))
            expected.add(tuple([-5]*k+[1]+[2]*(29-8*k)+[3]*(7*k-11)+[4]))
        self.assertEqual(states[0],(30,expected))

    def test_085(self):
        for n in range(3,8):
            for v in combinations(range(1,15),n):
                m=max(lcm(x,y) for x,y in combinations(v,2))
                self.assertGreaterEqual(m,n*v[0])
                self.assertEqual(m==n*v[0],all(k*x==v[-1] for k,x in enumerate(v[::-1],1)))
            v=[factorial(n)//i for i in range(1,n+1)]
            self.assertEqual(max(lcm(x,y) for x,y in combinations(v,2)),n*min(v))

    def test_091(self):
        for n in range(2,6):
            for a,b in [(1,2),(F(1,7),F(3,5))]:
                def f(x):
                    return (x+a)*(x+b)
                for v in tuples(range(6),n):
                    if sum(v):
                        x=[F(t,sum(v)) for t in v]
                        s=sum(min(f(i),f(j)) for i,j in combinations(x,2))
                        bound=n*(n-1)//2*f(F(1,n))
                        self.assertLessEqual(s,bound)
                        self.assertEqual(s==bound,len(set(v))==1)

    def test_092(self):
        for k,n,d in ((2,5,4),(3,9,3),(4,6,4)):
            for m in (2,3,5):
                for x in tuples(range(d+1),n):
                    if sum(x)<=k*d and sum(t**m for t in x)>=d**m:
                        self.assertGreaterEqual(sum(x[-k:]),d)
                        self.assertEqual(sum(x[-k:])==d,sum(x)==d or
                                         (m==2 and x.count(d//k)==k*k and x[-1]*k==d))

    def test_095(self):
        for v in product(range(5),repeat=5):
            p=sum(i*j for i,j in combinations(v,2))
            if p:
                s=sum(i*t for i,t in enumerate(v,1))
                self.assertGreaterEqual(s*s,8*p)
                self.assertEqual(s*s==8*p,v[0]==2*v[1] and sum(v[2:])==0)

    def test_098(self):
        for v in tuples(range(-5,6),5):
            q=2*sum((x*y)//9 for x,y in combinations(v,2))-4*sum(x*x//9 for x in v)
            self.assertLessEqual(q,6)
        for n in range(2,12):
            # Nonnegative radical products are floored exactly by integer square root.
            m=[F(2,3)]*(n//2)+[F(3,2)]*(n-n//2)
            q=2*sum(isqrt((x*y)//1) for x,y in combinations(m,2))-(n-1)*sum(floor(x) for x in m)
            self.assertEqual(q,n*n//4)

    def test_099(self):
        for n in range(1,6):
            for v in product(range(1,4),repeat=n):
                x=[F(t,sum(v)) for t in v]
                pairs=list(zip(x,x[1:]+x[:1]))
                p=sum(a*b for a,b in pairs)
                q=sum(a/(b*b+b) for a,b in pairs)
                self.assertGreaterEqual(p*q,max(1/(1+p),p*n*n/(n+1)))
                self.assertEqual(p*q==F(n,n+1),len(set(v))==1)

    def test_100(self):
        for n in range(1,7):
            N=n**(n-1)
            for v in tuples(range(6),n):
                if sum(v):
                    a=[n*t/sum(v) for t in v]
                    s=(N-1)*prod(a)**(1/n)+(sum(t**n for t in a)/n)**(1/n)
                    self.assertLessEqual(s,N+1e-8)
                    self.assertEqual(abs(s-N)<1e-8,len(set(v))==1)
