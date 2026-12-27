"""Finite checks of geometric, algebraic and extremal steps in lecture 24, 61–80."""
import cmath
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import asin, cos, log, pi, prod, sqrt
import unittest


def roots(n, phase=0, radius=1):
    return [radius*cmath.exp(1j*(phase+2*pi*j/n)) for j in range(n)]


def monic(zs):
    out = [1]
    for z in zs:
        out = [a-z*b for a,b in zip(out+[0],[0]+out)]
    return out


class Complex236Tests(unittest.TestCase):
    def test_063_extrema(self):
        for n in (2,3,4):
            for a in product((-1,-0.5,0,1,1j,-1j),repeat=n):
                value = sum(abs(1+x) for x in a)+abs(1+prod(a))
                optimum = 0 if n%2 else 2
                self.assertGreaterEqual(value,optimum-1e-12)
                expected = sum(x!=-1 for x in a)<=1-n%2 and all(x.imag==0 for x in a)
                self.assertEqual(abs(value-optimum)<1e-12,expected)

    def test_065_roots_and_coefficients(self):
        for a in (2,-2,2j,-2j):
            w = [-a/2]+[a/2]*3
            self.assertEqual(monic(w),[1,-a,0,a**3/4,-1])
            self.assertTrue(all(abs(a-z)>=abs(z) for z in w))
        for parts in product(range(7),repeat=4):
            if sum(parts)==6:
                mass = [F(k,6) for k in parts]
                self.assertEqual(sum((F(1,2)-u)**2 for u in mass),sum(u*u for u in mass))
                self.assertEqual(sum(u*u for u in mass)==1,max(mass)==1)

    def test_066_square_sum_variant(self):
        pts = [complex(i,j)/4 for i,j in product(range(-4,5),repeat=2)]
        for a,b in product(pts,repeat=2):
            z = a,b,-a-b
            r = [u.real**2+u.imag**2 for u in z]
            if max(r)>1:
                continue
            square = abs(sum(u*u for u in z))**2
            self.assertAlmostEqual(square,2*sum((x-y)**2 for x,y in combinations(r,2)))
            for c in (0,1,4,7):
                self.assertLessEqual(square+c*prod(r),max(4,c)+1e-12)
        for z in [(1,-1,0),roots(3)]:
            self.assertAlmostEqual(abs(sum(z)),0)
            self.assertAlmostEqual(abs(sum(x*x for x in z))**2+4*abs(prod(z))**2,4)

    def test_067_loss(self):
        for n in (1,2,3,4):
            for z in product((1,-1,0,1j,-0.5j),repeat=n):
                value=abs(sum(u*u for u in z))**2-sum(abs(u)**4 for u in z)
                loss=(n-1)*sum(1-abs(u)**4 for u in z)+sum(abs(u*u-v*v)**2 for u,v in combinations(z,2))
                self.assertAlmostEqual(value+loss,n*(n-1))
                self.assertEqual(loss==0,n==1 or (abs(z[0])==1 and len(set(u*u for u in z))==1))

    def test_069_inner_disk(self):
        for n in range(1,21):
            r=sqrt((11*n*n+1)/12)
            center=(n+1)/2
            for delta in roots(20,radius=r):
                ds=[abs(center+delta-k) for k in range(1,n+1)]
                self.assertAlmostEqual(sum(d*d for d in ds),n**3)
                self.assertGreaterEqual(sum(1/d for d in ds),1-1e-12)
            if n>1:
                self.assertGreater(sum(1/(center+r-k) for k in range(1,n+1)),1)

    def test_070_radius_and_wrap(self):
        for r in (.2,.5,.95):
            phi=asin(r)
            tangent=cos(phi)*cmath.exp(1j*phi)
            self.assertAlmostEqual(abs(1-tangent),r)
            points=(1-r/2,1+r/2,tangent,tangent.conjugate(),1)
            for factors in product(points,repeat=3):
                if any(abs(prod(group)-1)>r+1e-12 for j in (1,2,3) for group in combinations(factors,j)):
                    continue
                self.assertLessEqual(sum(abs(cmath.phase(v)) for v in factors),2*phi+1e-12)
                self.assertLessEqual(sum(abs(v-1) for v in factors),r-log(1-r)+2*phi+1e-12)

    def test_072_energy(self):
        for n in range(2,30):
            z=[1-F(6*j*(n-j),n*n-1) for j in range(n)]
            self.assertEqual(sum(z),0)
            self.assertEqual(max(map(abs,z)),1)
            self.assertEqual(sum((u-v)**2 for u,v in zip(z,z[1:]+z[:1])),F(12*n,n*n-1))
            v=[complex(j,(j*j)%5) for j in range(n)]
            v=[x-sum(v)/n for x in v]
            d=[y-x for x,y in zip(v,v[1:]+v[:1])]
            scale=12/(n*n-1)
            gap=sum(abs(x)**2 for x in d)-n*scale*abs(v[0])**2
            self.assertAlmostEqual(gap,sum(abs(x-scale*v[0]*(j-(n-1)/2))**2 for j,x in enumerate(d)))

    def test_075_critical_points(self):
        grid=[0,0.5,1]+roots(6)
        for a,b,c in product(grid,repeat=3):
            u,v=a-b,a-c
            delta=cmath.sqrt((u+v)**2-3*u*v)
            distances=[abs((-u-v+sgn*delta)/3) for sgn in (1,-1)]
            near=min(distances)
            self.assertLessEqual(near,1+1e-10)
            regular=all(abs(abs(x-y)-sqrt(3))<1e-10 for x,y in combinations((a,b,c),2))
            # Equilateral triples give a double critical point. Its floating-point
            # perturbation scales with the square root of the discriminant error.
            self.assertEqual(abs(near-1)<1e-7,regular)
            if regular:
                self.assertAlmostEqual(abs((u+v)**2-3*u*v),0,places=12)

    def test_076_sharp_polygons(self):
        for n in range(2,14):
            rho=(n-1)**(-1/n)
            lam=rho**(n-1)
            z=roots(n,.231,rho)
            self.assertAlmostEqual(sum(map(abs,monic(z))),lam*sum(map(abs,z)))
            for a in (0,.5,.9,1):
                z[0]=a
                self.assertGreaterEqual(sum(map(abs,monic(z)))+1e-10,lam*sum(map(abs,z)))

    def test_077_reflection(self):
        for alphas in ((0,2j,-3),(2+1j,-1j,.5),(-1,1),(2j,),roots(5)):
            beta=[a if abs(a)<=1 else 1/a.conjugate() for a in alphas]
            const=prod(-b for b in beta)
            n=len(beta)
            samples=roots(n,cmath.phase(const)/n)
            for u in samples:
                self.assertAlmostEqual(abs(prod(u-a for a in alphas)),
                                       abs(prod(u-b for b in beta))*prod(max(1,abs(a)) for a in alphas))
            self.assertGreaterEqual(max(abs(prod(u-a for a in alphas)) for u in samples)+1e-10,
                                    prod(1+abs(a) for a in alphas)/2**(n-1))

    def test_078_sampling(self):
        for n in range(1,12):
            for a in ([cmath.exp(1j*j*j) for j in range(n+1)],
                      [complex(j-1,j+2) for j in range(n+1)]):
                eta=a[0]*a[-1].conjugate()
                us=roots(n,cmath.phase(eta)/n)
                avg=sum(abs(sum(v*u**k for k,v in enumerate(a)))**2 for u in us)/n
                self.assertAlmostEqual(avg,sum(abs(v)**2 for v in a)+2*abs(eta))

    def test_079_odd_degrees(self):
        for a,b,d in product(range(1,8),range(1,8),range(1,16,2)):
            c=-a-b
            self.assertLess(a*b**d+b*c**d+c*a**d,0)

    def test_080_sign_and_multiplicity(self):
        for a in combinations_with_replacement(range(1,7),5):
            weights=[F(1,x) for x in a]
            k=sum(weights)
            if k.denominator!=1 or prod(a)==1:
                continue
            second=k*(k-1)/2-sum(u*v for u,v in combinations(weights,2))
            self.assertEqual(second,-sum(t*(1-t) for t in weights)/2)
            self.assertLess(second,0)
            for x in (F(-9,10),F(-1,2),F(1,100),F(1),F(17)):
                self.assertLess(prod(a)*(1+x)**int(k),prod(x+j for j in a))
