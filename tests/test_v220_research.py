"""Regression checks for new discovery coverage and selected mathematical certificates.
Finite examples and exact identities complement, not replace, the proofs.
"""
import json, math, runpy, unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=runpy.run_path(str(ROOT/'tools/research_lecture.py'))
class V220Research(unittest.TestCase):
    def test_all_indexed_proof_versions_covered(self):
        rows,methods,_=D['assets'](ROOT)
        self.assertEqual({r['proof_ref'] for r in rows},set(D['proof_index'](ROOT)))
        self.assertEqual(len(rows),188)
        self.assertTrue({'lecture-method.modular-orbit-and-root-capacity','lecture-method.uniform-cover-budget'}<={m['id'] for m in methods})
    def test_odd_path_matching_weights(self):
        for n in range(3,30,2):
            p,q=(n+1)//2,(n-1)//2; cover=[0]*n
            for k in range(0,n,2):
                kept=list(range(k))+list(range(k+1,n))
                for i,j in zip(kept[::2],kept[1::2]):
                    self.assertEqual(j-i,1);cover[i]+=1;cover[j]+=1
            self.assertEqual(cover,[q if i%2==0 else p for i in range(n)])
            z=[F(q,n) if i%2==0 else -F(p,n) for i in range(n)]
            self.assertEqual(sum(z),0); self.assertEqual(sum(t*t for t in z),F(p*q,n))
    def test_even_product_construction_exact(self):
        for n in range(2,42,2):
            b=[None]*(n+1);b[n-1]=F(2*(n-1));b[n]=F((2*n-1)**2)/b[n-1]
            for i in range(n-2,0,-1):b[i]=F((2*i+1)**2)/b[i+1]
            self.assertTrue(all(b[i]*b[j]<=(i+j)**2 for i in range(1,n) for j in range(i+1,n+1)))
            self.assertEqual(math.prod(b[1:]),math.prod((4*k-1)**2 for k in range(1,n//2+1)))
    def test_three_variable_threshold_identity(self):
        for a in map(F,range(1,6)):
            for b in (F(1,2),F(2),F(4)):
                for c in (F(1,3),F(2),F(6)):
                    self.assertEqual(sum(1/(1+t) for t in (a,b,c))-1,(a+b+c+2-a*b*c)/((a+1)*(b+1)*(c+1)))
    def test_quadratic_congruence_identity(self):
        for a,b,c in [(1,2,3),(-3,5,7),(2,-4,1)]:
            for x in range(-7,8):
                self.assertEqual(c*x*x-(b+c)*x+a+b,a+(b-c)*(1-x)+c*(1-x)**2)
    def test_sharp_threshold(self):
        for n in range(4,40):
            x=[2-n]+[2]*(n-1)
            self.assertEqual(sum(x),n);self.assertEqual(sum(t*t for t in x),n*n);self.assertEqual(max(x),2)
    def test_crt_r_subset_example(self):
        from itertools import combinations
        nodes=[1,2,3,4,5]; r=3
        subsets=list(combinations(nodes,r)); primes=[7,11,13,17,19,23,29,31,37,41]
        moduli=[2,3]+primes; coeffs=[[0,0,0],[0,0,0]]
        for subset,p in zip(subsets,primes):
            a=[1]
            for x in subset:
                v=pow(x,-1,p); b=a+[0]
                for i,t in enumerate(a):b[i+1]=(b[i+1]-v*t)%p
                a=b
            coeffs.append(a[1:])
        M=math.prod(moduli)
        C=[1]+[sum(row[k]*(M//p)*pow(M//p,-1,p) for row,p in zip(coeffs,moduli))%M for k in range(r)]
        vals=[sum(c*x**i for i,c in enumerate(C)) for x in nodes]
        self.assertTrue(all(math.gcd(*v)>1 for v in combinations(vals,r)))
        self.assertTrue(all(math.gcd(*v)==1 for v in combinations(vals,r+1)))
