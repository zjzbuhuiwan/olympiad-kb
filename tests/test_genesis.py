"""Research replay, prompt isolation and selected mathematical checks."""
from itertools import product
from fractions import Fraction as Q
from math import gcd
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import genesis as g


class Genesis(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(g.verify()['digest'], '8b96b6fa901145109138ebe2cffdcdc934cd9370bdafbcabb734a1cf87001cb6')
        self.assertEqual(g.data()['candidate_digest'], 'f0d08362d5319671ea8b06ab6a5d1d28dfdb2a4803cd625256332509476f1186')
        self.assertEqual(len({r['source_id'] for r in g.table()}), 80)

    def test_matches(self):
        r = g.report()
        self.assertEqual(r['hits'], dict(n=40, first=14, either=18, partial_only=15, neither=7))
        self.assertEqual(r['trial']['rank_raw'], .0761)
        self.assertEqual(r['review']['rank_raw'], .5247)
        self.assertEqual(r['same_two']['n'], 23)
        self.assertEqual(len(r['alternate_review']), 6)

    def test_prompt(self):
        self.assertIn('46', g.question('Z015'))
        self.assertIn('15n', g.question('Z036'))
        self.assertNotIn('31', g.question('Z036'))
        for arm in 'ABCD':
            self.assertEqual('是否' in g.paper(arm), arm in 'AC')
            self.assertEqual('东南' in g.paper(arm), arm in 'CD')
        self.assertEqual(g.show('Z071')['marks'], 'MM')
        self.assertTrue(g.show('Z071')['alternate'])
        self.assertIn('31', g.show('Z036')['also'])

    def test_tags(self):
        groups = g.context()['all']
        for key, n in [('binary',8),('unbounded',8),('bridge',34),('cross',29)]:
            self.assertEqual(groups[key][1]['n'], n)
            self.assertIn('Z036', groups[key][1]['ids'])
            self.assertNotIn('Z015', groups[key][1]['ids'])

    def test_weights(self):
        a = g.weights(15)
        self.assertEqual([r['weight'] for r in a['steps']], [1,4,9,11,7,14])
        self.assertEqual(a['labels'], [0,1,4,2,9,5,11,3,8,10,7,6,14,12,13])
        for k in range(2, 101):
            res = g.weights(k)
            if not res['found']:
                continue
            f = [None]+res['labels']
            self.assertEqual(sorted(f[1:]), list(range(k)))
            for i in range(1, k+1):
                for j in range(1, k//i+1):
                    self.assertEqual(f[i*j], (f[i]+f[j])%k)
        self.assertFalse(g.weights(35)['found'])
        self.assertRaises(ValueError, g.weights, 1)

    def test_sign_pairs(self):
        for p in (31,71):
            def inside(n):
                while n%p == 0:
                    n //= p
                return n%p in {1,p-1}
            for n in range(1, p):
                for r in (1,p,p*p):
                    self.assertEqual(sum(inside(n*r*k) for k in range(1, (p+1)//2)), 1)

    def test_z071(self):
        for k in range(2, 101):
            m = 4*k*k-5
            b = 2*k*k+k-2
            self.assertEqual(gcd(b,m), 1)
            self.assertEqual((b*b-b-1)%m, 0)

    def test_z035(self):
        for a in range(-15, 16):
            for b in range(1, 8):
                values = [Q(sum(i*a//b for i in range(1,k+1)), k*(k+1)//2) for k in range(1,15)]
                self.assertEqual(values, sorted(values))

    def test_z056(self):
        for n in range(3,9):
            for s in product((-1,1), repeat=n):
                if -1 not in s:
                    continue
                h = [sum(s[j:]) for j in range(n)]
                if min(h)<0:
                    continue
                k = max(j for j,v in enumerate(s) if v == -1)
                self.assertLess(k+1,n)
                self.assertGreater(sum(h), 1)

    def test_z087(self):
        for t,h in [(Q(1,3),Q(2)),(Q(1,2),Q(5)),(Q(1,5),Q(1))]:
            c,s = (1-t*t)/(1+t*t), 2*t/(1+t*t)
            self.assertGreater(h*c,s)
            u = t/(h-t)
            self.assertEqual(h*u/(1-u), h*(1-c)/(s*h-2*(1-c)))
