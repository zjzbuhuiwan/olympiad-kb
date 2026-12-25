"""Finite certificates for v2.22 research; not independent proof verification."""
import math, runpy, unittest
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
ROOT=Path(__file__).resolve().parents[1]
D=runpy.run_path(str(ROOT/'tools/research_lecture.py'))
class V222Research(unittest.TestCase):
    def test_proof_discovery_coverage(self):
        rows,methods,_=D['assets'](ROOT)
        ix=D['proof_index'](ROOT)
        self.assertEqual(set(ix),{r['proof_ref'] for r in rows})
        ids={f'lecture24.functional.{n:03d}.proof.01' for n in (29,30,33)}
        ids|={f'lecture24.polynomial.{n:03d}.proof.01' for n in (44,49,50,58,59)}
        self.assertTrue(ids<=set(ix))
        self.assertEqual(sum(len(r['operations']) for r in rows if r['proof_ref'] in ids),22)
    def test_rare_value_constructions(self):
        for b in range(2,8):
            def f(n):
                if not n:return 0
                q=b
                while n% b==0:n//=b;q*=b
                return q
            for x in range(-30,31):
                for y in range(-30,31):
                    self.assertEqual(f(f(x+y)+y),f(f(x)+y))
            self.assertEqual([x for x in range(-40,41) if f(x)==0],[0])
    def test_shifted_factorial_sufficiency(self):
        for h in range(-3,4):
            for s in range(1,4):
                roots=[-h,1-h,4-h]
                for n in range(15,25):
                    v=6*math.prod((n-a)**s for a in roots)
                    self.assertEqual(math.factorial(n+h)**s % v,0)
    def test_interval_lifting(self):
        for p in (5,13,17,29,37,41):
            for t in range(1,p+1):
                hits=sum((k*k+1)%p==0 for k in range(t,t+p-1))
                successes=sum(math.prod(k*k+1 for k in range(t+j*p,t+j*p+p-1))%(p*p)==0 for j in range(p))
                self.assertEqual(successes,p if hits==2 else 1)
    def test_matching_coefficients(self):
        c=[0,2,0,4,1,3,2,0,5,1,4]
        prev,cur={}, {0:1}
        for r in range(1,11):
            nxt={i+1:v for i,v in cur.items()}
            for i,v in prev.items():nxt[i]=nxt.get(i,0)+c[r-1]*v
            prev,cur=cur,nxt
            expected={}
            for k in range(r//2+1):
                expected[r-2*k]=sum(math.prod(c[i] for i in M) for M in combinations(range(1,r),k) if all(b-a>=2 for a,b in zip(M,M[1:])))
            self.assertEqual({i:v for i,v in cur.items() if v},{i:v for i,v in expected.items() if v})
    def test_two_shifted_cauchy_partitions(self):
        import random
        rng=random.Random(222)
        for n in range(2,15):
            for _ in range(30):
                c=[rng.randrange(8) for _ in range(2*n-1)]
                S=sum(c);R=sum(x*x for x in c);E=sum(a*b for a,b in zip(c,c[1:]))
                self.assertLessEqual(F(S*S,n),R+E)
                A=sum(c[:n-1])
                if F(S*S,n)==R+2*E+2*A:self.assertEqual(S,0)
if __name__=='__main__':unittest.main()
