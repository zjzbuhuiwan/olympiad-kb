"""Wang, volume IV: exact identities, boundary cases and extremal witnesses."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import comb, cos, floor, log, pi, prod, sin, sqrt
from statistics import median
import unittest


def parts(n, k):
    if k == 1:
        yield (n,)
    else:
        for x in range(n+1):
            for p in parts(n-x, k-1):
                yield (x,) + p


class WangFourth240(unittest.TestCase):
    def test_304(self):
        def value(x):
            return prod(sum(a*b for a, b in zip(x, x[j:]+x[:j])) for j in (1, 2))
        for n in range(1, 10):
            if n <= 6:
                self.assertEqual(value([F(1, n)]*n), F(1, n*n))
            else:
                x = [3, 2, 3]+[0]*(n-3)
                self.assertEqual(value(x), 108)
                self.assertEqual(max(map(value, parts(8, n))), 108)

    def test_308(self):
        for m in range(2, 20):
            for j in range(10):
                t = F(j, 10)
                x = [1+m*t]+[1-t]*m
                s = sum(a*a for a in x)
                D, E = (m+(m-1)*(s-a*a) for a in x[:2])
                d = m-1
                margin = (m+1)*D*E-m*m*(E+m*D)
                self.assertEqual(margin, m*(m*m-1)*t*t*(
                    d*d*(m+2)*(1-t)**2+d*t*t-(m-2)))
                self.assertEqual(margin == 0, j == 0)
                self.assertGreaterEqual(margin, 0)

    def test_313(self):
        for n in range(4, 9):
            for x in combinations_with_replacement(range(-3, 4), n):
                if sum(x):
                    continue
                p = sum(a*a for a in x)
                gap = sum((a-b)**2*((n-2)*(p-a*a-b*b)-(a+b)**2)
                          for a, b in combinations(x, 2))
                self.assertEqual(gap, (n*n-3*n+3)*p*p-n*(n-1)*sum(a**4 for a in x))
                self.assertGreaterEqual(gap, 0)
            mat = [[n-1]+[0]*(n-1)]+[[0]+[1]*(n-1)]*(n-1)
            self.assertEqual(sum(v*v for row in mat for v in row), 2*(n-1)**2)
            self.assertEqual(sum((a[k]+b[l]-b[k]-a[l])**4
                                 for a, b in combinations(mat, 2)
                                 for k, l in combinations(range(n), 2)), n**4*(n-1)**2)

    def test_314(self):
        for n in range(3, 24):
            s = sqrt(n)
            for j in range(11):
                t = j/10
                x = [1]+[t]*(n-1)
                lhs = sum(a**3 for a in x)+6*sum(map(prod, combinations(x, 3)))/((n-2)*(s+1))
                gap = sum(a*a for a in x)**3-lhs**2
                self.assertAlmostEqual(gap, (s-1)**2*t*t*(1-t)**2*
                                       (3-2*(s-1)*t+(s-1)*(3*s+5)*t*t), places=6)
                self.assertEqual(abs(gap) < 1e-7, j in (0, 10))

    def test_322(self):
        for p in (3, 5, 7, 11, 13, 17, 23, 29):
            n = p-1
            g = next(g for g in range(2, p) if len({pow(g, k, p) for k in range(n)}) == n)
            residues = {i*i % p for i in range(1, p)}
            x = [1 if v == 0 else 2*int(v in residues) for v in
                 (pow(g, k, p)-1 for k in range(n))]
            self.assertEqual([sum(abs(a-b) for a, b in zip(x, x[t:]+x[:t]))
                              for t in range(1, n)], [p+(-1)**t for t in range(1, n)])

    def test_332(self):
        for n in range(2, 16):
            h = (n-1)//2
            bound = n*(n-1)+(n-F(3, 2))*h
            for eps in (F(1, 1000), F(1, 10000)):
                a = F(3, 2)+eps
                x = [a]*h+[(n-h*a)/(n-h)]*(n-h)
                def nearest(u):
                    return int(u)+int(u-int(u) > F(1, 2))
                self.assertEqual(nearest(F(3, 2)), 1)
                self.assertEqual(sum((n-u)*nearest(u) for u in x), bound-h*eps)

    def test_335(self):
        for n in range(2, 6):
            for xs in combinations(range(1, 12), 2*n):
                a, b = xs[1::2], xs[::2]
                s, t = sum(a), sum(b)
                def e(x):
                    return sum(u*v for u, v in combinations(x, 2))
                self.assertGreater((n-1)*(2*s*t)**2, 2*n*(s+t)*(s*e(b)+t*e(a)))

    def test_342(self):
        def Q(p):
            return sum(F(a*b, 2**(j-i)) for (i, a), (j, b) in combinations(enumerate(p), 2))
        self.assertEqual(Q([2, 1, -1, -2]), 0)
        self.assertEqual(Q([2, 3, 2]), 7)
        for p in parts(7, 5):
            self.assertLessEqual(Q(p), 7)
        for a, b in product(range(1, 36), repeat=2):
            d = abs(log(a/b, 2))
            n = floor(d)
            f = lambda j: 0 if j == 0 else 2**(-j)
            self.assertLessEqual(a/b % 1+b/a % 1, 1+f(n)*(n+1-d)+f(n+1)*(d-n)+1e-10)

    def test_343(self):
        for a in combinations_with_replacement(range(1, 6), 3):
            for b in combinations_with_replacement(range(1, 6), 3):
                u = [F(x, x+y) for x, y in zip(a, b)]
                if 2*sum(u) != 3:
                    continue
                lhs = 2*sum(x*w for x, w in zip(a, u))*sum(y*(1-w) for y, w in zip(b, u))
                rhs = 3*max(a+b)*sum(y*w for y, w in zip(b, u))
                self.assertLessEqual(lhs, rhs)
                self.assertEqual(lhs == rhs, len(set(a+b)) == 1)

    def test_345(self):
        for row in product(range(3), repeat=6):
            lhs = sum((median(row[:i])-sum(row[:i])/i)**2 for i in range(1, 7))
            self.assertLessEqual(lhs, 2*sum(t*t for t in row))
        total = norm = val = 0
        for j in range(1, 500):
            total += 1/sqrt(j)
            norm += 1/j
            val += sum((total/i)**2 for i in (2*j+1, 2*j+2))
            self.assertTrue(0 < 2*norm-val < 10)

    def test_351(self):
        for m in range(1, 9):
            beta = sqrt(m*m+1)-m
            T = [0]
            for n in range(1, 1500):
                T.append(T[-1]+(-1)**floor(n*(1+beta)))
                self.assertIn(T[n]+T[floor(n*beta)], (-1, 0))
                self.assertLess(T[n], 1+log(n)/(2*log(1/beta)))
                self.assertLessEqual(abs(T[n]), 1+log(n)/(2*log(1/beta)))

    def test_352(self):
        for m, n in ((2, 2), (2, 3), (3, 2), (3, 3)):
            e = m**n-m
            for xs in combinations_with_replacement(map(F, ('1/4', '1/2', '3/4', '1', '2')), n):
                s = sum(xs)
                if s.denominator != 1:
                    continue
                d = sum(1-x**m % 1 for x in xs)
                self.assertGreater(2*m*d*(3*s)**e, 1)
        for a, b, s in product(range(1, 6), repeat=3):
            norm = prod(s+i*sqrt(a)+j*sqrt(b) for i, j in product((-1, 1), repeat=2))
            self.assertAlmostEqual(norm, (s*s+a-b)**2-4*s*s*a)

    def test_358(self):
        a, b = (6, 2, 2), (3+sqrt(3), 4, 3-sqrt(3))
        self.assertAlmostEqual(prod(a), prod(b))
        self.assertAlmostEqual(sum(a), sum(b))
        for p in (-3, -1, -0.5, 0, 0.5, 1, 1.5, 3):
            gap = sum(t**p for t in a)-sum(t**p for t in b)
            if p in (0, 1):
                self.assertAlmostEqual(gap, 0)
            else:
                self.assertGreater(gap if p > 1 else -gap, 0)

    def test_363(self):
        for n in range(1, 20):
            for i in range(71):
                u = pi*i/140
                val = 0.5+sum(cos(2*j*u)/(j+1) for j in range(1, n+1))
                rhs = sum(2*sin(j*u)**2/(j*(j+1)*(j+2)) for j in range(1, n))
                rhs += sin(n*u)**2/(n*(n+1))+sin((2*n+1)*u)*sin(u)/(n+1)
                self.assertAlmostEqual(2*sin(u)**2*val, rhs)
                self.assertGreaterEqual(val, 0)
                self.assertEqual(val < 1e-10, n == 1 and i == 70)

    def test_376(self):
        N = 256
        p = [1]+[0]*N
        for j in range(9):
            d = 2**j
            for k in range(d, N+1):
                p[k] += p[k-d]
        self.assertEqual([k for k, v in enumerate(p) if v % 2], [0, 1])
        for j in range(9):
            d = 2**j
            for k in range(N, d-1, -1):
                p[k] -= p[k-d]
            self.assertEqual(p[1:2*d], [0]*min(2*d-1, N))

    def test_382(self):
        for n in range(3, 7):
            for p in combinations_with_replacement(range(-3, 4), n):
                if sum(p) != 0:
                    continue
                s = sum(1/(n-1+sqrt((n-1)**2+4*n*2**i)) for i in p)
                self.assertLessEqual(s, 0.5+1e-10)
                self.assertEqual(abs(s-0.5) < 1e-10, p[-1] == 0)

    def test_388(self):
        for k in range(1, 6):
            last = F(1)
            for n in range(10):
                s = sum(F(1, prod((k-1)*x+1 for x in xs)) for xs in parts(n, k))
                self.assertLessEqual(s, last)
                self.assertEqual(s == 1, k == 1 or n <= 1)
                last = s

    def test_393(self):
        def value(a, k):
            n = len(a)
            return sum(x/sqrt(sum(a[(i+j) % n]**2 for j in range(k+1)))
                       for i, x in enumerate(a))
        for k in range(1, 5):
            for n in (4*k, 4*k+1, 5*k+1):
                u = [i % 5 + 1 for i in range(n)]
                self.assertLess(value(u, k), n-k)
                if n > 4*k:
                    v = u.copy()
                    v.remove(max(v))
                    self.assertLess(value(u, k), 1+value(v, k))
                self.assertAlmostEqual(value([1e-5**i for i in range(n)], k), n-k, places=6)

    def test_397(self):
        for n in range(1, 20):
            t = pi/(n+2)
            b = [1/(sin(i*t)*sin((i+1)*t)) for i in range(1, n+1)]
            p = [sin((i+2)*t)/(2*cos(t)*sin((i+1)*t)) for i in range(n+1)]
            for j, x in enumerate(b):
                self.assertAlmostEqual(p[j]-p[j+1], x/sum(b))
            f = sum(b)*prod(x+y for x, y in zip(b, b[1:]))/prod(b)
            self.assertAlmostEqual(f/(2*cos(t))**(n+2), 1)

    def test_399(self):
        for n in range(1, 14):
            for i, j in product(range(n+1), repeat=2):
                a, b = [[F(comb(k, r), comb(n, r)) for k in range(n+1)] for r in (i, j)]
                val = sum(x*y for x, y in zip(a[:-1], b[:-1]))/n-sum(a)*sum(b)/(n*n)
                self.assertLess(val, F(4, 45) if i*j else 0)
