"""Transfer packet identity and independent small certificates."""
import hashlib
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import random
import re
import sqlite3
from contextlib import closing
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from olympiad_kb import transfer as tr, difficulty as d


class TransferTrial(unittest.TestCase):
    def test_selection(self):
        records = {r['source_id']:r for r in d.table('audit')}
        selected = tr.load('families')
        ids = {r['source_id'] for r in selected}
        self.assertEqual(len(ids),12)
        self.assertEqual(sum(records[i]['contest']=='高联二试' for i in ids),8)
        self.assertFalse(ids & (set(d.read('scale')) | set(d.read('holdout').values())))
        for r in selected:
            row = records[r['source_id']]
            self.assertEqual(row['source'],r['source'])
            self.assertEqual(float(row['raw_score']),r['raw_score'])
            self.assertTrue(3<=r['raw_score']<=4.5)
        self.assertEqual(len(tr.view('parent')),12)
        self.assertEqual(len(tr.view('key')),12)
        for r in tr.view('paper'):
            self.assertEqual(set(r),{'stem','id','T','V','B'})

    def test_packet(self):
        data = {g['id']:g['runs'] for g in tr.load('responses')}
        hashes = tr.load('hashes')
        self.assertEqual(len(data),12)
        def check(name,body):
            self.assertEqual(hashes[name],hashlib.sha256(body.encode()).hexdigest(),name)
        instruction = '以下12组各有T、V、B三问。每问需给出完整论证，否定命题给反例。可引用同组自己已证的结果；各变动均相对T，不累计。'
        fields = 'TVB'
        check('paper.txt',instruction+'\n'+'\n\n'.join(r['id']+' '+r['stem']+'\n'+
              '\n'.join(k+' '+r[k] for k in fields) for r in tr.view('paper'))+'\n')
        check('parents.txt',''.join(r['id']+' '+r['question'].replace('\n',' ')+'\n' for r in tr.view('parent')))
        check('key.txt',''.join(i+' T:'+k['T']+'\nV '+k['V']+'\nB '+k['B']+'\n'
                                 for i,k in tr.load('solutions').items()))
        for j in (1,2):
            anon = {}
            sides = random.Random(4833+j).sample(list('FK'*6),12)
            for arm in 'FK':
                original = []
                for i in sorted(data):
                    r=data[i][arm+str(j)]
                    label=i+('X' if sides[int(i)-1]==arm else 'Y')
                    self.assertEqual(label,r['blind'])
                    self.assertTrue(all(r['grade'][c] in (0,1,2) for c in fields))
                    original.append('\t'.join([i,*[r['answer'][c] for c in fields],r['retrieval']]))
                    anon[label]=r
                check(arm+str(j)+'mix.tsv','\n'.join(original)+'\n')
            check(f'mixed{j}.txt','\n\n'.join(k+' '+' '.join(c+' '+v['answer'][c] for c in fields)
                                                for k,v in sorted(anon.items()))+'\n')
            check(f'judge{j}.tsv',''.join('\t'.join([k,*[str(v['grade'][c]) for c in fields],
                                                       v['review']])+'\n' for k,v in sorted(anon.items())))
        result = tr.results()['all']
        self.assertEqual(result['n_per_arm'],72)
        self.assertEqual(sum(result[k] for k in ('K_only','F_only','both','neither')),72)

    def test_sources_and_totals(self):
        trial = tr.results()
        self.assertEqual(trial['retrieval'],{'parent':14,'other':5,'unused':5})
        self.assertEqual([(trial[k]['full_F'],trial[k]['full_K']) for k in ['T','V','B','all']],
                         [(22,24),(23,24),(23,24),(68,72)])
        self.assertEqual(trial['all']['family_wins'],2)
        self.assertEqual(trial['all']['points_F'],140)
        reports = [row['runs'][k]['retrieval'] for row in tr.load('responses') for k in ('K1','K2')]
        for db in ('aops','shuzhimi'):
            path = ROOT/'sources/databases'/(db+'.db')
            with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as con:
                for i in re.findall(r'(?:aops|加试):[0-9_]+',' '.join(reports)):
                    if i.startswith('aops:') == (db=='aops'):
                        self.assertIsNotNone(con.execute('SELECT 1 FROM questions WHERE source_id=?',(i,)).fetchone(),i)
        # The archived moving threshold gives the wrong first digit for n=2.
        x=Q(1,4)
        u=int(3*x)
        self.assertGreater(abs(int(x>=Q(u,3))-x),Q(2,3))

    def test_04_06(self):
        c = [sum(Q(1,k) for k in range(i,13))-1 for i in range(1,13)]
        self.assertEqual(sum(x for x in c if x>0),Q(22727,5544))
        self.assertEqual(sum(c[:4])+c[4]/2,Q(25191,6160))
        edges = [(1,2,6),(2,3,3),(3,4,3),(4,5,3)]
        for extra in [False,True]:
            if extra:
                edges.append((1,5,1))
            scores={}
            for k in range(1,6):
                for s in combinations(range(1,6),k):
                    scores[s]=Q(sum(w for i,j,w in edges if i in s and j in s),k)
            self.assertEqual(max(scores.values()),Q(16,5) if extra else 3)
            self.assertEqual({s for s in scores if scores[s]==max(scores.values())},
                             {tuple(range(1,k+1)) for k in range(5 if extra else 2,6)})

    def test_07_08(self):
        t = [Q(i,14) for i in (3,-1,-3,1,3)]
        for i in range(4):
            self.assertEqual(((t[i]+Q(1,2))*(2+i%2)-Q(1,2)-t[i+1])%1,0)
        # F(m) > a iff (m-3)^1.5 + m + 3 > a m^1.5. Square positive sides twice.
        def above(m,a):
            rem = a*a*m**3-(m-3)**3-(m+3)**2
            return rem<0 or 4*(m-3)**3*(m+3)**2>rem*rem
        self.assertTrue(above(11,Q(1)))
        self.assertFalse(any(above(i,Q(1)) for i in range(4,11)))
        self.assertTrue(above(57,Q(1061525,1000000)))
        self.assertFalse(above(58,Q(1061525,1000000)))

    def test_10_11(self):
        h = [min(Q(i,2),Q(6-i,4)) for i in range(7)]
        self.assertEqual(sum(a*b for a,b in zip(h,[1,2,3,4,3,2,1])),9)
        def cost(bits):
            p=[0]
            for a,b in zip(bits,[28,63,41,81,26]):
                p.append(p[-1]+100*a-b)
            return max(p)-min(p)
        self.assertEqual(min(cost(b) for b in product(range(2),repeat=5)),48)
        self.assertEqual(cost([0,1,0,1,0]),48)
