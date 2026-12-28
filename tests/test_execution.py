from fractions import Fraction
from math import comb, prod
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import execution as e


class ExecutionTests(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(e.verify(), dict(ok=True, drawn=120, paired=116))
        rows = e.records()
        self.assertEqual([r['code'] for r in rows if r['status'] != 'F'],
                         ['Z004', 'Z031', 'Z041', 'Z073'])
        for key, new in [('student_evidence', 'observed'), ('route', 3.5), ('checkpoint', 'changed')]:
            changed = [dict(rows[0], **{key: new})]+rows[1:]
            with patch.object(e, 'records', return_value=changed), self.assertRaises(ValueError):
                e.verify()

    def test_paired(self):
        report = e.report()
        groups = report['groups']
        overall = groups['ABCD']
        self.assertEqual([overall[k]['within03'] for k in e.STAGES], [50, 54, 53])
        self.assertEqual([groups[k]['n'] for k in 'ABCD'], [12, 27, 39, 38])
        self.assertEqual(groups['BD']['route']['under03'], 14)
        self.assertEqual(report['high_minus_low'], dict(bias_gap=-.16335, gain_gap=.02196))
        self.assertEqual(report['exploratory']['matched']['n'], 41)
        self.assertEqual(report['exploratory']['high_plus03']['within03'], 26)

    def test_checkpoints(self):
        self.assertEqual(26**2*comb(38, 3)+18*19*comb(53, 3)-26**2*18*19, 13483236)
        self.assertEqual((1+Fraction(prod(36-i*i for i in range(1, 6)),
                                    120*prod(range(37, 42))))/36, Fraction(187465, 6744582))
        self.assertEqual(len({55*i % 90 for i in range(18)}), 18)
        self.assertEqual(sum(i <= j and i < 8 and j > 0 for i in range(12) for j in range(12)), 67)

    def test_tiling(self):
        color = ['0100', '1101', '1110', '1000']
        for sign in (1, -1):
            tile = [(0, 0), (1, 0), (sign, 1), (sign+1, 1)]
            for _ in range(2):
                for i in range(4):
                    for j in range(4):
                        count = sum(int(color[(y+j)%4][(x+i)%4]) for x, y in tile)
                        self.assertEqual(count % 2, int(sign == -1))
                tile = [(-y, x) for x, y in tile]
