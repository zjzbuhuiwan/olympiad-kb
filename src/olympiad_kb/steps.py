"""Read-only operation map, student prompts and internal retrieval checks."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
import re

from . import algebra
from .paths import REPO_ROOT


def data():
    return algebra.read(REPO_ROOT / 'research/algebra/steps.json')


def rows(db):
    for row in algebra.operations():
        tags = db['links'].get(row['operation'])
        if tags:
            dim = row.pop('detail')['four_dimensions']
            row.update(tags=tags, action=dim['operation'], cue=dim['discovery'],
                       boundary=dim['understanding'])
            yield row


def path(cards, key):
    """Suggested checks in dependency order, shared ancestors only once."""
    done, visiting = [], set()

    def visit(k):
        if k in visiting or k not in cards:
            raise ValueError('循环或未知前置项 ' + k)
        if k not in done:
            visiting.add(k)
            for parent in cards[k]['check']:
                visit(parent)
            visiting.remove(k)
            done.append(k)

    visit(key)
    return done


def plan(cards, key, passed=(), failed=(), other=False):
    sequence = path(cards, key)
    passed, failed = set(passed), set(failed)
    if passed & failed or (passed | failed) - set(sequence):
        raise ValueError('证据冲突或含路线外项目')
    if other:
        return {'next': 'review', 'why': '先核验另解，暂停补练。'}
    if key in passed:
        return {'next': 'resume', 'why': '回原题独立续写，逐行核算。'}
    if key not in failed:
        return {'next': 'probe', 'id': key, 'text': cards[key]['probe']}
    for k in sequence:
        if k not in passed:
            if k in failed:
                return {'next': 'practice', 'id': k, 'text': cards[k]['practice'],
                        'after': '独立完成后再发该项迁移题，最后回原题。'}
            return {'next': 'check', 'id': k, 'text': cards[k]['practice']}


def tokens(s):
    text = re.sub(r'[\W_]+', '', s.casefold())
    return set(zip(text, text[1:]))


def trial(db, records, field='cue', cross=True, details=False):
    """One query per family and case. Jaccard ties receive uniform credit."""
    by_family = defaultdict(dict)
    for r in records:
        for k in r['tags']:
            g = by_family[k[0]]
            item = g.setdefault(r['case'], [r['group'], set(), set()])
            item[1].add(k)
            item[2].update(tokens(r[field]))

    def scores(queries):
        n = len(queries)
        return dict(n=n, available=sum(x[0] > 0 for x in queries),
                    no_signal=sum(x[2] == 0 for x in queries),
                    random_pct=round(100 * float(sum(x[0] for x in queries)) / n, 2),
                    majority_pct=round(100 * float(sum(x[3] for x in queries)) / n, 2),
                    nearest_pct=round(100 * float(sum(x[1] for x in queries)) / n, 2))

    total, result, trace = [], {}, []
    for code, label in db['families'].items():
        items = by_family[code]
        values = []
        for case, (source, target, terms) in items.items():
            pool = [(Fraction(len(terms & ts), len(terms | ts) or 1), bool(target & tags), cid)
                    for cid, (g, tags, ts) in items.items()
                    if cid != case and (not cross or source != g)]
            if not pool:
                continue
            best = max(pool)[0]
            ties = [hit for sim, hit, _ in pool if sim == best]
            freq = Counter(k for _, _, cid in pool for k in items[cid][1])
            modes = {k for k, n in freq.items() if n == max(freq.values())}
            majority = Fraction(len(target & modes), len(modes))
            if details:
                trace.append(dict(family=code, case=case, expected=sorted(target),
                                  pool=len(pool), modes=sorted(modes), best=float(best), hits=sum(ties),
                                  nearest=[cid for sim, _, cid in pool if sim == best]))
            values.append((Fraction(sum(hit for _, hit, _ in pool), len(pool)),
                           Fraction(sum(ties), len(ties)), best, majority))
        total.extend(values)
        result[code] = dict(name=label, skipped=len(items)-len(values),
                            **(scores(values) if values else {}))
    return dict(trace=trace, field=field, cross_source=cross, total=scores(total), families=result,
                note='内部标签吻合率。随机与并列第一均取精确期望，无学生数据。')


def counts(records, k):
    hits = [r for r in records if k in r['tags']]
    groups = sorted({r['group'] for r in hits})
    return dict(cases=len({r['case'] for r in hits}), operations=len(hits), groups=groups)


def report(db, records):
    item = {k: counts(records, k) for k in db['cards'] if k[0] != 'B'}
    return dict(targets=len(item), basics=len(db['cards'])-len(item),
                cases=len({r['case'] for r in records}), operations=len(records),
                links=sum(len(r['tags']) for r in records),
                single_source=[k for k, v in item.items() if len(v['groups']) == 1],
                small=[k for k, v in item.items() if v['cases'] < 5],
                catalog={k: dict(title=db['cards'][k]['title'], **v) for k, v in item.items()})


def verify():
    db = data()
    records = list(rows(db))
    if db['student_evidence'] is not None or db['annotation_origin'] != 'AI_curated':
        raise ValueError('教学假设来源错误')
    if Counter(r['operation'] for r in records) != Counter(db['links'].keys()):
        raise ValueError('操作引用错误')
    for r in records:
        if not (r['statement_scope'] == 'as_stated' or
                (r['group'] == 'inequalities' and r['statement_scope'] is None)):
            raise ValueError('题面范围异常')
        if not r['tags'] or sorted(set(r['tags'])) != r['tags']:
            raise ValueError('空标签或重复关联')
        if any(k not in db['cards'] or k[0] not in db['families'] for k in r['tags']):
            raise ValueError('未知标签')
    cards = db['cards']
    for k, card in cards.items():
        path(cards, k)
        for f in ('title', 'probe', 'practice', 'answer', 'transfer', 'solution'):
            if not card[f].strip():
                raise ValueError(k + ' 缺失 ' + f)
        if card['practice'] == card['transfer']:
            raise ValueError(k + ' 练习重复')
        if k[0] != 'B' and (not card['check'] or counts(records, k)['cases'] < 2):
            raise ValueError(k + ' 缺少检查或题例')
    return dict(ok=True, cards=len(cards), operations=len(records))


def examples(records, key, exclude=None, cross=False):
    src = {r['group'] for r in records if r['case'] == exclude}
    if (exclude or cross) and not src:
        raise ValueError('指定的原题不在本批标注中')
    out, seen = [], set()
    for r in records:
        if key in r['tags'] and r['case'] != exclude and (not cross or r['group'] not in src):
            if r['case'] not in seen:
                out.append(r)
                seen.add(r['case'])
    return out


def main():
    db = data()
    cards = db['cards']
    p = argparse.ArgumentParser(prog='kb.py steps', description='教师操作索引与分步练习')
    sub = p.add_subparsers(dest='cmd', required=True)
    for cmd in ('verify', 'report', 'trial', 'case', 'path', 'card', 'plan', 'examples'):
        q = sub.add_parser(cmd)
        if cmd in ('path', 'card', 'plan', 'examples'):
            q.add_argument('id', choices=cards)
        if cmd == 'case':
            q.add_argument('case_id')
        if cmd == 'card':
            q.add_argument('stage', choices=('probe', 'practice', 'transfer', 'key'))
        if cmd == 'plan':
            q.add_argument('--passed', nargs='+', default=[])
            q.add_argument('--failed', nargs='+', default=[])
            q.add_argument('--other', action='store_true')
        if cmd == 'examples':
            q.add_argument('--exclude')
            q.add_argument('--cross', action='store_true')
        if cmd == 'trial':
            q.add_argument('--details', action='store_true', help='列出每次查询及并列首位题号')
            q.add_argument('--field', choices=('cue', 'action', 'boundary'), default='cue')
            q.add_argument('--within-bank', action='store_true', help='允许同资料来源，仍排除同题号')
    a = p.parse_args()
    try:
        if a.cmd == 'verify':
            out = verify()
        elif a.cmd == 'path':
            out = {k: {'title': cards[k]['title'], 'check': cards[k]['check'],
                       'probe': cards[k]['probe']} for k in path(cards, a.id)}
        elif a.cmd == 'card':
            if a.stage != 'key':
                print(cards[a.id][a.stage])
                return
            out = cards[a.id]
        elif a.cmd == 'plan':
            out = plan(cards, a.id, a.passed, a.failed, a.other)
        else:
            records = list(rows(db))
            if a.cmd == 'trial':
                out = trial(db, records, a.field, not a.within_bank, a.details)
            elif a.cmd == 'report':
                out = report(db, records)
            elif a.cmd == 'examples':
                out = examples(records, a.id, a.exclude, a.cross)
            else:
                out = [r for r in records if r['case'] == a.case_id]
                if not out:
                    p.error('本批未标注此题号')
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
