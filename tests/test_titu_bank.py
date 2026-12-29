import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import problem_bank as bank, ratings, titu, titu_bank as cross


class TituCrosswalk(unittest.TestCase):
    def test_coverage_and_source_integrity(self):
        self.assertEqual(cross.verify(), 199)
        report = cross.report('chapter1')
        self.assertEqual((report['estimated_positions'], report['matched_positions'],
                          report['matched_records'], report['excluded_positions'],
                          report['excluded_records']), (107, 25, 30, 28, 34))
        self.assertEqual((report['stats']['n'], report['stats']['mae']), (4, 1.25))
        self.assertEqual([s['delta'] for s in report['scores']], [1.47, .53, 1.1, 1.9])
        self.assertEqual(len(titu.show('E1.70')['bank_links']), 2)
        self.assertTrue(titu.show('Q1.15')['exam_excluded'])
        self.assertEqual(titu.search('', 1)['items'][0]['tags'], ['Titu'])

    def test_rating_boundaries(self):
        exact, variant = list(ratings.lookup(['IMO2005P2', 'IMO2006P5']))
        r = exact['records'][0]
        self.assertTrue(r['exam_excluded'])
        self.assertEqual(r['raw_score'], 3.2)
        v = variant['records'][0]
        self.assertIn('exam_review', v)
        self.assertNotIn('Titu', v.get('tags', []))

    @unittest.skipUnless(bank.DB.exists(), 'requires built database')
    def test_filter_before_paging(self):
        marked = bank.search_problems(tag='Titu', limit=30)
        self.assertEqual(marked['records'], 158)
        rows = [item for start in range(0, 158, 30)
                for item in bank.search_problems(tag='titu', offset=start, limit=30)['results']]
        self.assertEqual(len(rows), 158)
        self.assertEqual({r['source_id'] for r in rows}, cross.excluded_ids())
        for r in rows:
            self.assertTrue(r['exam_excluded'])
            self.assertIn('Titu', bank.get_problem(r['source_id'])['tags'])
        self.assertEqual(bank.search_problems(for_exam=True)['records'], 22798-158)
        self.assertEqual(bank.search_problems(tag='Titu', for_exam=True)['records'], 0)
        self.assertEqual(bank.search_problems(tag='Titu', bank='数之谜')['records'], 65)
        self.assertEqual(bank.search_problems(source='IMO2005第2题', for_exam=True)['records'], 0)
        self.assertRaises(ValueError, bank.search_problems, tag='typo')
        variants = bank.similar_problems(source_id='加试:984', contest='IMO', for_exam=True)
        self.assertTrue(variants['results'])
        self.assertFalse(any(x.get('exam_excluded') for x in variants['results']))

    def test_new_estimations(self):
        new = cross.report('new')
        self.assertEqual((new['estimated_positions'], new['stats']['n']), (172, 54))
        self.assertEqual((new['target']['n'], new['target']['high']), (32, 27))
        self.assertEqual((new['selected']['n'], new['hits']), (34, 25))
        self.assertEqual(new['target']['pairs_gap_03']['total'], 354)
        self.assertEqual(cross.report('chapter2')['matched_positions'], 15)
        self.assertEqual(cross.report('supplement')['estimated_positions'], 75)
        self.assertEqual(cross.report()['stats']['n'], 58)
        self.assertEqual(titu.show('E4.116')['initial_assessment']['estimates'], [1.5, 1.9, 2.2])
        self.assertIsNone(titu.show('Q5.18')['initial_assessment'])
        self.assertEqual(titu.show('Q5.18')['bank_links'][0]['relation'], 'same')
        shared = cross.annotate({'source_id': '加试:911'})
        self.assertEqual(len(shared['titu_links']), 2)
        self.assertTrue(shared['exam_excluded'])
        self.assertNotIn('exam_review', shared)
        self.assertFalse(any(v['source_id']=='加试:1471' for v in new['scores']))
        self.assertIn('加试:1471', cross.excluded_ids())

    def test_teacher_observation_is_separate_from_estimate(self):
        from olympiad_kb import genesis
        note = titu.show('E4.116')['teacher_feedback']
        self.assertEqual(note['student_evidence']['reported_guessed_exists'], 0)
        self.assertIsNone(note['student_evidence']['class_size'])
        self.assertEqual(note['teacher_judgment']['estimated_drop_at_least'], 1.5)
        self.assertIsNone(note['teacher_judgment']['measured_paired_difference'])
        self.assertNotIn('teacher_feedback', titu.paper(titu.get('E4.116')))
        other = titu.show('Q5.24')['teacher_feedback']
        self.assertEqual(other, genesis.show('Z063')['teacher_feedback'])
        self.assertEqual(other['teacher_judgment']['rating_interval'], [3.5, 3.8])
        self.assertIsNone(other['student_evidence'])
        rated = {v['source_id']: v for v in cross.report()['scores']}
        self.assertEqual([rated[k]['raw_score'] for k in ('加试:2879','加试:911')], [5.1, 3.2])
        self.assertTrue(all('teacher_feedback' not in r for r in rated.values()))
