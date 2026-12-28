"""Retrieve the v2.48 algebra transfer experiment. No model calls or writes."""
import argparse
import json
import re
from collections import Counter
from fractions import Fraction
from itertools import product
from . import paths
from .difficulty import questions

DATA = paths.RESEARCH/'transfer48'
KINDS = 'TVB'


def load(file):
    return json.loads((DATA/(file+'.json')).read_text(encoding='utf8'))


def compare(groups, kinds=KINDS):
    differences = []
    total = {k:0 for k in ('full_F','full_K','points_F','points_K','K_only','F_only','both','neither')}
    for group in groups:
        scores = group['runs']
        gap = 0
        for j in '12':
            for field in kinds:
                a,b = [scores[condition+j]['grade'][field] for condition in 'FK']
                total['full_F'] += a==2
                total['full_K'] += b==2
                total['points_F'] += a
                total['points_K'] += b
                total['both' if a==b==2 else 'neither' if max(a,b)<2 else
                      'F_only' if a==2 else 'K_only'] += 1
                gap += (b==2)-(a==2)
        differences.append(gap)
    n = len(groups)*len(kinds)*2
    d = sum(differences)
    # Flip each family as a unit. Descriptive sensitivity check, not a randomized trial.
    active = [x for x in differences if x]
    flips = [sum(x*y for x,y in zip(active, signs)) for signs in product((-1,1),repeat=len(active))]
    return dict(n_per_arm=n, **total, gap_pp=round(100*d/n,2),
                family_wins=sum(x>0 for x in differences),family_losses=sum(x<0 for x in differences),
                family_ties=differences.count(0),
                sign_flip_tail=float(Fraction(sum(abs(s)>=abs(d) for s in flips),len(flips))))


def results():
    grades = load('responses')
    parents = {r['id']:r['source_id'] for r in load('families')}
    retrieval = Counter()
    for g in grades:
        for arm in ('K1','K2'):
            note = g['runs'][arm]['retrieval']
            ids = re.findall(r'(?:aops|加试):[0-9_]+',note)
            kind = ('unused' if '未借鉴' in note else
                    'parent' if parents[g['id']] in ids else 'other')
            retrieval[kind] += 1
    return dict(retrieval=retrieval, excluding_07=compare([g for g in grades if g['id']!='07']),
                legend='F 独立，K 可查全库，满分即完整。每组两次，相同题目不能当独立样本。',
                all=compare(grades), **{c:compare(grades,c) for c in KINDS},
                by_run={a:{c:sum(g['runs'][a]['grade'][c]==2 for g in grades) for c in KINDS}
                        for a in ('F1','K1','F2','K2')})


def view(action, number=None):
    if action=='results':
        return results()
    rows = [r for r in load('families') if not number or number==r['id']]
    if not rows:
        raise ValueError('编号须在 01 到 12 之间')
    if action=='paper':
        return [{k:r[k] for k in ['id','stem',*KINDS]} for r in rows]
    if action=='parent':
        qs = questions(r['source_id'] for r in rows)
        return [dict(id=r['id'],source=r['source'],source_id=r['source_id'],
                     parent_score=r['raw_score'],question=qs[r['source_id']]) for r in rows]
    if action=='key':
        answers = load('solutions')
        return [dict(id=r['id'],ai_reference=answers[r['id']]) for r in rows]
    return dict(warning='作答保留原有疏漏，须对照审语与参考解。',groups=[
        r for r in load('responses') if not number or r['id']==number])


def main():
    ap = argparse.ArgumentParser(prog='kb.py transfer')
    ap.add_argument('action', choices=['paper','parent','key','results','review'])
    ap.add_argument('--id', type=int, choices=range(1,13))
    args = ap.parse_args()
    if args.action=='results' and args.id:
        ap.error('results 仅用于整卷，单组请用 review')
    print(json.dumps(view(args.action, f'{args.id:02}' if args.id else None),
                     ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
