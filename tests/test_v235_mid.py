"""Independent checks for the middle section of Algebra 100."""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, log
import unittest


def C(n,k):
    return comb(n,k)


class AlgebraMiddle(unittest.TestCase):
    def test_027_middle_moments(self):
        for n in range(1,13):
            self.assertLessEqual(16**n,4*n*C(2*n,n)**2)
            for d in range(2*n):
                self.assertEqual(sum((-1)**i*C(2*n,i)*i**d for i in range(2*n+1)),0)

    def test_028_three_columns(self):
        for n in range(1,10):
            for ijk in combinations(range(n+3),3):
                i,j,k=(v-t for t,v in enumerate(ijk))
                value=n*n*sum(C(r,i)*C(r,j)*C(r,k) for r in range(n))
                value-=C(n+1,i+1)*C(n+1,j+1)*C(n+1,k+1)
                self.assertLessEqual(8*value,n**3*C(n,i)*C(n,j)*C(n,k))
        for t in range(3,200):
            self.assertEqual(t**4-10*t**3+216*t-432,(t-6)**2*(t*t+2*t-12))

    def test_030_quadratic_factor(self):
        # f=x^j (x-a)(x-b). Check real-rootedness after binomial multiplication.
        for n in range(3,15):
            for j in range(1,n-1):
                for a,b in product(range(-3,4),repeat=2):
                    A,B,D=C(n,j+2),-(a+b)*C(n,j+1),a*b*C(n,j)
                    self.assertGreaterEqual(B*B-4*A*D,0)

    def test_033_integer_solution_count(self):
        for c,b,a in combinations(range(1,9),3):
            coeff=(a,b,c)
            found=set()
            for i,j,k in permutations(range(3)):
                for t in range(1,2*coeff[i]+1):
                    x=coeff[i]+t
                    L=F(x*coeff[j],t)
                    self.assertLessEqual(int(2*L)-int(L),L+F(1,2))
                    for y in range(int(L)+1,int(2*L)+1):
                        z=coeff[k]/(F(t,x)-F(coeff[j],y))
                        if z.denominator==1:
                            row=[0]*3
                            row[i],row[j],row[k]=x,y,int(z)
                            found.add(tuple(row))
            self.assertLessEqual(len(found),6*a*b*c*(3+log(2*a)))

    def test_049_chebyshev(self):
        for n in range(2,12):
            for l in range(n+1):
                x=F(2*l,n-1)-1
                prev,term=1,x
                for k in range(1,n):
                    if l<n:
                        self.assertLessEqual(abs(term),1)
                    else:
                        self.assertGreater(term,1+F(2*k*k,n))
                    prev,term=term,2*x*term-prev

    def test_051_cross_terms(self):
        for xs in combinations(range(-4,5),5):
            u=[sum(F(1,x-y) for y in xs if y!=x) for x in xs]
            A=sum((x-y)**2 for x,y in combinations(xs,2))
            B=sum(F(1,(x-y)**2) for x,y in combinations(xs,2))
            self.assertEqual(sum(x*y for x,y in zip(xs,u)),10)
            self.assertEqual(sum(x*x for x in u),2*B)
            self.assertGreaterEqual((A+B)**2,1000)

    def test_055_recurrence_periods(self):
        mat=[[1,0,0],[0,1,0],[0,0,1]]
        for _ in range(13):
            mat=mat[1:]+[[sum(row) for row in zip(*mat)]]
        self.assertEqual(mat,[[274,423,504],[504,778,927],[927,1431,1705]])
        v=(0,1,1)
        mod=13*3**8
        for t in range(13*3**7+1):
            if t in (39,13*3**7):
                self.assertEqual(v[0]%t,0)
            if t==168:
                self.assertEqual(tuple(x%13 for x in v),(0,1,1))
            v=v[1:]+(sum(v)%mod,)
