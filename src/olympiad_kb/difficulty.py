"""Archived review, candidate anchor retrieval and the paired pilot. No writes."""
import argparse
import csv
import json
import random
import sqlite3
from collections import Counter
from contextlib import closing
from itertools import combinations
from statistics import mean
from . import paths

DATA = paths.RESEARCH / 'difficulty'


def read(name):
    return json.loads((DATA / (name+'.json')).read_text(encoding='utf8'))


def table(name):
    with (DATA / (name+'.csv')).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def questions(ids):
    path = paths.SOURCES/'databases/shuzhimi.db'
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
        return {i: db.execute('SELECT question FROM questions WHERE source_id=?', (i,)).fetchone()[0]
                for i in ids}


def profile(items, arm, stage):
    actual = [r['raw_score'] for r in items]
    pred = [r[arm][stage] for r in items]
    err = [round(x-y, 6) for x, y in zip(pred, actual)]
    # Diagnostic only. Estimate each offset using all other items.
    adjusted = [abs(e-(sum(err)-e)/(len(err)-1)) for e in err]
    pairs = [(pred[i]-pred[j])*(actual[i]-actual[j])
             for i,j in combinations(range(len(items)), 2) if abs(actual[i]-actual[j]) >= .5-1e-9]
    return dict(n=len(items), mae=round(mean(map(abs, err)), 5), bias=round(mean(err), 5),
                within_05=sum(abs(e)<=.5 for e in err), within_10=sum(abs(e)<=1 for e in err),
                pairs=len(pairs), right=sum(p>0 for p in pairs), tied=pairs.count(0),
                loo_offset_mae=round(mean(adjusted), 5))


def change(values):
    rng = random.Random(247)
    n = len(values)
    boots = sorted(sum(rng.choices(values, k=n))/n for _ in range(10000))
    return dict(mean=round(mean(values), 5), positive=sum(x>1e-8 for x in values),
                equal=sum(abs(x)<1e-8 for x in values), negative=sum(x< -1e-8 for x in values),
                bootstrap95=[round(boots[i],5) for i in (249,9749)])


def metrics(items):
    def gain(r, a, s, t):
        return abs(r[a][s]-r['raw_score'])-abs(r[a][t]-r['raw_score'])
    results = {}
    for a in 'AB':
        complete = [r for r in items if r[a]['grade']==4]
        results[a] = dict(
            scores={s:profile(items,a,s) for s in ('pre','solve','scale')},
            full_only={s:profile(complete,a,s) for s in ('pre','solve','scale')},
            solve_gain=change([gain(r,a,'pre','solve') for r in items]),
            scale_gain=change([gain(r,a,'solve','scale') for r in items]),
            full=len(complete), key_step=sum(r[a]['idea']==2 for r in items),
            points=sum(r[a]['grade'] for r in items),
            cites=sum(r[a]['transfer']!='none' for r in items))
    results['C'] = dict(scores={s:profile(items,'C',s) for s in ('pre','scale')},
                        scale_gain=change([gain(r,'C','pre','scale') for r in items]))
    results['raw_split_exploratory'] = {
        level:{a:{s:profile(group,a,s)['mae'] for s in ('pre','solve','scale')} for a in 'AB'}
        for level,group in [('lt4',[r for r in items if r['raw_score']<4]),
                            ('ge4',[r for r in items if r['raw_score']>=4])]}
    results['cards_minus_solo_grade'] = change([r['B']['grade']-r['A']['grade'] for r in items])
    results['cards_minus_solo_gain'] = change([gain(r,'B','pre','solve')-gain(r,'A','pre','solve')
                                               for r in items])
    return results


def summary():
    audit = table('audit')
    panel = table('anchors')
    return dict(records=len(audit), levels=Counter(r['difficulty'] for r in audit),
                flags=Counter(x for r in audit for x in r['flags'].split('|') if x),
                anchors=len(panel), bands=Counter(r['anchor'] for r in panel),
                themes_approx=Counter(r['theme'] for r in panel),
                pilot=metrics(read('pilot')))


def main():
    ap = argparse.ArgumentParser(prog='kb.py difficulty')
    ap.add_argument('action', choices=['summary','anchors','audit','scale','pilot','contests'])
    ap.add_argument('--id', help='source_id 或试卷代号 T01 等')
    ap.add_argument('--theme', help='题面关键词粗分，非专家分类')
    ap.add_argument('--flag')
    ap.add_argument('--near', type=float)
    ap.add_argument('--questions', action='store_true')
    ap.add_argument('--limit', type=int, default=20)
    args = ap.parse_args()
    if args.action == 'summary':
        data = summary()
    elif args.action == 'contests':
        data = table('contests')
    else:
        if args.action == 'pilot':
            data = read('pilot')
        elif args.action == 'scale':
            panel = {r['source_id']:r for r in table('anchors')}
            data = [panel[i] for i in read('scale')]
        else:
            data = table(args.action)
        if args.id:
            data = [r for r in data if args.id in (r['source_id'],r.get('test'))]
        if args.theme or args.flag:
            if args.action == 'pilot':
                ap.error('pilot 请按 --id 查看。')
            data = [r for r in data if (not args.theme or r['theme']==args.theme)
                    and (not args.flag or args.flag in r['flags'].split('|'))]
        if args.near is not None:
            data.sort(key=lambda r: abs(float(r['raw_score'])-args.near))
        data = data[:max(0,args.limit)]
        if args.action in ('scale','anchors'):
            notes = read('notes')
            for r in data:
                if r['source_id'] in notes:
                    r['ai_teaching_note'] = notes[r['source_id']]
        if args.questions:
            qs = questions(r['source_id'] for r in data)
            for r in data:
                r['question'] = qs[r['source_id']]
        if args.action == 'pilot':
            data = dict(warning='AI 盲测原卷含错解，非题库标准证明。请同读 grade 和 review。', results=data)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
