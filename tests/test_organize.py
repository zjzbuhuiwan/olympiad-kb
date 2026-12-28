from collections import Counter
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import organize as o


class OrganizeTests(unittest.TestCase):
    def test_versions(self):
        self.assertEqual(o.verify()['variants'], 96)
        seen = Counter()
        for f in range(1, 7):
            for row, arm in o.assignment(f):
                seen[row['id'], arm] += 1
                versions = o.variants(row)
                for a, b in ('AB','CD','EF'):
                    self.assertEqual(versions[a]['first'], versions[b]['first'])
                self.assertEqual(versions['A']['first'], row['stem'])
                self.assertEqual(versions['E']['first'], versions['C']['first']+row['construction'])
        self.assertEqual(len(seen), 96)
        self.assertEqual(max(seen.values()), 1)
        self.assertNotIn('a_j', o.classroom('F01','method'))
        self.assertNotIn('P(x)', o.classroom('F01','name'))
        self.assertIn('P(x)', o.classroom('F01','bridge'))
        self.assertNotIn('P(x)', o.classroom('F01','wait'))

    def test_report(self):
        result = o.report()
        main = result['core']
        self.assertEqual((main['n'], main['both_positive']), (15, 11))
        self.assertEqual(main['measures']['organization']['mean'], .3767)
        self.assertEqual(main['measures']['organization']['at_least_03'], 8)
        self.assertEqual(main['audit']['CD']['ready'], 28)
        self.assertEqual(result['by_family']['F01']['organization'], .75)
        self.assertEqual(result['sensitivity']['historical_band']['n'], 12)
        self.assertEqual(o.key('F11')['replies']['C']['issue'], 'organization')
        rows = o.records()
        rows[0]['construction'] = 'changed'
        with patch.object(o, 'records', return_value=rows), self.assertRaises(ValueError):
            o.verify()

    def test_classroom(self):
        # Synthetic cases only. No student observations in the archive.
        rows = [dict(id='F01', known=k, before=b, arm=a, after=y)
                for k, b, a, y in [(True, 1, 'bridge', 3), (True, 2, 'wait', 2),
                                    (True, 3, None, None), (True, 4, None, None),
                                    (False, 0, 'wait', 0)]]
        trial = o.classroom_report(rows)['F01']
        self.assertEqual((trial['qualified'], trial['gap'], trial['extra_recovery']), (4, .75, 1))
        rows[1]['after'] = None
        self.assertIsNone(o.classroom_report(rows)['F01']['extra_recovery'])
        self.assertIsNone(o.classroom_report(rows[-1:])['F01']['gap'])
        for bad in [[], [dict(rows[0], name='test')], [dict(rows[0], before=3)]]:
            with self.assertRaises(ValueError):
                o.classroom_report(bad)

    def test_digit_checks(self):
        ns = (2026, 714, 628, 684)
        digit_sums = [sum(n//3**i % 3 for i in range(7)) for n in ns]
        self.assertEqual(digit_sums, [6, 8, 8, 6])
        self.assertEqual((sum(digit_sums[1:])-digit_sums[0])//2, 8)
        self.assertEqual(sum(1 for a in range(1,43) if a < 43-a), 21)
