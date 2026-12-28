import json
import math
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import split as s


class SplitTests(unittest.TestCase):
    def test_design(self):
        self.assertEqual(s.verify(), dict(ok=True, forms=4, families=16, variants=64))
        for f in range(1, 5):
            first, second = s.paper(f), s.paper(f, True)
            self.assertEqual(sum('提示：' in r['text'] for r in first['items']), 8)
            self.assertEqual(sum(r['text'] == s.FINISH for r in second['items']), 8)
            self.assertNotIn('source_id', json.dumps(first))
            for i, r in enumerate(s.ordered(f)):
                v = s.variants(r)
                self.assertEqual(v['A']['first'], v['B']['first'])
                self.assertEqual(v['C']['first'], v['D']['first'])
                self.assertEqual(v['A']['second'], v['C']['second'])
                self.assertEqual(v['B']['second'], v['D']['second'])
                arm = r['arms'][f-1]
                self.assertEqual(v[arm]['first'], first['items'][i]['text'])
                self.assertEqual(v[arm]['second'], second['items'][i]['text'])

    def test_alternate(self):
        data = s.split_math.traces()
        for fid, counts in [('F01',(26,11)), ('F12',(41,25)), ('F13',(35,101))]:
            a, b = data[fid].values()
            self.assertEqual(a['answer'], b['answer'])
            self.assertEqual((a['steps'], b['steps']), counts)
        self.assertEqual(data['F07']['reference']['answer'],
                         str(sum(math.comb(2026, k) % 3 != 0 for k in range(2027))))
        n = math.comb(2026, 714)*math.comb(1312, 628)
        self.assertEqual(n % 12**3, 0)
        self.assertNotEqual(n % 12**4, 0)
        self.assertEqual(Fraction(840*6561, 86428), Fraction(data['F12']['reference']['answer']))

    def test_block(self):
        # Artificial records to test denominator handling, never used as observations.
        block = s.template()
        for row in block:
            f, n = row['form'], row['no']
            arm = s.ordered(f)[n-1]['arms'][f-1]
            row.update(entry=arm != 'A', setup=arm != 'A', route='unit')
            if arm in 'BD':
                row.update(finish=arm == 'D', reason='arithmetic' if arm == 'B' else None)
        out = s.analyze(block)
        self.assertEqual(out['core']['arms']['A']['n'], 15)
        self.assertEqual(out['core']['hint_setup'], .5)
        self.assertEqual(out['all16']['arms']['B']['losses'], {'arithmetic': 16})
        for bad in [block[:-1], block[:-1]+block[:1], s.template(),
                    [dict(block[0], setup=True, entry=False)]+block[1:]]:
            with self.assertRaises(ValueError):
                s.analyze(bad)

    def test_pilot(self):
        pilot = s.pilot()
        main = pilot['ratings']['core']
        self.assertEqual(main['hint_drop']['mean'], .44)
        self.assertEqual(main['calculation']['mean'], .1933)
        self.assertEqual(pilot['grading']['core']['arms']['B']['losses'], {'arithmetic': 1})
        self.assertEqual(pilot['grading']['core']['arms']['D']['success'], 15)
        self.assertIsNone(pilot['student_evidence'])
