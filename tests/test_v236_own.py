"""Small exact checks for algebra 58–89 and the independent batch ledger."""
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from pathlib import Path
import hashlib
import json
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import lecture, study

L = ROOT / "research/lecture-imports"


def read(name):
    return json.loads((L/name).read_text(encoding="utf-8"))


class EndOfAlgebra(unittest.TestCase):
    def test_058_symmetric_polynomial(self):
        for x,y,z in combinations_with_replacement(range(10),3):
            if not y:
                continue
            a,b,c = (F(t,x+y+z) for t in (x,y,z))
            q,r = a*b+b*c+c*a,a*b*c
            A = 1-2*q
            u,v,w = a*a+b*b,b*b+c*c,c*c+a*a
            gap = 1/u+1/v+1/w+8/A-6/q
            self.assertEqual(A*q*u*v*w*gap,q*A*(1-5*q)**2+6*A*(2-7*q)*r+(6-20*q)*r*r)
            self.assertGreaterEqual(gap,0)

    def test_062_telescope(self):
        for inc in product(range(3), repeat=4):
            for p in range(1,6):
                u = prev = 0
                w = F(1)
                for j in range(1,p+1):
                    w /= j
                for n,d in enumerate(inc,1):
                    w *= F(max(1,n-1),n+p)
                    C = F(n+p,p)
                    T = w*C*(u+d)**p/n**(p-1)
                    self.assertGreaterEqual(w*((C+n*(p-1))*d**p-p*u*d**(p-1)),T-prev)
                    prev,u = T,u+d

    def test_063_balanced_collision(self):
        for n in range(4,8):
            m = 2
            a = list(range(1,n+1))
            seen = {}
            for z in product((-1,0,1),repeat=n):
                if sum(z) or z.count(1)>m:
                    continue
                val = sum(i*j for i,j in zip(a,z))
                self.assertLessEqual(abs(val),m*(n-m))
                if val in seen:
                    delta = [i-j for i,j in zip(z,seen[val])]
                    left,right = ([max(0,s*i) for i in delta] for s in (1,-1))
                    self.assertNotEqual(left,right)
                    self.assertEqual(sum(left),sum(right))
                    self.assertLessEqual(sum(left),2*m)
                    self.assertEqual(sum(i*j for i,j in zip(a,delta)),0)
                    break
                seen[val] = z
            else:
                self.fail("no collision")

    def test_069_sign_factorization(self):
        for n in range(2,12):
            for j in range(1,n):
                r = F(j,n)
                for i in range(1,11):
                    t = F(i,10)
                    gap = r/t**2+(1-r)**3/(1+r*t)**2-1
                    self.assertEqual(gap,r*(1+t)**2*(1-2*t+r*(2*t-t*t))/t**2/(1+r*t)**2)
                    if t*t+2*(n-1)*t <= n:
                        self.assertGreaterEqual(gap,0)

    def test_076_triangles(self):
        for n in range(2,25):
            for j in range(1,n+1):
                T = [F(k,j) if k<=j else F(n-k,n-j) for k in range(1,n+1)]
                sq = sum(x*x for x in T)
                if j<n:
                    self.assertEqual(sq,F(n,3)+(F(1,j)+F(1,n-j))/6)
                self.assertGreaterEqual(4*sum(T)**2,(3*n-3)*sq)

    def test_077_harmonic_weights(self):
        for a in product((1,2,9,16),repeat=5):
            s = 1
            bound = H = 0
            for k,d in enumerate(a,1):
                s += d
                bound += F(k*d,s*s)
                H += F(1,k)
                self.assertLess(bound,H-F(k,s))

    def test_080_all_four_cell_counts(self):
        for a,b,c,d in product(range(7),repeat=4):
            n = a+b+c+d
            if min(a+b,c+d,a+c,b+d):
                self.assertGreaterEqual((n-1)**2*(a*d+b*c)**2,(a+b)*(c+d)*(a+c)*(b+d))

    def test_084_both_sides_of_one(self):
        for r in range(1,12):
            for t in (F(i,11) for i in range(1,49)):
                self.assertGreaterEqual(r*t**r*(t-1)-t**r+1,(t-1)**2)

    def test_089_product(self):
        a,b = 1,1
        for _ in range(60):
            self.assertGreaterEqual(F(a+2*b,a)*F(b+2*a,b),9)
            a,b = b,a+b


class Batch08(unittest.TestCase):
    def test_binding(self):
        rows = read("342-research-batch-08.json")["records"]
        cases = {r["id"]:r for r in read("lecture24/data/cases.json")}
        records = {r["id"]:r for r in read("discovery/cases.json")}
        self.assertEqual(len({r["case_id"] for r in rows}),36)
        self.assertEqual(len(rows),36)
        for row in rows:
            c = cases[row["case_id"]]
            pr, = c["approved_proofs"]
            r = records[row["discovery_id"]]
            self.assertEqual(c["source_records"][0]["locator"],row["source_locator"])
            self.assertEqual(r["proof_ref"],pr["id"])
            self.assertEqual(r["source_ids"],[row["source_id"]])
            self.assertFalse(pr["independent_expert_review"])
            self.assertEqual(len(r["operations"]),3)
            for key in ("proof","statement"):
                h = hashlib.sha256(pr[key].encode()).hexdigest()
                self.assertEqual(h,row[key+"_sha256"])
                self.assertEqual(h,r[key+"_sha256"])

    def test_reference_and_scope(self):
        cases = {r["id"]:r for r in lecture.list_cases()}
        r = cases["lecture24.algebra100.043"]
        self.assertTrue(r["proof_available"])
        self.assertFalse(r["default_proof_visible"])
        self.assertEqual(r["primary_reference"],"algebra100.043")
        for n in ("041","044"):
            self.assertNotIn("lecture24.algebra100."+n,cases)

    def test_pending_is_not_complement_of_visible(self):
        cov = study.coverage()
        gaps = study.gaps("pending")
        for b,v in cov.items():
            self.assertEqual(sum(r["batch"]==b for r in gaps),v["total"]["pending_without_record"])
        self.assertEqual(sum("check" in r for r in gaps),16)
        self.assertEqual(len({r["occurrence_id"] for r in gaps}),len(gaps))
        self.assertEqual(cov["lecture24"]["total"]["records"],cov["lecture24"]["total"]["prerequisites_proposed"])
        self.assertEqual(len(study.gaps("prerequisites")),0)
        for r in read("discovery/cases.json"):
            layer = r.get("learning_layers") or {}
            if not layer.get("source_basis","").startswith("v2.37.0"):
                continue
            self.assertTrue(layer["minimal_prerequisites"])
            self.assertFalse(set(layer["minimal_prerequisites"]) & set(layer["optional_theory"]))
            self.assertEqual(layer["student_evidence"],"none")
            self.assertEqual([x["operation_id"] for x in layer["target_operations"]],[x["id"] for x in r["operations"]])

    def test_cli_filters_and_limits(self):
        import subprocess
        def cli(*args):
            return json.loads(subprocess.check_output([sys.executable, "kb.py", "study", "--gaps", *args],cwd=ROOT))
        out = cli("pending","--scope","lecture_discovery","--limit","1")
        self.assertEqual((out["total"], len(out["items"])),(28,1))
        self.assertEqual(cli("pending","--scope","research_only")["total"],275)
        self.assertEqual(cli("pending","--id","lecture24.algebra100.043")["total"],0)
        self.assertEqual(cli("prerequisites","--scope","research_only")["total"],0)

    def test_statement_drift_rejected(self):
        from unittest.mock import patch
        sys.path.insert(0,str(ROOT/"tools"))
        try:
            import research_lecture
        finally:
            sys.path.pop(0)
        real = research_lecture.load
        def altered(root,path):
            data = real(root,path)
            if path.endswith("lecture24/data/cases.json"):
                p = next(c for c in data if c["id"]=="lecture24.algebra100.058")
                p["approved_proofs"][0]["statement"] += " changed"
            return data
        with patch.object(research_lecture,"load",altered):
            result = research_lecture.verify(ROOT)
        self.assertFalse(result["ok"])
        self.assertIn("batch statement fingerprint mismatch lecture24.algebra100.058.proof.01",result["errors"])
