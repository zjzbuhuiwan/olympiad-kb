"""王永喜第三册新增二十题的独立数值、恒等式与边界回归。"""
import cmath
import itertools
import math
import unittest
from fractions import Fraction as F


class VolumeThree239(unittest.TestCase):
    def test_207(self):
        for z in ((1, 0, 0), (1j, 0), (1, -.25+.5j, -.25-.5j), (1, -1, 1j, -1j)):
            n = len(z)
            target = max(abs(sum(v**k for v in z)) for k in range(1, 2*n))
            self.assertGreaterEqual(target, 1-1e-10)
            w = [v/z[0] for v in z[1:]]
            p = [2*sum(v**k for v in w).real for k in range(2*n)]
            c = [1]
            for j in range(1, 2*n):
                c.append(-sum(p[k]*c[j-k] for k in range(1, j+1))/j)
            self.assertAlmostEqual(c[-1], 0)

    def test_217(self):
        for n in (1, 5, 120):
            h = math.pi/(2*n)
            a = [math.sin((i+1)*h)-math.sin(i*h) for i in range(n)]
            r = sum(x*x for x in a)*sum((1+max(i,j))*x*y for i,x in enumerate(a)
                                         for j,y in enumerate(a))
            self.assertAlmostEqual(r, n*(n+1)*math.sin(h/2)**2)
            self.assertGreater(r, math.pi**2/16)
        self.assertLess(r-math.pi**2/16, .006)

    def test_219(self):
        x = [1]*765+[-3]*255
        self.assertEqual(sum(x), 0)
        self.assertEqual(sum(v*v for v in x), 4*765)
        self.assertEqual(min(abs(a+b) for a,b in itertools.combinations(x, 2)), 2)

    def test_221(self):
        b = [2, 47]
        for _ in range(39):
            b.append(47*b[-1]-b[-2])
        a = b[::2]
        for n in range(2, 21):
            self.assertGreater(a[n], 2023**n)
            self.assertEqual(b[n]**2, a[n]+2)
            g = math.gcd(*(a[i]+a[n-i] for i in range(1,n)))
            self.assertEqual(g % b[n], 0)
            self.assertGreater(g*g, a[n])

    def test_230(self):
        for x in range(11):
            for y in range(11-x):
                a = x, y, 10-x-y
                s = sum(a[i]*a[j]*a[k] for i,j,k in itertools.product(range(3), repeat=3)
                        if (i+j+k)%3)
                self.assertLessEqual(s, 750)
                self.assertEqual(s == 750, sorted(a) == [0,5,5])

    def test_233(self):
        for x in itertools.product((1,2,5), repeat=5):
            s = [x[i]+x[i-1] for i in range(5)]
            t = [F(s[i-1],s[i]) for i in range(5)]
            b = sum(F(x[i-1],s[i]) for i in range(5))
            r = sum(F(x[i-2],s[i]) for i in range(5))
            self.assertEqual(r, sum(t)-b)
            self.assertGreaterEqual(r, F(35,16))

    def test_240(self):
        for x in range(21):
            for y in range(21-x):
                a = x, y, 20-x-y
                r = sum(i*j*(i+j)*(i**3+j**3) for i,j in itertools.combinations(a,2))
                self.assertLessEqual(12*r, 20**6)
        u = (1+1/math.sqrt(3))/2
        self.assertAlmostEqual(u*(1-u)*(u**3+(1-u)**3), 1/12)

    def test_241(self):
        for n in range(2,9):
            m = 2**(n-1)
            self.assertTrue(all(math.comb(m,j)%2 == 0 for j in range(1,m)))
            z = cmath.exp(1j*math.pi/m)
            self.assertAlmostEqual(abs(z**m+1),0)
        for a,b,c,d in itertools.permutations(range(1,5)):
            self.assertNotEqual((a-c)+1j*(b-d),0)

    def test_243(self):
        for n in range(2,8):
            for a in itertools.combinations_with_replacement((3,2,1,0),n):
                left = sum((sum(a[:k])-k*math.prod(a[:k])**(1/k))**2 for k in range(1,n+1))
                gap = (n*n//4)*sum(x*x for x in a)-left
                self.assertGreaterEqual(gap,-1e-8)
                m = sum(x>0 for x in a)
                self.assertEqual(abs(gap)<1e-8, not m or
                                 (m*(n-m)==n*n//4 and a[0]==a[m-1]))

    def test_247(self):
        for d in range(2,70):
            for k in range(d):
                t = F(k,d)
                for _ in range(d+1):
                    t = 2*t%1
                    t = min(t,1-t)
                    if t <= F(3,17) or t in (F(1,3), F(1,5)):
                        break
                else:
                    self.fail((d,k))
        self.assertEqual([min(3*2**k%17,(-3*2**k)%17) for k in range(1,6)],[6,5,7,3,6])

    def test_248(self):
        d = [v for i in range(1013) for v in (1014*(-1)**i, -1)][:-1]
        a = list(itertools.accumulate(d, initial=-1))
        self.assertEqual(a[-1],1)
        r = sum((-1)**i*a[i-1]*a[i] for i in range(1,2026))
        self.assertEqual(2*r, 1013*1014**2-1014)

    def test_252(self):
        for x in itertools.combinations(range(4,-5,-1),5):
            k = sum(v>0 for v in x)
            if k:
                s = sum(F(v**3,math.prod(v-u for u in x if u!=v)) for v in x[:k])
                self.assertGreaterEqual(s,0)
                self.assertEqual(s==0,k>=2 and min(x)>=0)

    def test_254(self):
        for a in itertools.combinations_with_replacement(range(5),6):
            count = sum((x-y)**2+(y-z)**2+(z-x)**2>=8
                        for x,y,z in itertools.product(a, repeat=3))
            if count>=144:
                self.assertGreaterEqual(sum(a),4)
                self.assertEqual(sum(a)==4,a==(0,0,0,0,2,2))

    def test_258(self):
        for n in range(5,25):
            x = [n-1]+[-1]*(n-1)
            self.assertEqual(sum(v*v for v in x),n*(n-1))
            self.assertEqual(sum(abs(i+j) for i,j in itertools.combinations(x,2)),
                             2*(n-1)*(n-2))
            self.assertLess(12*n-36,(n-1)*(n-2)**2)

    def test_267(self):
        for d in itertools.combinations_with_replacement(range(5),5):
            if sum(d):
                a = [F(u,sum(d)) for u in itertools.accumulate(d)][:-1]
                h = [(p+1)*sum(x**p for x in a) for p in range(7)]
                self.assertEqual(h,sorted(h,reverse=True))
                self.assertEqual(h[0]==h[1],d[0]==d[-1])
                self.assertEqual(h[1]==h[2],d[-2]==0)

    def test_268(self):
        for n in range(1,30):
            s = 1
            for k in range(1,n+1):
                a = 1+F(k,2*n)
                s += a/n
                self.assertEqual(s-a*a,F(k,4*n*n))
            self.assertEqual(a,F(3,2))

    def test_269(self):
        for w in (4,5,6):
            b = [1,w,8,F(40,3)]
            best = 0
            for i in range(21):
                for j in range(21-i):
                    a = [0,F(i,20),F(j,20),F(20-i-j,20)]
                    r = sum(b[k]*b[l]*a[k]*a[l] for k,l in itertools.combinations(range(4),2))
                    best = max(best,r)
            self.assertEqual(best==b[-1]*b[-2]/4,w<=5)

    def test_271(self):
        for n in range(1,6):
            for a in itertools.product((0,1,2),repeat=n):
                r = sum(F(1,1+n*x) for x in a)-F(n,n+math.prod(a))
                self.assertGreaterEqual(r,0)
                self.assertEqual(r==0,n==1 or set(a)=={1})

    def test_293(self):
        x = [k*(k+1)*(k+2) for k in range(81)]
        for n in (1,3,80):
            left = sum(F(1,x[k]-x[k-1]) for k in range(1,n+1))
            right = sum(F(k+1,x[k]) for k in range(1,n+1))
            self.assertEqual(left-F(4,9)*right,F(n*n,9*x[n]))

    def test_297(self):
        for n in range(1,6):
            for a in itertools.product((0,.25,.75,1),repeat=n):
                r = sum(math.prod(a[:i]+a[i+1:])**(n/2)*math.sqrt(1-u)
                        for i,u in enumerate(a))
                self.assertLessEqual(r,1)
                self.assertEqual(r==1,sorted(a)==[0]+[1]*(n-1))
