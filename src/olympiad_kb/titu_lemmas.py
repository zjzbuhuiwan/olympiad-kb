"""Read-only index of transferable intermediate results from Titu proof cards."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
import re
import sqlite3

from .paths import SOURCES


def excerpt(proof, span):
    parts = [p for p in re.split(r'(?<=[。；])', proof) if p.strip()]
    start, end = span
    if not 1 <= start <= end <= len(parts):
        raise ValueError('lemma span')
    return ''.join(parts[start-1:end])


def grade(card, bank):
    if any(u['target'] in bank and u['scope'] == '闭合' for u in card['uses']):
        return '另题闭合'
    if any(u['scope'] == '闭合' for u in card['uses']):
        return '书内闭合'
    if any(u['scope'] == '局部' for u in card['uses']):
        return '局部应用'
    return '部分相同'


def verify(d, cases, graph, pointers):
    if (d['student_evidence'] is not None or d['annotation_origin'] != 'ai_analysis_of_v272_cards'
            or d['teaching_review'] != 'hypothesis' or d['math_review'] != 'not_independent'):
        raise ValueError('lemma origin')
    if d['scan'].keys() != cases.keys():
        raise ValueError('lemma coverage')
    for k, row in d['scan'].items():
        proof = cases[k]['proof']
        if (not row['move'].strip() or not row['focus'].strip()
                or sha256(proof.encode()).hexdigest() != row['proof_sha256']):
            raise ValueError('lemma proof '+k)
        excerpt(proof, row['span'])
    known = {(v['source'], v['target']): v['pointer'] for v in pointers['items']}
    inferred = {(p['source'], k) for k, v in graph['nodes'].items() for p in v['parents']
                if p['evidence'] == 'teacher_inference'}
    bank = d['bank']
    outside = set()
    for label, card in d['lemmas'].items():
        source = card['source']
        if (not re.fullmatch('L[0-9]{2,}', label) or source not in cases or not card['uses']
                or not all(card[f].strip() for f in ('title','trigger','statement','proof','boundary','question','form'))):
            raise ValueError('lemma card '+label)
        seen = {source}
        for u in card['uses']:
            k = u['target']
            if (k in seen or (k not in cases and k not in bank) or not u['application'].strip()
                    or u['scope'] not in ('闭合','局部','仅共用部分')):
                raise ValueError('lemma use '+label)
            seen.add(k)
            pair = source, k
            if k in bank:
                outside.add(k)
                old = '题库另题'
            else:
                old = known.get(pair, '原图教学推断' if pair in inferred else '原图无此向边')
            if old != u['previous']:
                raise ValueError('lemma relation '+label)
    if outside != set(bank):
        raise ValueError('lemma bank coverage')
    for prefix, name in [('aops:', 'aops.db'), ('加试:', 'shuzhimi.db')]:
        path = SOURCES / 'databases' / name
        with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True)) as db:
            for k, v in bank.items():
                if not k.startswith(prefix):
                    continue
                row = db.execute('select source, question from questions where source_id=?', (k,)).fetchone()
                if not row or row[0] != v['source'] or sha256(row[1].encode()).hexdigest() != v['question_sha256']:
                    raise ValueError('lemma source '+k)
    if any(not k.startswith(('aops:', '加试:')) for k in bank):
        raise ValueError('lemma source id')


def query(d, records, code=None, prompt=False, search=None):
    from . import titu
    meta = {k: v for k, v in d.items() if k not in ('bank', 'lemmas', 'scan')}
    bank, cards = d['bank'], d['lemmas']
    rows = {x['id']: x for x in records}

    def location(k):
        if k in bank:
            return dict(id=k, source=bank[k]['source'])
        x = rows[k]
        return dict(id=k, title=x['title'], printed=x['question'][0][0], answer_start=x['answer_start'][0])

    def label(k):
        c = cards[k]
        return dict(id=k, title=c['title'], source=c['source'], grade=grade(c, bank))

    if prompt:
        if not code or code.upper() not in cards or search:
            raise ValueError('首问请指定引理编号')
        return dict(question=cards[code.upper()]['question'])
    if search is not None:
        if code or not search.strip():
            raise ValueError('单独使用 --search 关键词')
        term = search.strip().casefold()
        return dict(meta, matches=[label(k) for k, v in cards.items() if term in str(v).casefold()],
                    leads=[dict(id=k, move=v['move']) for k, v in d['scan'].items()
                           if term in (v['move'] + rows[k]['title']).casefold()])
    if code is None:
        uses = [u for c in cards.values() for u in c['uses']]
        return dict(meta, scanned=len(d['scan']), lemmas=len(cards), applications=len(uses),
                    targets=len({u['target'] for u in uses}), outside=len(bank),
                    scopes=Counter(u['scope'] for u in uses), previous=Counter(u['previous'] for u in uses),
                    grades=Counter(grade(v, bank) for v in cards.values()), index=[label(k) for k in cards])
    if code.upper() in cards:
        key = code.upper()
        c = cards[key]
        return dict(meta, **label(key), **{f: v for f, v in c.items() if f not in ('title','source','uses')},
                    origin=location(c['source']), uses=[dict(u, where=location(u['target'])) for u in c['uses']])
    k = code if code in bank else titu.get(code)['id']
    out = dict(meta, where=location(k), extracted=[label(x) for x, v in cards.items() if v['source'] == k],
               applications=[dict(**label(x), **u) for x, v in cards.items() for u in v['uses'] if u['target'] == k])
    if k in rows:
        lead = d['scan'][k]
        proof = titu.read('cases/'+k+'.json')['proof']
        out['lead'] = dict(move=lead['move'], focus=lead['focus'], passage=excerpt(proof, lead['span']))
    return out
