"""Historical reference pairs and a locked, within-session replay."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from . import adjacent as base
from . import pricing as p


def read(name):
    return json.loads((p.DATA / (name+'.json')).read_text(encoding='utf8'))


def records():
    return base.read()+read('ladder')


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def verify():
    base.verify()
    old = {r['source_id']: r for r in p.history()}
    banned = {r['id'] for r in p.read_panel()+p.second_panel()} | set(p.difficulty.read('scale'))
    groups = records()
    expected = [s+str(i) for s in base.THEMES for i in range(5, 26)]
    if [g['id'] for g in groups[16:]] != expected:
        raise ValueError('组号异常')
    known = {g['id'] for g in groups}
    ids = {r['source_id'] for g in groups for r in g['items']}
    if len(ids) != 200 or ids & banned or not ids <= old.keys():
        raise ValueError('锚题重复、超出历史池或撞留出题')
    qs = p.difficulty.questions(ids)
    for g in groups[16:]:
        a, b = g['items']
        if (not 2.5 <= a['raw_score'] < b['raw_score'] <= 4.5
                or abs(b['raw_score']-a['raw_score']-.3) > 1e-8
                or not g['topic'] or type(g['method_overlap']) is not bool):
            raise ValueError(g['id'])
        for x in (a, b):
            sid = x['source_id']
            r = old[sid]
            if (r['theme'] != base.THEMES[g['id'][0]] or r['contest'] == '高联二试'
                    or r['solution_state'] != 'unreviewed' or x['source'] != r['source']
                    or float(r['raw_score']) != x['raw_score'] or digest(qs[sid]) != x['question_sha256']
                    or x['display_fix'] is not None or not x['title'].strip()
                    or x['math_review'] != 'unverified' or x['student_evidence'] is not None
                    or x['annotation_origin'] != 'AI' or x['teaching_review'] != 'hypothesis'):
                raise ValueError(sid)

    trial = read('trial252')
    lookup = {r['source_id']: r for r in p.difficulty.table('audit') if 2022 <= int(r['year'] or 0) <= 2024}
    held = {r['source_id'] for r in trial}
    if len(held) != 64 or held & (ids | banned) or not held <= lookup.keys():
        raise ValueError('复测题号冲突')
    if [r['code'] for r in trial] != [f'X{i:02}' for i in range(1, 65)]:
        raise ValueError('复测编号')
    keys, first, second = {}, '', ''
    for r in trial:
        src = lookup[r['source_id']]
        if (r['source'] != src['source'] or r['theme'] != src['theme']
                or r['raw_score'] != float(src['raw_score']) or p.BAD.intersection(src['flags'].split('|'))):
            raise ValueError(r['code'])
        keys[r['code']] = dict(id=r['source_id'], pair=r['pair'])
        v, w = r['before'], r['after']
        if r['code'] == 'X02':
            if v is not None or w is not None:
                raise ValueError('争议题应弃评')
            v = w = '-'
        elif r['anchor'] not in known or not (1 <= v <= 7 and 1 <= w <= 7):
            raise ValueError(r['code'])
        first += f"{r['initial_subject']} {v} {r['idea']}\n"
        second += f"{w} {r['anchor']} {r['comparison']}\n"
    if (digest(first) != '30d46d52bbb851593835e55fc3b1324331c13a3c3bf9dd200f9682230e71ef26'
            or digest(second) != '179c1cb41ca221e4c9094510e8cdbe574be1c302088d3c3de0ebff9f0929602f'
            or digest(json.dumps(keys, ensure_ascii=False)) !=
            'c3f54a429275fc4f93bcf5e1134195798984e4951255afee9a58bb968bc8c737'):
        raise ValueError('封存输入变动')
    for t in base.THEMES.values():
        for i in range(1, 7):
            a, b = sorted(r['raw_score'] for r in trial if r['pair'] == t+str(i) and r['theme'] == t)
            if not 2.5 <= a < b <= 4.5 or abs(b-a-.3) > 1e-8:
                raise ValueError(t)
    compare()
    return dict(ok=True, anchors=len(ids), pairs=len(groups), trial=len(held), scored=63)


def report():
    # Exact units of 1/40 for threshold comparisons, including midpoint shrinkage.
    rows = [r for r in read('trial252') if r['before'] is not None]
    y = [round(40*r['raw_score']) for r in rows]
    first = [round(40*r['before']) for r in rows]
    last = [round(40*r['after']) for r in rows]
    groups = {r['pair'] for r in rows if r['pair']}
    pairs = [sorted([i for i, r in enumerate(rows) if r['pair']==g], key=y.__getitem__)
             for g in sorted(groups)]
    inside = [i for i, v in enumerate(y) if 120 <= v <= 180]
    free = [i for i, r in enumerate(rows) if not r['pair']]

    def stats(pred):
        e = [abs(a-b) for a, b in zip(pred, y)]
        def subset(ids):
            return dict(n=len(ids), mae=round(sum(e[i] for i in ids)/40/len(ids), 6),
                        within03=sum(e[i] <= 12 for i in ids))
        picks = [i for i, v in enumerate(pred) if 120 <= v <= 180]
        return dict(all=subset(range(len(rows))), target=subset(inside), extra=subset(free),
                    picked=len(picks), relevant=sum(i in inside for i in picks),
                    easy=sum(y[i] < 120 for i in picks), hard=sum(y[i] > 180 for i in picks),
                    severe=sum(y[i] >= 220 for i in picks),
                    right=sum(pred[i] < pred[j] for i, j in pairs),
                    tied=sum(pred[i] == pred[j] for i, j in pairs),
                    wrong=sum(pred[i] > pred[j] for i, j in pairs))

    diff = [abs(a-c)-abs(b-c) for a, b, c in zip(first, last, y)]
    return dict(before=stats(first), after=stats(last), half=stats([(v+150)//2 for v in first]),
                exploratory_minus01=stats([v-4 for v in first]),
                lower=sum(a>b for a,b in zip(first,last)), higher=sum(a<b for a,b in zip(first,last)),
                improved=sum(x>0 for x in diff), worse=sum(x<0 for x in diff),
                unchanged=diff.count(0),
                pair_changes=[[rows[i]['code'], rows[j]['code'], (first[j]-first[i])/40, (last[j]-last[i])/40]
                              for i,j in pairs if (first[i] < first[j], first[i] == first[j]) !=
                              (last[i] < last[j], last[i] == last[j])])


def compare():
    data = read('compare252')
    keys, initial, votes = data['key'], data['initial'], data['votes']
    if (digest(json.dumps(keys, ensure_ascii=False)) !=
            '150b056f03b83c38d6e8a93c25de3401b16771551b4f7df0994c7822c17b1810'
            or digest('\n'.join(initial)+'\n') !=
            'f643c4c6d42aecde78b6f2ac944e21101c5ed3b5d0a2db4efc773537e78f20ee'
            or digest('\n'.join(votes)+'\n') !=
            'b3709705c590c51dfb63f6324bfdd9e96eb3bfd4c0e442954ac0f2d7933085b3'):
        raise ValueError('第二轮封存输入变动')
    excluded = {r['id'] for r in p.read_panel()+p.second_panel()} | set(p.difficulty.read('scale'))
    excluded.update(r['source_id'] for r in read('trial252'))
    old = {r['source_id']: r for r in p.difficulty.table('audit') if 2022 <= int(r['year'] or 0) <= 2024
           and not p.BAD.intersection(r['flags'].split('|')) and r['source_id'] not in excluded}
    if len({r['id'] for r in keys.values()}) != 34:
        raise ValueError('题号重复')
    pred = {k: float(v.split()[0]) for k, v in zip(keys, initial)}
    rows = []
    for vote in votes:
        a,b,c,note = vote.split()
        left, right = old[keys[a]['id']], old[keys[b]['id']]
        x,y = float(left['raw_score']), float(right['raw_score'])
        if (left['theme'] != right['theme'] or c not in (a,b) or keys[a]['pair'] != keys[b]['pair']
                or abs(abs(x-y)-.3) > 1e-8 or min(x,y)<2.5 or max(x,y)>4.5):
            raise ValueError(a)
        rows.append(dict(codes=[a,b], source_ids=[keys[a]['id'],keys[b]['id']],
                         source=[left['source'], right['source']], raw=[x,y], initial=[pred[a],pred[b]],
                         higher=c, reason=note, first=(pred[a]-pred[b])*(x-y)>0, direct=(c==a)==(x>y)))
    return dict(pairs=len(rows), first=sum(r['first'] for r in rows),
                direct=sum(r['direct'] for r in rows),
                corrected=sum(r['direct'] and not r['first'] for r in rows),
                spoiled=sum(r['first'] and not r['direct'] for r in rows), details=rows)



def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='cmd', required=True)
    groups = records()
    for cmd in ('verify', 'report', 'trial', 'compare'):
        sub.add_parser(cmd)
    sub.add_parser('show').add_argument('id', type=str.upper, choices=[g['id'] for g in groups])
    for cmd in ('list', 'paper', 'key', 'grade'):
        opt = sub.add_parser(cmd)
        opt.add_argument('--subject', type=str.upper, choices=list(base.THEMES))
        opt.add_argument('--matched', action='store_true', help='只看第二批中共用具体步骤的12组')
        if cmd == 'list':
            opt.add_argument('--term', default='')
        else:
            opt.add_argument('--seed', type=int, default=252)
        if cmd == 'grade':
            opt.add_argument('answers', type=Path)
    args = parser.parse_args()
    if args.cmd == 'verify':
        out = verify()
    elif args.cmd == 'report':
        out = report()
    elif args.cmd == 'compare':
        out = compare()
    elif args.cmd == 'trial':
        out = read('trial252')
    elif args.cmd == 'show':
        out = base.show(next(g for g in groups if g['id'] == args.id))
    else:
        groups = [g for g in groups if (not args.subject or g['id'][0] == args.subject)
                  and (not args.matched or g.get('method_overlap'))]
        if args.cmd == 'list':
            out = {g['id']: [g.get('topic', '首批复导')]+[
                f"{r['raw_score']:.1f} {r['title']}" for r in g['items']]
                for g in groups if args.term in json.dumps(g, ensure_ascii=False)}
        else:
            out = base.practice(groups, args.seed, args.cmd != 'paper')
            if args.cmd == 'grade':
                try:
                    out = base.grade(out, json.loads(args.answers.read_text(encoding='utf-8-sig')))
                except (ValueError, OSError) as exc:
                    parser.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
