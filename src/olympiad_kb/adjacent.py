"""Read-only comparisons of historical questions, with separate practice keys."""
import argparse
import hashlib
import json
from pathlib import Path

from . import pricing as p

BANDS = [(2.5, 2.8), (3.0, 3.3), (3.6, 3.9), (4.2, 4.5)]
THEMES = dict(zip('AGNC', ('代数', '几何', '数论', '组合')))


def read():
    return json.loads((p.DATA / 'adjacent.json').read_text(encoding='utf8'))


def verify():
    data = read()
    if [g['id'] for g in data] != [s+str(i) for s in THEMES for i in range(1, 5)]:
        raise ValueError('缺组、重复或组号异常')
    rows = {r['source_id']: r for r in p.history()}
    excluded = {r['id'] for r in p.read_panel()+p.second_panel()} | set(p.difficulty.read('scale'))
    seen = set()
    for g in data:
        band = BANDS[int(g['id'][1])-1]
        if not g['contrast'].strip() or tuple(r['raw_score'] for r in g['items']) != band:
            raise ValueError(g['id'])
        for r in g['items']:
            sid = r['source_id']
            old = rows[sid]
            if (sid in seen or sid in excluded or old['contest'] == '高联二试'
                    or old['theme'] != THEMES[g['id'][0]] or old['source'] != r['source']
                    or float(old['raw_score']) != r['raw_score']
                    or r['display_fix'] != ('tex_escape' if sid == '加试:3176' else None)
                    or r['student_evidence'] is not None or r['teaching_review'] != 'hypothesis'
                    or r['math_review'] != 'ai_rederived' or r['annotation_origin'] != 'AI'
                    or not all(r[k].strip() for k in ('title', 'cue', 'proof', 'note'))):
                raise ValueError(sid)
            seen.add(sid)
    questions = p.difficulty.questions(seen)
    for g in data:
        for r in g['items']:
            raw = questions[r['source_id']]
            if hashlib.sha256(raw.encode()).hexdigest() != r['question_sha256']:
                raise ValueError(r['source_id']+' 题面已变更')
    return dict(ok=True, pairs=len(data), questions=len(seen))


def statement(r, raw):
    if r['display_fix'] == 'tex_escape':
        return raw.replace('\x0crac', r'\frac').replace('\text{', r'\text{')
    return raw


def show(g):
    raw = p.difficulty.questions([r['source_id'] for r in g['items']])
    return dict(g, items=[dict(r, question=statement(r, raw[r['source_id']])) for r in g['items']])


def practice(data, seed, key=False):
    def order(s):
        return hashlib.sha256(f'{seed}/{s}'.encode()).digest()

    raw = p.difficulty.questions([r['source_id'] for g in data for r in g['items']])
    out = {}
    for i, g in enumerate(sorted(data, key=lambda x: order(x['id'])), 1):
        a, b = sorted(g['items'], key=lambda r: order(r['source_id']))
        out[f'P{i:02d}'] = (dict(pair=g['id'], left=a['raw_score'], right=b['raw_score'],
                                higher='L' if a['raw_score'] > b['raw_score'] else 'R')
                           if key else dict(L=statement(a, raw[a['source_id']]),
                                            R=statement(b, raw[b['source_id']])))
    return out


def grade(key, answers):
    if not isinstance(answers, dict) or set(answers) != set(key) or any(
            v not in ('L', 'R', '?') for v in answers.values()):
        raise ValueError('每组均须提交 L、R 或 ?，请核对题数')
    missed = [x for x in key if answers[x] != key[x]['higher']]
    n = len(key)
    return dict(pairs=n, correct=n-len(missed), abstained=list(answers.values()).count('?'),
                review={x: key[x] for x in missed})


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('verify')
    sub.add_parser('list')
    data = read()
    sub.add_parser('show').add_argument('id', type=str.upper, choices=[g['id'] for g in data])
    for name in ('paper', 'key', 'grade'):
        a = sub.add_parser(name)
        a.add_argument('--seed', type=int, default=251)
        a.add_argument('--subject', type=str.upper, choices=list(THEMES))
        if name == 'grade':
            a.add_argument('answers', type=Path)
    opt = parser.parse_args()
    if opt.cmd == 'verify':
        out = verify()
    elif opt.cmd == 'list':
        out = {g['id']: [f"{r['raw_score']:.1f} {r['title']}" for r in g['items']] for g in data}
    elif opt.cmd == 'show':
        out = show(next(g for g in data if g['id'] == opt.id))
    else:
        selected = [g for g in data if not opt.subject or g['id'][0] == opt.subject]
        out = practice(selected, opt.seed, opt.cmd != 'paper')
        if opt.cmd == 'grade':
            try:
                out = grade(out, json.loads(opt.answers.read_text(encoding='utf-8-sig')))
            except (ValueError, OSError) as exc:
                parser.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
