from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from olympiad_kb import bands, pricing


class Bands(unittest.TestCase):
    def test_replay(self):
        report = bands.backtest(*pricing.model())['all']
        a = report['value']
        self.assertEqual((a['n'], a['core']['actual'], a['core']['within03']), (80, 39, 19))
        self.assertEqual((a['selection']['hits'], a['selection']['selected']), (37, 51))
        self.assertEqual(a['tail']['entered_core'], ['T09', 'T14'])
        self.assertEqual(a['fine']['gap03_to_05']['correct'], 11)
        self.assertEqual(report['estimate']['selection']['selected'], 54)

    def test_bounds(self):
        rows = [dict(paper=p, code=str(i), actual=y, value=v) for i, (p, y, v) in
                enumerate([('a', 2.5, 3), ('a', 2.8, 3), ('a', 3, 3.3),
                           ('b', 4.5, 4.5), ('c', 5.5, 4.5), ('c', 7, 6)])]
        r = bands.score(rows)
        self.assertEqual(r['fine']['exact03']['tied'], 1)
        self.assertEqual(r['fine']['gap03_to_05']['pairs'], 2)
        self.assertEqual(r['core']['within03'], 2)
        self.assertEqual(r['tail']['leakage'], .5)
        self.assertEqual(r['selection']['hits'], 2)
        self.assertEqual(r['selection']['below'], ['0', '1'])
        self.assertEqual(r['selection']['above'], ['4'])

    def test_no_evidence(self):
        r = bands.score([dict(code='a', paper='p', actual=2.1, value=1.9)])
        self.assertIsNone(r['selection']['precision'])
        self.assertIsNone(r['selection']['recall'])
        self.assertIsNone(r['core']['mae'])
        self.assertIsNone(r['fine']['exact03']['correct_share'])
        self.assertIsNone(r['tail']['leakage'])

    def test_matching(self):
        packet = pricing.batch([dict(id=i, subject='A', first=3.7, entry=1, finish=0,
                                     reason='检验汇总') for i in ('a', 'b')])
        truth = [dict(id=i, paper=i, actual=x) for i, x in [('b', 3.6), ('a', 3.9)]]
        report = bands.external(packet, truth)
        self.assertIsNone(report['all']['prior'])
        self.assertEqual(report['all']['value']['fine']['exact03']['pairs'], 0)
        for bad in ([], truth[:1], truth[:1]*2, truth[:1]+[dict(truth[1], actual=8)],
                    truth[:1]+[dict(truth[1], id='c')]):
            with self.assertRaises(ValueError):
                bands.external(packet, bad)
        packet['rows'][0]['prediction'] = 6.1
        with self.assertRaises(ValueError):
            bands.external(packet, truth)
