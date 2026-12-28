"""Decision graph invariants, replay and mathematical certificates."""
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import decisions as d


def graph(parents):
    return [dict(needs=p, contrast='test' if i in (0, 2) else None, supplied=False)
            for i, p in enumerate(parents)]


class TestDecisions(unittest.TestCase):
    def test_snapshot(self):
        result = d.verify()
        self.assertEqual((result['routes'], result['nodes'], result['contrasts']), (56, 298, 103))
        self.assertEqual(result['sha256'], '47795c480450f8a2a9e964efa7297c031f997640805f423f0b8bdcc4aa5f47fd')
        self.assertEqual(len(d.eligible()), 40)
        self.assertFalse(set(d.eligible()).intersection(r['source_code'] for r in d.split.records()))

    def test_chain(self):
        f = d.features(graph([[], [1], [2]]))
        self.assertEqual((f['size'], f['depth'], f['choices'], f['chain'], f['extra']), (3, 3, 2, 2, 0))

    def test_diamond(self):
        f = d.features(graph([[], [1], [1], [2, 3]]))
        self.assertEqual((f['depth'], f['extra'], f['split_sites'], f['join_sites']), (3, 1, 1, 1))
        self.assertEqual(f['blocked'], 3)
        self.assertEqual(d.features(graph([[], [], [], [1, 2, 3]]))['extra'], 2)

    def test_malformed(self):
        for parents in ([], [[], []], [[1]], [[], [1, 1]], [[], [1], [1, 2]], [[], [0]]):
            self.assertRaises(ValueError, d.features, graph(parents))

    def test_evidence(self):
        ns = d.data()['routes']['Z032']['nodes']
        self.assertEqual([i['id'] for i in d.frontier(ns)['ready']], [1, 3])
        self.assertEqual(d.frontier(ns, [1, 2], [3])['ready'][0]['status'], 'fail')
        self.assertEqual(d.frontier(ns, [2, 5])['ready'][0]['id'], 6)
        self.assertEqual(d.frontier(ns, [2], [1])['next'], 'review')
        self.assertEqual(d.frontier(ns, other=True)['next'], 'review')
        self.assertRaises(ValueError, d.frontier, ns, [2], [2])
        self.assertRaises(ValueError, d.frontier, ns, [7])

    def test_rank(self):
        self.assertEqual(d.ranks([2, 1, 4, 2]), [2.5, 1, 4, 2.5])
        self.assertIsNone(d.rho([dict(x=1,y=2)], 'x', 'y'))
        self.assertEqual(d.rho([dict(x=i,y=-i) for i in (1,1,2,4)], 'x','y'), -1)

    def test_archive(self):
        r = d.report()
        self.assertEqual(r['f15']['primary']['rho'], .54)
        self.assertEqual(r['f16']['primary']['n'], 16)
        self.assertEqual(r['z_basic']['primary']['n'], 31)
        self.assertEqual(r['z_basic']['primary']['rho'], .4771)
        self.assertEqual(r['z40']['primary']['rho'], .5102)
        self.assertEqual(r['exploratory']['errors_basic']['choices']['within03'], 14)
        self.assertEqual(d.show('Z032')['measures']['raw'], 4.2)
        self.assertEqual(d.show('F06')['measures']['drop'], .7)

    def test_cover(self):
        for m in range(2, 34, 2):
            c = d.cover(m)
            n = c['vertices']
            self.assertEqual(len(c['triangles']), n*((n-1+1)//2)//3)
            pairs = {tuple(sorted(p)) for tri in c['triangles'] for p in combinations(tri, 2)}
            self.assertEqual(pairs, set(combinations(range(n), 2)))
            self.assertEqual(c['repeated'], n//2)
        for m in (1,3,0,102):
            self.assertRaises(ValueError, d.cover, m)

    def test_rooms(self):
        for a in 'ABCD':
            self.assertEqual('先固定' in d.lab(a), a in 'BD')
            self.assertEqual('循环顺序' in d.lab(a), a in 'CD')
            self.assertNotIn('24', d.lab(a))
        self.assertNotIn('54', d.lab('transfer'))

    def test_counts(self):
        # Synthetic counts for software tests only.
        rows = [dict(arm=k, n=2, pre=True, lower=k in 'BD', build=k in 'CD', transfer=None)
                for k in 'ABCD']
        rows.append(dict(arm='D', n=5, pre=False, lower=True, build=False, transfer=False))
        r = d.analyze(rows)
        self.assertEqual((r['lower_hint_on_lower'], r['build_hint_on_build']), (1,1))
        self.assertEqual(r['arms']['D']['pre'], 2)
        self.assertEqual(r['arms']['D']['all'], 7)
        self.assertIsNone(r['arms']['A']['transfer_rate'])
        self.assertIsNone(d.analyze(rows[1:])['lower_hint_on_lower'])
        self.assertRaises(ValueError, d.analyze, [dict(rows[0], n=-1)])
        self.assertRaises(ValueError, d.analyze, [dict(rows[0], name='test')])
