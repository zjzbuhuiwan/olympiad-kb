"""v2.21 certificates: finite checks complement, never replace, proofs."""
import math, runpy, unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=runpy.run_path(str(ROOT/'tools/research_lecture.py'))
class V221Research(unittest.TestCase):
    def test_new_proofs_and_discovery(self):
        rows,methods,_=D['assets'](ROOT)
        ix=D['proof_index'](ROOT)
        self.assertEqual(set(ix),{r['proof_ref'] for r in rows})
        ids={f'lecture24.functional.{n:03d}.proof.01' for n in (9,10,14,17,27,28,34)}
        ids|={f'lecture24.polynomial.{n:03d}.proof.01' for n in (43,45,47,55,57)}
        self.assertTrue(ids<=set(ix))
        self.assertTrue(all(ix[k][1]=='as_stated' for k in ids))
        self.assertEqual(sum(len(r['operations']) for r in rows if r['proof_ref'] in ids),27)
    def test_simplex_coordinates(self):
        for a,b,c in [(1,2,3),(2,7,11),(5,5,5)]:
            x,y,z=F(a,b),F(b,c),F(c,a)
            self.assertEqual(x*y*z,1)
            self.assertEqual([1/(1+x+1/y),1/(1+y+1/z),1/(1+z+1/x)],[F(b,a+b+c),F(c,a+b+c),F(a,a+b+c)])
        for u,v,w in [(F(1,2),F(1,3),F(1,6)),(F(1,4),F(1,4),F(1,2))]:
            x,y,z=[(1-t)/(2*t) for t in (u,v,w)]
            self.assertEqual(x+y+z+1,4*x*y*z)
    def test_complete_tail_family(self):
        for a in range(2,12):
            def f(n): return a if n<a else n+1
            self.assertEqual(min(f(n) for n in range(1,40)),a)
            for n in range(1,40): self.assertEqual(f(f(n)),f(n)+1)
        self.assertEqual((lambda n:3 if n<3 else n+1)(1),(lambda n:3 if n<3 else n+1)(2))
    def test_ballot_coefficients(self):
        row=[1]
        for n in range(31):
            for j,x in enumerate(row):
                d=(n-j)//2
                expected=(math.comb(n,d)-(math.comb(n,d-1) if d>=1 else 0)) if (n-j)%2==0 else 0
                self.assertEqual(x,expected)
            nxt=[0]*(len(row)+1)
            for j,x in enumerate(row):
                nxt[j+1]+=x
                if j: nxt[j-1]+=x
            row=nxt
    def test_binomial_perturbation_envelope(self):
        # Exact comparison of squared maximum with 1; sample exact ratio before taking sqrt.
        for n in range(3,50):
            v=F(n-2,n)
            self.assertLess((F(n,2)**2)*(1-v)**2*v**(n-2),1)
            self.assertEqual((F(n,2)**2)*(1-v)**2*v**(n-2),v**(n-2))
    def test_square_difference_cover_and_avoidance(self):
        for t in range(1,40):
            self.assertEqual((t+1)**2-t*t,2*t+1)
            self.assertEqual((t+2)**2-t*t,4*t+4)
        for m in range(1,9):
            M=m+20
            K=M+10
            w=K*K+((-K*K-m)%4)
            self.assertEqual((w+m)%4,0)
            self.assertTrue(all(math.isqrt(w+v)**2!=w+v for v in range(1,M+1)))
    def test_modular_return_divisibility(self):
        for p in (2,3,5,7,11,13):
            for a in range(p):
                for b in range(p):
                    x=0; hits=[]
                    for n in range(1,4*p+1):
                        x=(a*x*x+b*x+1)%p
                        if x==0: hits.append(n)
                    if hits:
                        t=hits[0]
                        self.assertTrue(2<=t<=p)
                        self.assertEqual(hits,list(range(t,4*p+1,t)))
if __name__=='__main__':unittest.main()
