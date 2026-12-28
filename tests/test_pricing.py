"""Check old-paper separation, portable scoring and replay."""
import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import pricing as p


class TestPricing(unittest.TestCase):
    def setUp(self):
        self.item = dict(id="X", subject="G", first=3.7, entry=1, finish=1,
                         reason="先定位圆心，再验证等距")

    def test_locks(self):
        for name, expected in {
            "panel.csv": "80d35cf2b01d1e725e4a07e9403634d479272a3a0a9852b10c9558b48df80144",
            "second.csv": "f03905727c9225edee0ba4083d248214c509969010ed5957cfa91618d774f5fe",
            "model.json": "71663979ba31bd185e2f9f6f305d01fb0b6e43c73398abfee7c3f03e3d13f327",
            "refit.json": "4d5b2089a117526538c20359c463f5cdcdcc7b25a46bc8fcd1d15fcbdcc63364"
        }.items():
            payload = (p.DATA / name).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(payload).hexdigest(), expected)
        self.assertTrue(p.verify()["ok"])

    def test_windows(self):
        ids = {r['source_id'] for r in p.history()}
        self.assertEqual(len(ids), 2488)
        self.assertFalse(any(r['contest'] == p.COLD or int(r['year']) > 2021
                             for r in p.history()))
        self.assertFalse({r["id"] for r in p.examples("T")} & ids)
        self.assertFalse({r["id"] for r in p.second_panel()} & ids)
        self.assertEqual(len({r["id"] for r in p.read_panel()+p.second_panel()}), 120)
        with self.assertRaises(ValueError):
            p.history(2022)
        self.assertEqual(p.refine(p.fit())["n"], 68)
        self.assertEqual(len(p.history(2019)), 2199)

    def test_external(self):
        b = p.batch([self.item, dict(self.item, id="Y", key="CMO*第2题"),
                     dict(self.item, id="Z", form="five", number=3)])
        self.assertEqual([r["components"]["mode"] for r in b["rows"]],
                         ["none", "same", "proxy"])
        self.assertTrue(b["rows"][0]["review_reasons"])
        self.assertEqual(b["rows"][0]["components"]["weight_on_prior"], 0)
        self.assertEqual(b["rows"][1]["components"]["n"], 18)
        self.assertNotEqual(b["input_hash"], p.batch([self.item])["input_hash"])
        for sub in [dict(first=8), dict(first=float("nan")), dict(first=True),
                    dict(entry=3), dict(reason=""), dict(key="unknown"),
                    dict(raw_score=4), dict(form="five", number=6), dict(subject="")]:
            with self.assertRaises(ValueError):
                p.batch([dict(self.item, **sub)])
        with self.assertRaises(ValueError):
            p.batch([self.item, self.item])

    def test_replay(self):
        a = p.report()
        self.assertEqual(a['pooled_first_model']['all']['value']['mae'], .5823)
        self.assertEqual(a['second_round']['all']['v2']['over1'], 2)
        self.assertEqual(a['first_round']['cold']['first']['n'], 15)
        for s in 'AGNC':
            for r in p.reference(s, 4, True):
                self.assertTrue(r["question"])
                self.assertTrue(r["code"].startswith("D"))

    def test_compared_within_paper(self):
        x = [dict(paper=name, actual=v, guess=y) for name, v, y in
             [("x", 3.2, 3.3), ("x", 3.7, 3.3), ("x", 3.5, 3.), ("y", 5., 5.)]]
        a = p.metrics(x, "guess")
        self.assertEqual((a['pairs'], a['ties'], a['within05']), (1, 1, 4))
