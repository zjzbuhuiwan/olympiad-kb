"""Independent finite checks for the eleven ambiguous statements and the review index."""
import bisect
import itertools as it
import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import collection_stage as stage


def compositions(total, n):
    for cuts in it.combinations(range(1, total+n), n-1):
        yield tuple(b-a-1 for a,b in zip((0,)+cuts, cuts+(total+n,)))


class Audit(unittest.TestCase):
    def test_105(self):
        for start, expected in [(0, 10864), (1, 10714)]:
            bounds = {0: (0, 0)}
            for _ in range(20):
                nxt = {}
                for s, (lo, hi) in bounds.items():
                    for x in range(start, math.isqrt(520-s)+1):
                        t = s+x*x
                        a,b = nxt.get(t, (10**9, -1))
                        nxt[t] = min(a,lo+x**3), max(b,hi+x**3)
                bounds = nxt
            self.assertEqual(bounds[520], (2740, expected))

    def test_139(self):
        for k in range(2,5):
            self.assertLess(k*k*(2*k-2)**(2*k-2), (2*k-1)**(2*k-1))
        self.assertGreater(5*8**4,3*9**4)

    def test_148(self):
        def dist(x,y):
            return sum(abs(i-j) for i in x for j in y)
        for x in it.product(range(1,5), repeat=2):
            for y in it.product(range(1,4), repeat=3):
                a,b = sum(x),sum(y)
                delta = 2*a*b*dist(x,y)-a*a*dist(y,y)-b*b*dist(x,x)
                self.assertEqual(delta,2*sum((b*sum(i>t for i in x)-a*sum(i>t for i in y))**2
                                             for t in range(max(x+y))))
        self.assertGreater(2*1*2*dist([1],[2]),0)

    def test_149(self):
        def f(x):
            return sum(x[i-2]*x[i-1]*x[i] for i in range(len(x)))
        for n in range(3,9):
            t = 20
            self.assertEqual(f((-t,-t,1+2*t)+(0,)*(n-3)), (3 if n==3 else 1)*t*t*(1+2*t))
            scale = 15 if n==5 else 12
            best = max(map(f,compositions(scale,n)))
            self.assertEqual(best*{3:9,4:16,5:25}.get(n,27),scale**3)

    def test_150(self):
        for n in range(3,9):
            scale = 15 if n==5 else 12
            p,q = {3:(2,3),4:(1,2),5:(2,5)}.get(n,(1,3))
            best = positive = 0
            for x in compositions(scale,n):
                value = sum(x[i]*(x[i-1]+x[i-2]) for i in range(n))
                best = max(best,value)
                if min(x)>0:
                    positive = max(positive,value)
            self.assertEqual(best*q,scale**2*p)
            self.assertEqual(best==positive,n<=6)

    def test_180(self):
        for n in range(2,81):
            dp=[0,0,0]
            for k in range(n+1):
                dp.append(max(dp[-1],dp[-3]+math.comb(n,k)))
            self.assertEqual(3*dp[-1],2**n+(1 if n%2 else 2))

    def test_195(self):
        self.assertEqual(674*3+1,2023)
        for a,b in it.product(range(-10,11),repeat=2):
            w=complex(a,b)
            r=a*a+b*b
            self.assertAlmostEqual(abs(1+w+w*w)**2,1+2*a+4*a*a-r+2*a*r+r*r)
            if a>=0 and b*b<=3*a*a:
                self.assertGreaterEqual(abs(1+w+w*w),1)

    def test_326(self):
        cubes=[i**3 for i in range(1500)]
        def floor_root(k):
            return bisect.bisect_right(cubes,k)-1
        for q,n in it.product(range(2,51),range(1,101)):
            a,b = floor_root(q*n**3),floor_root(q*q*n**3)
            norm=b**3+q*a**3+q*q*n**3-3*q*a*b*n
            self.assertEqual(norm>0, q not in cubes)
            if q==8:
                self.assertEqual((a,b),(2*n,4*n))

    def test_344(self):
        for n in range(3,10):
            for a in it.combinations_with_replacement(range(6),n):
                p=sum(math.prod(a[:i]+a[i+1:]) for i in range(n))
                q=sum(a[i]*a[i-1] for i in range(n))
                self.assertLessEqual(p*p*n**(n-3),q**(n-1))
        self.assertGreater((2+1)**2,4*2)

    def test_349(self):
        for n in range(1,6):
            for powers in [(2,2),(1,2,2),(1.5,)*3]:
                m=len(powers)
                a=[[(i+1+j)**2 for i in range(n)] for j in range(m)]
                lhs=sum(math.prod(a[j][i] for j,i in enumerate(x))
                        for x in it.product(range(n),repeat=m) if sum(x)%n==0)
                rhs=math.prod(sum(round(t**k) for t in row)**int(6/k)
                              for row,k in zip(a,powers))
                self.assertLessEqual(lhs**6,rhs)
        self.assertGreater(sum([1,1]),math.prod([1,1]))

    def test_364(self):
        for n in range(3,12,2):
            for signs in it.product((-1,1),repeat=n-1):
                a=(0,)+signs
                corr=[sum(a[i]*a[i-j] for i in range(n)) for j in range(n)]
                self.assertTrue(all(c%2 for c in corr[1:]))
                self.assertGreaterEqual(sum(c*c for c in corr),n*(n-1))

    def test_joined_review(self):
        data=stage.review()
        self.assertEqual(data['total'],47)
        self.assertEqual((data['historical_flags'],stage.review(flagged=True)['total']),(43,41))
        for item in data['items']:
            self.assertFalse(item['independent_expert_review'])
            self.assertEqual(item['retrieval_scope'],'research_only')
            self.assertTrue(item['review_notes'])
            self.assertEqual(len(item['source_sha256']),64)
        self.assertEqual({i['occurrence_id'] for i in stage.review(
            scope='counterexample_and_corrected_statement')['items']},
            {'wang400.'+s for s in ('v1.032','v2.048','v2.049','v3.099','v4.026','v4.044','v4.049','v4.064')})

    def test_review_cli(self):
        output=subprocess.check_output([sys.executable,'-B',str(ROOT/'kb.py'),'collection','review',
                                        '--volume','v3','--flagged','--limit','1'],cwd=ROOT)
        self.assertEqual(json.loads(output),stage.review(volume='v3',flagged=True,limit=1))

    def test_duplicate_and_corrections(self):
        rows={r['occurrence_id']:r for r in stage.load('research.json')}
        for a,b in (('047','087'),('087','047')):
            self.assertIn('wang400.v2.'+b,rows['wang400.v2.'+a]['transfer'])
        self.assertNotEqual(rows['wang400.v2.047']['proof_sha256'],rows['wang400.v2.087']['proof_sha256'])
        self.assertEqual({x['occurrence_id'] for x in stage.load('issues.json')
                          if x['kind']=='proof_correction'},{'wang400.v1.081','wang400.v3.094','wang400.v3.095'})
