"""Certificate and extremizer regressions for Wang volume 2."""
from fractions import Fraction as F
from itertools import combinations, product, accumulate
from math import prod, pi, sin, sqrt, floor
import unittest


class WangVolumeTwo(unittest.TestCase):
    def test_103(self):
        steps = [1]*507+[-1]*506
        h = F(1,1014)
        a = [-h]
        for i in range(1,2026):
            a.append(a[-1]+(steps.pop(0) if i%2 else -h))
        self.assertEqual(a[-1],h)
        self.assertEqual(2*sum((-1)**i*x*y for i,(x,y) in enumerate(zip(a,a[1:]),1)),1013-h)
        for ds in product((-1,0,1),repeat=5):
            self.assertLessEqual(4*sum(x*x for x in ds[::2])-sum(ds[::2])**2,11)

    def test_106(self):
        for n in range(4,25):
            u,v = [[sin(j*k*pi/n) for k in range(1,n+1)] for j in (1,2)]
            self.assertAlmostEqual(sum(a*b for a,b in zip(u,v)),0)
            x = [2*a-3*b for a,b in zip(u,v)]
            self.assertAlmostEqual(sum(sum(a*b for a,b in zip(x,w))**2 for w in (u,v)),n*sum(t*t for t in x)/2)

    def test_107(self):
        for xs in product(range(4),repeat=5):
            s,t = sum(xs),sum(i*x for i,x in enumerate(xs,1))
            self.assertGreaterEqual(9*t*sum(x*x for x in xs),4*s**3)
            if not s:
                continue
            r = F(3*t,s)
            self.assertLess(3*sum(max(0,r-i)**2 for i in range(1,6)),r**3)
        for n in (1,10,100,1000):
            a = range(n,0,-1)
            q = F(sum(i*x for i,x in enumerate(a,1))*sum(x*x for x in a),sum(a)**3)
            self.assertEqual(q,F(2*(n+2)*(2*n+1),9*n*(n+1)))

    def test_114(self):
        n = 4
        for roots in product(range(4),repeat=n):
            xs = [t**n for t in roots]
            g,m = prod(roots),F(sum(xs),n)
            gap = n*sum((x-m)**2 for x in xs)-sum((x-g)**2 for x in xs)
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,len(set(xs))==1 or (xs.count(0)==1 and len(set(xs))==2))

    def test_118(self):
        for n in range(2,6):
            for l in range(1,n+1):
                sets = list(map(set,combinations(range(n),l)))
                for family in (sets,sets+[set(range(n)),sets[0]]):
                    a = sum(F(len(x&y)**2,len(x)*len(y)) for x,y in product(family,repeat=2))
                    b = len(family)**2*(F(1,n)+F((l-1)**2,n*(n-1)))
                    self.assertGreaterEqual(a,b)
                    if family is sets:
                        self.assertEqual(a,b)

    def test_126(self):
        for weights in ((0,0),(1,-2),(2,2)):
            for x,y in product((0,1,1j,-1,2-1j),repeat=2):
                d = abs(x)**2+abs(y)**2+abs(x*x+y*y)
                self.assertLessEqual(2*abs(weights[0]*x+weights[1]*y)**2,d*sum(t*t for t in weights)+1e-8)
            a,b = weights
            self.assertEqual(2*(a*a+b*b)**2,(a*a+b*b+abs(a*a+b*b))*sum(t*t for t in weights))

    def test_130(self):
        n = 3
        for xs in product((-1,1),repeat=3*n):
            x,y,z = xs[:n],xs[n:2*n],xs[2*n:]
            s = sum(x[i]*y[j]*z[k] for i,j,k in product(range(n),repeat=3) if (i+j+k+3)%n==0)
            self.assertLessEqual(abs(s),n*n)
            if len(set(xs))==1:
                self.assertEqual(abs(s),n*n)

    def test_135(self):
        h = (1+sqrt(5))/2
        x = [h,h,h,-1,1]
        pairs = list(zip(x,x[1:]+x[:1]))
        self.assertAlmostEqual(sum(a/b for a,b in pairs),0)
        self.assertAlmostEqual(abs(sum(a*b for a,b in pairs)),(h-1)*sum(map(abs,x)))

    def test_151(self):
        for x in product(range(-2,3),repeat=5):
            gap = sum(a*a for a in x)**3-8*sum((a*b)**3 for a,b in zip(x,x[1:]))
            self.assertGreaterEqual(gap,0)
            support = [i for i,a in enumerate(x) if a]
            self.assertEqual(gap==0,not support or (len(support)==2 and support[1]-support[0]==1 and x[support[0]]==x[support[1]]))

    def test_160(self):
        for n in range(2,6):
            for a in product(range(-2,3),repeat=n):
                w = sum((x*y*(x-y))**2 for x,y in combinations(a,2))
                r = sum((x-y)**2 for x,y in combinations(a,2))*sum(x*x for x in a)**2
                self.assertGreaterEqual(r,2*n*w)
                if a==(1,-1)+(0,)*(n-2):
                    self.assertEqual(r,2*n*w)

    def test_162(self):
        n = 7
        t = n*(n+1)//2
        for p in range(-31,32):
            b = [floor(F(i*p,13)) for i in range(1,n+1)]
            for j in range(1,n):
                m = sum(range(j+1,n+1))
                a = [-m]*j+[t-m]*(n-j)
                self.assertEqual(sum(i*x for i,x in enumerate(a,1)),0)
                self.assertGreaterEqual(sum(x*y for x,y in zip(a,b)),0)

    def test_178(self):
        for k in (2,10,100):
            c,t = F(k*k-1,k*k+1),F(2*k,k*k+1)
            a = [c+t,c-t]*50
            self.assertEqual(sum(x*x for x in a),100)
            self.assertEqual(sum((x-y)**2 for x,y in zip(a,a[1:]+a[:1]))/(100-sum(a)),4*(1+c))

    def test_184(self):
        for n in range(2,9):
            for body in product((0,1),repeat=n):
                b = (0,)+body+(0,)
                c = [x-y for x,y in zip(b,b[1:])]
                a = [y-x for x,y in zip(c,c[1:])]
                p = [0]+list(accumulate(a))
                lhs = sum(x*y for x,y in zip(a,body))**2
                rhs = sum((x-y)**2 for x,y in combinations(p,2))
                self.assertEqual((n+1)*lhs,sum(x*x for x in c)*rhs)

    def test_194(self):
        vals = (0,-1,1j,-2,2-1j,-0.2j,0.5,0.3+0.4j)
        for z,w in product(vals,repeat=2):
            self.assertGreaterEqual(abs(1+z)+abs(1+w)+abs(1+z*w)+1e-12,abs(z)+abs(w))

    def test_196(self):
        def sphere(x,y):
            r = x*x+y*y
            return tuple(F(t,1+r) for t in (2*x,2*y,r-1))
        points = list(product(range(-2,3),repeat=2))
        for (x,y),(u,v) in product(points,repeat=2):
            chord = sum((a-b)**2 for a,b in zip(sphere(x,y),sphere(u,v)))
            self.assertEqual(chord,F(4*((x-u)**2+(y-v)**2),(1+x*x+y*y)*(1+u*u+v*v)))
