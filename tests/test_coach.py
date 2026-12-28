import math
from fractions import Fraction as F
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from olympiad_kb import coach


class CoachTest(unittest.TestCase):
    def test_linked(self):
        for sid, target in (("加试:690", "ineq.v12.gaolian2001"),
                            ("加试:843", "ineq.v18.gaolian2025p2"),
                            ("加试:835", "wang400.v1.093")):
            hits = coach.lookup(sid, exact=True)["results"]
            self.assertIn(target, [x["case"] for x in hits])
        self.assertEqual(coach.lookup("加试:69x", exact=True)["total"], 0)
        self.assertTrue(coach.lookup("配对 上界", limit=1)["results"][0]["matched"])

    def test_pilot(self):
        result = coach.verify()
        self.assertEqual(result["agreement_out_of_72"], 68)
        self.assertEqual(result["two_reviews"]["B"][1]["all_three"], 8)
        self.assertEqual(result["exam"][2]["observed"], 18.75)
        self.assertEqual(coach.lesson("05")["estimates"], [4.4, 4.1, 4.1])
        self.assertEqual(sum(q["points"] for q in coach.mock()), 60)
        self.assertEqual([q["question"] for q in coach.mock()],
                         [coach.paper()[i]["question"] for i in (3, 1, 4)])
        for flag in (False, True):
            paper = coach.paper(flag)
            self.assertEqual(len(paper), 8)
            for row in paper:
                self.assertEqual(set(row), {"question", "id"} | ({"change"} if flag else set()))

    def test_counts(self):
        a = dict(reached=6, unknown=1, passed=2, hinted=2, resumed=1)
        self.assertEqual(coach.observe(a)["stopped_share"], .6)
        self.assertEqual(coach.observe(a)["resumed_share"], .5)
        zero = coach.observe(dict.fromkeys(a, 0))
        self.assertIsNone(zero["stopped_share"])
        self.assertIsNone(zero["resumed_share"])
        for extra in (dict(name="x"), dict(hinted=4), dict(passed=True),
                      dict(resumed=-1), dict(resumed=3), dict(unknown=5)):
            with self.assertRaises(ValueError):
                coach.observe(dict(a, **extra))

    def test_math_witnesses(self):
        self.assertNotEqual(4 + 27*2, (3+2)**2*(3+1))
        self.assertEqual((47 + 4*F(19, 2)**2)/51, 8)
        self.assertEqual((47 + 4*F(19, 2))/51, F(5, 3))
        self.assertLess(F(37, 192), F(16, 81))
        for i in range(-20, 21):
            t = F(i, 10)
            q, p = (1-t*t)/3, (t*(3-t*t)-2)/4
            self.assertEqual(p*(p+1), F(-27, 16)*q*q*(q+1))
            self.assertEqual(F(1, 4)+3*t/4-t**3, (1-t)*(t+F(1, 2))**2)
        xs = [1, F(2, 3), F(1, 3), 0]
        self.assertEqual(sum(x*x*(xs[(i+1)%4]-xs[i-1]) for i, x in enumerate(xs)), F(8, 27))

    def test_seven_terms(self):
        for q in (2, 4, 8):
            b = math.sqrt(q)+1/math.sqrt(q)
            d = b*b-4
            for t in (.1, .5, 1, 2, 10):
                u = math.sqrt(t)+1/math.sqrt(t)
                pair = sum(2*math.sqrt(s)/(1+s) for s in (q*t, t/q))
                self.assertAlmostEqual(pair, 2*b*u/(u*u+d))
                loss = 2*(u-2)*(2*u-d)/(b*(u*u+d))
                self.assertAlmostEqual(loss, 4/b-pair)
                self.assertGreaterEqual(1-2/u+loss, -1e-12)
                if q == 8 and t == 2:
                    self.assertLess(loss, 0)
