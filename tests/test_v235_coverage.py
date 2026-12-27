"""Check exact proof scopes, independent arithmetic certificates and coverage accounting."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from math import prod
import hashlib
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from olympiad_kb import lecture, study

L = ROOT/'research/lecture-imports'
read = study.read
def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def odd_count(n, multiplicity):
    while n % 2 == 0:
        n //= 2
    d = 3
    v = 0
    while d*d <= n:
        if n % d == 0:
            v += 1
            n //= d
            while n % d == 0:
                n //= d
                v += multiplicity
        d += 2
    return v + (n>1)


class Arithmetic(unittest.TestCase):
    def test_eight_pair_combinatorial_certificate(self):
        edges = [(0,1),(0,2),(0,5),(1,2),(1,4),(2,4),(2,5),(4,5)]
        for r in range(3):
            for a,b,c,d in product(range(3),repeat=4):
                w = 2*r-1
                self.assertIn(r, {v%3 for v in (w+a,w+b,w+d,1+a+b,a+c,1+b+c,1+b+d,2+c+d)})
                y = {0:2,1:a,2:b,4:c,5:d}
                self.assertIn(0, {(y[i]+y[j]+2-2*odd_count(j-i,True))%3 for i,j in edges})

    def test_two_factor_count_conventions(self):
        for r, k, multi in product(range(3),range(2,16), (False, True)):
            x = 2**k * (5**(2,1,3)[r] if multi else 75*(1,77,7)[r])
            ms = [3*x,3*x//2,3*x//5,3*(x+1),x+1,3*(x//2+1),x+2,3*(x+4)]
            self.assertGreaterEqual(min(ms)*5, 3*x)
            self.assertLessEqual(max(ms),3*x+12)
            actual = [odd_count(m*(m+3),multi) for m in ms]
            self.assertIn(r, {v%3 for v in actual})
            if not multi:
                a,b,c,d = (odd_count(x//i+1,False) for i in (1,2,4,5))
                w = odd_count(x,False)
                self.assertEqual(actual,[w+a,w+b,w+d,1+a+b,a+c,1+b+c,1+b+d,2+c+d])

    def test_geometry_uses_other_intersection(self):
        for u,v in product([F(i,3) for i in (-8,-2,1,2,4,6)], [F(j,2) for j in range(1,7)]):
            q = (1+u*u+v*v)/(2*u)
            z = (v*v+1-u*u)/(2*v)
            if not z or z==v:
                continue
            gx,gy = u*(u*u-z*z)/(u*u+z*z), 2*u*u*z/(u*u+z*z)
            self.assertEqual(gx*gx+gy*gy,u*u)
            self.assertEqual(u*gx+z*gy,u*u)
            self.assertNotEqual(gy,0)
            t = 2*u*q/((u+q)**2+v*v)
            x,y = t*(u+q),t*v
            self.assertEqual((gx-q)*y,(x-q)*gy)
            self.assertEqual(x*x+y*y-(q+2*u)*x-(v+z)*y+2*u*q,0)
            self.assertNotEqual(2*u*q,0)

    def test_affine_solutions(self):
        for n, step, b in product(range(1,11),range(1,11),range(1,7)):
            iff = n*(n-1)%step==0
            self.assertEqual(iff,any((pow(t,24,step)-n)%step==0 for t in range(step)))
            if iff:
                t = n+step
                self.assertEqual((t**b-n)%step,0)
        for a,j,b in product((-5,-2,2,3),range(5),range(1,8)):
            d = 1 if a>0 else 2
            n = abs(a)**(d*j)
            s = j+1
            k = d*(b*s-j)
            self.assertEqual(n*a**k,(abs(a)**(d*s))**b)

    def test_polynomial_elimination(self):
        for x,a,c in product(range(-4,7),range(2,6),range(1,5)):
            f,df = x*x+2*x+3,2*x+2
            self.assertEqual((x-1)*a*f**(a-1)*df-c*f**a,
                             f**(a-1)*(a*(x-1)*df-c*f))


class Integration(unittest.TestCase):
    def test_batches_and_versions(self):
        records = {r["id"]:r for r in read(L/'discovery/cases.json')}
        versions = {v["id"]:v for v in read(L/'discovery/statement-versions.json')}
        all_refs = set()
        for b in ("06","07"):
            rows = read(L/f'342-research-batch-{b}.json')["records"]
            if b=="06":
                self.assertEqual(len(rows),14)
            self.assertTrue(rows)
            for item in rows:
                ref = item["proof_ref"]
                self.assertNotIn(ref,all_refs)
                all_refs.add(ref)
                r = records[item["discovery_id"]]
                self.assertEqual((ref,item["proof_sha256"]),(r["proof_ref"],r["proof_sha256"]))
                self.assertEqual(r["statement_scope"],item["statement_scope"])
                self.assertEqual(r["occurrence_id"],item["case_id"])
                self.assertEqual(len(r["operations"]),3)
                self.assertTrue(r["learning_layers"]["minimal_prerequisites"])
                self.assertFalse(r["independent_expert_review"])
                if ref in versions:
                    self.assertEqual(r["statement_sha256"],sha(versions[ref]["statement"]))
        self.assertEqual({versions[k]["parent_id"] for k in versions.keys() & all_refs},
                         {"basic-ineq.189","lingyu-ineq.090","lingyu-ineq.091","mock-20261107.001"})

    def test_default_excludes_corrected_only(self):
        trusted = {c["id"] for c in lecture.list_cases()}
        for cid in ("basic-ineq.189","lingyu-ineq.090","lingyu-ineq.091","mock-20261107.001"):
            self.assertNotIn(cid,trusted)
            self.assertTrue(any(v["parent_id"]==cid and v["proof"]
                                for v in lecture.proof_versions(cid)["statement_versions"]))
        self.assertIn("mock-20261107.003",trusted)

    def test_coverage_by_series(self):
        stats=study.coverage()
        for data in stats.values():
            for k,v in data["total"].items():
                self.assertEqual(v,sum(g[k] for g in data["groups"].values()))
        self.assertEqual(stats["lecture25"]["total"]["pending_without_record"],0)
        self.assertEqual(stats["lecture25"]["total"]["direct_proofs"],109)
        self.assertEqual(stats["wang400"]["total"]["default_visible"],0)
        self.assertEqual(stats["wang400"]["total"]["pending_without_record"],275)
        self.assertEqual(sum(s["total"]["positions"] for s in stats.values()),742)
        self.assertEqual(sum(s["total"]["default_visible"] for s in stats.values()),len(lecture.list_cases()))


class Sharpenings(unittest.TestCase):
    def test_016_reduced_degree_budget(self):
        for n in range(1,80):
            m=next(i for i in range(1,2*n+1) if i**4 >= 2*n*n)
            self.assertLess((m-1)**4,2*n*n)
            self.assertLess(sum(F(n*n,m**4*t*t) for t in range(1,n+1)),1)

    def test_085_exact_defect_and_composite_gap(self):
        def g(x):
            return (x%1)*(1-x%1)
        for N in range(4,18):
            p = next((p for p in range(2,N) if N%p==0),None)
            if p is None:
                continue
            U=F(N*N-1,6*N)
            for xs in ([F(i,N) for i in range(1,N)],
                       [F(1,N)+F(1,24*N*N)]*(N-1),
                       [F(i*i+2,3*N) for i in range(1,N)]):
                sums = [sum(g(k*x) for x in xs) for k in range(1,N)]
                L=min(sums)
                loss=0
                for x in xs:
                    u=sorted(j*x%1 for j in range(N))
                    u += [a+1 for a in u]
                    loss+=sum((u[j+r]-u[j]-F(r,N))**2
                              for j in range(N) for r in range(1,N))
                self.assertEqual(N*(N-1)*(U-L),
                                 loss+2*sum((N-k)*(s-L) for k,s in enumerate(sums,1)))
                self.assertGreaterEqual(U-L,F(1,144*N**3*(N-1)))
