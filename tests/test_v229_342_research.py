import itertools
import json
import math
import pathlib
import random
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

def loadj(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))

def reverse_holder_constant(p, r):
    q = p / (p - 1)
    if abs(r - 1.0) < 1e-14:
        return 1.0
    c = (1.0 - r ** (1.0 - q)) / (r - 1.0)
    return (1.0 + c) / (p ** (1.0 / p) * q ** (1.0 / q) * c ** (1.0 / p))

def poly_from_roots(roots):
    coeff = [1.0]
    for root in roots:
        out = [0.0] * (len(coeff) + 1)
        for i, value in enumerate(coeff):
            out[i] -= root * value
            out[i + 1] += value
        coeff = out
    return coeff

def derivative_n_over_factorial(coeff, n):
    # Ascending coefficients of P^(n)/n!.
    return [coeff[k+n] * math.comb(k+n, n) for k in range(len(coeff)-n)]

def smooth_pair_step(xs, a_index, b_index, c):
    xs = list(xs)
    a, b = xs[a_index], xs[b_index]
    before = math.prod(xs) * (sum(1/x for x in xs) - len(xs) + c)
    xs[a_index] = 1.0
    xs[b_index] = a + b - 1.0
    after = math.prod(xs) * (sum(1/x for x in xs) - len(xs) + c)
    return xs, before, after

class V229ResearchTests(unittest.TestCase):
    def test_discovery_and_taxonomy_consistency(self):
        result = subprocess.run(
            [sys.executable, "tools/research_lecture.py", "verify"],
            cwd=ROOT, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["counts"]["research_records"], 203)
        self.assertEqual(data["counts"]["distinct_occurrences"], 202)
        self.assertEqual(data["counts"]["operations"], 501)
        self.assertEqual(data["counts"]["tags"], 502)

    def test_five_new_proofs_are_bound_and_review_state_is_explicit(self):
        cases = loadj("research/lecture-imports/lecture25/data/cases.json")
        cmap = {c["id"]: c for c in cases}
        discoveries = loadj("research/lecture-imports/discovery/cases.json")
        dmap = {d["occurrence_id"]: d for d in discoveries}
        for cid in ["algebra100.041", "algebra100.098", "algebra100.100",
                    "lingyu-ineq.084", "yipai-algebra.094"]:
            self.assertEqual(cmap[cid]["status"], "reviewed_ai")
            self.assertTrue(cmap[cid]["proof"])
            self.assertIn(cid, dmap)
            self.assertEqual(dmap[cid]["proof_ref"], cid)
            self.assertFalse(dmap[cid]["independent_expert_review"])
            self.assertTrue(cmap[cid]["source_pages_reviewed"])
        self.assertEqual(dmap["algebra100.041"]["canonical_id"], "lecture24.algebra100.041")

    def test_pair_ratio_reverse_holder_bound_and_sharp_endpoint_mix(self):
        rng = random.Random(229041)
        for p in [1.2, 1.5, 2.0, 3.0, 5.0]:
            q = p / (p - 1.0)
            for r in [1.01, 1.2, 2.0, 5.0, 20.0]:
                c = (1-r**(1-q))/(r-1)
                xstar = (1+c)/(p*c)
                theta = (r-xstar)/(r-1)
                weights = [theta, 1-theta]
                us = [1.0, r]
                aa = [(w*u)**(1/p) for w,u in zip(weights,us)]
                bb = [w/a for w,a in zip(weights,aa)]
                ratio = (sum(a**p for a in aa)**(1/p) *
                         sum(b**q for b in bb)**(1/q) /
                         sum(a*b for a,b in zip(aa,bb)))
                self.assertAlmostEqual(ratio, reverse_holder_constant(p,r), places=9)
                for _ in range(50):
                    ts = [rng.uniform(1,r) for _ in range(6)]
                    ws = [rng.random()+0.01 for _ in range(6)]
                    aa = [(w*t)**(1/p) for w,t in zip(ws,ts)]
                    bb = [w/a for w,a in zip(ws,aa)]
                    actual = (sum(a**p for a in aa)**(1/p) *
                              sum(b**q for b in bb)**(1/q) /
                              sum(a*b for a,b in zip(aa,bb)))
                    observed_r = max(ts)/min(ts)
                    self.assertLessEqual(actual, reverse_holder_constant(p,observed_r)+1e-9)

    def test_original_reverse_holder_constant_is_the_range_corollary(self):
        for p in [1.2, 1.5, 2.0, 3.0, 5.0]:
            q = p/(p-1)
            for A,B in [(1.1,1.4),(2.0,3.0),(5.0,1.2),(1.0,4.0)]:
                r=A**(p-1)*B
                original=((A**p*B**q-1) /
                          (p**(1/p)*q**(1/q)*
                           (B*A**p-A)**(1/q)*(A*B**q-B)**(1/p)))
                self.assertAlmostEqual(original,reverse_holder_constant(p,r),places=8)

    def test_common_tangent_weighted_identity_and_inequality(self):
        rng = random.Random(229098)
        for _ in range(1000):
            t = rng.uniform(0.5, 3.0)
            count = rng.randint(2, 8)
            pairs=[]
            weights=[rng.random()+0.01 for _ in range(count)]
            total=sum(weights)
            weights=[w/total for w in weights]
            for _j in range(count):
                a=rng.uniform(0.05,t)
                b=rng.uniform(t,4.0)
                q=(a*a+a*b+b*b)/3
                rr=a*b*(a+b)/2
                local=(t-a)*(b-t)*(t+a+b)
                self.assertAlmostEqual(2*((3*t*q-t**3)/2-rr),local,places=8)
                pairs.append((q,rr,a,b))
            Q=sum(w*x[0] for w,x in zip(weights,pairs))
            R=sum(w*x[1] for w,x in zip(weights,pairs))
            self.assertLessEqual(R,Q**1.5+1e-9)
            defect=(math.sqrt(Q)-t)**2*(2*math.sqrt(Q)+t)
            defect+=sum(w*(t-x[2])*(x[3]-t)*(t+x[2]+x[3]) for w,x in zip(weights,pairs))
            self.assertAlmostEqual(2*(Q**1.5-R),defect,places=7)

    def test_real_root_partial_sum_theorem_and_derivatives(self):
        rng = random.Random(229100)
        for degree in range(1,10):
            for _ in range(100):
                roots=[rng.uniform(0.001,0.999) for _ in range(degree)]
                coeff=poly_from_roots(roots)
                for j in range(degree+1):
                    self.assertGreater(((-1)**(degree-j))*sum(coeff[:j+1]),0.0)
                for n in range(degree):
                    deriv=derivative_n_over_factorial(coeff,n)
                    d=degree-n
                    for j in range(d+1):
                        self.assertGreater(((-1)**(d-j))*sum(deriv[:j+1]),0.0)

    def test_finite_smoothing_sufficient_range_and_boundary_obstruction(self):
        rng = random.Random(229084)
        for n in range(3,10):
            c=3-1/(n-1)
            for _ in range(150):
                raw=[math.exp(rng.uniform(-2.5,2.5)) for _ in range(n)]
                xs=[n*x/sum(raw) for x in raw]
                value=math.prod(xs)*(sum(1/x for x in xs)-n+c)
                steps=0
                while True:
                    lo=next((i for i,x in enumerate(xs) if x<1-1e-11),None)
                    hi=next((i for i,x in enumerate(xs) if x>1+1e-11),None)
                    if lo is None or hi is None:
                        break
                    xs2,before,after=smooth_pair_step(xs,lo,hi,c)
                    self.assertGreaterEqual(after+1e-9,before)
                    xs=xs2
                    steps+=1
                    self.assertLessEqual(steps,n)
                self.assertTrue(all(abs(x-1)<1e-8 for x in xs))
                self.assertLessEqual(value,c+1e-8)
            c_needed=(n/(n-1))**(n-1)
            eps=1e-8
            x=[eps]+[(n-eps)/(n-1)]*(n-1)
            limit=math.prod(x)*(sum(1/v for v in x)-n+(c_needed-1e-5))
            self.assertGreater(limit,c_needed-1e-5)

    def test_n3_exact_parameter_threshold(self):
        rng=random.Random(229083)
        for _ in range(3000):
            raw=[math.exp(rng.uniform(-4,4)) for _ in range(3)]
            xs=[3*x/sum(raw) for x in raw]
            value=math.prod(xs)*(sum(1/x for x in xs)-3+2.25)
            self.assertLessEqual(value,2.25+1e-9)
        self.assertAlmostEqual(2.25,(3/2)**2)

    def test_general_interpolation_weighted_minimum_and_equality(self):
        rng=random.Random(229094)
        for n in range(1,9):
            for _ in range(40):
                xs=sorted(rng.sample(range(-30,31),n+1))
                ws=[rng.uniform(0.1,4.0) for _ in xs]
                gammas=[]
                for i,x in enumerate(xs):
                    den=1.0
                    for j,y in enumerate(xs):
                        if i!=j:
                            den*=x-y
                    gammas.append(1.0/den)
                S=sum(g*g/w for g,w in zip(gammas,ws))
                ys=[g/(w*S) for g,w in zip(gammas,ws)]
                value=sum(w*y*y for w,y in zip(ws,ys))
                self.assertLessEqual(abs(value-1/S)/max(1.0,abs(1/S)),1e-12)
                self.assertAlmostEqual(sum(g*y for g,y in zip(gammas,ys)),1.0,places=8)

    def test_original_yipai94_factorial_constant_exactly(self):
        from fractions import Fraction
        from math import factorial
        for n in range(1,9):
            xs=[i*i for i in range(1,n+2)]
            total=Fraction(0,1)
            for i,x in enumerate(xs, start=1):
                den=1
                for j,y in enumerate(xs, start=1):
                    if i!=j:
                        den*=x-y
                gamma=Fraction(1,den)
                w=Fraction(i*i, math.prod((i+j)**2 for j in range(1,n+2)))
                total+=gamma*gamma/w
            expected=Fraction(4*factorial(2*n),factorial(n)**4)
            self.assertEqual(total,expected)

if __name__ == "__main__":
    unittest.main()
