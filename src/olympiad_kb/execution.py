"""Replay the 2.53 within-session execution-load experiment, without training."""
import argparse
import json
import random
import re
import sqlite3
from collections import Counter
from contextlib import closing

from . import ladder, pricing as p

STAGES = ('initial', 'route', 'worked')
THEMES = ladder.base.THEMES


def records():
    return ladder.read('execution')


def compact(text):
    text = re.sub(r'[\s$]|\\(?:left|right|displaystyle)\b', '', text or '')
    for name, char in zip('triangle angle cdots dfrac frac geq leq ge le cdot times sqrt circ sum prod perp parallel mid equiv'.split(),
                          '△∠…//≥≤≥≤·×√°ΣΠ⊥∥|≡'):
        text = text.replace('\\'+name, char)
    return text


def replay():
    skip = ({r['id'] for r in p.read_panel()+p.second_panel()} | set(p.difficulty.read('scale'))
            | {a['source_id'] for g in ladder.records() for a in g['items']})
    invalid = re.compile(r'[\x00-\x09\x0b\x0c\x0e-\x1f]|略去|解答略|未提供|暂无|待补|占位|尚未|只有答案|折叠|未显示|根据评论|没有提供|仅提供|未给出|如下图|下图|如图所示|见图')
    pool = {}
    path = p.paths.SOURCES/'databases/shuzhimi.db'
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
        for r in p.history():
            i = r['source_id']
            if (i in skip or r['contest'] == '高联二试' or r['theme'] == '未分'
                    or not 3 <= float(r['raw_score']) <= 4.5 or r['solution_state'] != 'unreviewed'):
                continue
            q, s = db.execute('SELECT question,solution FROM questions WHERE source_id=?', (i,)).fetchone()
            if invalid.search(q+s):
                continue
            q = compact(q)
            s = compact(re.split(r'解法\s*(?:二|2)|解二[：:]|证明方法二|另解|解答二', s)[0])
            if len(q) > 230 or not 90 <= len(s) <= 850:
                continue
            if r['theme'] != '几何' and re.search('△|切线|外接圆|内切圆|如图', q):
                continue
            pool[i] = dict(r, q=q, s=s, hint=s[:55])
    ids = []
    for theme in THEMES.values():
        eligible = (i for i in pool if pool[i]['theme'] == theme)
        ids.extend(sorted(eligible, key=lambda i: ladder.digest('253/'+i))[:30])
    return [pool[i] for i in sorted(ids, key=lambda i: ladder.digest('253/mix'+i))]


def verify():
    rows, ref = records(), replay()
    locks = ladder.read('execution-locks')
    if len(rows) != 120 or len(ref) != 120 or Counter(r['status'] for r in rows) != dict(F=116, P=2, X=2):
        raise ValueError('样本或配对数异常')
    for j, (r, src) in enumerate(zip(rows, ref), 1):
        expected = dict(code=f'Z{j:03}', source_id=src['source_id'], source=src['source'],
                        raw=float(src['raw_score']), annotation_origin='AI', student_evidence=None,
                        teaching_review='hypothesis', math_review=dict(F='ai_checkpoints',
                        X='statement_conflict', P='partial')[r['status']])
        if any(r[k] != v for k, v in expected.items()) or THEMES[r['subject']] != src['theme']:
            raise ValueError(f'来源或证据等级变化 Z{j:03}')
        for stage in STAGES:
            v = r[stage]
            if v is None and r['status'] == 'X':
                continue
            if not v or not 0 < v <= 7 or round(v, 1) != v:
                raise ValueError('估分异常')
    texts = dict(plan=locks['plan'], ids=''.join(r['source_id']+'\n' for r in rows))
    for k in ('q', 's', 'hint'):
        texts[k] = ''.join(f'{i:03} {r[k]}\n' for i, r in enumerate(ref, 1))
    texts['pre'] = ''.join(' '.join(f"{round(10*(r['initial'] or 0)):02}" for r in rows[i:i+10])+'\n'
                           for i in range(0, len(rows), 10))
    for key, stage, tag, note in [('work','worked','status','checkpoint'), ('route','route','group','method')]:
        texts[key] = ''.join(f"{round(10*(r[stage] or 0)):02}{r[tag]} {r[note]}\n" for r in rows)
    if {k: ladder.digest(v) for k, v in texts.items()} != locks['sha256']:
        raise ValueError('阶段记录或输入摘要变化')
    return dict(ok=True, drawn=len(rows), paired=116)


def errors(row):
    # One unit is 0.05 points, including the 3.75 baseline.
    return tuple(round(20*row['raw'])-round(20*x)
                 for x in (row['initial'], row['route'], row['worked'], 3.75, row['route']-.1))


def stats(z):
    out = dict(n=len(z))
    gains = [abs(e[1])-abs(e[2]) for e in z]
    for k, v in zip(STAGES+('constant375', 'route_minus_01'), zip(*z)):
        out[k] = dict(raw_minus_estimate=round(sum(v)/(20*len(v)), 5),
                      mae=round(sum(map(abs, v))/(20*len(v)), 5),
                      within03=sum(abs(a) <= 6 for a in v), under03=sum(a >= 6 for a in v))
    out.update(better=sum(a > 0 for a in gains), worse=sum(a < 0 for a in gains),
               gain=round(sum(gains)/(20*len(z)), 5))
    return out


def contrast(lo, hi):
    def means(z):
        return (sum(x[1] for x in z)/(20*len(z)),
                sum(abs(x[1])-abs(x[2]) for x in z)/(20*len(z)))
    return tuple(a-b for a, b in zip(means(hi), means(lo)))


def matched(rows):
    # Equal route score, subject and entry class. Weight by smaller arm.
    cells = {}
    for r in rows:
        key = r['subject'], r['group'] in 'CD', r['route']
        cells.setdefault(key, ([], []))[r['group'] in 'BD'].append(r['raw'])
    both = [(a, b, min(len(a), len(b))) for a, b in cells.values() if a and b]
    weight = sum(w for a, b, w in both)
    delta = sum(w*(sum(b)/len(b)-sum(a)/len(a)) for a, b, w in both)
    return dict(cells=len(both), n=sum(len(a)+len(b) for a, b, w in both),
                weight=weight, high_minus_low=round(delta/weight, 5) if weight else None)


def report():
    rows = [r for r in records() if r['status'] == 'F']

    def group(labels, subject=None):
        return [errors(r) for r in rows if r['group'] in labels and (not subject or r['subject'] == subject)]

    lo, hi, b = map(group, ['AC', 'BD', 'B'])
    rng = random.Random(253)
    samples = []
    for _ in range(4000):
        a, d, sub = (rng.choices(z, k=len(z)) for z in (lo, hi, b))
        samples.append((*contrast(a, d), sum(abs(x[1])-abs(x[2]) for x in sub)/(20*len(sub))))
    ci = {}
    for key, v in zip(('bias_gap', 'gain_gap', 'B_gain'), zip(*samples)):
        ci[key] = [round(sorted(v)[i], 5) for i in (99, 3899)]
    return dict(groups={g: stats(group(g)) for g in ['ABCD','AC','BD','A','B','C','D']},
                subject={t: {g: stats(group(g, t)) for g in ('AC','BD')} for t in THEMES},
                high_minus_low=dict(zip(('bias_gap', 'gain_gap'), map(lambda x: round(x, 5), contrast(lo, hi)))),
                bootstrap95=ci, student_evidence=None,
                exploratory=dict(matched=matched(rows), high_plus03=stats(
                    [(a, b-6, c, d, e-6) for a, b, c, d, e in hi])['route']))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('verify')
    sub.add_parser('report')
    rows = records()
    sub.add_parser('show').add_argument('id', type=str.upper, choices=[r['code'] for r in rows])
    opt = sub.add_parser('list')
    opt.add_argument('--group', type=str.upper, choices=list('ABCDX'))
    opt.add_argument('--subject', type=str.upper, choices=list(THEMES))
    args = parser.parse_args()
    if args.cmd == 'report':
        out = report()
    elif args.cmd == 'verify':
        out = verify()
    elif args.cmd == 'show':
        r = next(r for r in rows if r['code'] == args.id)
        i = r['source_id']
        out = dict(r, question=p.difficulty.questions([i])[i])
    else:
        out = [r for r in rows if (not args.group or r['group'] == args.group)
               and (not args.subject or r['subject'] == args.subject)]
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
