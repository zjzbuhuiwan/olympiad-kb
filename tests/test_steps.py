"""Operation provenance, evidence routing, classroom cards and the retrieval audit."""
from contextlib import redirect_stdout
from fractions import Fraction as F
import io
from itertools import product
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import steps


class StepsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = steps.data()
        cls.c = cls.d['cards']
        cls.r = list(steps.rows(cls.d))

    def test_coverage(self):
        self.assertTrue(steps.verify()['ok'])
        result = steps.report(self.d, self.r)
        self.assertEqual([result[i] for i in ('cases', 'operations', 'targets', 'basics', 'links')],
                         [328, 403, 39, 7, 432])
        self.assertEqual(set(result['single_source']), {'C3', 'F2'})

    def test_provenance(self):
        rows = [r for r in self.r if r['case'] == 'wang400.v2.014']
        self.assertEqual([r['tags'] for r in rows], [['N2'], ['C3']])
        self.assertTrue(all(r['research_only'] and r['proof_ref'] for r in rows))
        self.assertTrue(all(r['group'] == 'inequalities' or r['statement_scope'] == 'as_stated'
                            for r in self.r))

    def test_examples(self):
        hits = steps.examples(self.r, 'C3', 'wang400.v2.014')
        self.assertIn('wang400.v2.037', {r['case'] for r in hits})
        self.assertNotIn('wang400.v2.014', {r['case'] for r in hits})
        self.assertFalse(steps.examples(self.r, 'C3', 'wang400.v2.014', True))
        self.assertRaises(ValueError, steps.examples, self.r, 'C3', 'missing')

    def test_plans(self):
        plan = steps.plan
        self.assertEqual(plan(self.c, 'C3')['next'], 'probe')
        self.assertEqual(plan(self.c, 'C3', failed=['C3'])['next'], 'check')
        self.assertEqual(plan(self.c, 'C3', failed=['C3', 'B2'])['id'], 'B2')
        self.assertEqual(plan(self.c, 'C3', ['B2'], ['C3'])['id'], 'C3')
        self.assertEqual(plan(self.c, 'C3', ['C3'])['next'], 'resume')
        self.assertEqual(plan(self.c, 'C3', other=True)['next'], 'review')
        self.assertRaises(ValueError, plan, self.c, 'C3', ['C3'], ['C3'])
        self.assertRaises(ValueError, plan, self.c, 'C3', ['E1'])

    def test_chains(self):
        self.assertEqual(steps.path(self.c, 'V3'), ['B7', 'V2', 'V3'])
        self.assertRaises(ValueError, steps.path, {'a': {'check': ['a']}}, 'a')
        self.assertRaises(ValueError, steps.path, {'a': {'check': ['b']}}, 'a')

    def test_prompt_only(self):
        for key in self.c:
            for stage in ('practice', 'transfer'):
                with patch.object(sys, 'argv', ['steps', 'card', key, stage]), redirect_stdout(io.StringIO()) as out:
                    steps.main()
                self.assertEqual(out.getvalue().strip(), self.c[key][stage])

    def test_audit(self):
        t = steps.trial(self.d, self.r, details=True)
        self.assertEqual(t['total'], dict(n=385, available=378, no_signal=22,
                         random_pct=40.13, majority_pct=44.81, nearest_pct=52.02))
        groups = {r['case']: r['group'] for r in self.r}
        for q in t['trace']:
            self.assertTrue(all(groups[i] != groups[q['case']] for i in q['nearest']))
        miss = next(q for q in t['trace'] if q['case'] == 'yipai-algebra.095' and q['family'] == 'P')
        self.assertEqual(miss['hits'], 0)
        self.assertEqual(miss['nearest'], ['wang400.v4.076'])

    def test_ties_and_isolation(self):
        rows = [dict(case=str(i), group=str(i), tags=[k], cue=s)
                for i, (k, s) in enumerate(zip(('C1', 'C2', 'C1'), ('aa', 'bb', 'cc')))]
        total = steps.trial({'families': {'C': 'demo'}}, rows)['total']
        self.assertEqual(total['no_signal'], 3)
        self.assertEqual(total['random_pct'], 33.33)
        self.assertEqual(total['nearest_pct'], 33.33)

    def test_residual_bound(self):
        for n in range(2, 9):
            for m in range(1, 9):
                xs = [-m] + [F(m, n-1)] * (n-1)
                self.assertEqual(sum(xs), 0)
                self.assertEqual(sum(x*x for x in xs), F(n*m*m, n-1))
        self.assertEqual(9+F(9,5), F(54,5))

    def test_drill_identities(self):
        for x in range(-6, 8):
            self.assertEqual(x**3-12*x+16, (x+4)*(x-2)**2)
            self.assertEqual(sum(a*(x+j)**4 for j, a in enumerate([1,-4,6,-4,1])), 24)
        for xs in product(range(4), repeat=4):
            ns = [sum(x >= t for x in xs) for t in range(1, 4)]
            self.assertEqual(sum(n*(4-n) for n in ns),
                             sum(abs(x-y) for i,x in enumerate(xs) for y in xs[:i]))
