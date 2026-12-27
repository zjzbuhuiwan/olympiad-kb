"""Independent finite checks for the six Algebra 100 derivations."""
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from math import comb, factorial, log
import unittest


class LateAlgebra235(unittest.TestCase):
    def test_068_discrete_orthogonality(self):
        for n in range(1, 7):
            for k in (1, 3, 5):
                m = n+k+1
                def u(s):
                    return (-1)**n*factorial(n)**2*comb(s,n)*comb(m+n-1-s,n)
                q = [F(factorial(n),factorial(2*n))*sum(
                    (-1)**(n-j)*comb(n,j)*u(t+j) for j in range(n+1)) for t in range(m)]
                for r in range(n):
                    self.assertEqual(sum(t**r*v for t,v in enumerate(q)),0)
                self.assertEqual(sum(v*v for v in q),
                                 F(factorial(n)**4,factorial(2*n))*comb(m+n,2*n+1))

    def test_070_prefix_remainder(self):
        for a in product((1,3,7), repeat=5):
            s = t = u = rem = 0
            for k,v in enumerate(a,1):
                s += v
                t += F(k*k*v,s*s)
                u += F(k,s)
                if k>1:
                    rem += F(1,s-v)*(k-1-F(k*(s-v),s))**2
                self.assertEqual(2*u-t-F(k*k,s),rem)
            self.assertLess(t,4*sum(F(1,v) for v in a))

    def test_079_normalized_power_gap(self):
        for x in product((-3,-1,0,2), repeat=3):
            mu = F(sum(x),3)
            def gap(k):
                return F(sum(v**k for v in x),3)-mu**k
            for m in range(1,5):
                diff = gap(2*m)*gap(2*m+2)-(1-F(1,m*(2*m+1)))*gap(2*m+1)**2
                self.assertGreaterEqual(diff,0)
                self.assertEqual(diff==0,len(set(x))==1)

    def test_081_equal_product(self):
        def coeff(a):
            x,y,z=a
            return sum(a),x*y+y*z+z*x,x*y*z
        cases = list(combinations_with_replacement(range(1,10),3))
        count = 0
        for a,y in product(cases,repeat=2):
            b,c,d = coeff(a)
            e,f,g = coeff(y)
            if d==g and b<=e and c<=f and a!=y:
                count += 1
                self.assertGreater(sum(log(t)**2 for t in y),sum(log(t)**2 for t in a))
        self.assertGreater(count,0)

    def test_085_triangular_average_and_prime_sharpness(self):
        for n in range(1,10):
            N = n+1
            def g(t):
                s = t%1
                return s*(1-s)
            for den in range(1,14):
                for num in range(-3,den):
                    v = 2*sum((N-k)*g(F(k*num,den)) for k in range(1,N))
                    self.assertLessEqual(v,F(N*N-1,6))
            if N in (2,3,5,7):
                for k in range(1,N):
                    self.assertEqual(sum(g(F(i*k,N)) for i in range(1,N)), F(N*N-1,6*N))

    def test_088_weighted_walk(self):
        for b in (-3,0,1,2):
            p = {0:1}
            c,d = 0,1
            for n in range(1,26):
                p = {j:p.get(j-1,0)+b*p.get(j,0)+p.get(j+1,0) for j in range(-n,n+1)}
                self.assertEqual((n+1)*p[1], n*b*c+2*n*d)
                self.assertEqual(p[0],b*d+2*c)
                c,d = p[1],p[0]
