"""王永喜第三册新增题的等号、极限及关键变换回归。"""
import itertools as it
import math
import unittest
from fractions import Fraction as Q


class VolumeThree240(unittest.TestCase):
    def test_205(self):
        for a in it.combinations_with_replacement(range(8),4):
            d = [min((x-y)%8,(y-x)%8)/8 for x,y in it.product(a,repeat=2)]
            gap = sum(2**(.5-u)-2**u for u in d)
            self.assertGreaterEqual(gap,-1e-9)
            self.assertEqual(abs(gap)<1e-9,list(a)==sorted((x+4)%8 for x in a))

    def test_210(self):
        for n in range(2,13):
            m = n-n%2
            e = [(-1)**i for i in range(n)]
            x = [1/n+(e[i-1]-e[i])/math.sqrt(2*m*n) for i in range(n)]
            v = sum(abs(x[i]-x[i-1]) for i in range(n))
            s = sum((a-b)**2 for a,b in it.combinations(x,2))
            self.assertAlmostEqual(v*v*s/sum(a*a for a in x)**3,16*m*n*n/27)

    def test_211(self):
        for j in range(1,60):
            x = 1+Q(j,37)
            gap = 0
            for k in range(1,35):
                gap += Q(1,2*k-1)-(k*x%1)/int(k*x)
                self.assertGreater(gap,0)

    def test_213(self):
        for n in range(5,11):
            for p in range(1,n):
                q = n-p
                a = [math.sqrt(q/(2*p))]*p+[-math.sqrt(p/(2*q))]*q
                self.assertAlmostEqual(sum(a),0)
                self.assertAlmostEqual(sum(x*x for x in a),n/2)
                self.assertGreaterEqual(min(x*(y+z) for x,y,z in it.permutations(a,3)),-1-1e-9)

    def test_224(self):
        for n in range(2,7):
            c = (n-1+math.sqrt(n-1))/math.sqrt(n)
            self.assertAlmostEqual(c*math.sqrt(n),n-1+math.sqrt(n-1))
            for a in it.combinations_with_replacement(range(-2,3),n):
                for b in (-1,0,1):
                    r = c*sum(math.sqrt(abs(x-b)) for x in a)+math.sqrt(n*abs(sum(a)))
                    self.assertGreaterEqual(r+1e-9,sum(math.sqrt(abs(x)) for x in a))

    def test_229(self):
        for p in (3,5,7,11,17):
            u = 1/math.sqrt(p)
            b = -(1+u)/(p-1)
            a = [u,b+1]+[b]*(p-2)
            self.assertAlmostEqual(sum(a),0)
            self.assertAlmostEqual(sum(x*x for x in a),1)
            for i in range(p):
                self.assertAlmostEqual(sum((a[i*j%p]-a[(i+1)*j%p])**2 for j in range(p)),2)

    def test_244(self):
        c = 1
        for n in range(1,10001):
            self.assertLess(n*c,4)
            t = c/2
            self.assertAlmostEqual(t*t+(1-t)*c,c-c*c/4)
            c -= c*c/4
        self.assertGreater(n*c,3.99)

    def test_246(self):
        a = [0]*12+[9,42,44]
        b = [Q(3,2)**(i-14) for i in range(15)]
        t = sum(u*v for u,v in zip(a,b))
        self.assertEqual(sum(a),95)
        self.assertEqual(t,76)
        self.assertEqual(sum(a[i]*a[j]*b[i]*b[j] for i,j in it.combinations(range(15),2)),
                         16*95)
        for i in range(15):
            self.assertEqual(b[i]*(t-b[i]*a[i])==32,i>=12)

    def test_253(self):
        for n in range(1,18):
            a = [2*i for i in range(n)] if n%2 else [0,n]*(n//2)
            f = [sum(abs(abs(t-x)-n) for x in a) for t in range(2*n)]
            self.assertEqual(2*max(f),n*n+n%2)
            self.assertEqual(max(f)+min(f),n*n)

    def test_256(self):
        for a in it.product(range(4),repeat=5):
            f = sum(a[i]*a[j]*a[k] for k in range(5) for j in range(k) for i in range(j+1))
            self.assertEqual(24*f<5*sum(a)**3,any(a))
            u = sum(a)
            gap = 0
            for x in a:
                d = max(0,u)**3-max(0,u-2*x)**3-12*x*x*u+16*x**3
                self.assertGreaterEqual(d,0)
                gap += d
                u -= 2*x
            self.assertEqual(gap,5*sum(a)**3-24*f)

    def test_263(self):
        for n in range(2,15):
            for m in range(n-1):
                r = m+1
                a = [Q(n,2*((r+2-i%2)//2)) for i in range(r+1)]+[0]*(n-r-1)
                self.assertEqual(sum(a),n)
                edges = sorted((a[i]*a[i-1] for i in range(n)),reverse=True)
                self.assertEqual(edges[m],Q(n*n,4*((m+2)**2//4)))

    def test_266(self):
        for n in range(2,31):
            d = math.sqrt(n*n-n+1)-(n-1)
            for k in range(n):
                f = k/d**2+(n-k)**3/(n+k*d)**2
                if k<2:
                    self.assertAlmostEqual(f,n)
                else:
                    self.assertGreater(f,n)

    def test_275(self):
        a = math.sqrt(2)-1
        s = [0]
        for k in range(1,5001):
            s.append(s[-1]+(-1)**int(k*a))
            self.assertGreaterEqual(s[-1],0)
        for m in range(1,1001):
            self.assertEqual(s[int(2*m/a)],s[int(2*m*a)])

    def test_280(self):
        for n in range(2,15):
            def step(k):
                return [(int(i<k)-k/n)/math.sqrt(k*(n-k)/n) for i in range(n)]
            best = math.inf
            for i,j in it.product(range(1,n),repeat=2):
                x,y = step(i),step(j)
                best = min(best,sum(x[k]*(y[k]-y[-1-k]) for k in range(n)))
            self.assertAlmostEqual(best,n/math.sqrt((n-1)*(n*n//4)))

    def test_281(self):
        for a in it.product(range(3),repeat=6):
            if any(a):
                s,t = a[:3],a[3:]
                r = [max(s[i]+t[k-i] for i in range(3) if 0<=k-i<=2) for k in range(5)]
                self.assertGreater(math.hypot(*r),math.hypot(*s)+math.hypot(*t))

    def test_285(self):
        for k in (3,4,7):
            s = sorted({i**k+j**k+l**k for i,j,l in it.combinations_with_replacement(range(15),3)})
            for a,b in zip(s[2:],s[3:]):
                if b<=14**k:
                    self.assertLess(b-a,8**k*a**((1-1/k)**3))

    def test_288(self):
        for n in range(2,15):
            c = (n/(n-1))**(n-1)
            b = math.sqrt(n*c/(n-1))
            self.assertAlmostEqual(c/n+((n-1)*b/n)**2,b**(2*(n-1)/n))
            for k in range(1,n):
                self.assertGreaterEqual(c**k*((n-k)/n)**(n-k),1-1e-8)

    def test_290(self):
        for n in range(4,11):
            best = -math.inf
            for a in it.product(range(3),repeat=n):
                if sum(abs(a[i]-a[i-1]) for i in range(n))==4:
                    x = [1+(u-sum(a)/n)/4 for u in a]
                    best = max(best,sum(x[i]*x[i-1] for i in range(n)))
            self.assertAlmostEqual(best,n+(n-4)/16)

    def test_291(self):
        for n in range(4,14):
            e = Q(1,10**8)
            lo = [n-1+e]+[(1-e)/(n-1)]*(n-1)
            hi = [2-e]+[1-e]*(n-2)+[(n-1)*e]
            def value(a):
                self.assertEqual(sum(a),n)
                return sum(x*(x%1)/(1+x) for x in a)
            for gap in (value(lo)-Q(1,n),Q(n,2)-Q(1,3)-value(hi)):
                self.assertGreater(gap,0)
                self.assertLess(gap,1e-6)

    def test_300(self):
        for k in (0,1,50,98,99):
            a = [Q(1,2**k)]+[2]*k+[1]*(99-k)
            self.assertEqual(math.prod(a),1)
            r = sum(abs(x+y-4) for x,y in it.combinations(a,2))
            gap = r-99*(2-Q(1,2**99))
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,k==99)
