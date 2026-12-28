"""Exact finite checks complement the written proofs for volume 1."""
from fractions import Fraction as F
from itertools import product
from math import prod
import unittest


class FirstVolume(unittest.TestCase):
    def test_013_repeated_indices(self):
        for n in range(1, 6):
            for a in product(range(1, n+2), repeat=n):
                bound = n * max((i*x)**2 for i, x in enumerate(a, 1))
                total = sum(a[(x-1) % n]**2 for x in a)
                self.assertLessEqual(total, bound)
                if a == (n+1,) + (1,)*(n-1):
                    self.assertEqual(total, bound)

    def test_026_merge(self):
        def f(t):
            return t*t/(2+t*t)
        for i in range(25):
            for j in range(25-i):
                a, b = F(i, 12), F(j, 12)
                s, p = a+b, a*b
                loss = f(s)-f(a)-f(b)
                self.assertEqual(loss*(s*s+2)*(a*a+2)*(b*b+2), p*(8-(s*s+4)*p))
                self.assertGreaterEqual(loss, 0)
                self.assertEqual(loss == 0, p == 0 or a == b == 1)

    def test_027_nonpositive(self):
        def f(t):
            return t*t-t+1
        for n in range(1, 5):
            for xs in product((-2, -1, 0, F(1, 2), 1, 2), repeat=n):
                if min(xs) <= 0:
                    self.assertLessEqual(f(prod(xs)), F(4, 3)**(n-1)*prod(map(f, xs)))
            self.assertEqual(F(4, 3)**(n-1)*f(F(1, 2))**(n-1), f(0))

    def test_035_parity_and_attainment(self):
        for n in range(2, 90):
            h = (n+1)//2
            upper = [a*(a+n)*min(F(n, 2), n-a)**2 for a in range(n+1)]
            t = F(n-h, n)
            self.assertEqual(max(upper), h*(h+n)*(n*t)*n*min(t, 1-t))
            if n % 2:
                m = n//2
                self.assertEqual(upper[h]-upper[m], F(m*(4*m*m+m-1), 4))

    def test_043_equality(self):
        for xs in product((F(1, 3), F(1, 2), F(1), F(3)), repeat=4):
            pairs = list(zip(xs, xs[1:]+xs[:1]))
            val = sum(x+abs(x-1)/y for x, y in pairs)
            self.assertGreaterEqual(val, 4)
            self.assertEqual(val == 4, all(x == 1 or (x < 1 and y == 1) for x, y in pairs))

    def test_046_eliminate_phase(self):
        for x, y, u, v in product(range(-3, 4), repeat=4):
            z, w = complex(x, y), complex(u, v)
            t = -z-w
            def sq(a):
                return int((a*a.conjugate()).real)
            a, b, c = map(sq, (z, w, t))
            lhs = 16*sq(z*w+w*t+t*z)+sq(z*w*t)
            self.assertEqual(lhs, 16*(a*a+b*b+c*c-a*b-b*c-c*a)+a*b*c)
            if max(a, b, c) < 16:
                self.assertLess(lhs, 16**3)

    def test_049_two_extreme_ratios(self):
        for xs in product(range(1, 7), repeat=4):
            ratios = [F(a, b) for a, b in zip(xs, xs[1:]+xs[:1])]
            gap = sum(ratios)-4
            if gap <= F(1, 2):
                tv = sum(abs(x-1) for x in ratios)
                self.assertGreaterEqual(tv, 3*gap)
                self.assertEqual(tv == 3*gap, gap == 0 or sorted(ratios) == [F(1, 2), 1, 1, 2])

    def test_050_other_branch(self):
        for n in range(2, 20):
            for j in range(1, 11):
                g = F(j, 10)
                self.assertEqual((n-(n-1)*g)**2-n*(n-1)*(1-g)**2, n-(n-1)*g*g)
                lam = n/g
                t2 = 1-(n/lam)**n
                self.assertTrue(0 <= t2 < 1)
                self.assertEqual(1-t2, g**n)
                self.assertEqual(n-lam*g, 0)
