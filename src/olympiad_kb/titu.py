"""Read-only position catalogue for the 2021 Chinese edition, independent of SQLite."""
import argparse
from collections import Counter
import json
import re

from .paths import RESEARCH
from . import titu_bank, titu_lemmas

ROOT = RESEARCH / 'number-theory' / 'titu'


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf8'))


def rows():
    return [json.loads(line) for line in (ROOT / 'positions.jsonl').read_text(encoding='utf8').splitlines()]


def resolve(s):
    m = re.fullmatch(r'(?:titu\.)?([eq])([1-6])\.([0-9]{1,3})', s.lower())
    if not m:
        raise ValueError('请用 E2.31 指定例题或 Q2.31 指定实战题')
    return f'titu.{m[1]}{m[2]}.{int(m[3]):03d}'


def get(s):
    uid = resolve(s)
    for r in rows():
        if r['id'] == uid:
            return r
    raise ValueError('无此编号，例号与定义、定理等混排')


def cases():
    return {p.stem: read(p) for p in sorted((ROOT / 'cases').glob('*.json'))}


def counts():
    rs = rows()
    return dict(titu_example_positions=sum(r['id'][5] == 'e' for r in rs),
                titu_practice_positions=sum(r['id'][5] == 'q' for r in rs),
                titu_routes65_edges=sum(len(v['parents']) for v in read('routes65.json')['nodes'].values()),
                titu_review15_positions=len(read('review15.json')['items']),
                titu_chapter1_edges=chapter1()['edges'],
                titu_review_cards=len(cases()), titu_links=len(read('links.json')))


def report():
    rs = rows()
    toc = read('book.json')['contents']
    chapter = {}
    for i in '123456':
        chapter[i] = dict(title=toc[i]['title'],
                          examples=sum(r['id'].startswith('titu.e'+i) for r in rs),
                          practice=sum(r['id'].startswith('titu.q'+i) for r in rs),
                          cards=sum(k[6] == i for k in cases()))
    return dict(counts=counts(), chapter=chapter, contents_by_depth=dict(Counter(k.count('.')+1 for k in toc)),
                note='按编号位置计数。题名是检索摘要。未完成跨书去重，未改原评分库。两批 AI 初估及对库结果见 audit。')


def paper(r):
    offset = read('book.json')['pdf_offset']
    return dict(id=r['id'], clips=[dict(pdf_page=p+offset, top=y, bottom=z)
                                   for p, y, z in r['question']],
                unit='页高万分比，自上而下，PDF 页从 1 计')


def guide(section):
    guidebook = read('guide.json')
    if section not in guidebook:
        raise ValueError('请指定正文节号，如 6.1')
    examples = search('', 100, section, 'e')
    practice = search('', 100, section, 'q')
    return dict(section=section, title=read('book.json')['contents'][section]['title'],
                teaching_hypothesis=guidebook[section], examples=examples['total'],
                practice=practice['total'], first=practice['items'][0]['id'],
                last=practice['items'][-1]['id'], cards=search('', 100, section, cards_only=True)['items'])


def show(s):
    r = get(s)
    p, y = r['answer_start']
    section = '.'.join(r['section'].split('.')[:2])
    return dict(**r, **titu_bank.book_flags(),
                teacher_feedback=read('teacher-notes.json').get(r['id']),
                initial_assessment=titu_bank.read('estimates64.json')['nodes'].get(r['id']),
                bank_links=[v for v in titu_bank.links() if v['position'] == r['id']],
                guide=guide(section), scan=paper(r), answer_pdf_page=p+read('book.json')['pdf_offset'],
                answer_top_per_10000=y, card=cases().get(r['id']),
                related=[x for x in read('links.json') if r['id'] in x['positions']],
                pathway=path(s) if r['id'][6]=='1' or r['id'] in read('routes65.json')['nodes'] else None,
                review15=read('review15.json')['items'].get(r['id']),
                notice='题名为检索摘要，原件题号与纸页为准。未完成复导的题也可能已有估分、对库记录或教师反馈。')


def search(text, limit=20, section='', kind='', cards_only=False, method=False):
    toc = read('book.json')['contents']
    if section and section not in toc:
        raise ValueError('未找到该节')
    cards = cases()
    items = []
    q = text.strip().casefold()
    for r in rows():
        uid = r['id']
        if kind and uid[5] != kind or cards_only and uid not in cards:
            continue
        k = r['section']
        parts = k.split('.')
        path = ['.'.join(parts[:i]) for i in range(1, len(parts)+1)]
        if uid[5] == 'q':
            path.append(next(x for x in toc if x.startswith(uid[6]+'.') and toc[x]['title']=='实战题目'))
        if section and section not in path:
            continue
        literal = uid+' '+r['title']+' '+uid[5:7]+'.'+str(int(uid[8:]))
        hay = literal+' '+' '.join(toc[x]['title'] for x in path)
        if method:
            if uid not in cards:
                continue
            tags = cards[uid].get('methods', [])
            literal = ' '.join(tags)
            hay = literal+' '+' '.join(cards[uid][f] for f in ('cue','first_hint','proof','boundary','next_prompt'))
        if q not in hay.casefold():
            continue
        extra = dict(methods=tags) if method else {}
        items.append((q not in literal.casefold(), dict(id=uid, **titu_bank.book_flags(), title=r['title'], section=k,
                                                      printed=r['question'][0][0], card=uid in cards, **extra)))
    items.sort(key=lambda pair: pair[0])
    return dict(total=len(items), items=[r for _, r in items[:limit]],
                note='检索复导卡的线索、提示、证明、边界和追问。' if method else '例与实战分编号。检索题名、编号与目录，未作全文搜索。')


def chapter1():
    data = read('chapter1.json')
    nodes = data['nodes']
    edges = [e for v in nodes.values() for e in v['parents']]
    groups = {}
    for kind in ('e', 'q', 'all'):
        group = [x for i, x in nodes.items() if kind == 'all' or i[5] == kind]
        groups[kind] = dict(size=len(group),
                            mean=round(sum(round(sum(v['estimates'])*10) for v in group)/(30*len(group)), 3),
                            in_3_to_4_5=sum(3 <= x['mean'] <= 4.5 for x in group),
                            review=sum(x['spread'] > 0.6 for x in group))
    return dict(protocol=data['protocol'], groups=groups, edges=len(edges),
                explicit=sum(e['evidence']=='text_reference' for e in edges),
                anchors=data['anchors'],
                review=[dict(id=i, estimates=v['estimates'], spread=v['spread'])
                        for i, v in nodes.items() if v['spread'] > 0.6],
                reading='docs/titu-262.md')


def hint(code):
    uid = get(code)['id']
    card = cases().get(uid)
    if not card:
        raise ValueError('本题只有定位，尚未复导')
    return {key: card[key] for key in ('id', 'statement_paraphrase', 'first_hint')}


def teaching_graph():
    # Chapter 1 stores its own rating protocol. Join only the graph fields.
    first, later = read('chapter1.json'), read('routes65.json')
    return {field: {**first[field], **later[field]} for field in ('anchors', 'nodes')}


def path(code):
    uid = get(code)['id']
    if uid[6] != '1':
        return route65(uid)
    data = teaching_graph()
    nodes = data['nodes']
    labels = {r['id']: dict(title=r['title'], printed=r['question'][0][0]) for r in rows()}
    labels.update(data['anchors'])
    v = nodes[uid]
    parents = [dict(**edge, **labels[edge['source']]) for edge in v['parents']]
    children = [dict(id=i, **labels[i], evidence=edge['evidence'],
                     reference_printed=edge['reference_printed'], new_step=node['new_step'])
                for i, node in nodes.items() for edge in node['parents'] if edge['source']==uid]
    return dict(id=uid, **labels[uid], parents=parents, inherited=v['inherited'],
                new_step=v['new_step'], children=children,
                pre_solution_estimate={k:v[k] for k in ('order','estimates','mean','spread')},
                notice='text_reference 表示书中明引，页码为引用所在纸页。其余连线及教学拆分为推断。三份同模型初估，无学生数据。')


def chain(code, practice=False):
    # Shared prerequisites appear only once and before their dependents.
    target = get(code)['id']
    graph = teaching_graph()
    nodes = graph['nodes']
    if target not in nodes:
        raise ValueError('本题尚无生成关系，请用 show 查看现有资料')
    cards = cases()
    steps, anchors = [], {}
    done, active = set(), set()

    def visit(uid):
        if uid in done:
            return
        if uid in graph['anchors']:
            anchors[uid] = graph['anchors'][uid]
            return
        if uid in active or uid not in nodes:
            raise ValueError('cycle or missing source '+uid)
        active.add(uid)
        node = nodes[uid]
        for edge in node['parents']:
            visit(edge['source'])
        step = dict(id=uid, statement_paraphrase=cards[uid]['statement_paraphrase'])
        if not practice:
            step.update(parents=node['parents'], inherited=node['inherited'], new_step=node['new_step'])
        steps.append(step)
        active.remove(uid)
        done.add(uid)

    visit(target)
    result = dict(target=target, steps=steps)
    if not practice:
        result.update(anchors=anchors, notice='按依赖关系列出一种练习顺序。明引标原书纸页，其他关系为教学推断。')
    return result


def algebra_index():
    from . import algebra
    cards = algebra.read(RESEARCH / 'algebra' / 'transfer.json')['cards']
    pairs = algebra.read(RESEARCH / 'algebra' / 'derivations.json')['relations']
    return {row['id']: row for row in cards + pairs}


def verify_bridges(data, nodes):
    from . import algebra
    if (data['schema'] != 'titu-algebra-1' or data['student_evidence'] is not None
            or data['use_for_calibration'] is not False or data['teaching_review'] != 'hypothesis'
            or data['math_review'] != 'ai_checked_not_independent'
            or data['annotation_origin'] != 'ai_cross_domain_analysis' or not data['items']):
        raise ValueError('bridge provenance')
    sources = algebra_index()
    seen = set()
    for item in data['items']:
        key = (item['target'], item['algebra_id'])
        if (key in seen or key[0] not in nodes or key[1] not in sources
                or item['kind'] not in ('直接', '改造', '受阻')
                or not all(item[k].strip() for k in ('retained','change','boundary',
                                                     'diagnostic_question','success_criterion'))):
            raise ValueError('invalid bridge '+str(key))
        seen.add(key)
    algebra.resolve([sources[k] for k in sorted({k for _, k in seen})], algebra.REPO_ROOT)


def bridge(code=None, source=None):
    """Teacher-only links. Validate algebra references against the original operations."""
    from . import algebra
    data = read('bridges.json')
    uid = get(code)['id'] if code else None
    src = source.upper() if source else None
    index = algebra_index()
    links = [r for r in data.pop('items') if (not uid or r['target'] == uid)
             and (not src or r['algebra_id'] == src)]
    if not links:
        raise ValueError('未收录此组合，请用 titu bridge 查看目录')
    keys = sorted({r['algebra_id'] for r in links})
    if not uid and not src:
        fields = ('target','algebra_id','kind')
        links = [{k: r[k] for k in fields} for r in links]
    else:
        refs = algebra.resolve([index[k] for k in keys], algebra.REPO_ROOT)
        data['operations'] = {
            k: [dict(case=o['case'], operation=o['operation'],
                     action=o['detail']['four_dimensions']['operation']) for o in refs[k]]
            for k in keys}
        cs = cases()
        data['statements'] = {r['target']: cs[r['target']]['statement_paraphrase'] for r in links}
    return dict(data, titles={k:index[k]['title'] for k in keys}, items=links,
                targets=len({r['target'] for r in links}), counts=Counter(r['kind'] for r in links))


def verify_valuation(data, nodes, links):
    """Check topology and source links only. These are teaching hypotheses."""
    if (data['schema'] != 'titu-valuation-1' or data['student_evidence'] is not None
            or data['use_for_calibration'] is not False or data['teaching_review'] != 'hypothesis'
            or data['math_review'] != 'ai_checked_not_independent'
            or data['annotation_origin'] != 'ai_cross_domain_analysis' or not data['steps']):
        raise ValueError('valuation provenance')
    pairs = {(b['target'], b['algebra_id']) for b in links}
    done = set()
    for step in data['steps']:
        targets, sources = set(step['targets']), set(step['algebra_ids'])
        if (not step['id'] or step['id'] in done or not set(step['parents']) <= done
                or bool(done) != bool(step['parents']) or not targets or not sources
                or not targets <= nodes.keys()
                or any(len(step[k]) != len(set(step[k])) for k in ('parents','targets','algebra_ids'))
                or not all(step[k].strip() for k in ('title','question','mechanism','boundary'))
                or any(not any((t, s) in pairs for s in sources) for t in targets)
                or any(not any((t, s) in pairs for t in targets) for s in sources)):
            raise ValueError('invalid valuation step ' + step['id'])
        done.add(step['id'])


def valuation(code=None, questions=False):
    """Return the teaching sequence leading to a case, optionally hiding the derivation."""
    data = read('valuation.json')
    uid = get(code)['id'] if code else None
    steps = data.pop('steps')
    if uid:
        keep = {s['id'] for s in steps if uid in s['targets']}
        if not keep:
            raise ValueError('本题尚无赋值推导链，请用 titu valuation 查看目录')
        for step in reversed(steps):
            if step['id'] in keep:
                keep.update(step['parents'])
        steps = [s for s in steps if s['id'] in keep]
    if questions:
        steps = [{k:s[k] for k in ('id','targets','question')} for s in steps]
    elif uid:
        data['case'] = cases()[uid]
    return dict(data, target=uid, steps=steps)


def contrast(code=None):
    data = read('contrast.json')
    items = data.pop('items')
    if code is None:
        return dict(**data, items=[{key: row[key] for key in ('source', 'target', 'topic')}
                                  for row in items])
    uid = get(code)['id']
    row = next((r for r in items if r['target'] == uid), None)
    if row is None:
        raise ValueError('该题没有对照提问。请用 titu contrast 查看可选目标题号')
    cards = cases()
    return dict(**data, **row, statements=[
        dict(id=i, statement_paraphrase=cards[i]['statement_paraphrase'])
        for i in (row['source'], uid)])


def verify_contrasts(data, nodes):
    if (data['annotation_origin'] != 'ai_teaching_inference'
            or data['teaching_review'] != 'hypothesis' or data['student_evidence'] is not None
            or data['use_for_calibration'] is not False or not data['items']):
        raise ValueError('contrast provenance')
    seen = set()
    fields = ('topic', 'changed', 'inherited', 'possible_error', 'diagnostic_question',
              'success_criterion', 'follow_up')
    for row in data['items']:
        uid, source = row['target'], row['source']
        if (uid in seen or uid not in nodes or source not in nodes
                or source not in {edge['source'] for edge in nodes[uid]['parents']}
                or not all(isinstance(row.get(k), str) and row[k].strip() for k in fields)):
            raise ValueError('contrast target '+uid)
        seen.add(uid)


def review15():
    """Join the fixed review set to original scores without refitting or replacing them."""
    review = read('review15.json')
    archive = {row['position']: row for row in titu_bank.report()['scores']}
    feedback = read('teacher-notes.json')
    ordered = sorted(review['items'].items(), key=lambda pair: pair[1]['no'])
    data = [dict(archive[uid], **{k: val for k, val in item.items() if k != 'source_id'},
                 teacher_feedback=feedback[uid]) for uid, item in ordered]
    discussion = review['discussion']
    return dict(protocol=review['protocol'], items=data,
                archive_counts=dict(Counter(r['archive_status'] for r in data)),
                visible_only=dict(main=len(discussion['posts']), replies=len(discussion['replies']),
                                  method_mentions=dict(Counter(r['kind'] for r in discussion['posts']))),
                discussion=discussion)


def route65(uid):
    g = read('routes65.json')
    nodes = g['nodes']
    if uid not in nodes:
        raise ValueError('本题尚无生成关系，请用 show 查看现有资料')
    labels = {r['id']: dict(title=r['title'], printed=r['question'][0][0]) for r in rows()}
    labels.update(g['anchors'])
    node = nodes[uid]
    raw = titu_bank.estimates().get(uid)
    estimate = None
    if raw:
        a = raw['estimates']
        estimate = dict(order=raw['order'], estimates=a, mean=round(sum(a)/3, 2),
                        spread=round(max(a)-min(a), 1))
    return dict(id=uid, **labels[uid],
                parents=[dict(**e, **labels[e['source']]) for e in node['parents']],
                inherited=node['inherited'], new_step=node['new_step'],
                children=[dict(id=k, **labels[k], evidence=e['evidence'],
                               reference_printed=e['reference_printed'], new_step=v['new_step'])
                          for k, v in nodes.items() for e in v['parents'] if e['source']==uid],
                pre_solution_estimate=estimate,
                notice='明引 text_reference 给出纸页。其余是 AI 教学推断，可跨章节；空估分为未评。')


def verify65(rs, cs):
    g = read('routes65.json')
    nodes = g['nodes']
    anchors = g['anchors']
    must = {r['id'] for r in rs if r['id'][6] in '23456'}
    if not must <= nodes.keys() <= cs.keys() or anchors.keys() & cs.keys():
        raise ValueError('routes65 coverage')
    first = read('chapter1.json')
    if first['nodes'].keys() & nodes.keys() or first['anchors'].keys() & anchors.keys():
        raise ValueError('ambiguous teaching graph')
    # verify_chapter1 checks the first graph independently; only later nodes can link back.
    done, active = set(first['nodes']), set()

    def check(k):
        if k in done or k in anchors:
            return
        if k in active or k not in nodes:
            raise ValueError('cycle or missing source '+k)
        active.add(k)
        v = nodes[k]
        tags = cs[k].get('methods')
        if (not isinstance(tags, list) or not tags or not all(isinstance(x,str) and x.strip() for x in tags)
                or len(set(tags)) != len(tags)):
            raise ValueError('method tags '+k)
        if not (v['inherited'] and v['new_step'] and v['parents']):
            raise ValueError('empty route '+k)
        seen = set()
        for edge in v['parents']:
            source = edge['source']
            page = edge['reference_printed']
            if source in seen:
                raise ValueError('duplicate parent '+k)
            seen.add(source)
            if edge['evidence'] == 'text_reference':
                if type(page) is not int or not 1 <= page <= 481:
                    raise ValueError('citation '+k)
            elif edge['evidence'] != 'teacher_inference' or page is not None:
                raise ValueError('provenance '+k)
            check(source)
        active.remove(k)
        done.add(k)
    for k in nodes:
        check(k)

    links = read('bridges.json')
    verify_bridges(links, nodes)
    verify_valuation(read('valuation.json'), nodes, links['items'])
    verify_contrasts(read('contrast.json'), nodes)
    review = read('review15.json')
    items = review['items']
    scores = {v['position']: v['source_id'] for v in titu_bank.report()['scores']
              if 3 <= v['raw_score'] <= 3.5 and v['delta'] > 0}
    notes = read('teacher-notes.json')
    if (len(items) != 15 or {v['no'] for v in items.values()} != set(range(1,16))
            or not items.keys() <= cs.keys() or scores != {k:v['source_id'] for k,v in items.items()}):
        raise ValueError('review15 sample')
    for k,v in items.items():
        if (notes[k]['source_id'] != v['source_id'] or notes[k]['student_evidence'] is not None
                or v['archive_status'] not in {'unavailable','reconstructed','solution_field'}
                or (v['archive_summary'] is None) != (v['archive_status']=='unavailable')):
            raise ValueError('review15 evidence '+k)
    d = review['discussion']
    ids = {v['id'] for v in d['posts']}
    if (d['position']!='titu.q6.020' or d['source_id']!=scores[d['position']]
            or any(d[x] is not False for x in ('complete','identity_verified','use_for_calibration',
                                               'attachment_proofs_verified'))
            or len(ids)!=len(d['posts']) or any(r['parent'] not in ids for r in d['replies'])):
        raise ValueError('review15 screenshot')



def verify_chapter1(ids, cs):
    data = read('chapter1.json')
    nodes, anchors = data['nodes'], data['anchors']
    want = {uid for uid in ids if uid[6] == '1'}
    if set(nodes) != want or not want <= cs.keys() or set(anchors) & ids:
        raise ValueError('chapter1 coverage')
    if data['protocol']['student_evidence'] is not None:
        raise ValueError('chapter1 protocol')
    if {x['order'] for x in nodes.values()} != set(range(1, len(want)+1)):
        raise ValueError('chapter1 order')
    for ref, a in anchors.items():
        if not a['title'] or not 1 <= a['printed'] <= 42:
            raise ValueError('anchor '+ref)
    for uid, v in nodes.items():
        if not (v['inherited'] and v['new_step'] and cs[uid]['next_prompt'] and v['parents']):
            raise ValueError('transition '+uid)
        seen = set()
        for edge in v['parents']:
            src = edge['source']
            if src in seen or not (src in anchors or src in want and src < uid):
                raise ValueError('edge '+uid)
            seen.add(src)
            p = edge['reference_printed']
            if edge['evidence'] == 'text_reference':
                if not (type(p) is int and (1 <= p <= 42 if uid[5]=='e' else 335 <= p <= 354)):
                    raise ValueError('citation '+uid)
            elif edge['evidence'] != 'teacher_inference' or p is not None:
                raise ValueError('provenance '+uid)
        a = v['estimates']
        if (len(a) != 3 or not all(1 <= x <= 7 and round(x, 1)==x for x in a)
                or v['mean'] != round(sum(a)/3, 2) or v['spread'] != round(max(a)-min(a), 1)):
            raise ValueError('estimate '+uid)


def verify():
    book = read('book.json')
    rs = rows()
    expected = {k for k, v in book['contents'].items() if k.count('.')==1 and v['title']!='实战题目'}
    if set(read('guide.json')) != expected:
        raise ValueError('guide sections')
    ids = set()
    last = {}
    for r in rs:
        uid = r['id']
        kind, ch = uid[5:7]
        group = uid[5:7]
        if uid in ids or resolve(uid) != uid or not r['title'].strip():
            raise ValueError(uid)
        ids.add(uid)
        k = r['section']
        if k not in book['contents'] or k[0] != ch or not r['question']:
            raise ValueError('section '+uid)
        prev = last.get(group, (0, [0, 0], [0, 0]))
        point = prev[1]
        for p, y, z in r['question']:
            if not (1 <= p <= 333 and 0 < y < z < 10000 and [p, y] >= point):
                raise ValueError('clip '+uid)
            point = [p, z]
        a = r['answer_start']
        if not (len(a)==2 and a > point and a > prev[2] and 0 < a[1] < 10000):
            raise ValueError('answer '+uid)
        if kind == 'q':
            if not book['answers'][int(ch)-1] <= a[0] <= (book['answers']+[482])[int(ch)]:
                raise ValueError('answer section '+uid)
        elif a[0] > point[0]+1 or a[0] > 333:
            raise ValueError('example proof '+uid)
        if int(uid[8:]) <= prev[0]:
            raise ValueError('order '+uid)
        last[group] = (int(uid[8:]), point, a)
    for j, (e, q) in enumerate(zip([60,58,80,106,45,77], [47,39,62,66,40,45]), 1):
        if (sum(u.startswith('titu.e'+str(j)+'.') for u in ids) != e
                or {u for u in ids if u.startswith('titu.q'+str(j)+'.')}
                != {f'titu.q{j}.{i:03d}' for i in range(1, q+1)}):
            raise ValueError('chapter '+str(j))
    cs = cases()
    for uid, c in cs.items():
        if (uid not in ids or c['id'] != uid or c['source_position'] != uid
                or c['student_evidence'] is not None or c['teaching_review'] != 'hypothesis'
                or not all(c[f] for f in ('proof','first_hint','boundary','cue','statement_paraphrase'))):
            raise ValueError('case '+uid)
    for link in read('links.json'):
        pair = set(link['positions'])
        if (len(pair) != 2 or not pair <= cs.keys() or not link['teaching_move']
                or link['relation']=='same' and not link['keep_together']):
            raise ValueError('link '+link['topic'])
    verify_chapter1(ids, cs)
    titu_bank.verify()
    titu_lemmas.verify(read('lemmas.json'), cs, teaching_graph(), read('scaffold.json'))
    verify65(rs, cs)
    verify_scaffold(read('scaffold.json'), teaching_graph()['nodes'])
    rated = {(v['position'], v['source_id']) for v in titu_bank.links() if 'raw_score' in v}
    for uid, note in read('teacher-notes.json').items():
        if ((uid, note['source_id']) not in rated or not note['annotation_origin']
                or note['use_for_calibration'] is not False):
            raise ValueError('teacher feedback ' + uid)
    return dict(records=len(ids), cards=len(cs), check='结构与引用，不核验数学正确性')


def scaffold_stats():
    """Descriptive statistics only. Scores are archived estimates, never observations."""
    from itertools import combinations
    nodes = teaching_graph()['nodes']
    records = {v['id']: v for v in rows()}
    data = read('scaffold.json')['items']

    def section(k):
        return '.'.join(records[k]['section'].split('.')[:2])

    def position(k):
        return records[k]['question'][0][:2]

    evidence, directions = Counter(), Counter()
    backwards = []
    for j, node in nodes.items():
        for edge in node['parents']:
            i = edge['source']
            label = edge['evidence']
            evidence[label + ('_problem' if i in nodes else '_anchor')] += 1
            if i in nodes:
                directions[label + '_' + i[5] + j[5]] += 1
                if position(i) > position(j):
                    backwards.append([i, j])
    local = Counter()
    donor, receiver = Counter(), Counter()
    examples = Counter(section(k) for k in records if k[5] == 'e')
    total = Counter(k[6] for k in records if k[5] == 'e')
    baseline = 0
    for v in data:
        i, j = v['source'], v['target']
        key = i[5] + j[5]
        local[key + ('_cross' if i[6] != j[6] else '_same' if section(i) == section(j) else '_other')] += 1
        if key == 'eq' and i[6] == j[6]:
            donor[section(i)] += 1
            receiver[section(j)] += 1
            baseline += examples[section(j)] / total[j[6]]
    matched = sum(count * receiver[s] / sum(m for u, m in donor.items() if s[0] == u[0])
                  for s, count in donor.items())
    ratings = {**read('chapter1.json')['nodes'], **read('estimates64.json')['nodes']}
    def score(k):
        return sum(round(x * 10) for x in ratings[k]['estimates'])

    def compare(keys, pairs):
        gaps = [score(j) - score(i) for i, j in pairs]
        return dict(n=len(keys), pairs=len(gaps), up=sum(d > 0 for d in gaps),
                    flat=gaps.count(0), down=sum(d < 0 for d in gaps),
                    up_03=sum(d >= 9 for d in gaps), down_03=sum(d <= -9 for d in gaps),
                    mean_delta=round(sum(gaps) / (30 * len(gaps)), 3) if gaps else None)

    ordering = {}
    linked = {(v["source"], v["target"]) for v in data}
    consecutive = []
    for chapter in '12':
        keys = sorted((k for k in records if k[5:7] == 'e' + chapter), key=position)
        consecutive.extend((i, j) for i, j in zip(keys, keys[1:]) if section(i) == section(j))
        for group in sorted({section(k) for k in keys}):
            subset = [k for k in keys if section(k) == group]
            ordering[group] = compare(subset, combinations(subset, 2))
        for depth in (2, 3):
            groups = {k: '.'.join(records[k]['section'].split('.')[:depth]) for k in keys}
            xs = [(i, j) for i, j in combinations(keys, 2) if groups[i] == groups[j]]
            ordering[chapter + '_depth' + str(depth)] = compare(keys, xs)
        ordering[chapter + '_adjacent'] = compare(keys, [(i, j) for i, j in zip(keys, keys[1:])
                                                          if section(i) == section(j)])
    for flag in (True, False):
        pairs = [(i, j) for i, j in consecutive if ((i, j) in linked) == flag]
        ordering["linked" if flag else "unlinked"] = compare({x for pair in pairs for x in pair}, pairs)
    matched_sources = {v['source'] for v in data if v['source'][5] == 'e' and v['target'][5] == 'e'} & {
        v['source'] for v in data if v['source'][5] == 'e' and v['target'][5] == 'q'}
    cues = {}
    for source in sorted(matched_sources):
        family = [v for v in data if v['source'] == source]
        first = min(position(v['target']) for v in family if v['target'][5] == 'e')
        cues[source] = dict(examples=[v['target'] for v in family if v['target'][5] == 'e'],
                            later=[v['target'] for v in family
                                   if v['target'][5] == 'q' and position(v['target']) > first],
                            early=[v['target'] for v in family
                                   if v['target'][5] == 'q' and position(v['target']) < first],
                            named=[v['target'] for v in family if v['before_solution'] != '未点明此前题'])
    return dict(matched_sources=cues, positions=len(records), examples=sum(total.values()), evidence=evidence,
                directions=directions, backwards=backwards, local=local,
                targets=len({v['target'] for v in data}),
                practice_targets=len({v['target'] for v in data if v['target'][5] == 'q'}),
                practice_by_pointer=Counter(v['pointer'] for v in data if v['target'][5] == 'q'),
                pointer=Counter(v['pointer'] for v in data), transfer=Counter(v['transfer'] for v in data),
                eq_source_sections=donor, uniform_expected=round(baseline, 3),
                permuted_expected=round(matched, 3), ordering=ordering)


def verify_scaffold(data, nodes):
    expected = {(edge['source'], target, edge['reference_printed'])
                for target, node in nodes.items() for edge in node['parents']
                if edge['source'] in nodes and edge['evidence'] == 'text_reference'}
    if data.get('student_evidence') is not False or data.get('annotation_origin') != 'AI':
        raise ValueError('scaffold provenance')
    items = data['items']
    actual = {(v['source'], v['target'], v['reference_printed']) for v in items}
    if actual != expected or len(items) != len(expected):
        raise ValueError('scaffold coverage')
    sources = {k for k, _, _ in expected if k[5] == 'e'}
    shared = {k for k in sources if {j[5] for i, j, _ in expected if i == k} == {'e', 'q'}}
    for v in items:
        if (v['source'] in shared) != ('before_solution' in v) or ('before_solution' in v and
                (v['before_solution'] not in ('题前指向上一例', '题组前点名Bonse', '未点明此前题')
                 or not v.get('cue_printed'))):
            raise ValueError('scaffold cue')
        if (v['pointer'] not in ('题号', '相邻', '定理名', '疑误', '未见明引')
                or v['transfer'] not in ('结论', '证明中间结果', '操作', '再证')
                or not v['entry'].strip() or not v['ask'].endswith('？')
                or (v['pointer'] in ('疑误', '未见明引') and not v.get('note'))):
            raise ValueError('scaffold item')
        if 'ladder' in v and (set(v['ladder']) != {'direction', 'give', 'check'}
                              or not all(s.strip() for s in v['ladder'].values())):
            raise ValueError('scaffold ladder')


def scaffold(code=None, questions=False):
    data = read('scaffold.json')
    result = {k: v for k, v in data.items() if k != 'items'}
    if code is None:
        if questions:
            raise ValueError('请指定题号')
        return dict(result, **scaffold_stats())
    uid = get(code)['id']
    incoming = [v for v in data['items'] if v['target'] == uid]
    if questions:
        return dict(id=uid, prompts=[v['ask'] for v in incoming])
    return dict(result, id=uid, incoming=incoming,
                outgoing=[v for v in data['items'] if v['source'] == uid])


def lemma(code=None, question=False, search=None):
    return titu_lemmas.query(read('lemmas.json'), rows(), code, question, search)


def main():
    parser = argparse.ArgumentParser(prog='kb.py titu')
    sub = parser.add_subparsers(dest='cmd', required=True)
    for name in ('report','verify','toc','search','paper','show','links','guide','chapter1','audit','path','hint','chain','contrast','bridge','valuation','review15','scaffold','lemma'):
        arg = sub.add_parser(name)
        if name in ('paper','show','guide','path','hint','chain'):
            arg.add_argument('code')
        if name == 'lemma':
            arg.add_argument('code', nargs='?', help='引理编号、Titu 题号或主库来源 ID')
            arg.add_argument('--question', action='store_true', help='只出首问，含提示')
            arg.add_argument('--search', help='查找引理和候选步骤')
        if name == 'scaffold':
            arg.add_argument('code', nargs='?', help='教师研究，按题号查前后题，省略时给全书统计')
            arg.add_argument('--questions', action='store_true', help='只给目标的首问，含提示')
        if name == 'valuation':
            arg.add_argument('code', nargs='?', help='题号，如 Q5.26。留空查看全部推导')
            arg.add_argument('--questions', action='store_true', help='课堂追问，含提示，不用于盲评')
        if name == 'bridge':
            arg.add_argument('code', nargs='?', help='目标题号，如 Q4.35。留空列目录')
            arg.add_argument('--source', help='按代数编号反查，如 07 或 ID')
        if name == 'contrast':
            arg.add_argument('code', nargs='?', help='按目标题号查询教师对照提问，留空列出目录')
        if name == 'chain':
            arg.add_argument('--practice', action='store_true', help='仅返回题号与题面摘要，顺序含提示，不用于盲评')
        if name == 'audit':
            arg.add_argument('--batch', choices=titu_bank.BATCHES, default='all')
        if name == 'search':
            arg.add_argument('query', nargs='?', default='')
            arg.add_argument('--section', default='')
            arg.add_argument('--kind', choices=['e','q'], default='')
            arg.add_argument('--limit', type=int, default=20)
            arg.add_argument('--method', action='store_true', help='在复导卡中查找方法')
            arg.add_argument('--cards', action='store_true')
    a = parser.parse_args()
    try:
        if a.cmd == 'search':
            if a.limit <= 0:
                parser.error('limit 须为正数')
            result = search(a.query, a.limit, a.section, a.kind, a.cards, a.method)
        elif a.cmd == 'review15':
            result = review15()
        elif a.cmd == 'paper':
            result = paper(get(a.code))
        elif a.cmd == 'lemma':
            result = lemma(a.code, a.question, a.search)
        elif a.cmd == 'scaffold':
            result = scaffold(a.code, a.questions)
        elif a.cmd == 'valuation':
            result = valuation(a.code, a.questions)
        elif a.cmd == 'bridge':
            result = bridge(a.code, a.source)
        elif a.cmd == 'contrast':
            result = contrast(a.code)
        elif a.cmd == 'chain':
            result = chain(a.code, a.practice)
        elif a.cmd == 'path':
            result = path(a.code)
        elif a.cmd == 'hint':
            result = hint(a.code)
        elif a.cmd == 'audit':
            result = titu_bank.report(a.batch)
        elif a.cmd == 'chapter1':
            result = chapter1()
        elif a.cmd == 'guide':
            result = guide(a.code)
        elif a.cmd == 'show':
            result = show(a.code)
        elif a.cmd == 'report':
            result = report()
        elif a.cmd == 'verify':
            result = verify()
        else:
            result = read('links.json' if a.cmd == 'links' else 'book.json')
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
