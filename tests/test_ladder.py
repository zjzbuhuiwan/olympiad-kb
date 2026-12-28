from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import ladder as l


class LadderTests(unittest.TestCase):
    def test_archive(self):
        self.assertEqual(l.verify(), dict(ok=True, anchors=200, pairs=100, trial=64, scored=63))
        self.assertEqual(sum(g.get('method_overlap', False) for g in l.records()), 12)
        self.assertEqual(len(l.base.read()), 16)

    def test_reject_drift(self):
        data = l.records()
        data[-1]['items'][0]['student_evidence'] = 'unsupported'
        with patch.object(l, 'records', return_value=data), self.assertRaises(ValueError):
            l.verify()

    def test_paper(self):
        d = l.records()
        qs = l.base.practice(d, 252)
        key = l.base.practice(d, 252, True)
        self.assertEqual(len(qs), 100)
        self.assertEqual(set(key), set(qs))
        self.assertEqual(len({q for row in qs.values() for q in row.values()}), 200)
        self.assertTrue(all(set(row)=={'L','R'} for row in qs.values()))
        self.assertTrue(all(abs(abs(x['left']-x['right'])-.3)<1e-8 for x in key.values()))
        self.assertEqual(l.base.grade(key, {k:r['higher'] for k,r in key.items()})['correct'], 100)

    def test_trial(self):
        out = l.report()
        self.assertEqual([out[k]['target']['within03'] for k in ('before','after','half')], [25,25,24])
        self.assertEqual([out[k]['right'] for k in ('before','after')], [15,16])
        for k in ('before','after','half','exploratory_minus01'):
            r = out[k]
            self.assertEqual(r['picked'],r['easy']+r['hard']+r['relevant'])
            self.assertEqual(r['right']+r['tied']+r['wrong'],24)
            self.assertEqual(r['target']['n'],46)
        self.assertEqual(out['lower'],57)

    def test_direct(self):
        comp = l.compare()
        self.assertEqual([comp[k] for k in ('pairs','first','direct','corrected','spoiled')],[17,12,10,1,3])
        self.assertEqual(len(set(i for d in comp['details'] for i in d['source_ids'])),34)
