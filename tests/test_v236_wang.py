"""Small independent checks of the four-volume Wang research batch."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path
from math import prod, pi, sin, tan, sqrt, log
from itertools import permutations, combinations
from hashlib import sha256
import json
import unittest

COL = Path(__file__).resolve().parents[1] / "research/collections/wang-inequalities-400"
PAGES = {'wang400.v1.019': 12, 'wang400.v1.025': 14, 'wang400.v1.063': 33, 'wang400.v1.068': 35, 'wang400.v1.073': 37, 'wang400.v2.020': 61, 'wang400.v2.032': 68, 'wang400.v2.046': 75, 'wang400.v2.081': 94, 'wang400.v2.089': 98, 'wang400.v3.012': 112, 'wang400.v3.014': 113, 'wang400.v3.016': 114, 'wang400.v3.026': 119, 'wang400.v3.042': 126, 'wang400.v4.009': 164, 'wang400.v4.029': 178, 'wang400.v4.030': 179, 'wang400.v4.062': 207, 'wang400.v4.078': 221}


class Wang236(unittest.TestCase):
    def test_staged_metadata(self):
        rows = json.loads((COL/"research.json").read_text(encoding="utf8"))
        cases = json.loads((COL/"cases.json").read_text(encoding="utf8"))
        for cid, page in PAGES.items():
            c, = [x for x in cases if x["id"] == cid]
            p, = [x for x in c["approved_proofs"] if x["id"] == cid+".proof.01"]
            r, = [x for x in rows if x["proof_ref"] == p["id"]]
            self.assertEqual(c["locator"]["page_start"], page)
            self.assertEqual(c["retrieval_scope"], "research_only")
            self.assertEqual(r["source_ids"], [c["source_id"]])
            self.assertIn(c["collection_tags"][1], p["proof_origin"])
            self.assertEqual(r["occurrence_id"], cid)
            self.assertIsNone(r["canonical_id"])
            self.assertFalse(p["independent_expert_review"] or r["independent_expert_review"])
            self.assertIn("no student evidence",r["teaching_status"])
            ll = r["learning_layers"]
            self.assertTrue(p["prerequisites"])
            self.assertEqual(ll["minimal_prerequisites"],p["prerequisites"])
            self.assertEqual(len(r["operations"]),2)
            self.assertEqual([o["id"] for o in r["operations"]],
                             [o["operation_id"] for o in ll["target_operations"]])

            for k in ("proof","statement"):
                self.assertEqual(sha256(p[k].encode()).hexdigest(),r[k+"_sha256"])

    def test_019(self):
        for x in product(range(1,5),repeat=4):
            a = 3*max(x)*sum(i*v for i,v in enumerate(x,1))
            b = 5*sum(i*j for i,j in combinations(x,2))
            self.assertGreaterEqual(a,b)
            self.assertEqual(a==b,len(set(x))==1)

    def test_025(self):
        pairs = [(i,j) for i in range(1,4) for j in range(i,5)]
        for a in product(pairs,repeat=3):
            b = 3*prod(F(j,i) for i,j in a)
            value = prod(F(j+1,i+1) for i,j in a)
            self.assertLessEqual(value,(b+1)/4)
            inc = [i for i,j in a if i<j]
            self.assertEqual(value==(b+1)/4,inc in ([],[3]))

    def test_063(self):
        for n in range(1,4):
            for v in product((1,2,3),repeat=2*n):
                d = prod(abs(a-b) for a,b in zip(v,v[1:]+v[:1]))
                gap = sum(v)**(2*n) - n**(2*n)*(d+4**n*prod(v))
                self.assertGreaterEqual(gap,0)
                self.assertEqual(gap==0,n==1 or len(set(v))==1)

    def test_068(self):
        for a in product(range(1,6),repeat=4):
            if all(36*x>11*y*y for x,y in zip(a,a[1:])):
                val = prod(4*x-y*y for x,y in zip(a,a[1:]+a[:1]))
                self.assertLessEqual(val,4**4)
                self.assertEqual(val==4**4,set(a)=={2})

    def test_073(self):
        for a in permutations((1,2,2)):
            for b in permutations((-2,2,-1)):
                if sum(x*y for x,y in zip(a,b))==0:
                    self.assertEqual(sum((9-sum(a)*x-sum(b)*y)**2 for x,y in zip(a,b)),
                                     9*(27-sum(a)**2-sum(b)**2))

    def test_120(self):
        for n in range(1,10):
            f = lambda t:sum(abs(sin(t-j*pi/n)) for j in range(n))
            self.assertAlmostEqual(f(0),1/tan(pi/(2*n)))
            for i in range(50):
                self.assertGreaterEqual(f(i*pi/50)+1e-10,f(0))

    def test_132(self):
        for a,b in product(range(1,20),repeat=2):
            p,q=a/20,b/20
            gap = p*log(p/q)+(1-p)*log((1-p)/(1-q))-2*(p-q)**2
            self.assertGreaterEqual(gap,0)
            self.assertEqual(gap==0,a==b)

    def test_146(self):
        for n in range(2,10):
            k=n.bit_length()
            for a in product((0,1),repeat=n):
                m=sum(a)
                edges=sum(a[i-1]*a[j-1] for i,j in combinations(range(1,n+1),2) if j%i==0)
                self.assertLessEqual(2*k*edges,(k-1)*m*m)

    def test_181(self):
        for n in range(2,7):
            for points in combinations(range(10),n):
                value = sum(F(10,min(y-x,10+x-y)) for x,y in combinations(points,2))
                bound = sum(F(n*n,2*min(j,n-j)) for j in range(1,n))
                self.assertGreaterEqual(value,bound)
                self.assertEqual(value==bound,all((t-points[0])*n==10*i for i,t in enumerate(points)))

    def test_189(self):
        for n in range(1,6):
            c=F(n-1,2*n)
            for a in product((0,F(1,3),1),repeat=n):
                self.assertLessEqual(abs(F(sum(a),n)-c-prod(a)),c)

    def test_212(self):
        def value(v):
            return sum(prod(v[:i+1])*5**(len(v)-1-i) for i in range(len(v)))
        for a,b in product(product(range(1,5),repeat=3),repeat=2):
            if sum(a)==sum(b):
                rows=sorted(zip(a,b),key=lambda t:(t[0]>t[1],t[1] if t[0]<=t[1] else -t[1]))
                x,y=zip(*rows)
                self.assertLessEqual(value(x),value(y))
                self.assertEqual(value(x)==value(y),a==b)

    def test_214(self):
        for n in range(1,9):
            m,d=divmod(n,2)
            vals=[]
            for a in combinations_with_replacement((2,3,4),n):
                vals.append(sum(F(x**3,y) for x,y in zip(a,reversed(a)))/sum(x*x for x in a))
            self.assertEqual(max(vals),F(17*m+2*d,10*m+2*d))

    def test_216(self):
        for n in (2,4,6,8):
            for a in product((0,1),repeat=n):
                v=sum(a[i]*a[j]*min(j-i,n+i-j)**2 for i,j in combinations(range(n),2))
                self.assertLessEqual(16*v,n*n*sum(a)**2)
                self.assertEqual(16*v==n*n*sum(a)**2,
                                 not any(a) or (sum(a)==2 and a[:n//2]==a[n//2:]))

    def test_226(self):
        for n in range(1,9):
            for a in combinations_with_replacement(range(n+1),n):
                v=sum(x+y>=n for x,y in product(a,repeat=2))
                rhs=(2*n-n%2)*sum(a)
                self.assertLessEqual(n*v,rhs)
                opt = (0,)*(n-1)+(n,) if n%2 else (n//2,)*n
                self.assertEqual(n*v==rhs,not any(a) or a==opt)

    def test_242(self):
        for n in range(1,7):
            for a in combinations_with_replacement(range(1,6),n):
                d=min(abs(sum(s*t for s,t in zip(signs,a))) for signs in product((-1,1),repeat=n))
                gap=sum(t*t for t in a)-d*sum(a)
                self.assertGreaterEqual(gap,sum(t*t for t in a if t<d))
                self.assertEqual(gap==0,n%2==1 and len(set(a))==1)

    def test_309(self):
        for a in combinations_with_replacement(range(-3,4),5):
            gap=sum(sqrt(abs(x+y))-sqrt(abs(x-y)) for x,y in product(a,repeat=2))
            self.assertGreaterEqual(gap,-1e-10)
            self.assertEqual(abs(gap)<1e-10,all(x==-y for x,y in zip(a,reversed(a))))

    def test_329(self):
        for a,b,c,d in product(range(-2,3),repeat=4):
            v=2*(abs(a)+abs(b)+abs(c)+abs(d))+abs(a-b)+abs(c-d)+abs(a-c)+abs(b-d)
            self.assertGreaterEqual(v*v,16*(a*a+b*b+c*c+d*d))

    def test_330(self):
        n=5
        vals=[a for a in combinations_with_replacement(range(3),n) if a[0]!=a[-1]]
        def center(a):
            return [n*x-sum(a) for x in a]
        for a,b in product(vals,repeat=2):
            x,y=center(a),center(b)
            dot=sum(i*j for i,j in zip(x,y))
            self.assertGreater(dot,0)
            self.assertGreaterEqual(((n-1)*dot)**2,sum(i*i for i in x)*sum(j*j for j in y))

    def test_362(self):
        for n in range(3,6):
            for a in combinations_with_replacement(range(8),n):
                best=min(sum(min(k*t%8,-k*t%8) for t in a) for k in range(1,n+1))
                self.assertLessEqual(best*(n+1),8*((n+1)**2//4))
                if a==(2,4,6):
                    self.assertEqual(best,8)

    def test_378(self):
        for a in combinations(range(-3,5),4):
            y=[sum(F(1,i-j) for j in a if j!=i) for i in a]
            self.assertEqual(sum(t*t for t in y),2*sum(F(1,(i-j)**2) for i,j in combinations(a,2)))
            self.assertEqual(sum(i*j for i,j in zip(a,y)),6)
