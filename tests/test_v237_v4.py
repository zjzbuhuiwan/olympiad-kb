"""Mathematical regressions for the fourth Wang volume."""
from cmath import exp
from fractions import Fraction as Q
from itertools import product
from math import comb, cos, pi, prod, sqrt
import unittest


class WangFourth(unittest.TestCase):
    def test_prefix_and_signs(self):
        for a in product(range(1, 4), repeat=4):
            A = [Q(sum(a[:k]), k) for k in range(1, 5)]
            self.assertEqual(prod((A[k-1]/A[k])**k for k in range(1, 4)), prod(A)/A[-1]**4)
            self.assertLessEqual(4*float(prod(A)/A[-1]**4)**(1/16)+float(prod(a)/prod(A))**.25, 5+1e-10)
        for a in product((-1, 1), repeat=8):
            best = max(sum(abs(sum(a[4*i+2*j+k]*y[j]*z[k] for j in range(2) for k in range(2))) for i in range(2))
                       for y in product((-1, 1), repeat=2) for z in product((-1, 1), repeat=2))
            self.assertGreater(best, 2)

    def test_pairs_weights_radius(self):
        for v in product((Q(1, 2), Q(1, 3), 1), repeat=4):
            self.assertEqual(prod(1+x for x in v) == 8*(1+prod(v)), v.count(1)>=3)
        for d in product(range(-3, 4), repeat=4):
            if sum(sorted(d)[-3:]) <= 0:
                self.assertLessEqual(sum(Q(d[i], 21+2*i) for i in range(4)), 0)
        for b in range(1, 50):
            w = 1/(1+b*.1j)
            for m in range(2, 24):
                self.assertGreater(abs(1-w**m), abs(1-w))

    def test_convolutions(self):
        for a in product(range(3), repeat=3):
            for b in product(range(3), repeat=2):
                h = sum(max(a[i]*b[k-i] for i in range(3) if 0<=k-i<2) for k in range(4))
                self.assertGreaterEqual(h*h, sum(x*x for x in a)*sum(x*x for x in b))
                self.assertGreaterEqual(h*6, 4*sum(a)*sum(b))
                self.assertEqual(h*6 == 4*sum(a)*sum(b), not all((sum(a),sum(b))) or len(set(a))==len(set(b))==1)

    def test_shift_and_roots(self):
        for j in range(50):
            r,s = [cos(pi*k/50) for k in (j,j+1)]
            for k in range(51):
                c = cos(pi*k/50)
                self.assertGreaterEqual((c-r)*(c-s), 0)
        for n in range(3, 16):
            z = [exp(2j*pi*k/n) for k in range(n)]
            self.assertAlmostEqual(max(abs(x+1/x-1)**2 for x in z), 9 if n%2==0 else (1+2*cos(pi/n))**2)
            coeff = [1]
            for root in z:
                coeff = [u-root*v for u,v in zip(coeff+[0], [0]+coeff)]
            self.assertAlmostEqual(sum(abs(x)**2 for x in coeff[1:]), 1)

    def test_grid(self):
        for a,b,c,d in product(range(-2, 3), repeat=4):
            V = abs(a)+abs(a-c)+abs(c)+abs(b)+abs(b-d)+abs(d)
            H = a*a+(a-b)**2+b*b+c*c+(c-d)**2+d*d
            gap = V*V*H-8*sum(x**4 for x in (a,b,c,d))
            self.assertGreaterEqual(gap, 0)
            self.assertEqual(gap==0, (a==c==0 and (b*d==0 or b==d)) or (b==d==0 and (a*c==0 or a==c)))

    def test_windows_and_bernstein(self):
        for n in range(1, 7):
            for s in range(9):
                for t in range(s, 10):
                    a,b,c = [sum(comb(m,j) for j in range(s,t+1)) for m in (n-1,n,n+1)]
                    self.assertGreaterEqual(b*b, a*c)
                    self.assertEqual(b*b==a*c, s>n or t==0 or s==0 and t>n)
            for a in product((0,1), repeat=n+1):
                f = sum(comb(n,k)*x for k,x in enumerate(a))
                D = sum(comb(n,k)*x*(2*k-n) for k,x in enumerate(a))
                self.assertLessEqual(D*D, n*f*(2**n-f))

    def test_modular(self):
        for n in range(2, 10):
            for a in product(range(3), repeat=3):
                p = [1]+[0]*(n-1)
                for _ in range(n):
                    p = [sum(w*p[(k-i)%n] for i,w in enumerate(a)) for k in range(n)]
                self.assertGreaterEqual(p[0]*2**(n-1), sum(a)**n)
                if a==(1,1,0):
                    self.assertEqual(p[0], 2)
