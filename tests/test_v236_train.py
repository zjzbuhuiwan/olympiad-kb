"""Exact checks for five lecture 24 training inequalities."""
from fractions import Fraction as F
from itertools import product
from math import prod
import unittest


def rotations(xs):
    return [xs[i:]+xs[:i] for i in range(len(xs))]


class TrainingIdentities(unittest.TestCase):
    def test_131_order_and_schur(self):
        for xs in product(range(1, 6), repeat=3):
            cyc = rotations(tuple(F(x, sum(xs)) for x in xs))
            q, r = sum(a*b for a,b,c in cyc), prod(cyc[0])
            k = 1+r
            u = lambda x: x/(k+x*x)
            lhs = sum(1/(b*c+a+1/a) for a,b,c in cyc)
            diff = sum((a*a-b*b)*(u(a)-u(b)) for a,b,c in cyc)
            self.assertEqual(diff, 3-lhs*(3*k+sum(a*a for a in cyc[0])))
            self.assertGreaterEqual(diff, 0)
            self.assertLessEqual(lhs, 9/(11-2*q))
            self.assertEqual(lhs == F(27,31), len(set(xs)) == 1)

    def test_133_diagonal_and_boundary(self):
        for xs in product(map(F,[0,F(1,3),1,2,5]),repeat=3):
            t = xs[0]
            self.assertEqual(2*(1+t*t)**3-(1+t)**3*(1+t**3),
                             (t-1)**4*(t*t+t+1))
            lhs = prod((1+x*x)/(1+x) for x in xs)
            self.assertGreaterEqual(8*lhs**3,prod(1+x**3 for x in xs))
            self.assertGreaterEqual(lhs,(1+prod(xs))/2)
            self.assertEqual(2*lhs == 1+prod(xs), xs == (1,1,1))
        self.assertLess(F(5,3)**4,F(17,2))

    def test_138_cross_coefficient(self):
        for xs in product(map(F,[F(1,7),1,2,13]),repeat=4):
            a,b,c,d = xs
            s,u,v = sum(xs),a-c,b-d
            lhs = sum((x-y)*(x-z)/(x+y+z) for x,y,z,w in rotations(xs))
            coef = (b+d)/(s*(b+d)+a*c)-(a+c)/(s*(a+c)+b*d)
            self.assertLess(abs(coef)*s,1)
            self.assertEqual(2*lhs, u*u*(1/(s-d)+1/(s-b))
                             +v*v*(1/(s-a)+1/(s-c))+3*u*v*coef)
            self.assertGreaterEqual(4*s*lhs, u*u+v*v)
            self.assertEqual(lhs == 0, a == c and b == d)

    def test_148_reciprocals(self):
        for xs in product(range(1,6),repeat=3):
            abc = tuple(F(x,sum(xs)) for x in xs)
            cyc = rotations(tuple(1/a for a in abc))
            s,q,r = sum(cyc[0]),sum(x*y for x,y,z in cyc),prod(cyc[0])
            self.assertEqual(q,r)
            lhs = sum(a*a*b*b/(c**3*(a*a-a*b+b*b)) for a,b,c in rotations(abc))
            self.assertEqual(lhs,sum(z**3/(x*x-x*y+y*y) for x,y,z in cyc))
            self.assertEqual((s*s-2*q)**2-s*(s*q-6*r),
                             sum(x*x*(x-y)*(x-z) for x,y,z in cyc))
            self.assertGreaterEqual(lhs,s)
            self.assertEqual(lhs == 3*q/s,len(set(xs)) == 1)

    def test_196_square_root_budget(self):
        for k in range(5):
            for vs in product([F(1,5),F(1),F(3)],repeat=k):
                for scale in (1,2):
                    roots = vs + (F(scale,prod(vs)),)
                    bs = [v*v for v in roots]
                    n,B = len(bs),sum(bs)
                    for b in bs:
                        a = 1/b
                        self.assertEqual(a**4+3-(a+1)**2,(a-1)**2*(a*a+2*a+2))
                    self.assertLessEqual(sum((v-1)**2 for v in roots),B-n)
                    upper = sum(1/(1+b) for b in bs)
                    self.assertLessEqual(upper,(n+B)/4)
                    self.assertEqual(upper == B/2, all(b==1 for b in bs))
