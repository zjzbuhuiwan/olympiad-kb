"""Small independent checks of the four-volume Wang research batch."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path
from cmath import exp, pi
import json
import unittest

COL = Path(__file__).resolve().parents[1] / "research/collections/wang-inequalities-400"
PAGES = {'wang400.v1.020': 13, 'wang400.v1.044': 24, 'wang400.v1.080': 41, 'wang400.v2.004': 53, 'wang400.v2.086': 96, 'wang400.v2.097': 103, 'wang400.v3.060': 134, 'wang400.v3.074': 140, 'wang400.v3.084': 146, 'wang400.v3.098': 154, 'wang400.v4.003': 159, 'wang400.v4.020': 172, 'wang400.v4.021': 173, 'wang400.v4.055': 200}


class Wang235(unittest.TestCase):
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

    def test_v1_020(self):
        for n in range(2,6):
            for raw in product((1,2,3),repeat=n):
                a = [F(x,sum(raw)) for x in raw]
                s = sum(x*y/(1-(x-y)**2) for x,y in zip(a,a[1:]+a[:1]))
                self.assertLessEqual(s,F(1,2))
                self.assertEqual(s==F(1,2),n==2)

    def test_v1_044(self):
        for m in range(3,7):
            xs = [x for x in product(range(1,m+1),repeat=3) if sum(x)==m]
            ys = [y for y in product(range(m+1),repeat=3) if sum(y)==m]
            vals = [sum(F(a,a+b) for a,b in zip(x,y)) for x,y in product(xs,ys)]
            self.assertEqual(max(vals),3-F(m,2*m-2))
            self.assertEqual(vals.count(max(vals)),3)

    def test_v1_080(self):
        for n in range(3,25):
            b = F(n-2,n-1)
            self.assertEqual(n-b+n*n*b,n*n-2)
            self.assertEqual(n-b+n*b,2*n-2)
            self.assertEqual(2+4*(n-2),4*n-6)
            self.assertEqual(min((i-1)*(n-i) for i in range(2,n)),n-2)

    def test_v2_004(self):
        for n in range(1,8):
            for A,B in [(F(1,2),F(1,2)),(F(-4,7),F(2,3))]:
                target = n-1+(A+B)%1
                a = [(target-B)/n]*n
                a[-1] += A+B-target
                self.assertEqual(sum(a),A)
                self.assertEqual(n*sum((x+B/n)%1 for x in a), n*target)

    def test_v2_086(self):
        self.assertEqual([(5*3**i+2*(-4)**i)/7 for i in range(1,5)], [1,11,1,131])
        for n in range(1,50):
            self.assertEqual(any(3*n-7*m==n for m in range(n+1)),n%7==0)

    def test_v2_097(self):
        for n in range(1,10):
            roots = [exp(2j*pi*k/n) for k in range(n)]
            for z in roots+[0,0.25,0.25j]:
                vals = []
                for k,r in enumerate(roots):
                    v = r
                    for i,s in enumerate(roots):
                        if i!=k:
                            v *= z-s
                    vals.append(v)
                self.assertAlmostEqual(abs(sum(vals)-n),0)
                self.assertEqual(abs(sum(map(abs,vals))-n)<1e-8,
                                 z in roots or z==0 or n==1 or (n==2 and z==0.25))

    def test_v3_060(self):
        for n in range(1,6):
            for x in combinations_with_replacement(range(-2,5),n):
                score = sum(abs(abs(a-b)-2) for a,b in product(x,repeat=2))
                ok = True
                for shift in (0,1):
                    u = [(v+shift)//2 for v in x]
                    ok &= max(u)-min(u)<=2 and abs(sum((-1)**i for i in u))<=1
                self.assertGreaterEqual(score,2*((n*n+1)//2))
                self.assertEqual(score==2*((n*n+1)//2),ok)

    def test_v3_074(self):
        for n in range(2,40):
            d = [2*j-n-1 for j in range(1,n+1)]
            z = [sum(d[:k]) for k in range(n)]
            peak = max(abs(n*t-sum(z)) for t in z)
            self.assertEqual(sum(t*t for t in d)*n*(n*n-1),12*peak**2)

    def test_v3_084(self):
        for n in range(2,10):
            g = [j^(j>>1) for j in range(2**n)]
            val = sum(bin(a&b).count("1")*bin(a|b).count("1") for a,b in zip(g,g[1:]+g[:1]))
            self.assertEqual(val,2**(n-2)*(n*n+n-2))

    def test_v3_098(self):
        for n in range(1,9):
            best = max(sum(f[v]-v for v in f) for f in combinations_with_replacement(range(n),n))
            self.assertEqual(best,(n-1)**2//4)

    def test_v4_003(self):
        for n in range(2,16):
            t = ((n-2)/(2*(n-1)))**0.5
            x = [(1-t)/n]*n
            x[0] += t
            s = [sum(x[i]*x[(i+j)%n] for i in range(n)) for j in range(n)]
            self.assertAlmostEqual(s[0],0.5)
            for z in s[1:]:
                self.assertAlmostEqual(z*s[0],1/(4*(n-1)))

    def test_v4_020(self):
        spans = [(a,b) for a in range(4) for b in range(a+1,5)]
        for intervals in combinations_with_replacement(spans,3):
            value = sum(F(4,max(b,d)-min(a,c)) for (a,b),(c,d) in product(intervals,repeat=2)
                        if min(b,d)>=max(a,c))
            density = [sum(F(4,b-a) for a,b in intervals if a<=j<b) for j in range(4)]
            self.assertGreaterEqual(value,sum(w*w for w in density)/4)
            self.assertGreaterEqual(value,9)

    def test_v4_021(self):
        vectors = [(F(a,5),F(b,5)) for a,b in ((0,5),(5,0),(3,4),(4,-3))]
        for x,y in product(vectors, repeat=2):
            for lo,hi in product((F(1,2),F(1)),(F(1),F(3))):
                def dot(a,b):
                    return lo*a[0]*b[0]+hi*a[1]*b[1]
                c = sum(u*v for u,v in zip(x,y))
                v = dot(x,x)+c*c-dot(x,y)**2/dot(y,y)
                self.assertTrue(lo<=v<=hi)
                for j,l in enumerate((lo,hi)):
                    self.assertEqual(v==l,(1-l)*c*c==0 and
                                     (lo==hi or x[1-j]==c*y[1-j]))

    def test_v4_055(self):
        for rows in product(range(8), repeat=3):
            sizes = [bin(x).count("1") for x in rows]
            freq = [sum((x>>j)&1 for x in rows) for j in range(3)]
            val = sum(bin(a).count("1")*bin(a&b).count("1") for a,b in product(rows,repeat=2))
            self.assertGreaterEqual(9*val,sum(sizes)**3)
            self.assertEqual(9*val==sum(sizes)**3,len(set(sizes))==len(set(freq))==1)
