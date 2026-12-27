"""Independent finite checks for Algebra 100, batch v2.36."""
from fractions import Fraction as F
from itertools import product, combinations, combinations_with_replacement
from math import prod, cos, sin, pi, e, sqrt
import unittest


class Mid236(unittest.TestCase):
    def test_015_extreme_direction(self):
        def dg(t):
            return 4*t/(1-t*t)**2
        for n in range(2,7):
            for x in combinations_with_replacement(range(1,6),n):
                y=[F(v,sum(x)) for v in x]
                a,b=y[0],y[-1]
                delta=sum(2/(1-(u-v)**2) for u,v in combinations(y,2))
                gap=sum(1/v for v in y)/n+n*(n-2)-delta
                self.assertGreaterEqual(gap,0)
                self.assertEqual(gap==0,n==2 or a==b)
                direction=2*dg(b-a)+sum(dg(b-t)+dg(t-a) for t in y[1:-1])
                self.assertLessEqual(direction,(a**-2-b**-2)/n)

    def test_019_sorted_layers(self):
        for m,n in ((2,3),(3,2),(3,3),(4,3)):
            for xs in combinations_with_replacement(range(5),n*m):
                columns=[prod(xs[i::n]) for i in range(n)]
                self.assertLessEqual(sum(columns)*m**m*n**(m-1),sum(xs)**m)
                if xs[0]>0:
                    self.assertGreaterEqual(columns[0]*xs[-1],columns[-1]*xs[0])

    def test_023_convolution(self):
        for n in range(1,10):
            values=[F(1,(n-1)*j+1) for j in range(13)]
            out=[1]+[0]*12
            for _ in range(n):
                out=[sum(values[j]*out[i-j] for j in range(i+1)) for i in range(13)]
            for k,c in enumerate(out):
                self.assertLessEqual(c,1)
                self.assertEqual(c==1,n==1 or k<=1)

    def test_024_tail_kernel(self):
        for m in range(2,16):
            self.assertEqual(sum(j**3 for j in range(1,m+1)),(m*(m+1)//2)**2)
            weights=[F((j+1)**j,j**(j-1)) for j in range(1,m+1)]
            self.assertEqual(prod(weights),(m+1)**m)
            for raw in ([1]*m,[0]*(m-1)+[3],list(range(m)),list(reversed(range(m)))):
                scale=(2/(m*(m+1)*sum(v**1.2 for v in raw)))**(5/6)
                x=[v*scale for v in raw]
                tails=[sum(x[j:]) for j in range(m)]
                norm=sum(y*y for y in tails)
                self.assertAlmostEqual(norm,sum((1+min(i,j))*x[i]*x[j] for i,j in product(range(m),repeat=2)))
                self.assertLessEqual(norm,2/(m*(m+1))+1e-13)
                self.assertLess(sum(prod(tails[:j])**(2/j) for j in range(1,m+1)),e*norm)

    def test_026_three_samples(self):
        for a in (-4,1,3):
            for t in (0.11,0.23,0.45):
                d=(3*a-2*cos(2*t)-sin(5*t))/cos(8*t)
                def f(x):
                    return a+2*cos(2*x)+sin(5*x)+d*cos(8*x)
                values=[f(t+j*2*pi/3) for j in range(3)]
                self.assertAlmostEqual(values[0],4*a)
                self.assertAlmostEqual(sum(values),3*a)
                self.assertLess(min(values),0)

    def test_032_prefix_maximum(self):
        def decompositions(target,m,prev=1):
            if m==1:
                if target.numerator==1 and target.denominator>=prev:
                    yield [target.denominator]
                return
            for x in range(max(prev,int(1/target)+1),int(m/target)+1):
                for tail in decompositions(target-F(1,x),m-1,x):
                    yield [x]+tail
        for m,n in ((3,1),(3,2),(3,3),(4,1),(4,2),(5,1)):
            u=n
            for _ in range(m-1):
                u*=u+1
            solutions=list(decompositions(F(1,n),m))
            self.assertEqual(max(x[-1] for x in solutions),u)
            for sol in solutions:
                v=n
                remainder=F(1,n)
                for x in sol[:-1]:
                    remainder-=F(1,x)
                    v*=v+1
                    self.assertGreaterEqual(remainder,F(1,v))

    def test_034_fixed_length(self):
        for n in range(4,100,8):
            sums={a:sum(i**a for i in range(1,n+1)) for a in range(1,20)}
            for a,s in sums.items():
                self.assertEqual(s&-s,2 if a==1 or a%2==0 else 4)
            self.assertEqual([(a,b,c) for a,b,c in product(range(1,10),range(2,6),sums)
                              if sums[a]**b==sums[c]],[(1,2,3)])

    def test_047_monotone_quadratic(self):
        x,y=F(0),F(1)
        last=F(2)
        for n in range(2,200):
            a=F(n+1,n)
            x,y=y,a*y-x
            energy=(x*x+y*y-a*x*y)/(2-a)
            self.assertLessEqual(energy,last)
            self.assertLessEqual(x*x,F(8*n,3*n+1))
            last=energy

    def test_048_norm(self):
        for q in range(2,25):
            if q in (8,):
                continue
            t=q**(1/3)
            for n in range(1,90):
                a,b=round(n*t),round(n*t*t)
                norm=b**3+q*a**3+q*q*n**3-3*a*b*n*q
                self.assertGreaterEqual(norm,1)
                self.assertGreaterEqual(abs(a-n*t)+abs(b-n*t*t),1/(2*t*t*sqrt(n)))
