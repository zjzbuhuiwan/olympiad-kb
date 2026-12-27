import cmath
from fractions import Fraction as F
from itertools import product
from math import comb, factorial, sqrt, ceil, pi
import unittest


class Early235Tests(unittest.TestCase):
    def test_002(self):
        for a,b,c,d in product(range(-3,4),repeat=4):
            if a*d-b*c != 1:
                continue
            s,t = a*a+b*b+c*c+d*d, a*c+b*d
            self.assertEqual(s*s-4*t*t,4+(a*a+b*b-c*c-d*d)**2)
            for e,f in ((.5,.5),(.5,2),(3,.75)):
                gap=sqrt(e*e*s+e*t)+sqrt(f*f*s-f*t)-(e+f)*sqrt(2)
                self.assertGreaterEqual(gap,-1e-10)
                self.assertEqual(abs(gap)<1e-10,s==2)

    def test_008(self):
        for p in (3,5,7,11,13,17,19,23,29):
            roots={j*j%p for j in range(1,p)}
            chi=[0]+[1 if j in roots else -1 for j in range(1,p)]
            z=cmath.exp(2j*pi/p)
            w=[chi[k]*z**k for k in range(p)]
            self.assertAlmostEqual(abs(sum(w))**2,p)
            for a in range(p):
                self.assertAlmostEqual(abs(chi[a]*sum(w)-sum(chi[k]*z**(k*a) for k in range(p))),0)

    def test_010(self):
        # Hypergeometric intersection probabilities, averaged over the second size.
        for n in range(1,14):
            for i in range(1,n+1):
                for k in range(1,i+1):
                    weights=[F(comb(i-1,k-1)*comb(n-i,j-k),comb(n-1,j-1)) for j in range(k,n+1)]
                    self.assertEqual(sum(weights)/n,F(1,i))

    def test_011(self):
        u,v=F(0),F(4,3)
        for _ in range(70):
            w=3/v-u-v
            self.assertEqual((v+w)*(3-v*w),4)
            self.assertLess(abs(w-1),abs(v-1))
            self.assertLess((v-1)*(w-1),0)
            u,v=v,w

    def test_016(self):
        for n in range(1,35):
            m=ceil(2*sqrt(n))
            total=0
            for t in range(1,n+1):
                x=1-F(2*t,n)
                a,b=1,x
                for _ in range(1,m):
                    a,b=b,2*x*b-a
                value=((1-b)/(m*m*(1-x)))**2
                self.assertLessEqual(value,F(n*n,m**4*t*t))
                total+=value
            self.assertLess(total,1)

    def test_017(self):
        for n in range(1,18):
            nodes=[cmath.exp(1j*pi*(2*k+1)/n) for k in range(n)]
            self.assertAlmostEqual(sum(abs(1-v)**-2 for v in nodes),n*n/4)
            for z in (1,-1,1j,cmath.exp(.12j)):
                weights=[sum((z/v)**k for k in range(n))/n for v in nodes]
                self.assertAlmostEqual(sum(abs(w)**2 for w in weights),1)
                for k in range(n):
                    self.assertAlmostEqual(abs(sum(w*v**k for w,v in zip(weights,nodes))-z**k),0)

    def test_018(self):
        for n in range(2,51):
            lhs=sum(comb(n,i)*i**(n-i)*(n-i)**i for i in range(n+1))
            rhs=sum((-1)**k*comb(n,k)*factorial(k)*n**(n-k) for k in range(n+1))
            self.assertEqual(lhs,rhs)
            self.assertEqual(lhs,sum(comb(n,k)*factorial(k)*k*n**(n-k)//n for k in range(2,n+1,2)))
            self.assertLessEqual(2*lhs,n**n)
            self.assertEqual(2*lhs==n**n,n==2)
