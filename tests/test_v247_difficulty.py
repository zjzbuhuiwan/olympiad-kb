"""Check candidate panel, source references, blind packets and paired statistics."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from olympiad_kb import difficulty as d


class Pricing(unittest.TestCase):
    def test_rebuild(self):
        if not (ROOT/'build/problems.sqlite').is_file():
            self.skipTest('Run tools/build_database.py for the deterministic rebuild.')
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            runpy.run_path(str(ROOT/'tools/difficulty_audit.py'))['generate'](out)
            for name in ('audit','anchors','aliases','contests'):
                path = name+'.csv'
                self.assertEqual((out/path).read_text('utf8'), (d.DATA/path).read_text('utf8'))

    def test_panel(self):
        audit = {r['source_id']:r for r in d.table('audit')}
        panel = {r['source_id']:r for r in d.table('anchors')}
        self.assertEqual((len(audit),len(panel)), (3321,300))
        self.assertEqual(len(d.table('aliases')),16)
        self.assertEqual(len(d.table('contests')),19)
        self.assertFalse(set(panel) & set(d.read('holdout').values()))
        self.assertEqual(set(d.read('scale')),set(d.read('notes')))
        self.assertTrue(set(d.read('scale')) < set(panel))
        for i,r in panel.items():
            self.assertEqual(r,audit[i])
            self.assertFalse(r['flags'])
            self.assertNotEqual(r['contest'],'高联二试')
        for r in d.read('pilot'):
            ref = audit[r['source_id']]
            self.assertEqual(r['raw_score'],float(ref['raw_score']))
            self.assertEqual(r['source'],ref['source'])
            self.assertIn('holdout',ref['flags'])

    def test_card_sources(self):
        lookup = {}
        for f in ['collections/wang-inequalities-400/research.json','lecture-imports/discovery/cases.json']:
            lookup.update({r['id']:r for r in json.loads((ROOT/'research'/f).read_bytes())})
        cards = d.read('cards')
        self.assertEqual(len(cards),28)
        for c in cards:
            source = lookup[c['id']]
            for k in ['title','transfer','boundary']:
                self.assertEqual(source[k],c[k])

    def test_packets(self):
        trial, key, scale = d.read('pilot'), d.read('holdout'), d.read('scale')
        self.assertEqual({r['test']:r['source_id'] for r in trial},key)
        qs = d.questions(list(key.values())+scale)
        panel = {r['source_id']:r for r in d.table('anchors')}
        packets = {
            'paper.txt':'\n\n'.join(k+' '+qs[i] for k,i in key.items())+'\n',
            'methods.md':''.join(' '.join(c[k] for k in ['card','title','transfer','boundary'])+'\n'
                                 for c in d.read('cards')),
            'scale.txt':''.join(panel[i]['raw_score']+' '+qs[i].replace('\n',' ')+'\n' for i in scale)
        }
        anon = {}
        for arm in 'ABC':
            for stage in ('pre','scale'):
                packets[arm+stage+'.txt'] = ''.join(f"{r['test']} {r[arm][stage]:.1f}\n" for r in trial)
            if arm == 'C':
                continue
            fields = ['solve','status','bottleneck','attempt','transfer']
            packets[arm+'.tsv'] = ''.join(r['test']+'\t'+'\t'.join(str(r[arm][k]) for k in fields)+'\n'
                                          for r in trial)
            for r in trial:
                a = r[arm]
                self.assertIn(a['blind'],[r['test']+'X',r['test']+'Y'])
                anon[a['blind']] = a
        self.assertEqual(len(anon),40)
        packets['anonymous.txt'] = ''.join(i+' '+anon[i]['attempt']+'\n' for i in sorted(anon))
        packets['judge.tsv'] = ''.join(i+'\t'+'\t'.join(str(anon[i][k]) for k in ['grade','idea','review'])+'\n'
                                       for i in sorted(anon))
        hashes = d.read('locks')
        self.assertEqual(set(hashes),set(packets))
        for file, content in packets.items():
            self.assertEqual(hashlib.sha256(content.encode()).hexdigest(),hashes[file],file)

    def test_paired(self):
        p = d.summary()['pilot']
        for arm, mae, hits in [('A',[.845,.550,.520],[9,11,14]),('B',[.890,.560,.550],[7,9,11]),
                               ('C',[.735,.580],[8,12])]:
            scores = list(p[arm]['scores'].values())
            self.assertEqual([r['mae'] for r in scores],mae)
            self.assertEqual([r['within_05'] for r in scores],hits)
        self.assertEqual([p[a]['full'] for a in 'AB'],[19,17])
        self.assertEqual([p[a]['key_step'] for a in 'AB'],[20,19])
