from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import adjacent as a


class AdjacentTests(unittest.TestCase):
    def test_archive(self):
        self.assertEqual(a.verify(), dict(ok=True, pairs=16, questions=32))

    def test_no_student_claims(self):
        data = a.read()
        data[0]['items'][0]['student_evidence'] = 'unverified'
        with patch.object(a, 'read', return_value=data), self.assertRaises(ValueError):
            a.verify()

    def test_paper(self):
        data = a.read()
        paper = a.practice(data, 251)
        key = a.practice(data, 251, True)
        self.assertEqual(paper, a.practice(data, 251))
        self.assertNotEqual(paper, a.practice(data, 252))
        all_items = {r['question']: r for g in data for r in a.show(g)['items']}
        self.assertEqual(len(all_items), 32)
        self.assertEqual({q for x in paper.values() for q in x.values()}, set(all_items))
        for k, pair in paper.items():
            self.assertEqual(set(pair), {'L', 'R'})
            self.assertEqual(all_items[pair['L']]['raw_score'], key[k]['left'])
            self.assertEqual(all_items[pair['R']]['raw_score'], key[k]['right'])
            self.assertEqual(all_items[pair[key[k]['higher']]]['raw_score'],
                             max(key[k]['left'], key[k]['right']))

    def test_grading(self):
        key = a.practice(a.read()[:4], 251, True)
        answers = {k: r['higher'] for k, r in key.items()}
        self.assertEqual(a.grade(key, answers)['correct'], 4)
        answers['P01'] = '?'
        result = a.grade(key, answers)
        self.assertEqual((result['correct'], result['abstained']), (3, 1))
        self.assertEqual(list(result['review']), ['P01'])
        for invalid in ({}, dict(answers, P01='x'), [], dict(answers, other='?')):
            with self.assertRaises(ValueError):
                a.grade(key, invalid)

    def test_tex_only_on_display(self):
        q = a.show(next(g for g in a.read() if g['id'] == 'N4'))['items'][1]
        self.assertIn(r'\frac{k}{2}', q['question'])
        self.assertEqual(q['question'].count(r'\text{'), 2)
        self.assertIn('\x0c', a.p.difficulty.questions([q['source_id']])[q['source_id']])
