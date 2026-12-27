"""Exact small instances and extremal constructions for Wang volume 3."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product, accumulate
from math import cos, gcd, pi, prod, sin
from cmath import exp
import unittest


class WangVolumeThree(unittest.TestCase):
    def test_201(self):
        for n, m in [(1, 4), (3, 9), (5, 10), (5, 5)]:
            a = list(combinations(range(1, m+1), n))
            best = max(sum(abs(i-j) for i,j in zip(x,y))
                       for x,y in product(a, repeat=2) if sum(x)==sum(y))
            self.assertEqual(2*n*best, (n*n-1)*(m-n))

    def test_202(self):
        n = 2010
        b = [0]*n + [F(2*n)]
        for i in range(n-1,0,-1):
            b[i] = (2*i+1)**2/b[i+1]
            self.assertTrue(2*i <= b[i] <= 2*i+F(1,2*i+2))
        for i,j in combinations([*range(1,22), 999, 1000, 2009, 2010], 2):
            self.assertLessEqual(b[i]*b[j], (i+j)**2)
        self.assertEqual(prod(b[1:]), prod(range(3,2*n,4))**2)

    def test_203(self):
        for n in range(2,18):
            b = [0]*n+[F(n-1)]
            for i in range(n-1,0,-1):
                b[i] = i*i/b[i+1]
            for i,j in combinations(range(1,n+1),2):
                self.assertGreaterEqual(b[i]*b[j], i*i)
            self.assertEqual(prod(b[1:]), prod(range(1,n,2))**2 * ((n-1) if n%2 else 1))

    def test_204(self):
        for v in combinations_with_replacement(range(4), 7):
            p = sum(x*y for x,y in combinations(v,2))
            if p:
                self.assertGreaterEqual(p*sum(F(1,sum(v)-x) for x in v)**2, 20)
        for n in [6, 2018]:
            s = (n-2)**0.5
            a = (s+(n-6)**0.5)/2
            self.assertAlmostEqual(1/(s-a)+1/(s-1/a)+(n-2)/s, 2*s)

    def test_206(self):
        for n in range(2,9):
            rho = F(1,2) if n%2 else F(n-2,2*n-2)
            lengths = [1-rho+rho*sum(t)**2/n for t in product((-1,1),repeat=n)]
            self.assertEqual(max(lengths)*min(lengths), F((n+n%2)**2,4*(n-1+n%2)))

    def test_208(self):
        for n in range(2,9):
            r = (n-1)**(-1/n)
            roots = [r*exp(2j*pi*k/n) for k in range(n)]
            coeff = [sum(prod(c) for c in combinations(roots,k)) for k in range(1,n+1)]
            self.assertAlmostEqual((1+sum(map(abs,coeff)))/sum(map(abs,roots)), r**(n-1))

    def test_209(self):
        for zs in product((0, 1, -1, 1j, -1j, 0.6+0.8j, -0.5j),repeat=4):
            self.assertGreaterEqual(abs(4-sum(zs))+1e-12,abs(1-prod(zs)))

    def test_218(self):
        for x in combinations_with_replacement(range(-2,3), 5):
            a = sum(i*i*j*j*(i-j)**2 for i,j in combinations(x,2))
            b = sum((i-j)**2 for i,j in combinations(x,2))*sum(i*i for i in x)**2
            self.assertGreaterEqual(b,10*a)
            if x==(-1,0,0,0,1):
                self.assertEqual(b,10*a)

    def test_222(self):
        for x in combinations_with_replacement(range(-3,4), 5):
            total = sum(F((i-j)**2, (1+i*j)**2+9*(i-j)**2) for i,j in product(x, repeat=2))
            self.assertLessEqual(12*total,25)

    def test_231(self):
        for b in product((1,2,4,5),repeat=4):
            for w in ((1,2,3,4),(3,1,1,2)):
                s = sum(w)
                avg = F(sum((s-i)*j for i,j in zip(w,b)),3*s)
                val = prod(b)*sum(F(i,j*s) for i,j in zip(w,b))
                self.assertGreaterEqual(avg**3,val)
                self.assertEqual(avg**3==val,len(set(b))==1)

    def test_236(self):
        for p,q in [(3,5),(5,7)]:
            n = p*q
            for a in [[(i%p==1)-(i%p==p-1) for i in range(n)],
                      [i-n//2 for i in range(n)]]:
                value = sum(a[i]*a[j] for i,j in product(range(n),repeat=2) if gcd(i+j,n)==1)
                bound = (q-1)*sum(x*x for x in a)
                self.assertLessEqual(abs(value),bound)
                self.assertEqual(value==bound, a[0]==0)

    def test_249(self):
        for x in product(range(-2,3),repeat=5):
            b = list(accumulate(i*t for i,t in enumerate(x,1)))
            self.assertLessEqual(sum(x)**2,2*max(map(abs,x))*max(map(abs,b)))

    def test_255(self):
        for n in range(2,15):
            t = pi/(2*n+1)
            v = [sin(i*t) for i in range(1,n+1)]
            for i,y in enumerate(v,1):
                self.assertAlmostEqual(sum(min(i,j)*z for j,z in enumerate(v,1))/y,1/(2-2*cos(t)))

    def test_257(self):
        for n in range(1,6):
            for x in product(range(4),repeat=n):
                if sum(x)==n+2:
                    value = sum(F(x[i]*x[j],2**abs(i-j)) for i,j in product(range(n),repeat=2))
                    self.assertGreaterEqual(value,3*(n+2))
                    self.assertEqual(value==3*(n+2), x==((3,) if n==1 else (2,)+(1,)*(n-2)+(2,)))

    def test_287(self):
        for f in combinations_with_replacement([F(i,4) for i in range(3,-4,-1)],5):
            u,v = 0,1
            for t in f:
                u,v = v,2*t*v-u
                self.assertLessEqual((1-f[0])*(1+t)*v*v,1)
