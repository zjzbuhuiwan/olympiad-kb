"""Checks for the fourth volume, v2.41. Exact arithmetic unless radicals or angles intervene."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import comb, cos, floor, gcd, pi, prod, sqrt
import unittest


def parts(n, k):
    if k == 1:
        yield (n,)
    else:
        for i in range(n+1):
            for z in parts(n-i, k-1):
                yield (i,)+z


class WangFourth241(unittest.TestCase):
    def test_301(self):
        for n in range(2, 66):
            q = [v.denominator for v in sorted({F(i,j) for j in range(1,n+1) for i in range(j+1)})]
            h = (2*(n+1)+2)//3
            d = h + int(all(gcd(i,h)>1 for i in range(n+1-h,2*h-n)))
            self.assertEqual(min(map(sum,zip(q,q[1:],q[2:]))),2*d)

    def test_305(self):
        for prefix in product((1,2,4), repeat=4):
            # Tail 1-1/(4-...) = sqrt(3)-1.
            x = sqrt(3)-1
            for a in reversed(prefix):
                x = 1-1/(2*a-1+x)
            total = 0
            for k in range(1,350):
                total += (-1)**floor(k*x)
                self.assertGreaterEqual(total,0)

    def test_312(self):
        for n in range(3,9):
            for x in combinations_with_replacement((F(1,2),F(1),F(2)),n-1):
                x += (1/prod(x),)
                s = sum(x)
                r = sum((1+s)/(1+n*t) for t in x)-s
                self.assertGreaterEqual(r,0)
                self.assertEqual(r==0, len(set(x))==1)
            for r in map(F, (1,2,4)):
                v = 1/r
                s = n*r**(n-1)
                e = [F(1)]+[comb(n,k)*r**(n-k) for k in range(1,n+1)]
                bound = sum((n-k+(n-k-1)*s)*n**k*a for k,a in enumerate(e))
                gap = ((1+n*v)**(n-1)-1)*(n-1-n*v+v**(n-1))-(n-1)*v*(1-v**(n-1))-v*(1-v**(2*n-2))
                self.assertEqual(bound,n*r**(2*n-1)*gap)

    def test_327(self):
        for n in range(1,7):
            for prefix in combinations_with_replacement((F(1,3),F(1),F(2)),n-1):
                x = prefix + (1/prod(prefix, start=F(1)),)
                for k in (0,1,2,5):
                    v = sum(1/(a**k+sum(x)-a) for a in x)
                    self.assertLessEqual(v,1)
                    self.assertEqual(v==1,len(set(x))==1 or (n,k)==(2,0))

    def test_331(self):
        def value(x):
            return sum(prod(z) for z in combinations(x,3))
        for p in (7,11,13):
            m = (p-1)//2
            u,v = F((m-1)*(m-2),6*m*m),F(m*(m-1),6*(2*m-1)**2)
            self.assertEqual(value([F(1,m)]*m),u)
            self.assertEqual(value([m-1]+[-1]*m),v*(2*m-1)**3)
            for x in parts(4,2*m):
                self.assertLessEqual(value(x[:m]+tuple(-a for a in x[m:])),64*max(u,v))

    def test_338(self):
        for z in combinations_with_replacement((0,1,-1,1j,-1j,0.5j),5):
            for k in range(1,6):
                lhs = sum(map(prod,combinations(z,k)))-comb(5,k)
                rhs = comb(4,k-1)*(sum(z)-5)
                gap = (rhs*rhs.conjugate()-lhs*lhs.conjugate()).real
                self.assertGreaterEqual(gap,0)
                self.assertEqual(gap==0,k==1 or z.count(1)>=4)

    def test_357(self):
        for n in (1,2,3,4,5,6,7):
            for a in product((F(1,4),F(1),F(4)),repeat=n-1):
                a += (1/prod(a,start=F(1)),)
                s = sum(a)
                t = sum(x/(x+y) for x,y in zip(a,a[1:]+a[:1]))
                self.assertGreaterEqual(t,s/(s-n+2))
                self.assertEqual(t==s/(s-n+2),n<=2 or len(set(a))==1)
                if n==4:
                    x,y,z,w = a
                    self.assertEqual(abs(t-2)*prod(i+j for i,j in zip(a,a[1:]+a[:1])),
                                     abs((x-z)*(y-w)*(x*z-y*w)))

    def test_368(self):
        for a,b,c,d,e,f in product(range(4),repeat=6):
            if a+b>d or b+c>e or d+c>f or a+e>f:
                continue
            z = (a,b,c,d,e,f)
            gap = 4*sum(i**4 for i in z)-sum(i**2 for i in z)**2
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,a==c==0 and b==d==e==f)
        for x,y,t in product(range(6),repeat=3):
            z = x+y+t
            self.assertEqual((x+t)**4+(y+t)**4+(z-t)**4-x**4-y**4-z**4,t**4-12*x*y*z*t)

    def test_370(self):
        for j in range(25):
            x = -1+j/32
            u = complex(x,sqrt(1-x*x))
            w,d = -2-u,5+4*x
            h = 2+u*u+w*w*(1-2/d)
            self.assertAlmostEqual(d*d*(25/4-abs(h)**2),-0.75*(4*x+5)*(4*x+1)*(8*x+7)**2)
            self.assertEqual(abs(abs(h)-2.5)<1e-10,j in (4,24))

    def test_372(self):
        self.assertEqual(sum(max(24-j,0) for j in range(301)),300)
        self.assertEqual(sum(max(480-j,0) for j in range(6001)),115440)
        self.assertEqual(max(min(600-b,b*b) for b in range(601)),576)
        for l,d in product(range(1,20),range(20)):
            self.assertEqual(2*sum(i*d%l for i in range(l)),l*(l-gcd(l,d)))

    def test_373(self):
        n = 2023
        def check(a):
            self.assertEqual(sorted(y-x for x,y in zip([0]+a,a)),sorted(abs(x-round(x)) for x in a))
            return sum(a)
        self.assertEqual(check([F(min(i,1349),2) for i in range(1,n+1)]),F(1819801,2))
        t = 2**(n-2)
        first = F(1,2*t)
        z = t*(1+first)/(t+1)
        s = check([first]+[z/2**i for i in reversed(range(n-1))])
        self.assertEqual(s,3*z-1)
        self.assertGreater(s,2-F(3,t+1))

    def test_377(self):
        for m in range(2,16):
            s = int(sqrt(m))
            d = s*s if s*s==m else (s*s+2*s if m<=s*s+s else (s+1)**2)
            def gap(a):
                return sum(a)**2-d*sum(x*y>=m for x in a for y in a)
            witness = [s,s] if m==s*s else ([s]+[s+1]*s if m<=s*s+s else [s+1]*2)
            self.assertEqual(gap(witness),0)
            self.assertTrue(all(gap(a)>=0 for a in combinations_with_replacement(range(m+1),4)))

    def test_379(self):
        def value(p,q):
            if p<q:
                return value(q,p)
            if p==q:
                return 1
            if p<2*q:
                return 2-value(2*q-p,q)
            return 2+value(p-2*q,q)
        for p,q in product(range(1,20,2),repeat=2):
            actual = sum(2/(cos(2*pi*m/p)+cos(2*pi*n/q)) for m in range(p) for n in range(q))/(p*q)
            self.assertAlmostEqual(actual,value(p,q))
            self.assertLessEqual(abs(value(p,q)-1),abs(p-q))
        self.assertEqual((value(7,3),value(5,3)),(5,-1))

    def test_386(self):
        for n in range(1,9):
            m = [2**i-1 for i in range(1,n+1)]
            M,A = m[-1],sum(m)
            D = sqrt(M*M+1)
            target = A+(M*A+n)/D
            self.assertGreater(target,2*A)
            d = [(M*b+1)/D for b in m]
            for eps in (0.1,0.001):
                a = [b+(1-eps)*(t-b) for b,t in zip(m,d)]
                self.assertTrue(all(floor(x*y)==b*c for x,b in zip(a,m) for y,c in zip(a,m)))
                r = sum(x*y%1 for x,y in product(a,repeat=2))/sum(x%1 for x in a)
                self.assertAlmostEqual(r,2*A+(1-eps)*(target-2*A),places=6)

    def test_389(self):
        for n in [*range(1,15),1012]:
            def evaluate(p,q):
                f = sum(((2*k-1)*p)%q-(2*k*p)%q for k in range(1,n+1))
                g = sum(k*p%q-(k+n)*p%q for k in range(1,n+1))
                return F(f,q),F(g,q)
            self.assertEqual(evaluate(1,2)[0],F(n,2))
            self.assertEqual(evaluate(2*n-1,2*n)[1],F(n,2))
            if n<20:
                for q in range(1,2*n+1):
                    for p in range(q):
                        self.assertLessEqual(max(map(abs,evaluate(p,q))),F(n,2))

    def test_390(self):
        for a,b in product(((1,1,1),(1,1,3),(3,2,1),(1,5,2)),repeat=2):
            A,B = max(a),max(b)
            for p in (1.5,2,3,4):
                q = p/(p-1)
                c = 1 if A==B==1 else (A**p*B**q-1)/((p*(A*B**q-B))**(1/p)*(q*(B*A**p-A))**(1/q))
                if p==2:
                    self.assertAlmostEqual(c,(A*B+1)/(2*sqrt(A*B)))
                self.assertLessEqual(sum(x**p for x in a)**(1/p)*sum(y**q for y in b)**(1/q),
                                     c*sum(x*y for x,y in zip(a,b))+1e-10)
