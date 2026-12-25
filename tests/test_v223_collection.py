"""Staged collection invariants and finite certificates; not independent math review."""
import sys, unittest, math
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from olympiad_kb import collection_stage as C, lecture

class V223Collection(unittest.TestCase):
    def test_all_occurrences_and_source_boundaries(self):
        r=C.verify();self.assertTrue(r['ok'],r['errors']);self.assertEqual(r['counts']['occurrences'],400)
        self.assertEqual(r['counts']['pages'],242)
        self.assertEqual(r['counts']['pending_occurrences'],381)
    def test_staged_proofs_are_not_default_proofs(self):
        ids={c['id'] for c in lecture.list_cases()}
        self.assertFalse(any(c['id'] in ids for c in C.load('cases.json')))
        a=C.case('wang400.v1.036');self.assertEqual(a['links'][0]['target_occurrence'],'basic-ineq.222');self.assertFalse(a['case']['approved_proofs'])
    def test_search_and_issue_scope(self):
        s=C.search('前缀',10);self.assertGreater(s['total'],0);self.assertTrue(all(c['retrieval_scope']=='research_only' for c in s['items']))
        for n in (1,6):
            r=C.case(f'wang400.v1.{n:03}');self.assertEqual(r['research'][0]['statement_scope'],'clarified_domain');self.assertTrue(r['issues'])
    def test_general_weighted_zero_certificate(self):
        for a in [(F(1),F(2),F(3)),(F(1,2),F(5,3)),(F(4),F(4),F(4))]:
            S=sum(a);x=[S-y for y in a]
            for t in [F(1,3),F(1),F(4)]:
                self.assertEqual(S*S*(1-sum(t/(t+z) for z in x)),sum((y-t)*z+z*(y-t)**2/(t+z) for y,z in zip(a,x)))
    def test_affine_support(self):
        for k in range(1,500):
            y=math.sqrt(k);L=math.sqrt(2)-1+(k-2)*(math.sqrt(3)-math.sqrt(2));self.assertLessEqual(y-math.floor(y),L+1e-12)
    def test_cyclic_budget_and_sharpness(self):
        for t in [F(1,2),F(1),F(2)]:
            Q=t*t+t
            for B in [2*Q+1,2*Q+2]:
                self.assertEqual(Q*Q+Q+(B-2*Q-1)*t,t**4+B*t)
    def test_reciprocal_equivalence(self):
        for n in range(1,12):
            a=[F(i) for i in range(1,n+1)];b=[1/x for x in a]
            self.assertEqual(sum(F(k)/sum(a[:k]) for k in range(1,n+1)),sum(F(k)/sum(1/x for x in b[:k]) for k in range(1,n+1)))
    def test_telescope(self):
        for a in [(F(1,2),F(1,2)),(F(1),F(3),F(0),F(2))]:
            self.assertEqual(sum(x*math.prod(1+y for y in a[:i]) for i,x in enumerate(a)),math.prod(1+x for x in a)-1)
if __name__=='__main__':unittest.main()
