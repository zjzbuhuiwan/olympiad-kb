"""第三册最后十八题的数学回归，含原卷条件问题与两处书解勘误。"""
import itertools as it
import math
import unittest
from fractions import Fraction as Q


class VolumeThree241(unittest.TestCase):
    def test_227(self):
        for n in range(2,8):
            for a in it.combinations_with_replacement(range(6),n):
                d = n*sum(x*x for x in a)-sum(a)**2
                gap = (n-1)*math.sqrt(1+d/(n-1))+math.prod(a)-sum(a)
                self.assertGreaterEqual(gap,0)
                self.assertEqual(gap==0,set(a)=={1})

    def test_237(self):
        for n in range(1,8):
            def valid(a):
                f = lambda i:a[(i-1)%n]
                return a[-1]<=a[0]+n and all(f(f(f(i)))<n+i for i in range(1,n+1))
            best = max(sum(a) for a in it.combinations_with_replacement(range(1,2*n+1),n)
                       if valid(a))
            self.assertEqual(best,n*n+n*n//4)

    def test_238(self):
        for a in it.product(range(3),repeat=8):
            f = sum(a[i-1]*min(a[i-2],a[i]) for i in range(8))
            self.assertLessEqual(8*f,sum(a)**2)
        x = [1]*4+[0]*96
        self.assertEqual(sum(x[i-1]*min(x[i-2],x[i]) for i in range(100)),2)

    def test_239(self):
        x = [a for i in range(1,34) for a in (67-2*i,68-2*i,67+i)]+[67]
        self.assertEqual(sorted(x),list(range(1,101)))
        med = {sorted((x[i-2],x[i-1],x[i]))[1] for i in range(100)}
        self.assertEqual(med,set(range(2,67,2))|{67})
        self.assertEqual(sum(med),1189)
        self.assertEqual(min(m*(m+1)//2-l*(m-l-1)
                             for m in range(67,101) for l in range(34)),1189)

    def test_245(self):
        for n in range(4,12):
            e = Q(1,10**8)
            x = [(1+(n-2)*e)/2]*2+[1-e]*(n-2)
            a = [x[0]+1]+x[1:]
            self.assertEqual(sum(a),n)
            gap = n-Q(3,4)-sum(x[i-1]*a[i] for i in range(n))
            self.assertGreater(gap,0)
            self.assertLess(gap,1e-6)

    def test_251(self):
        for n in range(2,10):
            for a in it.combinations_with_replacement(range(-3,4),n):
                if sum(a)==0:
                    h = sum(y-x for x,y in it.combinations(a,2) if x+y>=0)
                    bound = 3*n*(n//2)
                    self.assertLessEqual(h,bound)
                    self.assertEqual(h==bound,a.count(3)==n//2 and
                                     sum(x>0 for x in a)==n//2)

    def test_259(self):
        for x,y in (([100]+[20]*62+[19]*36+[0],39415),([100]*20+[24]+[0]*79,192400)):
            self.assertEqual((len(x),sum(x)),(100,2024))
            self.assertEqual(sum(x[i-1]*x[i] for i in range(100)),y)
        for u,v in it.product(range(1,81),range(1,21)):
            if u*v>=1545:
                self.assertEqual(v,20)
                self.assertGreaterEqual(u,78)
                self.assertGreaterEqual(40960-u*v+u-25,39415)

    def test_265(self):
        for a in it.product((10,11,12),repeat=4):
            for b in it.product((10,11,12),repeat=4):
                s = [x+y for x,y in zip(a,b)]
                if sum(sorted(s)[-2:])<=sum(b):
                    gap = sum(y*y-x*x for x,y in zip(a,b))
                    self.assertGreaterEqual(gap,0)
                    self.assertEqual(gap==0,len(set(s))==1 and sum(a)==sum(b))

    def test_272(self):
        for a in it.product(range(3),repeat=8):
            b = [min(a[i-1],a[i]) for i in range(8)]
            f = sum(b[i-1]*b[i] for i in range(8))
            self.assertLessEqual(8*f,sum(a)**2)
            if sum(a)>0 and 8*f==sum(a)**2 and len(set(a))>1:
                self.assertTrue(any((a[i-7],a[i-6],a[i-5])==(0,0,0)
                                    and a[i-3]==a[i-2]==a[i-1]==a[i-4]+a[i]
                                    for i in range(8)))

    def test_276(self):
        def r2(k):
            return 2*(k & -k)
        self.assertEqual([r2(i) for i in (12,48,1)],[8,32,2])
        for n in range(1,96):
            k = n.bit_length()-1
            a = n*n+sum((n-d)*r2(d) for d in range(1,n))
            err = sum((n%q)*(q-n%q) for q in [1<<j for j in range(1,k+1)])
            self.assertEqual(2*a,(2+k)*n*n+2*n*(n-(1<<k))+err)
            self.assertLess(2*a,(3+k)*n*n)
        self.assertEqual(1+4048//2,2025)

    def test_277(self):
        for n in (7,8,9,11):
            h = 1/math.sqrt(2*math.cos(2*math.pi/n)-1)
            for a in it.product((h,1/h),repeat=n):
                g = sum(a[i-2]/(a[i-1]+a[i]) for i in range(n))-n/2
                self.assertGreaterEqual(g,-1e-9)
                self.assertEqual(abs(g)<1e-9,all(a[i]==a[i-2] for i in range(n)))

    def test_278(self):
        for v in it.product((1,2,4),repeat=6):
            x,y = v[:3],v[3:]
            z = [max(math.sqrt(x[i]*y[k-i]) for i in range(3) if 0<=k-i<3)
                 for k in range(5)]
            g = (max(z)+sum(z))**2-4*sum(x)*sum(y)
            self.assertGreaterEqual(g,-1e-9)
            self.assertEqual(abs(g)<1e-9,len(set(x))==len(set(y))==1)

    def test_279(self):
        t = [10-i%10 for i in range(1,99)]
        self.assertEqual(max(98*j-10*sum(x<j for x in t) for j in t),106)
        x = [Q(19,98)]*98
        x[0] += 79
        self.assertEqual(sum(x),98)
        self.assertEqual(sum(math.floor(u+Q(i,10)) for i,u in enumerate(x,1)),529)

    def test_282(self):
        for l in (3,5,7,2025):
            n = (1<<l)-1
            self.assertEqual(pow(2,l,n),1)
            c = [math.cos(2*math.pi*(l//2)*j/l) for j in range(l)]
            self.assertAlmostEqual(sum(c),0)
            self.assertAlmostEqual(sum(c[i]*c[i-1] for i in range(l)),
                                   -math.cos(math.pi/l)*l/2)

    def test_292(self):
        for n in range(3,9):
            for a in it.combinations_with_replacement(range(1-n,n),n):
                if sum(a)==0 and sum(x*x for x in a)==n*(n-1):
                    for p in (3,5,7):
                        g = (n-1)**p-(n-1)-sum(x**p for x in a)
                        self.assertGreaterEqual(g,0)
                        self.assertEqual(g==0,a[-1]==n-1)

    def test_294(self):
        def objective(a):
            return sum(1/(a[i-1]*max(a[i-1],a[i])) for i in range(len(a)))
        u = 3/2**(2/3)
        for n in range(2,12):
            w = (n//2)*u+n%2
            a = [2**(-2/3),2**(1/3)]*(n//2)+[1]*(n%2)
            self.assertAlmostEqual(sum(a),w)
            self.assertAlmostEqual(objective([x*n/w for x in a]),w**3/n**2)
        lo,hi = 1,2
        for _ in range(60):
            e = (lo+hi)/2
            if e**3-e**2<2:
                lo = e
            else:
                hi = e
        d = 1+1/e
        old = (1+d+e)/(2*d)**(1/3)
        self.assertLess((u+1)**3/9,old**3/9)
        for a in it.product(range(1,6),repeat=5):
            self.assertGreaterEqual(objective(a)*sum(a)**2,(2*u+1)**3)

    def test_295(self):
        for x,y in it.product(map(Q,(-4,-2,-1,1,2,3)),repeat=2):
            z = 1/(x*y)
            den = [t*t+t+1 for t in (x,y,z)]
            gap = sum(t*t/d for t,d in zip((x,y,z),den))-1
            self.assertEqual(2*gap*math.prod(den),(x*y-y*z)**2+(y*z-z*x)**2+(z*x-x*y)**2)
            self.assertEqual(gap==0,x==y==z==1)
        self.assertLess(2/4,1)
        for n in range(4,8):
            for a in it.product((-.5,.5,2),repeat=n-1):
                x = a+(1/math.prod(a),)
                self.assertGreater(sum(t*t/(t*t-2*t*math.cos(2*math.pi/n)+1) for t in x),1)

    def test_299(self):
        for n in range(1,8):
            for a in it.combinations_with_replacement(range(1,2*n+1),n):
                if a[-1]<=n+a[0] and all(a[i]<=n and a[a[i]-1]<=n+i for i in range(n-1)):
                    if n==1:
                        self.assertEqual(sum(a)>n*n,a==(2,))
                    else:
                        self.assertLessEqual(sum(a),n*n)
                        self.assertEqual(sum(a)==n*n,any(a==(n-1,)*r+(n,)*(n-1-r)+(n+r,)
                                                          for r in range(n)))
