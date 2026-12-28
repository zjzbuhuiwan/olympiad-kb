"""Train a small, inspectable seven-point calibrator; never edit source scores."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

from . import difficulty, paths

DATA = paths.RESEARCH / 'pricing'
COLD = '日本数学奥林匹克'
AP = '亚太地区数学奥林匹克'
SIX = ('CMO', 'IMO', '美国数学奥林匹克', '欧洲女子数学奥林匹克', '罗马尼亚大师杯')
SUBJECTS = 'AGNC'
BAD = {'dual_score', 'statement_missing', 'name_collision', 'holdout', 'text_collision'}
CUTOFF = 2021


def read_panel():
    with (DATA / 'panel.csv').open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def history(cutoff=CUTOFF):
    # Do not use anchor membership, anomaly-by-slot flags or peer statistics.
    if cutoff > CUTOFF:
        raise ValueError("训练年份超过封存线")
    return [r for r in difficulty.table('audit') if int(r['year']) <= cutoff
            and r['contest'] != COLD and not BAD.intersection(r['flags'].split('|'))]


def slot(r):
    return re.sub(r'(?:19|20)\d{2}', '*', r['source'], count=1)


def pool(rows):
    stats = defaultdict(list)
    for r in rows:
        stats[slot(r)].append(float(r['raw_score']))
    return {k: [len(v), round(mean(v), 6)] for k, v in sorted(stats.items())}


def prior(stats, key='', form='none', number=0):
    if key and key in stats and stats[key][0] >= 5:
        return stats[key][1], stats[key][0], 'same'
    if form == 'none':
        return None, 0, 'none'
    if form not in ('five', 'six') or not 1 <= number <= (5 if form == 'five' else 6):
        raise ValueError('请核对卷型与题号')
    events = [AP] if form == 'five' else SIX
    vals = [stats[f'{c}*第{number}题'] for c in events
            if f'{c}*第{number}题' in stats and stats[f'{c}*第{number}题'][0] >= 5]
    if not vals:
        return None, 0, 'none'
    return mean(v for n, v in vals), sum(n for n, v in vals), 'proxy'


def examples(part):
    lookup = {r['source_id']: r for r in difficulty.table('audit')
              if (part == 'D' and 2020 <= int(r['year']) <= 2021)
              or (part == 'T' and 2022 <= int(r['year']) <= 2024)}
    for p in read_panel():
        if p['code'][0] != part:
            continue
        r = lookup[p['id']]
        yield dict(p, paper=r['contest'] + r['year'], key=slot(r),
                   actual=float(r['raw_score']), first=float(p['first']),
                   form='five' if r['contest'] == COLD else 'none',
                   number=int(re.search(r'第(\d+)题', r['source'])[1]))


def correct(dev):
    # Partial pooling by subject. Sparse subjects fall back toward the overall bias.
    errors = [(r['subject'], r['first']-r['actual']) for r in dev]
    avg = mean(e for s, e in errors)
    out = {}
    for s in SUBJECTS:
        es = [e for t, e in errors if t == s]
        out[s] = round((sum(es)+12*avg)/(len(es)+12), 6)
    return out


def price(model, first, subject, key='', form='none', number=0):
    if subject not in tuple(SUBJECTS) or not 1 <= first <= 7:
        raise ValueError('学科用 A/G/N/C，初估应在 1 至 7 之间')
    base, n, mode = prior(model['stats'], key, form, number)
    content = max(1., min(7., first-model['bias'][subject]))
    w = model['w'] if base is not None else 0.
    value = content*(1-w) + (base or 0)*w
    return dict(first=first, corrected=round(content, 6), prior=base, n=n, mode=mode,
                weight_on_prior=w, value=round(value, 6), estimate=round(value, 1),
                review=base is None or mode == 'proxy' or abs(content-base) >= 1)


def fit_mix(dev, stats):
    # Out-of-paper subject corrections. Minimise SSE plus 4*(w-0.5)^2.
    num, den = 2., 4.
    for r in dev:
        offset = correct([t for t in dev if t['paper'] != r['paper']])[r['subject']]
        a = r['first']-offset
        b = prior(stats, r['key'])[0]
        if b is None:
            raise ValueError("校准卷缺少历史题位")
        num += (b-a)*(r['actual']-a)
        den += (b-a)**2
    return dict(bias=correct(dev), w=round(max(0., min(1., num/den)), 6))


def fit():
    dev = list(examples('D'))
    rows = history()
    learned = fit_mix(dev, pool(history(2019)))
    return dict(cutoff=CUTOFF, skipped_contest=COLD, n=len(rows),
                n_dev=len(dev), stats=pool(rows), **learned)


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def forecast(model, r):
    return price(model, r['first'], r['subject'], r['key'], r['form'], r['number'])


def metrics(rows, field):
    err = [r[field]-r['actual'] for r in rows]
    pairs = [(x[field]-y[field])*(x['actual']-y['actual']) for x, y in combinations(rows, 2)
             if x['paper'] == y['paper'] and abs(x['actual']-y['actual']) >= .5-1e-9]
    return dict(n=len(rows), mae=round(mean(map(abs, err)), 4), bias=round(mean(err), 4),
                within05=sum(abs(e) <= .5000001 for e in err),
                over1=sum(abs(e) > 1.0000001 for e in err), pairs=len(pairs),
                right=sum(p > 1e-9 for p in pairs), ties=sum(abs(p) <= 1e-9 for p in pairs))


def summary(rows):
    return {f: metrics(rows, f) for f in ('first', 'corrected', 'prior', 'value')}


def evaluate(model):
    records = [dict(r, **forecast(model, r)) for r in examples('T')]
    subsets = {'all': records, 'known': [r for r in records if r['mode'] == 'same'],
               'CMO': [r for r in records if r['key'].startswith('CMO')],
               'cold': [r for r in records if r['mode'] == 'proxy'],
               '3-4.5': [r for r in records if 3 <= r['actual'] <= 4.5]}
    for s in SUBJECTS:
        subsets[s] = [r for r in records if r['subject'] == s]
    return dict(scores={k: summary(v) for k, v in subsets.items()}, records=records)


def second_panel():
    with (DATA / 'second.csv').open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def features(first, subject, entry, finish, base):
    if (subject not in tuple(SUBJECTS) or not 1 <= first <= 7
            or entry not in (0, 1, 2) or finish not in (0, 1, 2)):
        raise ValueError('学科、初估或步骤分级无效')
    x = [1., first-4, entry-1, finish-1] + [int(subject == s) for s in SUBJECTS]
    if base is not None:
        x.extend([base-4, max(0., min(first-4, base-3.5))])
    return x


def ridge(x, y, center):
    # Positive diagonal penalty makes all pivots positive.
    d = len(center)
    scales = [2., 6., 12., 12., 9., 9., 9., 9., 6., 6.]
    aug = [[sum(a[i]*a[j] for a in x) + (scales[i] if i == j else 0)
            for j in range(d)] +
           [sum(a[i]*b for a, b in zip(x, y)) + scales[i]*center[i]] for i in range(d)]
    for i in range(d):
        pivot = aug[i][i]
        aug[i] = [v / pivot for v in aug[i]]
        for j in range(d):
            if j != i:
                aug[j] = [v - aug[j][i]*w for v, w in zip(aug[j], aug[i])]
    return [round(a[-1], 8) for a in aug]


def refine(m):
    # First holdout now belongs to development, except Japan. Keep V out.
    xf, xb, y = [], [], []
    for part, stats in [('D', pool(history(2019))), ('T', m['stats'])]:
        for r in examples(part):
            if r['form'] == 'five':
                continue
            fields = (r['first'], r['subject'], int(r['entry']), int(r['finish']))
            xf.append(features(*fields, None))
            xb.append(features(*fields, prior(stats, r['key'])[0]))
            y.append(r['actual']-4.)
    return dict(n=len(y), blind=ridge(xf, y, [0., 1.] + [0.]*6),
                known=ridge(xb, y, [0., .35] + [0.]*6 + [.65, 0.]))


def refined(params, first, subject, entry, finish, base=None):
    x = features(first, subject, entry, finish, base)
    coeff = params['blind' if base is None else 'known']
    return round(max(1., min(7., 4 + sum(a*b for a, b in zip(x, coeff)))), 6)


def second_test(m, params):
    src = {r['source_id']: r for r in difficulty.table('audit')}
    records = []
    for p in second_panel():
        s = src[p['id']]
        old = price(m, float(p['first']), p['subject'], slot(s))
        args = (old['first'], p['subject'], int(p['entry']), int(p['finish']))
        records.append({**p, **old, 'paper': s['contest'] + s['year'], 'key': slot(s),
                        'actual': float(s['raw_score']), 'blind': refined(params, *args),
                        'v2': refined(params, *args, old['prior'])})
    sets = {'all': records, 'CMO': [r for r in records if r['key'].startswith('CMO')],
            '3-4.5': [r for r in records if 3 <= r['actual'] <= 4.5],
            '5+': [r for r in records if r['actual'] >= 5]}
    return dict(scores={k: {**summary(v), **{f: metrics(v, f) for f in ('blind', 'v2')}}
                        for k, v in sets.items() if v}, records=records)


def load(name):
    return json.loads((DATA / name).read_text(encoding='utf8'))


def model():
    return load('model.json'), load('refit.json')


def assess(request, m, params):
    """One anonymous first judgment, optionally followed by revealed paper metadata."""
    required = {'id', 'subject', 'first', 'entry', 'finish', 'reason'}
    optional = {'key', 'form', 'number'}
    if (not isinstance(request, dict) or not required <= request.keys()
            or request.keys() - required - optional):
        raise ValueError('缺少字段或混入标签。必填 ' + ', '.join(sorted(required)))
    for k in ('id', 'reason', 'subject'):
        if not isinstance(request[k], str) or not request[k].strip():
            raise ValueError('缺少有效文本 ' + k)
    if type(request['first']) not in (int, float) or any(
            type(request.get(k, 0)) is not int for k in ('entry', 'finish', 'number')):
        raise ValueError('初分须为数字，步骤与题号须为整数')
    key, form, number = request.get('key', ''), request.get('form', 'none'), request.get('number', 0)
    if not isinstance(key, str) or key and key not in m['stats']:
        raise ValueError('未知历史题位。未收录赛事请省略 key')
    if form not in ('five', 'six', 'none') or (form == 'none' and number != 0):
        raise ValueError('卷型与题号须成对提供')
    if key and form != 'none':
        raise ValueError('同赛题位与跨赛卷型不能同时使用')
    args = (request['first'], request['subject'], request['entry'], request['finish'])
    old = price(m, *args[:2], key, form, number)
    alt = refined(params, *args, old['prior'])
    shadow = round(alt, 1)
    warnings = []
    if old['mode'] != 'same':
        warnings.append('无可靠同赛题位，人工复核')
    if old['prior'] is not None and abs(old['prior']-old['corrected']) >= 1:
        warnings.append('题位和内容相差至少一分')
    if abs(old['value']-alt) >= .5:
        warnings.append('两版校准分歧至少半分')
    if max(old['first'], alt) >= 5:
        warnings.append('检查高分尾部低估')
    return dict(**request, prediction=old['estimate'], shadow=shadow,
                provenance='AI_estimate_only', components=old, refit_value=alt,
                review_reasons=warnings)


def batch(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError('需要非空 JSON 数组')
    m, params = model()
    result = [assess(r, m, params) for r in rows]
    if len(set(r['id'] for r in result)) != len(result):
        raise ValueError('同一批内 id 不得重复')
    return dict(model=digest(m), secondary=digest(params), input_hash=digest(rows),
                output_hash=digest(result), rows=result)


def reference(subject, near, include_questions=False):
    if subject not in tuple(SUBJECTS) or not 1 <= near <= 7:
        raise ValueError('学科 A/G/N/C，难度 1–7')
    # Only the original calibration set, not test labels, for live estimation.
    options = [r for r in examples('D') if r['subject'] == subject]
    out = []
    for side, cond in [('lower', lambda v: v <= near), ('upper', lambda v: v > near)]:
        candidates = [r for r in options if cond(r['actual'])]
        if candidates:
            r = min(candidates, key=lambda t: (abs(near-t['actual']), t['code']))
            out.append(dict(side=side, **r))
    if include_questions and out:
        questions = difficulty.questions([r['id'] for r in out])
        for r in out:
            r['question'] = questions[r['id']]
    return out


def report():
    m, p = model()
    t, v = evaluate(m), second_test(m, p)
    both = t['records'] + v['records']
    groups = {'all': both, 'CMO': [r for r in both if r['key'].startswith('CMO')],
              '3-4.5': [r for r in both if 3 <= r['actual'] <= 4.5]}
    for s in SUBJECTS:
        groups[s] = [r for r in both if r['subject'] == s]
    return dict(development=m['n_dev'], history=m['n'], model_hash=digest(m),
                first_round=t['scores'], second_round=v['scores'],
                pooled_first_model={k: summary(rows) for k, rows in groups.items()},
                warning='T 已加入第二版开发，第二版只评 V。日本赛按亚太五题卷代理。')


def verify():
    m, params = model()
    if digest(fit()) != digest(m) or digest(refine(m)) != digest(params):
        raise ValueError('拟合参数与归档不一致')
    panel = read_panel() + second_panel()
    if len({r['id'] for r in panel}) != 120 or len(panel) != 120:
        raise ValueError('重复或缺少记录')
    src = {r['source_id']: r for r in difficulty.table('audit')}
    if set(r['id'] for r in panel if not r['code'].startswith('D')) & {
            r['source_id'] for r in history()}:
        raise ValueError('题位训练集与留出题重合')
    for r in panel:
        s = src[r['id']]
        if int(s['year']) > 2024 or BAD.intersection(s['flags'].split('|')) or not r['note']:
            raise ValueError('无效样本 ' + r['code'])
        features(float(r['first']), r['subject'], int(r['entry']), int(r['finish']), None)
    for prefix, count in [('D', 40), ('T', 43), ('V', 37)]:
        if [r['code'] for r in panel if r['code'][0] == prefix] != [
                f'{prefix}{i+1:02}' for i in range(count)]:
            raise ValueError('编号异常 ' + prefix)
    if load('results.json') != report():
        raise ValueError('报告与估分底稿不一致')
    return dict(ok=True, records=len(panel), trained=m['n'], refit=params['n'])


def main():
    parser = argparse.ArgumentParser(description='用已封存的 AI 判断估计数之谜七分制原分')
    sub = parser.add_subparsers(dest='cmd', required=True)
    for c in ['report', 'verify', 'fit', 'slots']:
        sub.add_parser(c)
    b = sub.add_parser('band', help='目标段筛选与局部分辨能力')
    b.add_argument('--predictions', type=Path)
    b.add_argument('--truth', type=Path)
    sub.add_parser('estimate').add_argument('input', type=Path)
    sub.add_parser('cases').add_argument('part', choices=('D', 'T', 'V'))
    a = sub.add_parser('anchors')
    a.add_argument('subject', choices=list(SUBJECTS))
    a.add_argument('near', type=float)
    a.add_argument('--questions', action='store_true')
    opt = parser.parse_args()
    try:
        if opt.cmd == 'band':
            from . import bands
            if bool(opt.predictions) != bool(opt.truth):
                raise ValueError('外部复核须同时给出预测文件和原分文件')
            if opt.predictions:
                out = bands.external(json.loads(opt.predictions.read_text(encoding='utf-8-sig')),
                                     json.loads(opt.truth.read_text(encoding='utf-8-sig')))
            else:
                out = bands.backtest(*model())
        elif opt.cmd == 'report':
            out = report()
        elif opt.cmd == 'verify':
            out = verify()
        elif opt.cmd == 'fit':
            m = fit()
            out = dict(model=m, refit=refine(m))
        elif opt.cmd == 'slots':
            out = model()[0]['stats']
        elif opt.cmd == 'estimate':
            out = batch(json.loads(opt.input.read_text(encoding='utf-8-sig')))
        elif opt.cmd == 'anchors':
            out = reference(opt.subject, opt.near, opt.questions)
        else:
            m, p = model()
            if opt.part == 'D':
                out = list(examples('D'))
            else:
                out = (evaluate(m) if opt.part == 'T' else second_test(m, p))['records']
    except (OSError, ValueError) as e:
        parser.error(str(e))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
