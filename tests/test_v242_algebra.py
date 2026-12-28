"""Source bindings, staged classroom access and finite checks of new derivations."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod
from pathlib import Path
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import algebra


def cli(*args):
    return json.loads(subprocess.check_output(
        [sys.executable, "-B", str(ROOT / "kb.py"), "algebra", *args], cwd=ROOT))


class TransferIndex(unittest.TestCase):
    def test_source_coverage(self):
        self.assertEqual(algebra.verify()["references"], 33)
        rows = list(algebra.operations())
        self.assertEqual(Counter(r["group"] for r in rows),
                         dict(wang400=801, lectures=748, inequalities=723))
        self.assertEqual(len({x["record"] for x in rows}), 925)
        self.assertEqual(len({x["operation"] for x in rows}), len(rows))
        self.assertEqual(len(cli("list")["items"]), 9)

    def test_trace(self):
        self.assertEqual([c["id"] for c in cli("trace","wang400.v4.075")["items"]],["03","07"])
        chapter = cli("show","4","--evidence")["items"][0]
        first = chapter["sources"][0]
        self.assertTrue(first["research_only"])
        self.assertEqual(first["statement_scope"],"counterexample_and_corrected_statement")
        self.assertEqual(algebra.browse(case=first["operation"])["items"][0]["id"], "04")

    def test_invalid_source(self):
        cards = algebra.read(ROOT / algebra.INDEX)["cards"]
        cards[0]["sources"][0]["digest"] = "0"*64
        with self.assertRaises(ValueError):
            algebra.resolve(cards,ROOT)

    def test_no_spoilers(self):
        for k in "ABCDEFGHI":
            self.assertEqual(set(algebra.practice(k)), {"exercise","question"})
            self.assertNotIn("solution",algebra.practice(k, hint=True))
            self.assertTrue(algebra.practice(k, solution=True)["solution"])
        self.assertEqual(cli("practice","f","--hint"),algebra.practice("F",hint=True))
        self.assertNotIn("提示",str(cli("practice","D")))
        with self.assertRaises(ValueError):
            algebra.practice("Z")

    def test_counts(self):
        for key,counts in [("前缀",(17,10,28)),("平移",(8,21,25)),("差分",(10,16,13))]:
            r = algebra.search(key)
            self.assertEqual(tuple(r["records_by_group"].values()), counts)
            self.assertEqual(r["items"][1:3],algebra.search(key,offset=1,limit=2)["items"])
        self.assertEqual(algebra.search(gaps=True)["operations"], 0)
        self.assertEqual(algebra.search(additions=True)["roles"],
                         {"support":195,"routine":58,"breakthrough":2})
        self.assertEqual({x["case"] for x in cli("additions","--role","breakthrough")["items"]},
                         {"ineq.v13.imo1999p2","ineq.v13.imosl2016a1"})
        with self.assertRaises(ValueError):
            algebra.search(" ")

    def test_all_early_cases_have_discovery(self):
        for group, case in algebra.sources(ROOT):
            if group == "inequalities":
                self.assertTrue(any(o["four_dimensions"]["discovery"] for o in case["operations"]))


def compositions(s,n):
    for cuts in combinations(range(1,s+n),n-1):
        yield tuple(b-a-1 for a,b in zip((0,)+cuts,cuts+(s+n,)))


def windows(a,r):
    return sum(prod((a+a)[i:i+r]) for i in range(len(a)))


class TransferMath(unittest.TestCase):
    def test_median_exponents(self):
        for n in (3,5,7):
            for a in product(range(3), repeat=n):
                m = [sorted((a[i-2],a[i-1],a[i]))[1] for i in range(n)]
                for p in (1,2,3,4,7):
                    loss=sum(abs(a[i-1]-m[i])**p for i in range(n))
                    total=sum(abs(a[i-1]-a[i])**p for i in range(n))
                    self.assertLessEqual((n-1)*loss,(n-2)*total)
                    if a == tuple(i%2 for i in range(n)):
                        self.assertEqual((n-1)*loss,(n-2)*total)

    def test_window_bound_and_equality(self):
        for n,r in [(4,2),(6,3),(7,3),(8,4),(9,4),(10,5),(11,5)]:
            s = 2*r if n<=8 else r
            best = 0
            for a in compositions(s,n):
                v=windows(a,r)*r**r
                best=max(best,v)
                self.assertLessEqual(v,s**r)
                if r>=3 and v==s**r:
                    b=a+a
                    self.assertTrue(any(all(r*x==s for x in b[i+1:i+r])
                                        and (b[i]+b[i+r])*r==s for i in range(n)))
            self.assertEqual(best,s**r)
            if r>=3:
                split = (1,)+(2,)*(r-1)+(1,)+(0,)*(n-r-1)
                self.assertEqual(windows(split,r),2**r)
        self.assertGreater(27*windows((1,)*5,3),5**3)
        self.assertEqual(windows((1,)*4,2),4)

    def test_merge_and_average(self):
        for a,b,c in product(range(1,7),repeat=3):
            f=lambda x,y,z:sum(i*j*(i*i+j*j) for i,j in combinations((x,y,z),2))
            self.assertEqual(f(a+b,0,c)-f(a,b,c),a*b*(3*(a+b)*c-a*a-b*b))
            self.assertEqual((4+(a+b)**2)**2-16*(1+a*a)*(1+b*b),
                             (a-b)**2*(a*a+6*a*b+b*b-8))

    def test_variance_identity(self):
        for a in product(range(-2,3),repeat=4):
            for r in (1,2,3):
                s=4-r
                u,v=Q(sum(a[:r]),r),Q(sum(a[r:]),s)
                internal=sum((x-u)**2 for x in a[:r])+sum((x-v)**2 for x in a[r:])
                self.assertEqual(sum((x-Q(sum(a),4))**2 for x in a),
                                 internal+Q(r*s,4)*(u-v)**2)

    def test_interpolation(self):
        x=(0,1,3,4)
        for d in range(4):
            self.assertEqual(sum(w*t**d for t,w in zip(x,(-1,2,-2,1))),12*int(d==3))
        self.assertEqual([(t-2)**3-3*(t-2) for t in x],[-2,2,-2,2])
        for a,m in product((3,4,5),range(1,10)):
            bound=Q(a-1,2)**m
            values=[a**i-(-1)**(m-i)*bound for i in range(m+1)]
            for _ in range(m):
                values=[y-x for x,y in zip(values,values[1:])]
            self.assertEqual(values,[0])

    def test_recurrence_errors(self):
        for q in (Q(1,2),Q(2,3)):
            for errors in product([-1,1], repeat=6):
                a=[0,0]
                for t,error in enumerate(errors,1):
                    a.append((1+q)*a[-1]-q*a[-2]+error)
                    bound=sum((1-q**j)/(1-q) for j in range(1,t+1))
                    self.assertLessEqual(abs(a[-1]),bound)
                    self.assertEqual(abs(a[-1])==bound,len(set(errors[:t]))==1)

    def test_integer_domain_counterexample(self):
        for x,y in combinations(range(-2,6),2):
            self.assertLessEqual(2**(2*2**(-y)),2**(2**(-x)))

    def test_tree_distance(self):
        # Tree edges 01, 12, 13 have lengths 1, 2, 3 respectively.
        dist=[[0,1,3,4],[1,0,2,3],[3,2,0,5],[4,3,5,0]]
        for a,b,c in product(range(-2,3),repeat=3):
            v=(a,-a-b-c,b,c)
            form=sum(v[i]*v[j]*dist[i][j] for i,j in product(range(4),repeat=2))
            self.assertEqual(form,-2*(a*a+2*b*b+3*c*c))
