import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from olympiad_kb import titu


class Titu(unittest.TestCase):
    def test_positions(self):
        self.assertEqual(titu.verify()['records'], 725)
        self.assertEqual(titu.report()['contents_by_depth'], {1:6, 2:27, 3:58})
        self.assertEqual(titu.counts()['titu_review_cards'], 725)
        self.assertEqual(titu.search('', 1, '4.6')['total'], 66)
        self.assertEqual(titu.search('', 1, '2', 'e')['total'], 58)

    def test_boundary(self):
        for name, k in [('E1.43','1.1.2'), ('E1.44','1.2.1'), ('E4.85','4.3.2'),
                        ('E6.118','6.3.3'), ('Q6.1','6.1'), ('Q6.25','6.3')]:
            self.assertEqual(titu.get(name)['section'], k)
        self.assertEqual(titu.show('Q2.39')['answer_pdf_page'], 386)
        self.assertEqual(titu.show('Q3.1')['answer_pdf_page'], 386)
        self.assertLess(titu.get('Q2.39')['answer_start'], titu.get('Q3.1')['answer_start'])

    def test_names(self):
        self.assertNotEqual(titu.get('Q2.31'), titu.get('E2.31'))
        self.assertEqual(titu.get('e2.31'), titu.get('titu.e2.031'))
        for k in ('2.31', '../a', 'E1.1', 'Q6.46'):
            with self.assertRaises(ValueError):
                titu.get(k)

    def test_paper(self):
        paper = titu.paper(titu.get('Q4.52'))
        self.assertEqual(set(paper), {'id','clips','unit'})
        self.assertEqual([c['pdf_page'] for c in paper['clips']], [258,259])
        self.assertEqual(len(titu.paper(titu.get('E6.77'))['clips']), 2)

    def test_links(self):
        self.assertEqual(titu.show('Q6.5')['card']['student_evidence'], None)
        self.assertEqual(titu.show('Q6.6')['card']['id'],'titu.q6.006')
        self.assertEqual(titu.show('E4.90')['related'][0]['relation'], 'specialization')
        self.assertEqual(sum(l['relation']=='same' for l in titu.read('links.json')), 3)
        self.assertIn('titu.e5.060', [x['id'] for x in titu.search('阶乘加一', cards_only=True)['items']])

    def test_chapter1(self):
        report = titu.chapter1()
        self.assertEqual(report['groups']['all']['size'], 107)
        self.assertEqual(len(report['review']), 30)
        self.assertEqual(report['explicit'], 18)
        self.assertEqual(report['edges'], 177)
        self.assertEqual(titu.report()['chapter']['1']['cards'], 107)
        self.assertEqual(titu.show('E1.37')['pathway']['parents'][0]['reference_printed'], 13)
        self.assertEqual(titu.path('E1.26')['parents'][0]['evidence'], 'teacher_inference')
        self.assertIn('titu.q1.046', [c['id'] for c in titu.path('E1.89')['children']])
        self.assertTrue(titu.path('Q1.35')['parents'])
        self.assertTrue(titu.show('Q6.6')['pathway']['parents'])
        with self.assertRaises(ValueError):
            titu.path('Q6.46')
        with self.assertRaises(ValueError):
            titu.hint('Q6.46')

    def test_hint_isolation(self):
        self.assertEqual(set(titu.hint('Q1.45')), {'id','statement_paraphrase','first_hint'})
        self.assertEqual(set(titu.paper(titu.get('Q1.45'))), {'id','clips','unit'})

    def test_section_cards_and_routes(self):
        cards = titu.cases()
        ids = [r['id'] for r in titu.rows() if r['section'].startswith(('3.1','3.2'))]
        self.assertEqual(len(ids), 52)
        self.assertTrue(set(ids) <= cards.keys())
        self.assertEqual(titu.counts()['titu_routes65_edges'], 1094)
        self.assertEqual(titu.report()['chapter']['3']['cards'], 142)
        self.assertEqual(titu.path('E3.41')['parents'][0]['reference_printed'], 114)
        self.assertIn('titu.e3.029', [c['id'] for c in titu.path('E3.28')['children']])
        self.assertIsNone(titu.path('Q3.1')['pre_solution_estimate'])
        self.assertEqual(titu.show('Q6.20')['pathway']['pre_solution_estimate']['estimates'], [4.1,4.8,4.2])
        self.assertIn('13,3', cards['titu.e3.020']['proof'])
        hits = {x['id'] for x in titu.search('抽屉', 200, method=True)['items']}
        self.assertTrue({'titu.e5.017','titu.e3.094','titu.e3.064'} <= hits)
        self.assertTrue(all('methods' in x for x in titu.search('抽屉', method=True)['items']))
        self.assertTrue(all('methods' not in x for x in titu.search('抽屉')['items']))

    def test_chapter3_and_section21(self):
        cards = titu.cases()
        ids = {r['id'] for r in titu.rows() if r['section'].split('.')[:2] == ['2','1']}
        self.assertEqual(len(ids), 32)
        self.assertTrue(ids <= titu.read('routes65.json')['nodes'].keys())
        self.assertEqual(titu.report()['chapter']['2']['cards'], 97)
        self.assertIn('奇次', titu.get('E2.30')['title'])
        self.assertIn('奇素数', cards['titu.e3.086']['statement_paraphrase'])
        self.assertIn("k=0", cards["titu.q3.044"]["review"]["counterexample"])
        self.assertIn('titu.e2.012', [p['source'] for p in titu.path('E3.68')['parents']])
        self.assertEqual(titu.path('Q3.44')['parents'][0]['reference_printed'], 391)

    def test_chain(self):
        for code in ['E1.26', 'Q2.17', 'Q3.55', 'Q3.61', 'Q6.6', 'Q6.42', 'Q6.45']:
            full = titu.chain(code)
            practice = titu.chain(code, practice=True)
            seen = set(full['anchors'])
            for step in full['steps']:
                self.assertNotIn(step['id'], seen)
                self.assertTrue(all(e['source'] in seen for e in step['parents']))
                seen.add(step['id'])
            self.assertEqual(practice['target'], titu.resolve(code))
            self.assertEqual(practice['steps'][-1]['id'], practice['target'])
            self.assertEqual(set(practice), {'target', 'steps'})
            self.assertEqual(practice['steps'], [
                {k: s[k] for k in ('id','statement_paraphrase')} for s in full['steps']])
        self.assertEqual([s['id'] for s in titu.chain('Q3.55')['steps'][-3:]],
                         ['titu.e3.119','titu.e3.120','titu.q3.055'])
        with self.assertRaises(ValueError):
            titu.chain('Q6.46')

    def test_chapter2_complete(self):
        cards = titu.cases()
        nodes = titu.read('routes65.json')['nodes']
        ch2 = [r['id'] for r in titu.rows() if r['id'][6] == '2']
        self.assertEqual(len(ch2), 97)
        self.assertTrue(set(ch2) <= nodes.keys() <= cards.keys())
        self.assertTrue(all(cards[i]['methods'] and cards[i]['next_prompt'] for i in ch2))
        self.assertEqual(titu.path('E2.106')['parents'][0]['reference_printed'], 90)
        self.assertEqual(titu.path('Q2.39')['parents'][1]['source'], 'titu.q2.038')
        for no in ('049','083','087','090'):
            self.assertTrue(cards['titu.e2.'+no]['review']['correction'])
        self.assertIn('负整数', titu.hint('E2.90')['statement_paraphrase'])
        self.assertIn('1−2R²', cards['titu.e2.090']['proof'])
        self.assertIn('titu.e2.105', [s['id'] for s in titu.chain('Q2.39')['steps']])

    def test_cross_chapter_references(self):
        downstream = {item['id']: item for item in titu.path('Q1.36')['children']}
        self.assertEqual(downstream['titu.q2.038']['reference_printed'], 371)
        self.assertEqual(downstream['titu.e2.105']['evidence'], 'teacher_inference')
        rows = titu.chain('Q2.39', practice=True)['steps']
        ids = [s['id'] for s in rows]
        self.assertEqual(ids.count('titu.q1.036'), 1)
        self.assertLess(ids.index('titu.q1.036'), ids.index('titu.e2.105'))
        self.assertTrue(all(set(s) == {'id', 'statement_paraphrase'} for s in rows))

    def test_teacher_contrasts(self):
        catalog = titu.contrast()
        self.assertEqual(len(catalog['items']), 23)
        for entry in catalog['items']:
            uid = entry['target']
            detail = titu.contrast(uid)
            self.assertEqual(detail['source'], entry['source'])
            self.assertEqual([s['id'] for s in detail['statements']], [entry['source'], uid])
            self.assertIsNone(detail['student_evidence'])
            self.assertIs(detail['use_for_calibration'], False)
            self.assertNotIn('diagnostic_question', entry)
            self.assertNotIn('possible_error', titu.hint(uid))
            self.assertNotIn('possible_error', titu.chain(uid, practice=True)['steps'][-1])
        with self.assertRaises(ValueError):
            titu.contrast('Q4.66')
        nodes = titu.read('routes65.json')['nodes']
        data = titu.read('contrast.json')
        with self.assertRaises(ValueError):
            titu.verify_contrasts(dict(data, use_for_calibration=True), nodes)
        with self.assertRaises(ValueError):
            titu.verify_contrasts(dict(data, items=data['items'] * 2), nodes)
        data['items'][0]['source'] = 'titu.e2.107'
        with self.assertRaises(ValueError):
            titu.verify_contrasts(data, nodes)

    def test_fermat_wilson_coverage(self):
        cards = titu.cases()
        nodes = titu.teaching_graph()['nodes']
        for section, size in [('4.1', 42), ('4.2', 28)]:
            ids = [r['id'] for r in titu.rows() if r['section'] == section
                   or r['section'].startswith(section + '.')]
            self.assertEqual(len(ids), size)
            self.assertTrue(set(ids) <= nodes.keys())
            for uid in ids:
                self.assertTrue(cards[uid]['methods'] and cards[uid]['boundary'])
                self.assertIsNone(cards[uid]['student_evidence'])
        self.assertEqual(titu.report()['chapter']['4']['cards'], 172)
        self.assertIn('n=3', cards['titu.q4.025']['review']['correction'])
        self.assertEqual(set(titu.hint('Q4.25')), {'id','statement_paraphrase','first_hint'})
        self.assertIn('威尔逊定理', cards['titu.e4.044']['methods'])

    def test_fermat_wilson_transfer(self):
        parents = {r['source']: r for r in titu.path('Q4.5')['parents']}
        self.assertEqual(parents['titu.e2.012']['reference_printed'], 405)
        self.assertEqual(parents['titu.e4.006']['evidence'], 'teacher_inference')
        self.assertEqual(titu.path('Q4.20')['parents'][0]['reference_printed'], 411)
        for target in ('E4.48','Q4.25'):
            pair = titu.contrast(target)
            self.assertEqual(pair['source'], 'titu.e4.046')
            self.assertIs(pair['use_for_calibration'], False)
            practice = titu.chain(target, practice=True)['steps']
            self.assertEqual([r['id'] for r in practice], [pair['source'], pair['target']])
            self.assertTrue(all(set(r) == {'id','statement_paraphrase'} for r in practice))

    def test_chapter4_complete(self):
        cards = titu.cases()
        nodes = titu.teaching_graph()['nodes']
        for section, count in [('4.3',26), ('4.4',40), ('4.5',36)]:
            ids = [r['id'] for r in titu.rows() if r['section'] == section
                   or r['section'].startswith(section + '.')]
            self.assertEqual(len(ids), count)
            for uid in ids:
                self.assertIn(uid, nodes)
                self.assertIsNone(cards[uid]['student_evidence'])
                self.assertTrue(cards[uid]['methods'] and cards[uid]['boundary'])
        for uid in ('E4.82','E4.152','E4.170','Q4.28','Q4.51'):
            self.assertTrue(cards[titu.resolve(uid)]['review']['correction'])
        self.assertNotIn('review', cards['titu.e4.171'])
        for uid in ('titu.e4.081','titu.q4.035'):
            alt = cards[uid]['alternative']
            self.assertTrue(alt['proof'] and set(alt['algebra_ids']) <= titu.algebra_index().keys())
        self.assertEqual(titu.chain('Q4.66')['steps'][-1]['id'], 'titu.q4.066')

    def test_bridge_lookup(self):
        catalog = titu.bridge()
        self.assertEqual(catalog['targets'], 58)
        self.assertEqual(catalog['counts'], {'直接':20,'改造':33,'受阻':9})
        self.assertNotIn('operations', catalog)
        detail = titu.bridge('Q4.35')
        self.assertIsNone(detail['student_evidence'])
        self.assertIs(detail['use_for_calibration'], False)
        self.assertEqual({r['kind'] for r in detail['items']}, {'直接','受阻'})
        self.assertEqual(detail['operations']['07'][0]['case'], 'yipai-algebra.096')
        self.assertEqual(titu.bridge(source='id')['targets'], 3)
        self.assertEqual(titu.bridge('Q4.35', 'cd')['counts'], {'受阻':1})
        for src in catalog['titles']:
            self.assertTrue(titu.bridge(source=src)['operations'][src])
        with self.assertRaises(ValueError):
            titu.bridge('Q4.35','03')
        self.assertTrue(all(set(r) == {'id','statement_paraphrase'}
                            for r in titu.chain('Q4.35', practice=True)['steps']))
        self.assertEqual(set(titu.hint('Q4.35')), {'id','first_hint','statement_paraphrase'})

    def test_bridge_provenance(self):
        nodes = titu.teaching_graph()['nodes']
        data = titu.read('bridges.json')
        data['use_for_calibration'] = True
        with self.assertRaises(ValueError):
            titu.verify_bridges(data, nodes)
        data['use_for_calibration'] = False
        data['items'][0]['algebra_id'] = 'unknown'
        with self.assertRaises(ValueError):
            titu.verify_bridges(data, nodes)

    def test_review15(self):
        r = titu.review15()
        self.assertEqual([x['no'] for x in r['items']], list(range(1,16)))
        self.assertEqual(r['archive_counts'], dict(solution_field=11, reconstructed=1, unavailable=3))
        self.assertEqual([i['no'] for i in r['items'] if not i['archive_summary']], [3,8,12])
        self.assertTrue(r['items'][5]['teacher_feedback']['teacher_judgment']['independent'])
        self.assertEqual(r['visible_only'],dict(main=10,replies=1,
                         method_mentions=dict(other=5,euler_named=3,euler_proposed=2)))
        self.assertTrue(r['discussion']['posts'][-1]['partial'])
        self.assertFalse(r['discussion']['use_for_calibration'])
        for row in r['items']:
            k = row['position']
            self.assertEqual(set(titu.hint(k)), {'id','statement_paraphrase','first_hint'})
            self.assertEqual(set(titu.paper(titu.get(k))), {'id','clips','unit'})
            self.assertNotIn('review15', titu.cases()[k])

    def test_fifth_chapter_complete(self):
        cs, nodes = titu.cases(), titu.teaching_graph()['nodes']
        ids = {r['id'] for r in titu.rows() if r['section'].startswith('5.')}
        self.assertEqual((len(ids),len(ids & cs.keys()),len(ids & nodes.keys())), (85,85,85))
        self.assertEqual(sum(i[5]=='q' for i in ids), 40)
        for i in ids:
            self.assertTrue(cs[i]['methods'] and cs[i]['boundary'])
            self.assertIsNone(cs[i]['student_evidence'])
        self.assertEqual(titu.report()['chapter']['5']['cards'],85)
        self.assertIn('m,n>1',cs['titu.q5.033']['review']['correction'])
        for i in ('titu.q5.012','titu.q5.026'):
            alt = cs[i]['alternative']
            self.assertTrue(alt['proof'])
            self.assertEqual(alt['math_review'],'ai_checked_not_independent')
            self.assertTrue(set(alt['algebra_ids']) <= titu.algebra_index().keys())

    def test_valuation_lookup(self):
        self.assertEqual(len(titu.valuation()['steps']),8)
        for code, last in [('Q5.26','pair'),('E5.34','unit'),('Q5.12','orbit'),('Q5.37','simple')]:
            out = titu.valuation(code)
            self.assertEqual(out['case']['id'],titu.resolve(code))
            self.assertEqual(out['steps'][-1]['id'],last)
            self.assertEqual(out['steps'][0]['id'],'shift')
            self.assertIs(out['use_for_calibration'],False)
            self.assertIsNone(out['student_evidence'])
        self.assertEqual([s['id'] for s in titu.valuation('Q5.26')['steps']],
                         ['shift','factor','weight','pair'])
        with self.assertRaises(ValueError):
            titu.valuation('Q5.31')

    def test_valuation_rejects_bad_refs(self):
        nodes = titu.teaching_graph()['nodes']
        items = titu.read('bridges.json')['items']
        for k,v in [('parents',['pair']),('targets',['titu.q5.031']),('algebra_ids',['ID'])]:
            data = titu.read('valuation.json')
            data['steps'][0][k] = v
            with self.assertRaises(ValueError):
                titu.verify_valuation(data,nodes,items)
        data = titu.read('valuation.json')
        data['use_for_calibration'] = True
        with self.assertRaises(ValueError):
            titu.verify_valuation(data,nodes,items)

    def test_valuation_separation(self):
        for code in (None,'Q5.26','Q5.12'):
            out = titu.valuation(code,questions=True)
            self.assertNotIn('case',out)
            self.assertTrue(all(set(s)=={'id','targets','question'} for s in out['steps']))
        self.assertEqual(set(titu.hint('Q5.26')),{'id','first_hint','statement_paraphrase'})
        self.assertEqual(titu.bridge('Q5.12')['counts'],{'直接':1,'受阻':1})
        self.assertIn('titu.q5.026',{i['target'] for i in titu.bridge(source='TI')['items']})
        self.assertTrue(all(set(s)=={'id','statement_paraphrase'}
                            for s in titu.chain('Q5.40',practice=True)['steps']))

    def test_sixth_chapter_complete(self):
        cs = titu.cases()
        nodes = titu.teaching_graph()['nodes']
        ids = {r['id'] for r in titu.rows()}
        self.assertEqual(set(cs),ids)
        self.assertEqual(set(nodes),ids)
        chapter = {i for i in ids if i[6]=='6'}
        self.assertEqual(len(chapter),122)
        self.assertEqual(sum(i[5]=='e' for i in chapter),77)
        for i in chapter:
            self.assertTrue(cs[i]['methods'] and cs[i]['next_prompt'])
            self.assertIsNone(cs[i]['student_evidence'])
            self.assertEqual(cs[i]['teaching_review'],'hypothesis')
            self.assertTrue(nodes[i]['parents'])
        self.assertEqual(sum('review' in cs[i] for i in chapter),10)

    def test_sixth_chapter_sources_and_practice(self):
        self.assertIn('titu.e6.008',{s['id'] for s in titu.chain('Q6.13')['steps']})
        self.assertEqual(titu.bridge('Q6.20')['counts'],{'改造':1})
        self.assertEqual(titu.bridge('Q6.36')['counts'],{'受阻':1})
        self.assertIn('titu.q6.039',{s['id'] for s in titu.chain('Q6.42')['steps']})
        self.assertEqual(set(titu.hint('Q6.44')),{'id','statement_paraphrase','first_hint'})
        self.assertEqual(set(titu.paper(titu.get('Q6.13'))),{'id','clips','unit'})

    def test_sixth_chapter_require_routes(self):
        rows = titu.rows()
        cs = titu.cases()
        cs.pop('titu.q6.045')
        with self.assertRaisesRegex(ValueError,'routes65 coverage'):
            titu.verify65(rows,cs)

    def test_scaffold_report(self):
        s = titu.scaffold()
        self.assertEqual((s['targets'], s['practice_targets']), (92, 28))
        self.assertEqual(sum(s['pointer'].values()), 98)
        self.assertEqual(s['local']['eq_same'], 14)
        self.assertEqual(len(s['backwards']), 6)
        self.assertEqual(s['ordering']['1_depth2']['pairs'], 589)
        self.assertEqual(s['ordering']['2_adjacent']['up'], 32)

    def test_scaffold_prompt(self):
        s = titu.scaffold('Q1.46', questions=True)
        self.assertEqual(set(s), {'id', 'prompts'})
        self.assertEqual(len(s['prompts']), 1)
        self.assertNotIn('连续', s['prompts'][0])
        self.assertEqual(titu.scaffold('E1.89')['outgoing'][-1]['target'], 'titu.q1.046')
        self.assertEqual(len(titu.scaffold('E2.56')['incoming']), 2)
        self.assertEqual(titu.scaffold('Q4.65')['incoming'][0]['pointer'], '疑误')
        with self.assertRaises(ValueError):
            titu.scaffold(questions=True)

    def test_scaffold_integrity(self):
        nodes = titu.teaching_graph()['nodes']
        for field, value in [('reference_printed', 0), ('source', 'X'), ('ask', ''), ('transfer', 'X')]:
            data = titu.read('scaffold.json')
            data['items'][0][field] = value
            with self.assertRaisesRegex(ValueError, 'scaffold'):
                titu.verify_scaffold(data, nodes)
        data = titu.read('scaffold.json')
        data['items'].append(data['items'][0])
        with self.assertRaisesRegex(ValueError, 'coverage'):
            titu.verify_scaffold(data, nodes)

    def test_scaffold_visible_cues(self):
        groups = titu.scaffold()['matched_sources']
        self.assertEqual(len(groups), 7)
        self.assertEqual(groups['titu.e2.012']['early'], ['titu.q4.005'])
        self.assertEqual(groups['titu.e3.084']['named'], ['titu.e3.085', 'titu.e3.086'])
        self.assertEqual(sum(bool(g['named']) for g in groups.values()), 2)

    def test_lemma_counts(self):
        stats = titu.lemma()
        self.assertEqual([stats[k] for k in ('scanned','lemmas','applications','targets','outside')],
                         [725,36,77,72,9])
        self.assertEqual(stats['scopes'], {'闭合':42,'局部':32,'仅共用部分':3})

    def test_lemma_links(self):
        self.assertEqual(titu.lemma('加试:3218')['applications'][0]['id'], 'L17')
        self.assertEqual(titu.lemma('E3.40')['extracted'][0]['id'], 'L17')
        self.assertEqual(set(titu.lemma('l17', True)), {'question'})
        self.assertEqual(titu.lemma('L29')['grade'], '部分相同')
        self.assertEqual({x['id'] for x in titu.lemma('Q6.22')['applications']}, {'L20','L21'})
        self.assertTrue(titu.lemma('Q1.46')['lead']['passage'])
        self.assertIn('L17', {v['id'] for v in titu.lemma(search='子集和')['matches']})
        for code in ('L99', None, 'Q1.46'):
            with self.assertRaises(ValueError):
                titu.lemma(code, True)

    def test_lemma_integrity(self):
        cs, graph, refs = titu.cases(), titu.teaching_graph(), titu.read('scaffold.json')
        for key in ('span','proof','same','prior','grade','review','source'):
            data = titu.read('lemmas.json')
            a = data['scan']['titu.e1.006']
            u = data['lemmas']['L01']['uses'][0]
            if key == 'span':
                a['span'] = [0,1]
            if key == 'proof':
                a['proof_sha256'] = 'changed'
            if key == 'same':
                u['target'] = data['lemmas']['L01']['source']
            if key == 'prior':
                u['previous'] = '题号'
            if key == 'grade':
                u['scope'] = '未知'
            if key == 'review':
                data['student_evidence'] = True
            if key == 'source':
                data['bank']['加试:875']['question_sha256'] = 'changed'
            with self.assertRaisesRegex(ValueError, 'lemma'):
                titu.titu_lemmas.verify(data, cs, graph, refs)
