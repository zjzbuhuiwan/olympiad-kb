"""第 4 册新增 16 题的构造、端点及等号回归。"""
from cmath import exp
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from math import comb, cos, e, pi, prod, sin, sqrt, tan
import unittest


class WangFourth238(unittest.TestCase):
    def test_306_307(self):
        p = [1]
        for d, middle in [(2, 1), (1, 2)]:
            q = [0]*(len(p)+2*d)
            for i, a in enumerate(p):
                q[i] += a
                q[i+d] += middle*a
                q[i+2*d] += a
            p = q
        D = len(p)-1
        b = [sum(p[max(0,i-D):i+1]) for i in range(2*D+1)]
        self.assertGreater(min(b), 0)
        for t in (pi/3, -pi/3, pi):
            self.assertLess(abs(sum(x*exp(1j*t*i) for i,x in enumerate(b))), 1e-10)
        for factors in product((.75, 1.2, exp(1j*.2), exp(-1j*.3)), repeat=4):
            if all(abs(prod(group)-1)<=.5 for r in range(1,5) for group in combinations(factors, r)):
                self.assertLess(sum(abs(z-1) for z in factors), 3)

    def test_311_319(self):
        for x in product(range(1,4), repeat=3):
            for weights in ((1,0,2),(1,1,1)):
                def moment(k):
                    return Q(sum(w*a**k for w,a in zip(weights,x)),3)
                s = [moment(k)-moment(1)**k for k in range(9)]
                for m in range(1,4):
                    gap = s[2*m]*s[2*m+2]-(1-Q(1,m*(2*m+1)))*s[2*m+1]**2
                    self.assertGreaterEqual(gap,0)
                    self.assertEqual(gap==0, len({a for a,w in zip(x,weights) if w})==1)
        for t in (1010,1011):
            z = 2023*10000+t
            self.assertEqual(10000*(z+1)**2023>10001*z**2023, t==1010)

    def test_324(self):
        values = []
        for v in combinations_with_replacement(range(28),4):
            if sum(v)>27:
                continue
            a = (27-sum(v),)+v
            if a[0] > a[1]:
                continue
            moments = [sum(j**k*w for j,w in enumerate(a,96)) for k in range(1,4)]
            if moments[:2]==[2682,266428]:
                values.append((moments[2],a))
        self.assertEqual(sorted(values),[(26468346,(0,1,2,11,13)),(26468352,(0,0,5,8,14))])

    def test_334_337(self):
        for n in range(1,25):
            for r in range(1,90):
                x = pi*r/90
                self.assertGreater(sum(sin(k*x)/k for k in range(1,n+1)),0)
                t = .6
                y = sum(t**(k-1)*sin(k*x) for k in range(1,n+1))
                self.assertAlmostEqual((1-2*t*cos(x)+t*t)*y,
                                       sin(x)-t**n*sin((n+1)*x)+t**(n+1)*sin(n*x))
        for ds in combinations_with_replacement(range(1,8),3):
            angles = [sum(ds[:j])*pi/4 for j in range(4)]
            total = abs(sum(exp(1j*x) for x in angles))
            bound = (1/tan(ds[0]*pi/16)+tan(ds[-1]*pi/16))/2
            self.assertLessEqual(total,bound+1e-12)
            if ds[0]==ds[-1]:
                self.assertEqual(abs(total-bound)<1e-10,ds[0]%2==1)

    def test_341_350(self):
        for b in product((0,1,-1,1j,-1j),repeat=4):
            gap = sum(abs(x+y) for x in b for y in b)-4*sum(map(abs,b))
            self.assertGreaterEqual(gap,-1e-12)
            self.assertEqual(abs(gap)<1e-12,not any(b) or
                             len(set(b))==2 and sum(b)==0)
        for a in product((1,2,5),repeat=4):
            g = [prod(a[:k])**(1/k) for k in range(1,5)]
            gap = 1.25-(sum(g)/sum(a))**.25-g[-1]/sum(g)
            self.assertGreaterEqual(gap,-1e-12)
            self.assertEqual(abs(gap)<1e-12,len(set(a))==1)

    def test_356_361(self):
        for n in range(1,7):
            for k in range(n//2+1,n+1):
                for a in combinations_with_replacement(range(4),n):
                    subsets = list(combinations(a,k))
                    gap = prod(sum(s)/k for s in subsets)**(1/len(subsets))
                    gap -= sum(prod(s)**(1/k) for s in subsets)/len(subsets)
                    self.assertGreaterEqual(gap,-1e-11)
                    self.assertEqual(abs(gap)<1e-11,a.count(0)>=k or a[0]==a[-1])
        for N in range(2,14):
            for x in (Q(0),Q(1,N),Q(-3,7),Q(1,2)):
                y = [k*x%1 for k in range(1,N)]
                value = 2*sum((N-k)*z*(1-z) for k,z in enumerate(y,1))
                self.assertLessEqual(value,Q(N*N-1,6))
                if x==Q(1,N):
                    self.assertEqual(value,Q(N*N-1,6))

    def test_375_381(self):
        for n in range(2,16):
            u = 1+Q(2,n-1)
            a,b = 1,u
            for k in range(1,n):
                self.assertGreater(b,1+Q(2*k*k,n))
                self.assertLessEqual(b,2**(k+1)-1)
                a,b = b,2*u*b-a
        for a in product((.1,1,5), repeat=5):
            left = 0
            for k in range(1,6):
                roots = [sqrt(i*x) for i,x in enumerate(a[:k],1)]
                left += prod(a[:k])**(1/k)/e+(max(roots)-min(roots))**2/(k*(k+1))
            self.assertLess(left,sum(a)-sum(i*x for i,x in enumerate(a,1))/6)

    def test_384_391(self):
        for n in range(1,6):
            for a in combinations_with_replacement((pi/2,pi/3,0,-.7),n):
                self.assertGreaterEqual(max(abs(prod(cos(k*t) for t in a))
                                            for k in range(1,2**n+1)),2**-n-1e-11)
        for c in (-.5,-.2,0,.5):
            for r in range(1,90):
                x = pi*r/90
                self.assertGreaterEqual(sin(x)+c*sin(2*x),0)
                self.assertGreater(sin(x)+c*sin(2*x)/2,0)
                for t in (.1,.5,.99):
                    self.assertGreater(t*sin(x)+c*t*t*sin(2*x),0)

    def test_396(self):
        for n in range(1,8):
            for i in range(1,n+1):
                for k in range(1,i+1):
                    # 交集大小为 k−1 的超几何分布，对列号求平均。
                    s = sum(Q(comb(i-1,k-1)*comb(n-i,j-k),comb(n-1,j-1))
                            for j in range(k,n+1))
                    self.assertEqual(s,Q(n,i))
            for a in product((1,3),repeat=n):
                means = [sum(a[:i])/i for i in range(1,n+1)]
                rms = [sqrt(sum(x*x for x in a[:i])/i) for i in range(1,n+1)]
                gap = sum(rms)/n-sqrt(sum(x*x for x in means)/n)
                self.assertGreaterEqual(gap,-1e-11)
                self.assertEqual(abs(gap)<1e-11,len(set(a))==1)
