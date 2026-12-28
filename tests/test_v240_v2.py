"""王永喜第 2 册 2.40 增补，独立检查关键恒等式、严格边界及构造。"""
import itertools as it
import math
import unittest
from fractions import Fraction as Q


def compositions(s, n):
    if n == 1:
        yield (s,)
    else:
        for a in range(s + 1):
            for rest in compositions(s-a, n-1):
                yield (a,) + rest


def edges(x, d=1):
    return sum(a*b for a, b in zip(x, x[d:]+x[:d]))


class Wang240Vol2(unittest.TestCase):
    def test_109(self):
        for n in (3, 6, 8):
            for x in it.combinations_with_replacement(range(5), n):
                f = 2*sum(a*b for a,b in zip(x,x[1:]))-sum(a*b for a,b in zip(x,x[2:]))
                d = [u-v for u,v in zip(x,(0,)+x)]
                den = 4*sum(a*a for a in x)+x[-1]**2
                self.assertGreaterEqual(f,0)
                self.assertLessEqual(4*f,den)
                self.assertEqual(den-4*f, x[-1]**2+4*x[-1]*d[-1]-4*sum(a*b for a,b in zip(d,d[1:])))
                self.assertEqual(f==0,x[-2]==0)
        x = [1]+[2]*2022
        self.assertEqual(4*(2*(edges(x)-2)-(edges(x,2)-6)),4*sum(a*a for a in x)+4)

    def test_110(self):
        for n in range(4,9):
            for a in compositions(8,n):
                m = min(a)
                j = a.index(m)
                b = [u-m for u in a[j+1:]+a[:j]]
                if max(b) in b[::2]:
                    u,v = sum(b[::2]),sum(b[1::2])
                else:
                    u,v = sum(b[1::2]),sum(b[::2])
                r = n-4
                gap = 64-4*edges(a)-4*r*m*max(a)
                cert = 4*(u*v-edges([0]+b))+(u-v-r*m)**2+4*r*m*(u-max(b))
                self.assertEqual(gap,cert)
                self.assertGreaterEqual(gap,0)
            a = [n-1,3]+[1]*(n-2)
            self.assertEqual(n*n-edges(a),(n-4)*max(a))

    def test_112(self):
        for n in (8,9):
            for y in compositions(6,n):
                x = [u+1 for u in y]
                t = edges(x)-n
                f = sum(x[i-2]*x[i-1]*x[i] for i in range(n))
                v = 16*(f-n)-24*t
                self.assertTrue(0<=v<=t*t)
                self.assertEqual(v==0, edges(y)+edges(y,2)==0)
                self.assertEqual(v==t*t,edges(y)==0 and all(y[i-2]+y[(i+2)%n]==3 for i,u in enumerate(y) if u))
        for n in (8,9,20):
            a = [n+1,1,n+1]+[1]*(n-3)
            self.assertEqual(edges(a),5*n)
            self.assertEqual(sum(a[i-2]*a[i-1]*a[i] for i in range(n)),7*n+n*n)

    def test_113(self):
        samples = [[2]*k+[1]*(22-k) for k in range(23)]
        samples += [[Q(3,2)]+[2]*7+[Q(3,2)]+[1]*13]
        for i,j in it.combinations_with_replacement(range(11),2):
            for k in (2,6,8,11,15,20):
                samples.append([1+Q(i,10)]*k+[1+Q(j,10)]*(22-k))
        for x in samples:
            y = [u-1 for u in x]
            s = sum(y)
            a,b = min(y),1-max(y)
            d = s-edges(y)
            self.assertGreaterEqual(d,1+(20-s)*a+(s-2)*b-20*a*b+a*a+b*b)
            self.assertLessEqual(20*edges(x),sum(x)**2)
            cond = s==8 and a==b==0 and sum(max(0,y[i-1]-y[i]) for i in range(22))==1
            cond &= all(y[i-1] in (0,1) or y[i] in (0,1) for i in range(22))
            self.assertEqual(20*edges(x)==sum(x)**2,cond)

    def test_119(self):
        h = Q(2,5)
        f = lambda k: Q(630**2,2*k)+h*k*(k-1)
        self.assertEqual(min(range(1,631),key=f),63)
        self.assertEqual(63*62//2*(100-h)+(630*629//2-63*62//2)*h,Q(2729916,10))
        for u,v,w in it.product((Q(1,10),Q(1,2),1,4,20),repeat=3):
            self.assertLessEqual(abs(u*w-h)+abs(v*w-h),abs((u+v)*w-h)+h)

    def test_121(self):
        for n in (4,6,8):
            for a in it.combinations_with_replacement(range(-2,3),n):
                if sum(a) or not any(a):
                    continue
                norm = sum(x*x for x in a)
                best = min(abs(sum(g)) for g in it.combinations(a,n//2))
                self.assertLessEqual(4*(n-1)*best**2,n*norm)
            extreme = [1]*(n-1)+[1-n]
            self.assertEqual(min(Q(abs(sum(g)),min(k,n-k)) for k in range(1,n)
                                 for g in it.combinations(extreme,k)),1)

    def test_125(self):
        for a in it.product(range(3),repeat=6):
            if not any(a):
                continue
            b = [x*x for x in a]
            p,q = edges(b),edges(b,2)
            rem = sum(a[i-2]**2*(a[i-1]-a[i])**2 for i in range(6))
            lhs = sum((a[i-2]**2+2*a[i-1]*a[i])**2 for i in range(6))
            self.assertEqual(lhs,sum(x*x for x in b)+6*p+2*q-2*rem)
            t = sum(a[i-1]**2*a[i] for i in range(6))
            self.assertLess(9*t*t,2*sum(b)**3)

    def test_127(self):
        for c in (Q(51,100),Q(2,3),Q(9,10)):
            for n in (101,501,1024):
                m = int(c*n)
                p = (m+n+1-2*c*n)/n
                a = [p/m]*m+[(1-p)/(n-m)]*(n-m)
                self.assertEqual(a,sorted(a))
                self.assertEqual(sum(a),1)
                self.assertEqual(sum(i*x for i,x in enumerate(a,1)),c*n)
                self.assertGreater(sum(a[:m]),1-c)
                self.assertLessEqual(p-(1-c),Q(1,n))

    def test_134(self):
        for n in (3,4,6,7):
            d = 2*(n-1)
            self.assertEqual(min(sum((u*u+v*d)*(n-1)<d*d for u in a for v in a)
                                 for a in compositions(d,n)),n)
        self.assertLess(44**2,2021)
        self.assertGreater(45**2,2021)

    def test_138(self):
        for a in it.product(range(3),repeat=10):
            if any(a[i-2]+a[i-1]+a[i]>3 for i in range(10)):
                continue
            s,t = edges(a),edges(a,2)
            self.assertTrue(s<=10 and s+2*t<=30 and 4*t<=45)
            self.assertLessEqual(s*s+t*t,200)
            self.assertEqual(s*s+t*t==200,a==(1,)*10)

    def test_142(self):
        for n in (5,8,11):
            gmax = smax = 0
            for x in it.product(range(2),repeat=n):
                cnt = sum(x[i-2]*x[i-1]*x[i] for i in range(n))
                gmax = max(gmax,2*sum(x)-cnt)
                smax = max(smax,sum(x)-cnt)
            self.assertEqual(gmax,2*(2*n//3))
            self.assertEqual(smax,2*n//3)

    def test_144(self):
        for n in range(2,8):
            m = 1/n
            self.assertLess(9*m*(1+m),32)
            for a in compositions(8,n):
                x = [u/8 for u in a]
                v = sum(map(math.sqrt,x))*sum(1/math.sqrt(1+t) for t in x)
                bound = n*n/math.sqrt(n+1)
                self.assertLessEqual(v,bound+1e-12)
                self.assertEqual(abs(v-bound)<1e-12,len(set(a))==1)

    def test_155(self):
        for k in (1,3,1012):
            for t in (1,1e-4,1e-12):
                a = b = 0
                for x in reversed([t,0.5]*k):
                    a,b = 1/(x+a),1/(x*x+b)
                self.assertGreater(b,a*a/k)
                self.assertLess(a-b,k/4)
            self.assertAlmostEqual(a-b,k/4,places=3)

    def test_159(self):
        for i in range(1,601):
            a = Q(i,100)
            u,v = abs(a-round(a)),abs(1/a-round(1/a))
            self.assertLessEqual(8*u*u+5*v,4)
            self.assertEqual(8*u*u+5*v==4,a==Q(5,2))

    def test_163(self):
        opt = 1.
        for n in range(1,2001):
            if n>1:
                opt -= opt*opt/4
            if n in (1,5,30,500,2000):
                v = sum((2-1/j)**2 for j in range(1,n+1))/n**2
                self.assertTrue(opt<=v<4/n)
                delta = math.sqrt(opt)
                self.assertGreaterEqual(n*opt,4*(math.sqrt(1+delta)-math.sqrt(delta))**2)
        self.assertGreater(2000*opt,3.95)

    def test_165(self):
        for left,mid,right,before,after in it.product(range(1,6),repeat=5):
            f0,f1,f2 = before*mid-left**2,left*right-mid**2,mid*after-right**2
            self.assertEqual((f1**2-f0*f2)%mid,0)
        a = [1,2]
        for _ in range(15):
            q,r = divmod(a[-1]**2+1,a[-2])
            self.assertEqual(r,0)
            a.append(q)

    def test_174(self):
        a = (1,9,3,7,5,6,4,8,2,55)
        self.assertEqual((len(set(a)),sum(a),edges(a)),(10,100,359))
        self.assertEqual(min(edges((1,)+p) for p in it.permutations(range(2,11))),224)

    def test_176(self):
        for n in range(1,5):
            for x in it.combinations_with_replacement(range(1,6),n+1):
                for y in it.combinations_with_replacement(range(max(x),8),n):
                    if math.prod(x)<math.prod(y):
                        self.assertLess(sum(t*t for t in x),sum(t*t for t in y))

    def test_190(self):
        for n in range(2,7):
            c = Q(n,n-1)**(n-1)
            self.assertLess(c,math.e)
            for a in compositions(2*n,n):
                p = Q(math.prod(a),2**n)
                q = Q(sum(math.prod(a[:i]+a[i+1:]) for i in range(n)),2**(n-1))
                self.assertLessEqual(q-(n-c)*p,c)
                self.assertEqual(abs(q-(n-math.e)*p-math.e)<1e-12,len(set(a))==1)

    def test_193(self):
        for n in (4,5,8,11):
            for a in it.product(range(2),repeat=n):
                r = sum(a[i-2]+a[i-1]+a[i]>=2 for i in range(n))
                self.assertLessEqual(2*r,sum(a)**2)
        for a in it.product(range(1,4),repeat=6):
            v = sum(sorted((a[i-2],a[i-1],a[i]))[1]**2 for i in range(6))
            self.assertGreater(sum(a)**2,2*v)


if __name__ == '__main__':
    unittest.main()
