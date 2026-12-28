"""Independent small instances and sharpness checks for volume two."""
import unittest
from fractions import Fraction as F
from itertools import accumulate, product
from math import comb, gcd, pi, prod, sqrt


class Wang238VolumeTwo(unittest.TestCase):
    def test_101(self):
        for x in product([F(1,2), F(3,4), 2],repeat=4):
            lhs=prod((1+2*a/3)**(2*a) for a in x)
            rhs=(4/3)**4*sqrt(prod(a+b for a,b in zip(x,x[1:]+x[:1])))
            self.assertGreaterEqual(lhs+1e-10,rhs)
            self.assertEqual(abs(lhs-rhs)<1e-10,max(x)==F(1,2))

    def test_116(self):
        for a,b in product(range(1,7),repeat=2):
            d=gcd(a,b)
            for x,y in [(F(1,3),F(-3,8)),(F(d,2*b),F(0))]:
                i,j=min(product(range(-7,8),repeat=2),key=lambda p:abs(b*(x+p[0])-a*(y+p[1])))
                t=(x+y+i+j)/(a+b)
                error=max(abs(a*t-x-i),abs(b*t-y-j))
                self.assertLessEqual(error,F(d,2*(a+b)))
                if not y:
                    self.assertEqual(error,F(d,2*(a+b)))

    def test_117(self):
        for sets in product(({1},{3},{1,3}),repeat=3):
            q=sum(F(sum(a&b&c),sum(a)*sum(b)*sum(c)) for a,b,c in product(sets,repeat=3))
            u=[sum(F(1,sum(a)) for a in sets if i in a) for i in [1,3]]
            self.assertEqual(q,u[0]**3+3*u[1]**3)
            self.assertGreaterEqual(q,F(27,16))
            self.assertEqual(q==F(27,16),u[0]==u[1])

    def test_123(self):
        p=[F(1,6),F(1,3),F(1,2)]
        for t in [F(1),F(1,5),F(1,10000)]:
            x=[1+t,1,1]
            mean=lambda k:sum(w*a**k for w,a in zip(p,x))
            self.assertEqual((mean(3)-mean(1)**3)/(mean(2)-mean(1)**2),3+(1+p[0])*t)

    def test_128(self):
        for a in product(range(1,5),repeat=4):
            c=[sum(i>=k for i in a) for k in range(1,max(a)+1)]
            h=sum(1/k for t in a for k in range(1,t+1))
            self.assertAlmostEqual(h,sum(v/k for k,v in enumerate(c,1)))
            self.assertLess(h*h,pi*pi/3*sum(i*t for i,t in enumerate(a,1)))

    def test_136(self):
        for x,y in product([(1,0),(0,1),(F(3,5),F(-4,5)),(-1,0)],repeat=2):
            for w in product([0,F(1,3),1],repeat=2):
                self.assertLessEqual(sum(c*(a*a-b*b) for c,a,b in zip(w,x,y))**2+
                                     sum(a*b for a,b in zip(x,y))**2,1)

    def test_140(self):
        for n in (1,2,3):
            for x in product((1,2,3),repeat=2*n):
                if sum((t+2)**n for t in x)>=2*n*prod(x):
                    gap=4**n*sum((t+1)**n for t in x)-3**n*2*n*prod(x)
                    self.assertGreaterEqual(gap,0)
                    self.assertEqual(gap==0,set(x)=={2})

    def test_143(self):
        for x in product((-2,0,1),repeat=3):
            f=lambda p:sum(abs(a)**p for a in x)**(1/p)
            for p,q in [(0.25,0.75),(2,1),(3,3)]:
                d=f(p)+f(q)-2*f((p+q)/2)
                self.assertGreaterEqual(d,-1e-9)
                self.assertEqual(abs(d)<1e-9,p==q or x.count(0)>=2)

    def test_152(self):
        for x in product((-1,0,1),repeat=5):
            q=sum((5-abs(i-j))*x[i]*x[j] for i,j in product(range(5),repeat=2))
            self.assertEqual(q,sum(t*t+(sum(x)-t)**2 for t in accumulate(x)))
            self.assertGreaterEqual(2*q,sum(t*t for t in x))
        for n in [2,7,10000]:
            p=[0]+[(-1)**i for i in range(1,n)]+[0]
            self.assertEqual(sum((a-b)**2 for a,b in zip(p,p[1:])),4*n-6)
            self.assertEqual(2*sum(t*t for t in p),2*(n-1))

    def test_153(self):
        for x in product((-1,0,1),repeat=5):
            y=[a-sqrt(sum(b*b for b in x[:i])) for i,a in enumerate(x)]
            self.assertLessEqual(sum(a*a for a in x),5*sum(2**(4-i)*b*b for i,b in enumerate(y)))
        s=1
        for m in range(2,101):
            s+=s
            self.assertEqual(s,2**(m-1))
        self.assertGreater(s,100*1.9**99)

    def test_156(self):
        for a in product(range(4),repeat=5):
            if any(a[i+j-1]>a[i-1]+a[j-1] for i in range(1,5) for j in range(1,6-i)):
                continue
            d=sum(F(t,k*k)-F(a[-1],5*k) for k,t in enumerate(a,1))
            self.assertGreaterEqual(d,0)
            self.assertEqual(d==0,all(t==k*a[0] for k,t in enumerate(a,1)))

    def test_164(self):
        for a in [(1,),(2,2),(2,3,6),(2,3,7,42),(2,3,7,43,1806)]:
            n=len(a)
            self.assertEqual(sum(F(1,t) for t in a),1)
            for i,t in enumerate(a):
                self.assertLessEqual(t,(n-i)*prod(a[:i]))
                self.assertLessEqual(t,n**(2**i))

    def test_169(self):
        for n in [2,3,5,2025]:
            r=F(n,n-1)
            ratios={r,1/r} if n>5 else {F(a,b) for a,b in product(range(1,n+1),repeat=2) if a!=b}
            self.assertEqual(min(sum(x) for x in product(ratios,repeat=4) if prod(x)==1),2*(r+1/r))

    def test_177(self):
        for k in range(1,5):
            for a in product([1,2**(k-1),2**k],repeat=5):
                counts=[0]*k
                s=0
                for t,p in zip(a,accumulate(x*x for x in a)):
                    j=min(k-1,t.bit_length()-1)
                    counts[j]+=1
                    self.assertLessEqual(t*t*counts[j],4*p)
                    s+=t/sqrt(p)
                self.assertLess(s,4*sqrt(k*len(a)))

    def test_179(self):
        lo=[1]*40+[max(i,18) for i in range(1,61)]
        hi=[0]*40+list(range(1,60))+[253]
        for a,v in [(lo,77573),(hi,134219)]:
            self.assertEqual(sum(a),2023)
            self.assertEqual(sum(t*t for t in a),v)
        for t in range(1,10):
            self.assertTrue(77573<sum((x*t+y*(10-t))**2 for x,y in zip(lo,hi))/100<134219)

    def test_183(self):
        for ratios in [(3,2,2,1,1),(2,)*5,(4,4,4,4,3)]:
            x=[1]+list(accumulate(ratios,lambda a,b:a*b))
            z=[sum(comb(n,i)*x[i] for i in range(n+1)) for n in range(6)]
            for n in range(1,5):
                d=z[n]**2-z[n-1]*z[n+1]
                self.assertGreaterEqual(d,0)
                self.assertEqual(d==0,len(set(ratios[:n+1]))==1)

    def test_185(self):
        for a in product((1,2,3),repeat=5):
            s=sum(a)
            b=min(abs(2*sum((a+a)[i:i+k])-s) for i in range(5) for k in range(6))
            self.assertLessEqual(s*b,sum(t*t for t in a))
            if len(set(a))==1:
                self.assertEqual(b,a[0])

    def test_199(self):
        for n in (1,4,25,100):
            for i in range(1,n+1):
                self.assertLess(sum(sqrt(i/j)/max(i,j) for j in range(1,n+1)),4)
        for a in product((-1,0,2),repeat=4):
            self.assertLessEqual(sum(F(x*y,max(i,j)) for i,x in enumerate(a,1)
                                     for j,y in enumerate(a,1)),4*sum(t*t for t in a))
