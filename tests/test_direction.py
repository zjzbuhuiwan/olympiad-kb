"""Protocol isolation, metadata integrity and rating arithmetic only."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import direction as d


class DirectionTests(unittest.TestCase):
    def test_single_form(self):
        for a in 'ABCD':
            first = d.prompt(a)
            self.assertEqual('2018 年东南第 4 题' in first, a in 'CD')
            self.assertEqual('证明存在' in first, a in 'BD')
            self.assertEqual('是否存在' in first, a in 'AC')
            for text in (first, d.prompt(a, 2)):
                for banned in ('计算器', '编程验证', '手算', 'CAS'):
                    self.assertIn(banned, text)
                for leak in ('Z036', '4.4', '模31', '配权', '加试:567'):
                    self.assertNotIn(leak, text)
        self.assertEqual(len({d.prompt(a, 2) for a in 'ABCD'}), 1)

    def test_integrity(self):
        self.assertEqual(d.verify()['forms'], 4)
        for path, value in [(('student_evidence',), []),
                            (('arms', 'B', 'first', 'difficulty'), 4.3),
                            (('arms', 'C', 'second', 'manual'), False),
                            (('arms', 'A', 'paper_sha256'), '')]:
            db = d.data()
            parent = db
            for key in path[:-1]:
                parent = parent[key]
            parent[path[-1]] = value
            with self.assertRaises(ValueError):
                d.verify(db)

    def test_summary(self):
        result = d.report()
        self.assertIsNone(result['student_evidence'])
        rows = result['observations']
        self.assertEqual({r['ai'] for r in rows.values()}, {'构造'})
        self.assertEqual([rows[a]['predicted_student'] for a in 'AC'], ['反证', '两向并试'])
        self.assertEqual([a for a, r in rows.items() if len(set(r['routes'])) > 1], ['B', 'D'])
        for stage, source, given in [('first', -.3, .2), ('second', 0, -.1)]:
            diff = result['differences'][stage]
            self.assertEqual((diff['source_mean'], diff['given_mean']), (source, given))
            self.assertEqual(diff['interaction'], .6)
