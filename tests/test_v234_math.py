"""Independent finite checks of the three arguments in follow-up 05."""
from fractions import Fraction as F
from itertools import product
from math import gcd, comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from olympiad_kb.followup05 import cyclic_dimension, legendre_invariants


def rank(rows, p):
    basis = {}
    for row in rows:
        for j, x in enumerate(row):
            if not x % p:
                continue
            if j not in basis:
                basis[j] = [v*pow(x, -1, p) % p for v in row]
                break
            # Update in place so the row iterator sees the new entries.
            for k in range(j, len(row)):
                row[k] = (row[k] - x*basis[j][k]) % p
    return len(basis)


class FollowupTests(unittest.TestCase):
    def test_direct_cyclic_system(self):
        for n in range(2, 9):
            for m in range(1, 2*n+2):
                if gcd(n, m) != 1:
                    continue
                for h, b, p, c in product({1, n-1}, range(n), (2, 3, 5, 7), (0, 1, -1)):
                    rows = []
                    for x in range(n):
                        row = [-c]*n
                        row[(m*x+b) % n] += 1
                        for j in range(m):
                            row[(x+j*h) % n] -= 1
                        rows.append(row)
                    self.assertEqual(cyclic_dimension(n, m, h, b, c, p),
                                     n-rank(rows, p), (n,m,h,b,c,p))

    def test_legendre_direct(self):
        # Ordinary Legendre recurrence, independent of the generating function.
        polys = [[F(1)], [F(0), F(1)]]
        for n in range(1, 16):
            a = [0]+polys[-1]
            b = polys[-2]+[0,0]
            polys.append([((2*n+1)*u-n*v)/F(n+1) for u,v in zip(a,b)])
        for n, row in enumerate(polys):
            for k in range(n%2, n+1, 2):
                factor = F(1)
                for i in range((n-k)//2):
                    factor *= F(-2*k-1-2*i, 2*(i+1))
                self.assertEqual(row[k], F(comb(2*k,k),2**k)*factor)
        for r, parity, p, power in product(range(1,5), (0,1), (3,5,7), (1,2)):
            mod = p**power
            if mod**r > 12000:
                continue
            idx = range(parity, 2*r, 2)
            def residue(value):
                return value.numerator*pow(value.denominator,-1,mod)%mod
            matrix = [[residue(polys[n][k]) if k <= n else 0 for n in idx] for k in idx]
            _, rk, loss = legendre_invariants(r, parity, p, power)
            self.assertEqual(rank([line[:] for line in matrix],p),rk)
            total = sum(all(sum(x*y for x,y in zip(row,v))%mod==0 for row in matrix)
                        for v in product(range(mod),repeat=r))
            self.assertEqual(total,p**loss)
        self.assertEqual(legendre_invariants(4,0,3,2),([0,1,0,1],2,2))

    def test_corner_refinement(self):
        for p, alpha in product((2,3,5,7), (1,2)):
            rho = F(1,p**alpha)
            D = [None]+[1-rho+rho/n for n in range(1,p+1)]
            for n in range(p+1, 1001):
                a,b = divmod(n,p)
                D.append(1-rho+rho/((p-b)/D[a]+b/D[a+1]))
            steps = [1/D[n+1]-1/D[n] for n in range(1,1000)]
            for n in range(2,1000):
                ratio = steps[n-2]/steps[n-1]
                self.assertGreater(ratio,1)
                if p*n<1000:
                    self.assertGreater(steps[p*n-2]/steps[p*n-1],ratio)
                if n>=p:
                    a,b = divmod(n,p)
                    E = b*D[a]+(p-b)*D[a+1]
                    G = E+D[a]-D[a+1]
                    expected = rho*D[a]*D[a+1]*(D[a]-D[a+1])/(E*G)
                    self.assertEqual(D[n]-D[n+1],expected)
