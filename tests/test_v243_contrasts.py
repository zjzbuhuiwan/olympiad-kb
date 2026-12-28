"""Regression tests for the v2.43 teaching annotations and paired exercises."""
import itertools as it
import json
import subprocess
import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import algebra


def cli(*args):
    return subprocess.check_output([sys.executable, "-B", str(ROOT / "kb.py"),
                                    "algebra", *args], cwd=ROOT, encoding="utf-8")


class ReviewTests(unittest.TestCase):
    def test_ledger(self):
        summary = algebra.verify()
        self.assertEqual((summary["contrast_pairs"], summary["additions"]), (9, 255))
        self.assertEqual(algebra.search(gaps=True)["operations"], 0)
        rows = algebra.search(additions=True, limit=300)
        self.assertEqual(rows["records_by_group"], {"inequalities":185,"lectures":0,"wang400":0})
        self.assertEqual(len({r["detail"]["four_dimensions"]["discovery"] for r in rows["items"]}), 255)
        self.assertEqual(rows["items"][8:15],algebra.search(additions=True,limit=7,offset=8)["items"])
        self.assertEqual(algebra.read(ROOT/algebra.LEDGER)["student_evidence"],"none")

    def test_changed_source_rejected(self):
        row = algebra.search(additions=True, limit=1)["items"][0]
        row["detail"]["four_dimensions"]["operation"] = "changed"
        with patch.object(algebra, "operations", return_value=[row]):
            with self.assertRaisesRegex(ValueError,"原操作不匹配"):
                algebra.check_additions(ROOT)

    def test_question_and_hint_isolation(self):
        for key in algebra.sections(ROOT)[0]:
            pair = algebra.contrast(key, solution=True)
            self.assertEqual(pair["guide_section"], key)
            self.assertTrue(pair["comparison"])
            for name in ("A","B"):
                for hint in (False, True):
                    row = algebra.contrast(key, side=name, hint=hint)
                    self.assertEqual(set(row), {"pair","common","questions"})
                    self.assertEqual(list(row["questions"]), [name])
                    self.assertEqual(set(row["questions"][name]), {"text","hint"} if hint else {"text"})
                response = algebra.contrast(key, side=name, solution=True)
                self.assertNotIn("comparison", response)
                self.assertEqual(response["questions"], {name:pair["questions"][name]})
        for key in ["00","10"]:
            with self.assertRaises(ValueError):
                algebra.contrast(key)

    def test_cli_papers(self):
        prompts,notes=algebra.contrasts()
        for side in ("A","B"):
            paper=cli("paper","--side",side)
            self.assertEqual(paper.count("## 第 "),9)
            for key in prompts:
                self.assertIn(prompts[key][side],paper)
                self.assertNotIn(notes[key]["提示 "+side],paper)
                self.assertNotIn(notes[key]["证明 "+side],paper)
        self.assertEqual(json.loads(cli("contrast","3","--side","B","--hint")),
                         algebra.contrast("03", side="B",hint=True))
        self.assertEqual(json.loads(cli("contrast","7","--solution")),algebra.contrast("07",solution=True))


class PairMath(unittest.TestCase):
    def test_01_distance(self):
        for a,b in it.product(it.combinations_with_replacement(range(-2,3),3),repeat=2):
            def diff(p):
                return sum(abs(x-y)**p for x in a for y in b)-sum(
                    abs(x-y)**p for r in (a,b) for x,y in it.combinations(r,2))
            self.assertEqual(diff(1),sum((sum(x>t for x in a)-sum(x>t for x in b))**2
                                         for t in range(-2,2)))
            self.assertEqual(diff(1)==0,a==b)
            self.assertEqual(diff(2),(sum(a)-sum(b))**2)

    def test_02_prefix(self):
        for u in it.product(range(-2,3),repeat=3):
            prefix=list(it.accumulate(u))
            for start in (0,-2):
                ok=all(sum(a*b for a,b in zip(u,weights[::-1]))>=0
                       for weights in it.combinations_with_replacement(range(start,3),3))
                self.assertEqual(ok,min(prefix)>=0 and (not start or not sum(u)))

    def test_03_integer_constraint(self):
        real=[Q(3,2)]*8+[0,0]
        self.assertEqual((sum(real),sum(t*t for t in real)),(12,18))
        possible=[a for a in it.combinations_with_replacement(range(5),10)
                  if sum(a)==12 and sum(t*t for t in a)==18]
        self.assertEqual(max(a.count(0) for a in possible),1)
        self.assertEqual([a for a in possible if 0 in a],[(0,)+(1,)*6+(2,)*3])

    def test_04_sign(self):
        for sign in (1,-1):
            values={(x,y,12-x-y): y*(12-y)+sign*x*(12-x-y)
                    for x in range(13) for y in range(13-x)}
            self.assertEqual(max(values.values()),48 if sign==1 else 36)
            self.assertEqual({a for a,v in values.items() if v==max(values.values())},
                             {(4,4,4)} if sign==1 else {(0,6,6),(6,6,0)})

    def test_05_variance(self):
        for n in (5,6):
            v=max(n*sum(x*x for x in a)-sum(a)**2 for a in it.product(range(5),repeat=n))
            self.assertEqual(v,16*(n*n//4))

    def test_06_shift(self):
        for n in range(1,16):
            for x in range(8):
                s=sum(i*(Q(1,2)**(x+i+1)-Q(1,2)**(x+i)) for i in range(1,n+1))
                self.assertEqual(-s,Q(1,2)**(x+1)*(2-Q(n+2,2**n)))
                self.assertLessEqual(abs(s),1)

    def test_07_error(self):
        w=(-1,3,-3,1)
        for k in range(4):
            self.assertEqual(sum(c*i**k for i,c in enumerate(w)),6 if k==3 else 0)
        for e in [(-Q(3,4),Q(3,4),-Q(3,4),Q(3,4)),(0,2,0,0),tuple(3*Q(c,10) for c in w)]:
            self.assertEqual(sum(c*d for c,d in zip(w,e)),6)
        self.assertEqual(sum(x*x for x in e),Q(9,5))

    def test_08_orbit(self):
        for x in range(1,12):
            self.assertEqual(2**(2*x),(2**x)**2)
            self.assertLessEqual(2**(1/x),2)

    def test_09_period(self):
        increments={k*k-k for k in range(-12,13)}
        self.assertIn(2,increments)
        self.assertTrue(all(k%2==0 for k in increments))
        self.assertEqual(Q(1,2)**2-Q(1,2),-Q(1,4))
