"""Finite, independently evaluated certificates for the five v2.35 lecture derivations."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
import unittest


class Basic235Tests(unittest.TestCase):
    def test_169_schur_and_radical_certificates(self):
        for z,y,x in combinations_with_replacement(range(1,10),3):
            a,b,c = [F(3*v,x+y+z) for v in (x,y,z)]
            triples = [(a,b,c),(b,c,a),(c,a,b)]
            q = a*b+b*c+c*a
            P = (a+b)*(b+c)*(c+a)
            self.assertEqual(P,3*q-a*b*c)
            self.assertGreaterEqual(P,8*a*b*c)
            correction = c*(a-b)**2*(1+a+b-c)/((a+b*c)*(b+c*a)) + (c-a)*(c-b)/(c+a*b)
            right = sum(1/(u+v*w) for u,v,w in triples)
            self.assertEqual(2*q*(9/(2*q)-right),correction)
            self.assertGreaterEqual(correction,0)
            for u,v,w in triples:
                self.assertEqual(((u+v)*(u+w))**2-4*u*(v+w)*(u*u+v*w),(u-v)**2*(u-w)**2)
                self.assertGreaterEqual(1/(2*u*u*(u*u+v*w)),2*(v+w)**3/(u*P*P))
        # Independent rational choices for t in the last univariate step.
        for t in [F(i,10) for i in range(10,42)]:
            lhs = 8*t**6+1-9*t**5
            self.assertEqual(lhs,(t-1)*(8*t**5-sum(t**i for i in range(5))))
            self.assertGreaterEqual(lhs,3*t**4*(t-1))

    def test_182_vertex_regrouping_and_exact_local_gap(self):
        for n in range(2,7):
            pairs = list(combinations(range(n),2))
            for xs in combinations_with_replacement(range(1,5),n):
                sq = sum(x*x for x in xs)
                target = F(2*sq,n)*sum(F(1,xs[i]+xs[j]) for i,j in pairs)
                upper, delta = 0,0
                for i,j in pairs:
                    x,y = xs[i],xs[j]
                    g = F(x*x+y*y,x+y)
                    f4 = F((x*x+y*y)*(x*x-x*y+y*y),2)
                    self.assertEqual(g**4-f4,F((x*x+y*y)*(x-y)**4*(x*x+x*y+y*y),2*(x+y)**4))
                    self.assertGreaterEqual(g**4,f4)
                    upper += g
                    delta += F((x-y)**2*(x+y),n)*sum(F(1,(x+t)*(y+t))
                                                     for k,t in enumerate(xs) if k not in (i,j))
                self.assertEqual(target-upper,delta)
                self.assertGreaterEqual(delta,0)

    def test_189_exact_square_losses_and_domain(self):
        # 1-t=u^2 and 1+t=v^2 via rational points of u^2+v^2=2.
        for r in [F(k,10) for k in range(1,5)]:
            u=(1-2*r-r*r)/(1+r*r)
            v=(1+2*r-r*r)/(1+r*r)
            t=1-u*u
            self.assertEqual(v*v,1+t)
            for a,b in [(F(1),F(1,2)),(F(2,3),F(1,5)),(F(5),F(2))]:
                c2=(a+b**3)/(a-b)
                gap=(a+b)**2*c2/4-t*(a*u+b*b*v)**2
                self.assertEqual(gap,c2*(a+b-2*(a-b)*t)**2/4+t*a*b*(v-b*u)**2)
                self.assertGreater(gap,0)
        for b in range(2,10):
            a=F(b*(3*b*b-1),b*b-3)
            t=F(b*b-1,b*b+1)
            self.assertGreater(a,1)
            self.assertEqual((a+b**3)/(a-b),F(b*b-1,2))
            self.assertEqual(a+b,2*(a-b)*t)
            self.assertEqual(1+t,b*b*(1-t))

    def test_221_triangle_linearization(self):
        for x,y,z in combinations_with_replacement(range(1,11),3):
            if x+y<=z:
                continue
            triples=[(x,y,z),(y,z,x),(z,x,y)]
            for s in (1,2,5,7):
                linear=sum(F(a**(s-1)*(a-b)*(a-c),b+c-a) for a,b,c in triples)
                self.assertGreaterEqual(linear,0)
                self.assertEqual(linear==0,x==z)
                for p in (1,2,3):
                    moment=sum(a**s*F(b*c,a*(b+c-a))**p for a,b,c in triples)
                    self.assertGreaterEqual(moment,sum(a**s for a,b,c in triples)+p*linear)
            raw=sum(F(a,(b+c-a)**2) for a,b,c in triples)*(x*y*z)**2
            self.assertGreaterEqual(raw**2,9*F(x*x+y*y+z*z,3)**5)
        self.assertLess(29**2*F(3,11)**5,9)

    def test_077_weighted_prefix_bounds_and_limit(self):
        for m,d in product(range(1,5),range(1,16)):
            for j in range(d+2):
                x=m+F(j,d)
                slack=F(0)
                for k in range(1,20):
                    b=k*x//1
                    slack+=F(1,(m+1)*k-1)-(k*x-b)/b
                    self.assertGreater(slack,0)
        for m,n in product((1,3,7),(1,2,9,25)):
            eps=F(1,2*n)
            x=m+1-eps
            slack=F(0)
            predicted=F(0)
            for k in range(1,n+1):
                h=F(1,k+2)
                b=k*x//1
                slack+=h*(F(1,(m+1)*k-1)-(k*x-b)/b)
                predicted+=eps*h*k/((m+1)*k-1)
            self.assertEqual(slack,predicted)
        self.assertGreater(F(1,20)*F(2,5)+F(2,5), F(1,20)+F(1,3))
