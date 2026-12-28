"""Local algebra, witnesses and boundary regressions for Wang volume IV."""
import unittest
from fractions import Fraction as F
from itertools import product, combinations, combinations_with_replacement
from math import comb, prod, pi, cos, sin, sqrt, log
from cmath import exp


class WangFourth239(unittest.TestCase):
    def test_302(self):
        for n in (91, 101, 2048):
            t = n**(1/3)
            terms = [t*t+4-(x-t)**2 for x in range(2, n+2)]
            self.assertLess(sum(x > 0 for x in terms), 2*t)
            self.assertGreater(4*t**3, sum(max(x, 0) for x in terms))
            self.assertLess(4*n**3+sum(x*x for x in range(3, n+2)), 8*n**3)
            self.assertGreater(2*sum(range(3, n+2)), n*n)

    def test_316(self):
        for n in range(3, 30):
            s = sin(pi/n)
            c = (3-4*s*s)/(4*s)
            if n == 3:
                self.assertAlmostEqual(c, 0)
                continue
            for r in range(1, n):
                b = [cos(2*pi*r*j/n) for j in range(n)]
                d = [b[j]-b[(j+3) % n] for j in range(n)]
                h = 2*abs(sin(3*pi*r/n))
                a = [x/h if h > 1e-10 else 0 for x in d]
                lhs = sum(x*y for x, y in zip(a, d))
                rhs = c*sum((v[j]-v[j-1])**2 for v in (a, b) for j in range(n))
                self.assertLessEqual(lhs, rhs+1e-8)
                self.assertEqual(abs(lhs-rhs) < 1e-8, r in (1, n-1))

    def test_317(self):
        tail = F(0)
        prev = 0
        for k in range(1, 80):
            x = k*(k+1)*(k+2)*(k+3)
            self.assertEqual((x*x-prev*prev)*(k+3)**2, 8*(k+1)*x*x)
            tail += F(8*(k+1)*(k+3), 9*x)-F(k*k+3*k+3, x)
            self.assertEqual(tail, F(k**3, 9*x))
            prev = x

    def test_318(self):
        for n in (1, 2, 3):
            vs = [x for x in product(range(1, 6), repeat=n) if sum(t*t for t in x) <= 25]
            for a, b in product(vs, repeat=2):
                t = 25-sum(x*y+5*abs(x-y) for x, y in zip(a, b))
                lhs = prod(125-sum(x**3 for x in v) for v in (a, b))
                self.assertGreaterEqual(lhs, t**3)
                self.assertEqual(lhs == t**3, 5 in a+b)

    def test_323(self):
        tight = set()
        for x in combinations_with_replacement(range(-5, 10), 5):
            if sum(x) != 15 or not x[2] <= 3 <= x[3] or x[0] == x[4]:
                continue
            margin = sum(t**4 for t in x)-405-42*(sum(t*t for t in x)-45)
            self.assertGreaterEqual(margin, 0)
            if not margin:
                tight.add(x)
        self.assertEqual(tight, {(-1, 3, 3, 5, 5)})

    def test_333(self):
        candidates = set()
        for a, b in product(range(-2, 3), repeat=2):
            d = (4-a*a)*(4-b*b)
            if int(sqrt(d))**2 != d:
                candidates.add((a*b, d))
        self.assertEqual(candidates, {(0, 12)})
        self.assertAlmostEqual(cos(2*pi/6), 0.5)
        self.assertAlmostEqual(cos(3*pi/6), 0)

    def test_336(self):
        for n in range(1, 6):
            for xs in combinations_with_replacement(range(1, 6), n):
                s = sum(xs)
                lhs = sum(F(1, n*x) for x in xs)+F(n*(n-2), s)
                rhs = sum(F(1, s+x-y)+F(1, s+y-x) for x, y in combinations(xs, 2))
                self.assertGreaterEqual(lhs, rhs)
                self.assertEqual(lhs == rhs, n <= 2 or xs[0] == xs[-1])

    def test_340(self):
        for points in combinations_with_replacement((0, 1, -1, 1j, -1j, 2+1j, 1-2j), 4):
            total = sum(round(abs(z)**2) for z in points)
            value = prod(round(abs(a-b)**2) for a, b in combinations(points, 2))
            self.assertLessEqual(16*value, total**6)
            if total and 16*value == total**6:
                self.assertEqual(set(points), {1, -1, 1j, -1j})

    def test_348(self):
        for k in range(1, 5):
            L = 2**k
            for xs in product((1, sqrt(L), L), repeat=5):
                s = 0
                val = 0
                for x in xs:
                    s += x*x
                    val += x/sqrt(s)
                self.assertLess(val*val, (4+2*k*log(2))*len(xs))

    def test_353(self):
        subtotal = F(1)
        for k in range(2, 100):
            d2 = F(4, (k+1)**2)*F(k-1, k+1)**(k-1)
            self.assertLessEqual(d2, F(4, 3*(k+1)**2))
            subtotal += d2
            self.assertLess(subtotal, 2*(pi*pi-3)/9)
            N = 2*k+3
            self.assertAlmostEqual(sum(1/sin(j*pi/N)**2 for j in range(1, (N+1)//2)),
                                   (N*N-1)/6)

    def test_359(self):
        for K in range(1, 7):
            seq = [F(-1)]
            for n in range(1, 13):
                coeff = [F(1, i+1) for i in range(n+1)]
                for _ in range(K):
                    coeff = [sum(seq[j]*coeff[i-j] for j in range(min(i+1, n)))
                             for i in range(n+1)]
                seq.append(coeff[n]*F((-1)**K, K))
                self.assertGreater(seq[n], 0)
            self.assertEqual(seq[1], F(1, 2*K))

    def test_360(self):
        for n in range(1, 8):
            r = tuple(2**(2**i) for i in range(n))
            bound = 2-F(1, prod(r))
            self.assertEqual(prod(F(a+1, a) for a in r), bound)
            if n < 5:
                for xs in combinations_with_replacement(range(2, 19), n):
                    val = prod(F(a+1, a) for a in xs)
                    if val < 2:
                        self.assertLessEqual(val, bound)
                        self.assertEqual(val == bound, xs == r)

    def test_366(self):
        for n in range(1, 7):
            for xs in combinations(map(F, ('1/3', '1/2', '3/4', '1', '4/3', '2', '3')), n):
                s = sum(((1-a*b)/(a-b))**2 for a, b in combinations(xs, 2))
                self.assertGreaterEqual(2*s, n*(n-2))
                self.assertEqual(2*s == n*(n-2), n == 2 and prod(xs) == 1)

    def test_369(self):
        for p in (3, 5, 7, 11, 17, 23, 29, 41):
            squares = {j*j % p for j in range(1, p)}
            def value(j):
                return sum((1 if k in squares else -1)*exp(2j*pi*j*k/p) for k in range(1, p))
            self.assertEqual(value(0), 0)
            values = [exp(-1j*pi*j)*value(j)/value(1) for j in range(1, p)]
            self.assertTrue(all(abs(z.imag) < 1e-9 for z in values))
            self.assertEqual(sum(a.real*b.real < 0 for a, b in zip(values, values[1:])),
                             (p-3)//2)

    def test_371(self):
        c = [0]
        levels = [r for r in range(24) for _ in range(r+1)]
        for n in range(1, 301):
            c.append(min(c[m-1]+max(1, m-1)+(n-m)*(n-m+1)//2 for m in range(1, n+1)))
            self.assertEqual(c[n], 1+sum(levels[:n]))
            if n <= 7:
                brute = min(sum(j-v for j, v in enumerate(g))
                            for g in product(*(range(max(1, i)) for i in range(n+1)))
                            if all(v+g[v] <= j for j, v in enumerate(g)))
                self.assertEqual(c[n], brute)
        self.assertEqual(c[-1]+301**2-300*301//2, 50052)

    def test_374(self):
        for a in combinations_with_replacement((0, 1, 4, 9), 4):
            if a[0] == a[-1]:
                continue
            h = sum((sqrt(x)-sqrt(y))**2 for x, y in combinations(a, 2))
            for w in product((0, 1, 2), repeat=4):
                s = sum(w)
                if not s:
                    continue
                av = sum(x*y for x, y in zip(a, w))/s
                geo = prod(x**(y/s) for x, y in zip(a, w) if y)
                self.assertGreaterEqual(av-geo+1e-10, min(w)*h/(3*s))
                self.assertLessEqual(av-geo-1e-10, max(w)*h/s)
                if abs(av-geo-max(w)*h/s) < 1e-10:
                    self.assertEqual(a[0], 0)
                    self.assertEqual(len(set(a[1:])), 1)
                    self.assertTrue(all(q == max(w) for q in w[1:]))

    def test_380(self):
        for n in range(4, 28):
            for t in range(2, n//2+1):
                bound = (sin(t*pi/n)/sin(pi/n))**2
                for r in range(1, n):
                    actual = abs(sum(exp(2j*pi*r*h/n) for h in range(t)))**2
                    self.assertLessEqual(actual, bound+1e-9)
                    self.assertEqual(abs(actual-bound) < 1e-9, r in (1, n-1))

    def test_387(self):
        for n in range(1, 5):
            intervals = [[range(l, r+1) for l in range(i+1) for r in range(i, n)]
                         for i in range(n)]
            for row in product(*intervals):
                s = sum(sum(F(1, len(I)) for I in row if j in I)**2 for j in range(n))
                self.assertLessEqual(s, 6*n-4*sum(F(1, len(I)) for I in row))

    def test_392(self):
        def compose(a, b):
            return (a[0]+a[1]*b[0], a[1]*b[1])
        for p in product((F(0), F(1, 2), F(1, 3), F(1), F(2), F(3)), repeat=2):
            q = compose(p, p)
            if all(x.denominator == 1 for x in q+compose(p, q)):
                self.assertTrue(all(x.denominator == 1 for x in p))
        # P=2X²+1/2 has integral second iterate but nonintegral third iterate.
        self.assertEqual((2*F(1, 2)**2+F(1, 2), 4*F(1, 2)*2, 2*2**2), (1, 4, 8))
        self.assertEqual(2*1**2+F(1, 2), F(5, 2))

    def test_395(self):
        for n in range(1, 8):
            for powers in combinations_with_replacement(range(-3, 4), n):
                if sum(powers) != 0:
                    continue
                y = [F(2)**(i*r) for i, r in enumerate(powers, 1)]
                diff = sum(t-1/t for t in y)
                self.assertGreaterEqual(diff, 0)
                self.assertEqual(diff == 0, not any(powers))

    def test_398(self):
        for n in range(1, 25):
            for j in range(1, 60):
                t = pi*j/120
                f = 1+sum(cos(2*k*t)/k for k in range(1, n+1))
                self.assertGreater(f, 0)
                if n >= 3:
                    bound = 1/4+2*cos(t)**2/3+sin((2*n+1)*t)/(2*n*sin(t))
                    self.assertGreaterEqual(f+1e-10, bound)
                    self.assertGreater(bound, 0)
