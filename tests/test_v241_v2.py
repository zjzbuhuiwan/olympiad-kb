"""王永喜第二册第 2.41 版新增题的极值、等号和局部恒等式测试。"""
import itertools as it
import math
import unittest
from fractions import Fraction as Q


def parts(n, total):
    if n == 1:
        yield (total,)
    else:
        for k in range(total+1):
            for tail in parts(n-1,total-k):
                yield (k,)+tail


class Wang241Volume2(unittest.TestCase):
    def test_102(self):
        for n in (2,3,4):
            for a in it.product((Q(1,3),Q(1,2),1,2,3),repeat=n):
                lhs = sum(a)**2*n**(n-2)
                rhs = (n-1)**(n-1)*math.prod(1+x*x for x in a)
                self.assertLessEqual(lhs,rhs)
                eq = math.prod(a)==1 if n==2 else all(x*x*(n-1)==1 for x in a)
                self.assertEqual(lhs==rhs,eq)
        for n in range(2,15):
            t = 1/math.sqrt(n-1)
            self.assertAlmostEqual((n*t)**2/(1+t*t)**n,(n-1)**(n-1)/n**(n-2))

    def test_115(self):
        for n in range(2,9):
            def value(a):
                return sum((4-a[i-1]**2)*a[i] for i in range(n))
            self.assertEqual(max(value(a) for a in it.product(range(3),repeat=n)),4*n-2*(n%2))
        for u,v,w in it.product(range(5),repeat=3):
            gap = (16-u*u)*4+(16-v*v)*w-(16-u*u)*w
            self.assertEqual(gap,64-u*u*(4-w)-v*v*w)

    def test_147(self):
        for a in it.product(range(-2,3),repeat=5):
            if sum(a) or not any(a):
                continue
            b = max(a)
            q = sum(x*x for x in a)
            self.assertGreaterEqual(5*b*sum((b-x)*x*x for x in a),q*q)
            self.assertEqual(5*b*sum((b-x)*x*x for x in a)==q*q,len(set(a))==2)

    def test_157(self):
        for n in (2,4,6,8):
            for x in it.product(range(3),repeat=n):
                s = [1 if x[(i+1)%n]>=x[(i+2)%n] else -1 for i in range(n)]
                t = [1 if s[i-1]==1 and s[i]==-1 else 2 for i in range(n)]
                c = [t[i]**2+s[i-1]*t[i-1]**2-s[i-2]*t[i-2]**2 for i in range(n)]
                self.assertEqual(c.count(-1),t.count(1))
                self.assertTrue(all(z==-1 or z>=1 for z in c))
                d = [x[i]+abs(x[(i+1)%n]-x[(i+2)%n]) for i in range(n)]
                self.assertEqual(sum(z*w for z,w in zip(c,x)),sum(u*u*v for u,v in zip(t,d)))
                if min(d)>0:
                    val = sum(Q(1,z) for z in d)
                    self.assertGreaterEqual(val,Q(3*n,8))
                    self.assertEqual(val==Q(3*n,8),all(abs(x[i]-x[i-1])==2 for i in range(n)))

    def test_166(self):
        def prime(p):
            return p>1 and all(p%i for i in range(2,math.isqrt(p)+1))
        a = [0,2]
        for i in range(2,44):
            a.append(6*a[-1]-a[-2])
        for p in filter(prime,range(3,44)):
            for q in filter(prime,range(3,300)):
                if a[p]%q==0:
                    self.assertGreaterEqual(q,2*p-1)
                    self.assertIn(q%p,(1,p-1))
                if q==2*p-1:
                    self.assertEqual(a[p]%q==0,pow(2,(q-1)//2,q)==q-1)
        self.assertEqual(a[3]%5,0)

    def test_171(self):
        for n in range(2,11):
            bound = 36 if n==2 else 18 if n<=4 else 12 if n<=6 else 9
            best = 0
            for x in parts(n,6):
                val = sum(x[i-2]*max(x[i-1],x[i]) for i in range(n))
                best = max(best,val)
                if val==bound and n>=5:
                    adj = [set() for _ in x]
                    for i in range(n):
                        j = max(((i+1)%n,(i+2)%n),key=lambda k:x[k])
                        if x[i]*x[j]:
                            adj[i].add(j)
                            adj[j].add(i)
                    groups = {frozenset(h) for h in adj if h}
                    self.assertEqual(len(groups),3 if n<=6 else 2)
                    for h in groups:
                        self.assertEqual(sum(x[j] for j in h),2*bound//6)
            self.assertEqual(best,bound)

    def test_172(self):
        for n in range(2,8):
            for a in it.product(range(4),repeat=n):
                if any(a[i]==a[i-1] for i in range(n)):
                    continue
                m = max(a)
                d = [abs(a[(i+1)%n]-a[(i+2)%n]) for i in range(n)]
                gap = sum(Q(x*x,y) for x,y in zip(a,d))-sum(a)
                self.assertGreaterEqual(gap,max(Q((m-y)**2,y) for x,y in zip(a,d) if x==m))
                self.assertEqual(gap==0,all({a[i],a[i-1]}=={0,m} for i in range(n)))

    def test_173(self):
        for n in (2,4,6):
            hi = 2*n-1+Q(2,3*n+2)
            found = False
            by_sum = {}
            for p in it.combinations_with_replacement(range(1,2*n+1),n):
                by_sum.setdefault(sum(p),[]).append(p)
            for f in it.combinations_with_replacement((Q(1,4),Q(1,2),Q(3,4)),n):
                if sum(f)%1:
                    continue
                for p in by_sum[3*n-sum(f)]:
                    value = sum(min(t,1-t)*(u+1)/(t*u) for t,u in zip(f,p))
                    self.assertGreater(value,Q(3,2))
                    self.assertLessEqual(value,hi)
                    self.assertEqual(value==hi,all(t==Q(1,2) for t in f) and p[-2]==1)
                    found |= value==hi
            self.assertTrue(found)

    def test_175(self):
        for p in (5,13,17,29,37):
            rs = {i*i%p for i in range(1,p)}
            d = next(i for i in range(1,p) if i not in rs)
            for a in it.combinations(range(p),3):
                if all((x-y)%p in rs for x,y in it.combinations(a,2)):
                    self.assertEqual(len({(u+d*v)%p for u in a for v in a}),9)
            self.assertLessEqual(4*math.isqrt(p),p+3)
        for x in parts(5,8):
            val = sum(x[i]*x[j]*(1 if (i-j)%5 in (1,4) else -1) for i,j in it.combinations(range(5),2))
            self.assertLessEqual(val,16)
            self.assertEqual(val==16,any(x[i]==x[i-1]==4 for i in range(5)))

    def test_187(self):
        for n in range(2,8):
            for y in it.combinations_with_replacement(range(-2,3),n):
                if sum(y) or sum(u*u for u in y)!=n:
                    continue
                b = max(y)
                gap = 2*n*(b-1)-sum(u**3 for u in y)
                self.assertEqual(gap,sum((b-u)*(u+1)**2 for u in y))
                self.assertEqual(gap==0,n%2==0 and set(y)=={-1,1})

    def test_188(self):
        for n in range(3,8):
            for z in parts(n,12-n):
                x = [v+1 for v in z]
                f = [Q(x[i-1]*x[i],144-(x[i-1]-x[i])**2) for i in range(n)]
                self.assertLessEqual(sum(6*t>=1 for t in f),1)
                self.assertLessEqual(sum(f),Q(1,3))
                self.assertEqual(sum(f)==Q(1,3),n==3 and len(set(x))==1)

    def test_192(self):
        for n in (4,5,6):
            best = 0
            for x in parts(n,4*n):
                u = [abs(z%4-2) for z in x]
                val = sum((2-u[i-1])*x[i] for i in range(n))
                best = max(best,val)
                eq = not any(u) if n%2==0 else (
                    min(u)==0 and max(u)==1 and sum(u)==2 and
                    sum(u[i-1]*u[i] for i in range(n))==1 and
                    all(not u[i-1] or x[i]==2-u[i] for i in range(n)))
                self.assertEqual(val==8*n-3*(n%2),eq)
            self.assertEqual(best,8*n-3*(n%2))


if __name__ == '__main__':
    unittest.main()
