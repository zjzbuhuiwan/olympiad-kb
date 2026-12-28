"""第 2 册新增条目的独立算例、极值及恒等式校验。"""
import itertools as it
import math
import unittest
from fractions import Fraction as Q


def parts(total, length):
    if length == 1:
        yield (total,)
    else:
        for head in range(total+1):
            for tail in parts(total-head, length-1):
                yield (head,)+tail


class Wang239Volume2(unittest.TestCase):
    def test_108(self):
        for n in (2, 4, 6, 8):
            a = [i for i in range(1, 3*n) if math.gcd(i, 6)==1]
            values = [sum(k*3**r for k, r in zip(a, x)) for x in parts(n, n)]
            self.assertEqual(min(values), 7*n*n//2)
            self.assertEqual(values.count(min(values)), 1)

    def test_111(self):
        for a in it.product(range(-2, 3), repeat=5):
            s = abs(sum(a))
            m = max(map(abs, a))
            if not m:
                continue
            t = list(it.accumulate(i*v for i,v in enumerate(a, 1)))
            n = max(map(abs, t))
            self.assertLess(s*s, 2*m*n)
            k = (s+m-1)//m
            self.assertLessEqual(k*s, n+k*(k-1)*m//2)

    def test_122(self):
        for n in range(1, 6):
            c = Q(3*2**(n-1)-2, 2**n-1)
            for a in it.combinations(range(16, 0, -1), n):
                v = Q(sum(math.lcm(x, y) for x,y in zip(a,a[1:]+a[:1])),sum(a))
                self.assertGreaterEqual(v,c)
                self.assertEqual(v==c, all(x==2*y for x,y in zip(a,a[1:])))

    def test_124(self):
        for x,y,z in it.product(range(8), repeat=3):
            self.assertLessEqual(3*sorted((x,y,z))[1],3*x+2*y-2*min(x,y)+min(y,z))
        a = (0,2,1)
        self.assertEqual(3*sum(sorted((a[i],2*a[i-2],4*a[i-1]))[1] for i in range(3)),7*sum(a))

    def test_129(self):
        for a in it.combinations(range(1, 11), 5):
            s = list(it.accumulate(a))
            p = [Q(x,y) for x,y in zip(a,s)]
            v = math.prod(Q(a[i-1]*a[i],s[i]**2) for i in range(1,len(a)))
            self.assertEqual(v,p[-1]*(1-p[-1])*math.prod(t*t*(1-t) for t in p[1:-1]))
            self.assertLessEqual(v,Q(1,4)*Q(4,27)**3)
        for n in range(2, 21):
            self.assertEqual(Q(((3**n-1)//2)**2,3**(2*n-3)),Q(27,4)*(1-Q(1,3**n))**2)

    def test_131(self):
        for theta in [0,0.3,1.8,math.pi]:
            a = [0]*34+[theta]+[math.pi]*14
            v = sum((i+1)*(j+1)*math.cos(a[i]-a[j]) for i,j in it.combinations(range(49),2))
            self.assertAlmostEqual(v,-19600)
        self.assertEqual(sum(range(35)),sum(range(36,50)))

    def test_133(self):
        for n in range(1,6):
            best = -1000
            for x in it.product((-1,1),repeat=2*n):
                t = sum(x)//2
                value = sum((j-i-n)*x[i]*x[j] for i,j in it.combinations(range(2*n),2))
                self.assertEqual(value,n*n-sum((sum(x[:i])-t)**2 for i in range(2*n)))
                best = max(best,value)
            self.assertEqual(best,n*n-n)

    def test_137(self):
        for n in (4,5):
            opts = tuple(parts(n-1,n))
            for a,b in it.product(opts,repeat=2):
                v = sum(u*(u+w) for u,w in zip(a,b))
                d = sum(w*(u+w) for u,w in zip(a,b))
                self.assertLessEqual(v,(n-1)*d)
                self.assertEqual(v==(n-1)*d, max(a)==n-1 and max(b)==1 and b[a.index(n-1)]==0)

    def test_141(self):
        for n in (4,5,6):
            best = 1000
            for t in parts(n,n):
                for signs in it.product((-1,1),repeat=n):
                    a = [u*v for u,v in zip(t,signs)]
                    best = min(best,sum(abs(x+y) for x,y in it.combinations(a,2)))
            self.assertEqual(best,n*(n-1)-2*(n*n//4))

    def test_145(self):
        for scale in (10**7,10**9,10**11):
            a = [scale**2+i*scale if i%2 else i for i in range(1,2020)]
            self.assertEqual(len(set(a)),2019)
            v = math.fsum(a[i]/abs(a[(i+1)%2019]-a[(i+2)%2019]) for i in range(2019))
            self.assertGreater(v,1010)
            self.assertLess(v,1010+4/scale)

    def test_154(self):
        for a in parts(12,5):
            v = sum(x*y*abs(x-y) for x,y in it.combinations(a,2))
            m = max(a)
            r = sum(x*x for x in a)
            self.assertLess(27*v,4*12**3)
            if m<=6:
                self.assertLessEqual(m*v,m*12*r-r*r)
            else:
                self.assertLessEqual(v,m*m*(12-m)+(12-2*m)*(r-m*m))

    def test_158(self):
        a = (Q(3,4),Q(7,4),Q(11,4),Q(17,4))
        d = [u*u-v*v for u,v in zip(a,(0,)+a)]
        for t in it.product(range(-2,3),repeat=4):
            x = [u*v for u,v in zip(a,t)]
            energy = sum(min(u,v)/max(u,v)*s*r for u,s in zip(a,x) for v,r in zip(a,x))
            self.assertEqual(energy,sum(w*sum(t[i:])**2 for i,w in enumerate(d)))
            for u,s in zip(a,x):
                self.assertLessEqual(s*s*(u*u-Q(1,4)),energy*u**3)
        self.assertEqual(1/d[1]+1/d[2],a[1]/(a[1]**2-Q(1,4)))

    def test_161(self):
        for c in (Q(-3,4),Q(0),Q(1,2),Q(9,10),Q(49,50)):
            m = int(2/(1-c))+1
            for j in range(m+1):
                coeff = math.comb(m,j)-2*(1+c)*(math.comb(m-2,j-1) if j else 0)
                self.assertEqual(coeff/math.comb(m,j),1-2*(1+c)*j*(m-j)/(m*(m-1)))
                self.assertGreater(coeff,0)
            p = q = 1-2*c
            a = [1,-p,p*p-q]
            for _ in range(200):
                a.append(-p*a[-1]-q*a[-2]-a[-3])
            self.assertTrue(any(x<0 for x in a[-m-2:]))

    def test_167(self):
        for n in range(1,6):
            for a in it.combinations(range(1,10),n):
                v = sum(Q(1,t) for t in a)*sum(t**3 for t in a)-sum(a)**2
                self.assertEqual(v,sum(Q((x*x-y*y)**2,x*y) for x,y in it.combinations(a,2)))
                self.assertGreaterEqual(3*v,n*n*(n*n-1))
        m = 10**6
        self.assertLess((Q((2*m+1)**2,m*(m+1))+Q(2,m))/12,Q(1,3)+Q(1,m))

    def test_168(self):
        u = (0,-21,-2,9,17,23,28)
        table = [[min(i*j*k-u[i]-u[j]-u[k] for k in range(j,7)) for j in range(i,7)] for i in range(1,7)]
        self.assertEqual(table,[[20,7,2,0,0,1],[0,0,0,6,18],[0,5,20,43],[13,37,71],[56,101],[132]])
        cols = [t[i:]+t[:i] for t in ((1,5,6),(2,3,4)) for i in range(3)]
        self.assertTrue(all(sorted(row)==list(range(1,7)) for row in zip(*cols)))
        self.assertEqual(sum(map(math.prod,cols)),3*sum(u))

    def test_170(self):
        n = 4
        for a in it.combinations_with_replacement(range(4*n+1),n):
            occupied = {min(v//2,2*n-1) for v in a}
            centers = [2*j+1 for j in range(2*n) if j not in occupied][:n]
            self.assertEqual(len(centers),n)
            mean = sum(4/abs(t-v) for t in centers for v in a)
            self.assertLess(mean,8*n*sum(1/(2*i+1) for i in range(n)))

    def test_182(self):
        for a in it.product(range(-2,3),repeat=4):
            e = [sum(math.prod(t) for t in it.combinations(a,k)) for k in range(5)]
            r2 = e[1]**2+2*abs(e[2])
            for k in range(1,5):
                self.assertEqual(k*e[k],sum((-1)**(j-1)*sum(x**j for x in a)*e[k-j] for j in range(1,k+1)))
                self.assertLessEqual(e[k]**2,r2**k)
                self.assertEqual(e[k]**2==r2**k,e[2]==0 if k==1 else not any(a))

    def test_191(self):
        for x in range(11):
            for y in range(x+1):
                self.assertEqual(8*x**3*(x-y)-2*(x**4-y**4),3*(x*x-y*y)**2+(x-y)**3*(3*x+y))
        for n in (1,10,100,1000):
            a = [math.sqrt(k/n) for k in range(n+1)]
            z = n*(math.fsum(x**3*(x-y) for x,y in zip(a[1:],a))-0.25)-3/8
            self.assertGreater(z,0)
            self.assertLessEqual(z,sum(1/i for i in range(1,n+1))/(2*n))

    def test_198(self):
        for n in (2,3,4):
            d = 2*n
            v = max(sum(x*(y%d) for i,x in enumerate(a) for j,y in enumerate(a) if i!=j)
                    for a in parts(n*d,n))
            self.assertEqual(Q(v,d*d),(n-1)**2+Q(n-1,4*n))

    def test_200(self):
        for p in (3,5,7,11,13,17):
            sq = {i*i%p for i in range(1,p)}
            def chi(t):
                return 0 if t%p==0 else (1 if t%p in sq else -1)
            matrix = [[chi(i+j) for j in range(1,p+1)] for i in range(1,p+1)]
            def apply(v):
                return [sum(x*y for x,y in zip(row,v)) for row in matrix]
            for i,row in enumerate(matrix):
                self.assertEqual(apply(row),[p*(i==j)-1 for j in range(p)])
            a = apply(range(1-p,p,2))
            b = apply(a)
            v = sum(abs(x-y) for x,y in it.combinations(b,2))
            self.assertEqual(3*v*v,p*p*(p*p-1)*sum(x*x for x in a))


if __name__ == '__main__':
    unittest.main()
