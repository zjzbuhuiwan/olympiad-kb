"""Small exact certificates and scope checks for the 2.37 research increment."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import prod, sqrt, gcd
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from olympiad_kb import collection_stage as stage, lecture, study


def cycle4(x):
    return sum(prod(x[(i+j)%len(x)] for j in range(4)) for i in range(len(x)))


class Algebra237(unittest.TestCase):
    def test_029_grid_and_maxima(self):
        for n,den in ((5,125),(6,216),(7,256),(8,256),(9,256)):
            for mass in (4,6):
                for z in combinations_with_replacement(range(n),mass):
                    x = [z.count(i) for i in range(n)]
                    self.assertLessEqual(cycle4(x)*den,mass**4)
            witness = [1]*n if n<7 else [1]*4+[0]*(n-4)
            self.assertEqual(cycle4(witness)*den,sum(witness)**4)

    def test_029_seven_directions(self):
        v = (2,1,0,-2,-2,0,1)
        self.assertEqual(sum(v),0)
        self.assertEqual([sum(x*v[(i+d)%7] for i,x in enumerate(v)) for d in (1,2,3)],[8,-3,-12])
        def Q(y):
            return sum(w*sum(a*y[(i+d)%7] for i,a in enumerate(y))
                       for d,w in enumerate((4,-6,8),1))
        def coefficient(y):
            # Extract t² exactly, removing the t⁴ term before summing.
            return sum((cycle4([a+b for a,b in zip(y,h)])+cycle4([a-b for a,b in zip(y,h)]))//2
                       -cycle4(y)-cycle4(h) for h in [v[j:]+v[:j] for j in range(7)])
        for J in combinations(range(7),4):
            a = [int(i in J) for i in range(7)]
            self.assertEqual(coefficient(a),Q(a))
            self.assertGreaterEqual(Q(a),2)
        for a in product(range(3),repeat=7):
            if sum(a)==8:
                self.assertGreaterEqual(Q(a),2)
        self.assertEqual(coefficient(list(range(7))),Q(list(range(7))))

    def test_060_two_regions(self):
        C = F(108,3125)
        self.assertLess(2*C*F(4,5)**4+F(1,243),C)
        self.assertLess(F(81,64)*F(27,256),F(3,20))
        self.assertLess(F(4,5)**5/125+7*(1-F(4,5)**5)/150,C)
        for n in range(3,9):
            for z in combinations_with_replacement(range(n),5):
                x = [F(z.count(i),5) for i in range(n)]
                value = sum(x[i-1]**3*x[i]**2 for i in range(n))+n**(2*n-2)*prod(x)**3
                self.assertLessEqual(value,C)
                self.assertEqual(value==C,any(x[i-1]==F(3,5) and x[i]==F(2,5) for i in range(n)))


class WangFirst(unittest.TestCase):
    def test_029(self):
        for b in product((1,3),repeat=6):
            a = [0,0]
            for x in b:
                a.append(3*a[-1]-2*a[-2]+x)
                self.assertGreater(a[-1],0)
        a = [1,4,-1,-1]
        self.assertEqual(2*a[1]-3*a[2]+a[3],10)
        self.assertLess(a[3],0)

    def test_030(self):
        x,y = F(1,4),F(1,3)
        for a in (-y,-y+F(1,100),0,1):
            seq = [1,a]
            for _ in range(18):
                seq.append(x*seq[-1]+y*seq[-2])
            R=[1-x+a-(1-x-y)*sum(seq[:j]) for j in range(len(seq)+1)]
            self.assertEqual(R[1]>0,a>-y)
            self.assertTrue(all(R[j+2]==x*R[j+1]+y*R[j] for j in range(len(R)-2)))

    def test_031(self):
        for a in product((1,2,4),repeat=4):
            x = [F(z,sum(a)) for z in a]
            gap = 4-2*sum(1/(1-t) for t in x)*sum(u*v for u,v in combinations(x,2))
            self.assertEqual(gap,sum((u-v)**2*(1-u-v)/((1-u)*(1-v)) for u,v in combinations(x,2)))
            self.assertEqual(gap==0,len(set(a))==1)

    def test_034(self):
        for x in combinations_with_replacement(range(1,10),4):
            if all(x[i]*(i+2)>=x[i+1]*(i+1) for i in range(3)):
                self.assertLessEqual(24*sum(x)**4,10**4*prod(x))

    def test_040(self):
        for t in (1,2,3):
            z = [complex(0.64,0.48)]*t+[complex(0.64,-0.48)]*t
            self.assertAlmostEqual(abs(sum(z))*abs(sum(1/u for u in z)),len(z)**2*0.64)

    def test_047(self):
        # A two-atom distribution with exact moments, not presumed equal weights.
        l,h = (-1-sqrt(5))/2,(-1+sqrt(5))/2
        for k,m in enumerate((1,0,1,-1)):
            self.assertAlmostEqual((h*l**k-l*h**k)/(h-l),m)

    def test_048(self):
        r=(1+sqrt(7))/6
        for k in range(13):
            x=[1]*k+[0]*(12-k)
            t=F(k,12)
            self.assertEqual(sum(abs(a-b*c) for a,b,c in product(x,repeat=3)),12**3*(t+t*t-2*t**3))
            self.assertAlmostEqual((10+7*sqrt(7))/54-(t+t*t-2*t**3),(r-t)**2*(2*t+4*r-1))

    def test_052(self):
        for x in combinations_with_replacement((F(i,4) for i in range(7)),4):
            if sum(x)>=sum(a*a for a in x):
                gap=prod(1+a for a in x)-sum(a**3 for a in x)
                self.assertGreaterEqual(gap,1)
                self.assertEqual(gap==1,sum(x)==0 or x==(0,0,0,1))

    def test_055(self):
        for n in range(3,15):
            x = [F(3,4*n)]*n
            x[0]+=F(1,4)
            windows = [(x+x)[i:i+3] for i in range(n)]
            self.assertEqual(sum(map(max,windows))*sum(map(min,windows)),F(9,8))

    def test_067(self):
        c,r=2/sqrt(3)-1,(sqrt(3)-1)/2
        for i in range(101):
            t=i/100
            self.assertAlmostEqual(c*(1+t+t*t)-t*(1-t),(1+c)*(t-r)**2)

    def test_072(self):
        for a in product((-2,-1,0,3),repeat=5):
            s=0
            for t in a:
                s=abs(s-abs(t))
            self.assertLessEqual(s,max(map(abs,a)))
            self.assertLessEqual(s*s+sum(a)**2,6*sum(t*t for t in a))

    def test_074(self):
        a=(0,0,1,1,1,3)
        self.assertEqual([sum(t**j for t in a) for j in (1,2,3)],[6,12,30])
        for t in range(20):
            self.assertLessEqual((1-t)*(2-t)*(3-t),6*int(t==0))

    def test_077(self):
        for n in range(3,35):
            t=F(n-3,4*(n-1))
            self.assertEqual((1+(n-1)*t)*(1-t+t/n)**3,F(27*(n+1)**4,256*n**3))

    def test_078(self):
        for p,q in ((1,2),(2,7),(5,5)):
            self.assertEqual(max(sum(a)*sum(F(1,x) for x in a) for a in product((p,q),repeat=5)),
                             25+6*F((p-q)**2,p*q))

    def test_084(self):
        for n in range(2,16):
            a=[2**j for j in range(n-1)]+[2**(n-2)]
            self.assertEqual([gcd(x,y) for x,y in zip(a,a[1:])],a[:-1])
            self.assertEqual(sum(F(1,x) for x in a),2)

    def test_088(self):
        for a in combinations_with_replacement(range(1,7),4):
            # Midpoints between consecutive forbidden interval boundaries.
            points=sorted({F(8*k+s,8*t) for t in a for k in range(t+1) for s in (-1,1)}|{0,1})
            length=sum(v-u for u,v in zip(points,points[1:]) if 0<=u<v<=1
                       and all(min((t*(u+v)/2)%1,(-t*(u+v)/2)%1)>=F(1,8) for t in a))
            self.assertGreaterEqual(length,F(3,8*max(a)))

    def test_093(self):
        for r in range(1,17):
            c=F(1,2) if r%2 else F(r,2*r+2)
            x=c
            for _ in range(20):
                self.assertEqual(min(x,1-x),c)
                x=r*x%1

    def test_097(self):
        for x,y,h in product((1,2,4,9),repeat=3):
            self.assertEqual(F(1,x+y),F(2*h,(x+h)*(y+h))+F((x-h)*(y-h),(x+h)*(y+h)*(x+y)))


class Scope(unittest.TestCase):
    def test_reuse(self):
        for i,target in ((36,'basic-ineq.222'),(53,'lecture24.algebra100.077'),(96,'lecture24.algebra100.060')):
            result=stage.case(f'wang400.v1.{i:03d}')
            self.assertFalse(result['case']['approved_proofs'])
            ref,=result['referenced_proofs']
            self.assertEqual(ref['target_occurrence'],target)
            self.assertEqual(ref['scope'],'research_only')
            self.assertTrue(ref['proof'])
            link,=result['links']
            self.assertIsNone(stage._resolve(dict(link,target_proof_sha256='wrong'),result['case'],stage._lecture_targets(ROOT)))

    def test_lessons(self):
        rows=list(study.profiles())
        self.assertEqual(len(rows),679)
        self.assertEqual(study.gaps('prerequisites'),[])
        self.assertEqual(len([r for r in study.gaps('pending') if r.get('check') and r["group"]=="algebra100"]),1)
        for item,r in rows:
            ll=r['learning_layers']
            self.assertTrue(ll['minimal_prerequisites'])
            if ll.get('source_basis','').startswith('v2.37.0'):
                self.assertFalse(set(ll['minimal_prerequisites']) & set(ll['optional_theory']))
                self.assertEqual(ll['student_evidence'],'none')
                for t in ll['target_operations']:
                    op=next(o for o in r['operations'] if o['id']==t['operation_id'])
                    self.assertEqual(t['operation'],op['four_dimensions']['operation'])

    def test_corrected_version_boundary(self):
        row=stage.case('wang400.v1.097')
        self.assertFalse(row['referenced_proofs'])
        hit=next(r for r in row['classification']['links'] if r['target_occurrence']=='lecture24.inequality_training.147')
        self.assertEqual(hit['status'],'corrected_version_only')
        self.assertNotIn('lecture24.inequality_training.147',{c['id'] for c in lecture.list_cases()})
