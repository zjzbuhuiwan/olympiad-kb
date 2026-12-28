"""Selection and local resolution on locked predictions. No fitting or rescaling."""
from itertools import combinations
from statistics import mean


def share(x, n):
    return round(x/n, 5) if n else None


def resolution(rows, field, lo, hi):
    """Pair only within one paper; bounds apply to the archived gap."""
    n = right = ties = 0
    for a, b in combinations(rows, 2):
        if a['paper'] != b['paper']:
            continue
        gap = round(a['actual']-b['actual'], 8)
        if not lo <= abs(gap) <= hi:
            continue
        n += 1
        sign = (a[field]-b[field])*gap
        right += sign > 0
        ties += sign == 0
    return dict(pairs=n, correct=right, tied=ties, reversed=n-right-ties,
                correct_share=share(right, n))


def score(rows, field='value'):
    def inside(x):
        return 3 <= x <= 4.5

    core = [r for r in rows if inside(r['actual'])]
    fine = [r for r in rows if 2.5 <= r['actual'] <= 4.5]
    picked = [r for r in rows if inside(r[field])]
    missed = [r['code'] for r in core if not inside(r[field])]
    low = [r['code'] for r in picked if r['actual'] < 3]
    high = [r['code'] for r in picked if r['actual'] > 4.5]
    tail = [r for r in rows if r['actual'] >= 5.5]
    leaks = [r['code'] for r in tail if inside(r[field])]
    hits = len(core)-len(missed)
    err = [abs(r[field]-r['actual']) for r in core]
    close = sum(e <= .30000001 for e in err)
    return dict(n=len(rows), core=dict(actual=len(core), within03=close,
                within03_share=share(close, len(core)), mae=round(mean(err), 5) if err else None),
                selection=dict(selected=len(picked), hits=hits, precision=share(hits, len(picked)),
                               recall=share(hits, len(core)), missed=missed,
                               below=low, above=high),
                fine=dict(actual=len(fine), exact03=resolution(fine, field, .3, .3),
                          gap03_to_05=resolution(fine, field, .3, .5),
                          gap_ge03=resolution(fine, field, .3, 2.)),
                tail=dict(actual=len(tail), entered_core=leaks,
                          leakage=share(len(leaks), len(tail))))


def backtest(model, params):
    from . import pricing
    t = pricing.evaluate(model)['records']
    v = pricing.second_test(model, params)['records']
    return {subset: {field: score(rows, field) for field in
                     ('first', 'corrected', 'prior', 'value', 'estimate')}
            for subset, rows in [('all', t+v), ('T', t), ('V', v)]}


def external(packet, key):
    """Match one frozen pricing estimate packet to a complete ID-keyed answer list."""
    from . import pricing
    if not isinstance(packet, dict) or not isinstance(packet.get('rows'), list) or not packet['rows']:
        raise ValueError('需要完整的估分输出')
    inputs = []
    for r in packet['rows']:
        if not isinstance(r, dict):
            raise ValueError('预测行无效')
        inputs.append({k: r[k] for k in ('id', 'subject', 'first', 'entry', 'finish',
                                         'reason', 'key', 'form', 'number') if k in r})
    if pricing.batch(inputs) != packet:
        raise ValueError('预测文件与当前冻结参数的复算结果不符')
    if not isinstance(key, list) or len(key) != len(inputs):
        raise ValueError('原分表应逐题对应，不能静默遗漏')
    actual = {}
    for k in key:
        if (not isinstance(k, dict) or set(k) != {'id', 'paper', 'actual'}
                or not all(isinstance(k[i], str) and k[i].strip() for i in ('paper', 'id'))
                or k['id'] in actual or type(k['actual']) not in (float, int)
                or not 1 <= k['actual'] <= 7):
            raise ValueError('请检查题号、卷名、原分和重复记录')
        actual[k['id']] = k
    if set(actual) != {r['id'] for r in inputs}:
        raise ValueError('原分与预测的题号集合不符')
    rows = [dict(**actual[r['id']], code=r['id'], first=r['first'],
                 corrected=r['components']['corrected'], value=r['components']['value'],
                 estimate=r['prediction'], prior=r['components']['prior'],
                 v2=r['refit_value']) for r in packet['rows']]

    def compare(group):
        result = {f: score(group, f) for f in ('first', 'corrected', 'value', 'estimate', 'v2')}
        result['prior'] = score(group, 'prior') if all(r['prior'] is not None for r in group) else None
        return result

    return dict(output_hash=packet['output_hash'], all=compare(rows),
                papers={p: compare([r for r in rows if r['paper'] == p])
                        for p in sorted({r['paper'] for r in rows})})
