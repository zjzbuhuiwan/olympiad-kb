from fractions import Fraction
from itertools import combinations, product
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import bridge as b


def compositions(n):
    if n == 0:
        yield ()
    for first in range(1,n+1):
        for tail in compositions(n-first):
            yield (first,)+tail


def even_count(n):
    return sum(sum(x > y for x, y in combinations(seq,2)) % 2 == 0
               for seq in compositions(n))


class BridgeTests(unittest.TestCase):
    def test_index(self):
        self.assertEqual(b.verify()['distinct_questions'], 102)
        data = b.records()
        data[0]['student_evidence'] = 'observed'
        with patch.object(b, 'records', return_value=data), self.assertRaises(ValueError):
            b.verify()

    def test_routing(self):
        for i in range(1,17):
            fid = f'F{i:02}'
            self.assertEqual(b.diagnose(fid)['action'], 'probe')
            self.assertEqual(b.diagnose(fid,'fail','fail')['step'], 'entry')
            self.assertEqual(b.diagnose(fid,'pass','unknown','fail')['action'], 'probe')
            self.assertEqual(b.diagnose(fid,'pass','fail')['card'], fid+'.link')
            self.assertEqual(b.diagnose(fid,'pass','pass','pass')['action'], 'complete')
            self.assertEqual(b.diagnose(fid,other=True)['action'], 'review_other')
            later = b.diagnose(fid,'pass','pass','fail')
            self.assertEqual(later['action'], 'practice' if i in (7,12,15) else 'check_work')
        cards = [b.lookup(f)['link'] for f in b.GENERATORS]
        for stage in ('practice','transfer'):
            text = b.worksheet(cards,stage)
            for c in cards:
                self.assertNotIn(c[stage+'_key'], text)
                self.assertNotIn(c['id'], text)
                self.assertIn(c[stage+'_key'], b.worksheet(cards,stage,True))

    def test_replay_and_new_inputs(self):
        self.assertEqual(b.replay()['counts'], dict(match=8,conflict=4,unresolved=12))
        self.assertEqual(b.check_claim('F07','2026=(2210001)₃')['status'],'match')
        self.assertEqual(b.check_claim('F12','xyz=16/70。')['status'],'match')
        self.assertEqual(b.check_claim('F11','-1类有42对')['status'],'conflict')
        self.assertEqual(b.check_claim('F15','v_3=9')['card'],'F15.calc')
        for fid, txt in [('F12','xyz=3/0'), ('F11','-1类有21对，-1类有3对'),
                         ('F07','三进制'), ('F15','最终答案为3'), ('F11','-1类有'+'9'*5000+'对')]:
            self.assertEqual(b.check_claim(fid,txt)['status'],'unresolved')

    def test_generated_keys(self):
        for i in range(1,9):
            # Interpolate at a+1 from the value at 0 and two zero values.
            a = i+1
            self.assertEqual(Fraction(b.generate('F01',i)['result']),
                             (i+2)*Fraction(1,-a)*Fraction(-2,-a-3))
            self.assertEqual(int(b.generate('F06',i)['result']),even_count(i+6))
        for i, (p,t) in enumerate([(5,2),(7,2),(11,3),(13,2),(17,4),(19,3),(23,5),(29,12)],1):
            expected = []
            for r in [-1,t]:
                pairs = [(u,v) for u,v in combinations(range(1,p),2)
                         if (u-r*v)%p == 0 or (v-r*u)%p == 0]
                conflicts = [((a*x+c*y)*(a*y+c*x))%p == 0
                             for (a,c),(x,y) in combinations(pairs,2)]
                self.assertTrue(all(conflicts) or not any(conflicts))
                expected.append(1 if all(conflicts) else len(pairs))
            self.assertEqual(b.generate('F11',i)['result'],str(tuple(expected)))
        for i,(n,k) in enumerate([(5,2),(6,3),(7,3),(7,4),(8,4),(8,5),(9,3),(9,5)],1):
            vertices = list(combinations(range(n),k))
            clubs = [{v for v in vertices if j in v} for j in range(n)]
            record = b.generate('F14',i)
            self.assertEqual(int(record['result']),len(vertices))
            self.assertIn(f'每个有 {len(clubs[0])} 人',record['question'])
            for c,d in combinations(clubs,2):
                self.assertIn(f'两两共有 {len(c&d)} 人',record['question'])

    def test_fixed_examples(self):
        self.assertEqual(even_count(6),20)
        self.assertEqual(sum(len(set(seq)) == 4 and all(seq[j-1] != seq[j] for j in range(4))
                             for seq in product(range(4),repeat=4)),24)
        self.assertEqual(sum(math.comb(37,k)%5 != 0 for k in range(38)),18)
        self.assertEqual(sum(math.comb(3+2*5+25,k)%5 != 0 for k in range(39)),24)
        self.assertEqual(sum(math.comb(4,k)*(-1)**(4-k)*k**6 for k in range(5)),
                         65*math.factorial(4))
