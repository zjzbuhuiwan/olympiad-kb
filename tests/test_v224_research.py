"""v2.24 finite certificates and archive gates. These checks do not replace proofs."""
import itertools, math, sys, unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from olympiad_kb import collection_stage as C, lecture

class V224Research(unittest.TestCase):
    def test_archive_gates(self):
        for n in (7,9,10,12,15,16):
            r=C.case(f'wang400.v1.{n:03}')
            self.assertEqual(len(r['case']['approved_proofs']),1)
            self.assertEqual(len(r['research']),1)
            self.assertEqual(r['case']['retrieval_scope'],'research_only')
        ids={r['id'] for r in lecture.list_cases()}
        self.assertTrue({'lecture24.functional.008','lecture24.polynomial.056'}<=ids)
    def test_prefix_coordinate_identity_and_sharpness(self):
        for n in range(1,10):
            rs=[F(1,n-i) for i in range(n)]
            s=F(1);a=[];ss=[]
            for r in rs:
                a.append(s*r);s+=a[-1];ss.append(s)
            h=math.prod(x*x for x in ss)/math.prod(a)
            self.assertEqual(h,math.prod((1+r)**(n-i+1)/r for i,r in enumerate(rs)))
            self.assertEqual(h,(n+1)**(n+1))
    def test_weighted_cycle_sign_maximum(self):
        for n in range(2,9):
            w=list(range(1,n+1))
            mx=max(sum((w[i]*e[i]-w[i-1]*e[i-1])**2 for i in range(n))
                   for e in itertools.product((-1,1),repeat=n))
            bound=sum((w[i]+w[i-1])**2 for i in range(n))-(4*min(w[i]*w[i-1] for i in range(n)) if n%2 else 0)
            self.assertEqual(mx,bound)
    def test_regular_graph_gap(self):
        for n in range(3,10):
            for a in itertools.product((F(0),F(1,4)),repeat=n):
                Q=F(1);d=2
                delta=[Q-a[i]-a[i-1]-a[(i+1)%n] for i in range(n)]
                E=sum((a[i]-a[(i+1)%n])**2 for i in range(n))
                edge=sum(a[i]*a[(i+1)%n] for i in range(n))
                self.assertEqual(F(n*d,2*(d+1)**2)*Q*Q-edge,F(d,2*(d+1))*(Q*sum(delta)/(d+1)+sum(x*y for x,y in zip(a,delta))+E/d))
    def test_simplex_product_at_sharp_point(self):
        for n in range(3,12):
            t=F(1,n-1);P=t*((1-t)/(n-1))**(n-1)
            C0=F((n-1)**(2*n-2),(n-2)**(n-2))
            self.assertEqual(t+C0*P,1)
    def test_lattice_coefficient_identity(self):
        for p in range(-4,5):
            for q in range(1,6):
                y=F(p,q)
                def f(x):return x*x+F(1,4)
                for k in range(-3,4):
                    x=F(k*q,2)
                    self.assertEqual(4*f(x)*f(y)+F(1,2),f(2*x*y+F(1,2))+f(x-y))
    def test_window_arithmetic_construction(self):
        for b,d,k in itertools.product(range(1,5),range(4),range(2,7)):
            a=[b+i*d for i in range(12)]
            for n in range(12-k):
                self.assertEqual(math.prod(a[n]+j*d for j in range(1,k+1)),math.prod(a[n+1:n+k+1]))
if __name__=='__main__':unittest.main()
