"""Decision graphs and a descriptive check against two archived measurements."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from math import sqrt
from statistics import mean

from . import execution, ladder, organize, split


def data():
    return ladder.read('decisions')


def features(nodes):
    """Source is virtual. A join has all parents required, never OR."""
    depth, fan, closure = {}, Counter(), {}
    for i, node in enumerate(nodes, 1):
        parents = node['needs']
        if (not isinstance(parents, list) or
                any(type(j) is not int or not 0 < j < i for j in parents)
                or len(set(parents)) != len(parents)):
            raise ValueError('前置节点编号错误')
        ancestors = set().union(*(closure[j] for j in parents))
        if ancestors.intersection(parents):
            raise ValueError('有可传递删除的边')
        closure[i] = ancestors.union(parents)
        depth[i] = 1 + max((depth[j] for j in parents), default=0)
        fan.update(parents or [0])
    if not nodes or len(closure[len(nodes)]) != len(nodes)-1:
        raise ValueError('存在未通向终点的节点')
    branches = sum(d-1 for d in fan.values())
    joins = sum(max(len(n['needs'])-1, 0) for n in nodes)
    if branches != joins:
        raise ValueError('分出与汇合的边数不一致')
    risk_path, exposed = {}, set()
    for i, n in enumerate(nodes, 1):
        risk_path[i] = int(bool(n['contrast'])) + max((risk_path[j] for j in n['needs']), default=0)
        if any(nodes[j-1]['contrast'] for j in closure[i]):
            exposed.add(i)
    return dict(chain=max(risk_path.values()), blocked=len(exposed), size=len(nodes), depth=max(depth.values()),
                split_sites=sum(d > 1 for d in fan.values()),
                join_sites=sum(len(n['needs']) > 1 for n in nodes),
                extra=branches, choices=sum(bool(n['contrast']) for n in nodes),
                given=sum(n['supplied'] for n in nodes),
                resolved=sum(bool(n['contrast']) and n['supplied'] for n in nodes))


def eligible():
    skip = {r['source_code'] for r in split.records()}
    valid = [r for r in execution.records() if r['status'] == 'F' and r['code'] not in skip]
    return {r['code']: r for t in 'AGNC' for r in [x for x in valid if x['subject'] == t][:10]}


def verify():
    db = data()
    fingerprint = db.pop('sha256')
    if fingerprint != ladder.digest(json.dumps(db, sort_keys=True, ensure_ascii=False)):
        raise ValueError('标注或分析计划变化')
    if db['student_evidence'] is not None or db['annotation_origin'] != 'AI' or db['teaching_review'] != 'hypothesis':
        raise ValueError('证据等级错误')
    z = eligible()
    if len(z) != 40 or set(db['routes']) != set(z) | {r['id'] for r in organize.records()}:
        raise ValueError('来源题号变化')
    total = Counter()
    for code, r in db['routes'].items():
        if r['band'] not in ('B', 'T') or not r['tools'].strip():
            raise ValueError('工具标记异常')
        for node in r['nodes']:
            risk = node['contrast']
            if not node['goal'].strip() or (risk is not None and not risk.strip()) or type(node['supplied']) is not bool:
                raise ValueError('决策标注缺失')
        fs = features(r['nodes'])
        if bool(fs['given']) != code.startswith('F'):
            raise ValueError('提示标记错误')
        total.update(fs)
    return dict(ok=True, routes=len(db['routes']), nodes=total['size'], contrasts=total['choices'],
                sha256=fingerprint)


def observations():
    f = organize.compare(organize.observations())['by_family']
    z = eligible()
    subjects = {r['id']: r['subject'] for r in organize.records()}
    rows = []
    for code, route in data()['routes'].items():
        row = dict(code=code, band=route['band'], **features(route['nodes']))
        if code in z:
            old = z[code]
            row.update(subject=old['subject'], raw=old['raw'], route=old['route'],
                       gap=round(old['raw']-old['route'], 2), group=old['group'])
        else:
            old = f[code]
            row.update(subject=subjects[code], name=old['name'], after=old['construction'],
                       drop=old['organization'], stop=old['stop'], continued=old['continue'])
        rows.append(row)
    return rows


def ranks(values):
    counts = Counter(values)
    start, mid = 1, {}
    for v in sorted(counts):
        mid[v] = start + (counts[v]-1)/2
        start += counts[v]
    return [mid[v] for v in values]


def rho(rows, x, y, within=None):
    """Pearson correlation of midranks. Optional grouped centering after ranking."""
    def centered(key):
        v = ranks([r[key] for r in rows])
        groups = [r[within] if within else None for r in rows]
        avg = {g: mean(a for a, label in zip(v, groups) if label == g) for g in set(groups)}
        return [a-avg[g] for a, g in zip(v, groups)]
    a, b = centered(x), centered(y)
    norm = sqrt(sum(v*v for v in a)*sum(v*v for v in b))
    return round(sum(i*j for i, j in zip(a, b))/norm, 4) if norm else None


def describe(rows, x, y):
    one_out = [rho(rows[:i]+rows[i+1:], x, y) for i in range(len(rows))]
    valid = [v for v in one_out if v is not None]
    return dict(n=len(rows), x=x, y=y, rho=rho(rows, x, y),
                leave_one_range=[min(valid), max(valid)] if valid else None,
                centered_subject=rho(rows, x, y, 'subject'),
                centered_size=rho(rows, x, y, 'size'))


def group_table(rows, x, ys):
    out = []
    for value in sorted({r[x] for r in rows}):
        subset = [r for r in rows if r[x] == value]
        out.append(dict(value=value, n=len(subset), ids=[r['code'] for r in subset],
                        means={y: round(mean(r[y] for r in subset), 4) for y in ys}))
    return out


def summary(rows, is_f):
    x, y = ('resolved', 'drop') if is_f else ('choices', 'raw')
    fields = ['size', 'depth', 'split_sites', 'join_sites', 'extra', 'choices', 'chain', 'blocked']
    if is_f:
        fields.extend(['given', 'resolved'])
    targets = ['drop', 'name', 'after', 'stop', 'continued'] if is_f else ['raw', 'route', 'gap']
    return dict(primary=describe(rows, x, y), groups=group_table(rows, x, targets),
                rho={k: {j: rho(rows, k, j) for j in targets} for k in fields})


def sensitivity(rows, x, y, floor):
    """Range when any one count changes by one, keeping the graph size fixed."""
    values = []
    for i, row in enumerate(rows):
        for k in (row[x]-1, row[x]+1):
            if floor <= k <= row['size']:
                v = rho(rows[:i] + [dict(row, **{x: k})] + rows[i+1:], x, y)
                if v is not None:
                    values.append(v)
    return dict(n=len(values), minimum=min(values), maximum=max(values))


def errors(rows):
    """Exploratory leave-one-out check. Continuous outputs, no production fit."""
    out = {}
    for field in ('mean', 'size', 'depth', 'extra', 'choices', 'chain', 'blocked', 'route'):
        diffs = []
        for i, row in enumerate(rows):
            train = rows[:i]+rows[i+1:]
            pred = mean(r['raw'] for r in train)
            if field == 'route':
                pred = row['route']
            elif field != 'mean':
                center = mean(r[field] for r in train)
                numerator = sum((r[field]-center)*(r['raw']-pred) for r in train)
                denom = sum((r[field]-center)**2 for r in train)
                if denom:
                    pred += numerator/denom*(row[field]-center)
            diffs.append(abs(pred-row['raw']))
        out[field] = dict(mae=round(mean(diffs), 4), within03=sum(x <= .300000001 for x in diffs))
    return out



def report():
    rows = observations()
    f = [r for r in rows if r['code'][0] == 'F']
    z = [r for r in rows if r['code'][0] == 'Z']
    core = [r for r in f if r['code'] != 'F13']
    basic = [r for r in z if r['band'] == 'B']
    return dict(f15=summary(core, True), f16=summary(f, True),
                z_basic=summary(basic, False), z40=summary(z, False),
                exploratory=dict(
                    sensitivity=sensitivity(basic, 'choices', 'raw', 0),
                    errors_basic=errors(basic), errors_all=errors(z),
                    f_chains=describe(core, 'chain', 'drop'),
                    chains_two=group_table([r for r in basic if r['choices'] == 2], 'chain', ['raw', 'gap']),
                    exposure=describe(basic, 'blocked', 'raw')),
                basic_gap=describe(basic, 'choices', 'gap'),
                basic_by_subject={t: describe([r for r in basic if r['subject'] == t], 'choices', 'raw')
                                  for t in 'AGNC'},
                student_evidence=None, annotation_origin='AI',
                scope='F 为已见评分的提示对照，Z 为既有题目总难度。均非学生作答。')


def frontier(nodes, passed=(), failed=(), other=False):
    """Teacher marks independent evidence. Do not infer whether an omitted step is wrong."""
    yes, no = set(passed), set(failed)
    if yes & no or (yes | no) - set(range(1, len(nodes)+1)):
        raise ValueError('状态冲突或编号越界')
    if other:
        return dict(next='review', note='先独立核验另解，暂停按参考路线追问。')
    if len(nodes) in yes:
        return dict(next='review' if no else 'resume', note='复核完整性及标记是否一致。')
    needed = set()

    def visit(i):
        if i in yes or i in needed:
            return
        needed.add(i)
        for p in nodes[i-1]['needs']:
            visit(p)

    visit(len(nodes))
    if no - needed:
        return dict(next='review', note='已通过的后续环节跨过了已标错误，请复查证据。')
    ids = sorted(i for i in needed if set(nodes[i-1]['needs']) <= yes)
    return dict(next='teacher_check', ready=[dict(id=i, status='fail' if i in no else 'unknown',
                goal=nodes[i-1]['goal'], contrast=nodes[i-1]['contrast']) for i in ids],
                blocked=sorted(needed-set(ids)))


def show(code):
    route = data()['routes'][code]
    if code.startswith('F'):
        src = next(r for r in organize.records() if r['id'] == code)
        ref = {k: src[k] for k in ('stem', 'method', 'construction')}
    else:
        src = eligible()[code]
        ref = {k: src[k] for k in ('source_id', 'source', 'checkpoint')}
    return dict(code=code, ref=ref, band=route['band'], tools=route['tools'],
                nodes=[dict(id=i, **n) for i, n in enumerate(route['nodes'], 1)],
                measures=next(r for r in observations() if r['code'] == code))


def cover(m):
    """Certificate on 3m vertices, m even. In each block fix the last vertex."""
    if type(m) is not int or m < 2 or m > 100 or m % 2:
        raise ValueError('演示取 2 到 100 之间的偶数')
    triangles = []
    for g in range(3):
        for k in range(m):
            r = k % (m-1)
            pairs = [(m-1, r)] + [((r-j) % (m-1), (r+j) % (m-1)) for j in range(1, m//2)]
            for a, b in pairs:
                triangles.append([g*m+a, g*m+b, (g+1)%3*m+k])
    counts = Counter((min(u,v), max(u,v)) for a,b,c in triangles for u,v in [(a,b),(b,c),(c,a)])
    n = 3*m
    if (len(counts) != n*(n-1)//2 or any(a == b or a < 0 or b >= n for a,b in counts)
            or len(triangles) != n*m//2):
        raise ValueError('覆盖证书未通过')
    return dict(vertices=n, lower_bound=n*m//2, edges=len(counts),
                repeated=sum(k>1 for k in counts.values()), triangles=triangles)


def lab(arm):
    stem = '圆上有 12 个不同的点。每次选其中三个点组成一个三角形。至少要选多少个三角形，才能让每一条连接两点的线段都成为所选三角形的边？请证明最少性，并给出可核验的方案。'
    first = '试用计数给出下界。'
    second = '再设法构造。'
    if arm == 'pre':
        return '① 一条线段有几个端点？一个三角形有几个顶点？② 用 4 个人组成两对，每人恰用一次，列出全部不同分法。③ 用 2 个一组装 11 个球，至少需要几组？'
    if arm == 'transfer':
        return '有 18 支队，每场由 3 支不同的队共同参赛。每两支队至少要同场一次。至少开多少场？给出严格下界和逐场可生成的安排。'
    if arm in ('B', 'D'):
        first = '先固定一个点，算经过它的三角形至少有多少个，再汇总。'
    if arm in ('C', 'D'):
        second = '将点分成三组各四个，按循环顺序，让下一组的每个点与本组的两对分别组成三角形。'
    return stem+'\n'+first+second


def analyze(rows):
    """Anonymous aggregate per answer pattern. No individual identifiers."""
    fields = {'arm', 'n', 'pre', 'lower', 'build', 'transfer'}
    if not isinstance(rows, list):
        raise ValueError('需要匿名计数行数组')
    totals = {k: Counter() for k in 'ABCD'}
    for row in rows:
        if (not isinstance(row, dict) or set(row) != fields or row['arm'] not in totals
                or type(row['n']) is not int or row['n'] <= 0
                or any(type(row[k]) is not bool for k in ('pre','lower','build'))
                or (row['transfer'] is not None and type(row['transfer']) is not bool)):
            raise ValueError('请按文档提供各二值结果组合对应的人数')
        group = totals[row['arm']]
        n = row['n']
        group['all'] += n
        if not row['pre']:
            continue
        group['pre'] += n
        for k in ('lower', 'build'):
            group[k] += n*row[k]
        group['both'] += n*(row['lower'] and row['build'])
        group['followed'] += n*(row['transfer'] is not None)
        group['transfer'] += n*(row['transfer'] is True)
    def rates(c):
        out = {k: c[k] for k in ('all','pre','lower','build','both','followed','transfer')}
        for k in ('lower','build','both','transfer'):
            d = c['followed'] if k == 'transfer' else c['pre']
            out[k+'_rate'] = c[k]/d if d else None
        return out
    arms = {k: rates(v) for k,v in totals.items()}
    def delta(pairs, field):
        vals = [arms[a][field+'_rate'] for a in pairs]
        if None in vals:
            return None
        return round((vals[0]-vals[1]+vals[2]-vals[3])/2, 5)
    return dict(arms=arms, lower_hint_on_lower=delta('BADC','lower'),
                build_hint_on_build=delta('CADB','build'),
                note='只比较先修通过者。空组不补零，迁移仅以实际参加者为分母。')



def main():
    db = data()
    parser = argparse.ArgumentParser(prog='kb.py decisions', description='解题依赖、对照岔路与历史复查，教师用')
    sub = parser.add_subparsers(dest='cmd', required=True)
    for cmd in ('verify', 'plan', 'show', 'next', 'table', 'report', 'lab', 'cover', 'analyze'):
        p = sub.add_parser(cmd)
        if cmd == 'lab':
            p.add_argument('arm', choices=['pre', 'A', 'B', 'C', 'D', 'transfer'])
        if cmd == 'cover':
            p.add_argument('m', type=int, help='每组点数，取偶数，原题取4')
        if cmd == 'analyze':
            p.add_argument('file')
        if cmd in ('show', 'next'):
            p.add_argument('code', choices=db['routes'])
        if cmd == 'next':
            p.add_argument('--passed', type=int, nargs='+', default=[])
            p.add_argument('--failed', type=int, nargs='+', default=[])
            p.add_argument('--other', action='store_true')
        if cmd == 'table':
            p.add_argument('--basic', action='store_true')
    a = parser.parse_args()
    try:
        if a.cmd == 'lab':
            print(lab(a.arm))
            return
        if a.cmd == 'cover':
            out = cover(a.m)
        elif a.cmd == 'analyze':
            with open(a.file, encoding='utf-8-sig') as f:
                out = analyze(json.load(f))
        elif a.cmd == 'show':
            out = show(a.code)
        elif a.cmd == 'next':
            out = frontier(db['routes'][a.code]['nodes'], a.passed, a.failed, a.other)
        elif a.cmd == 'table':
            out = [r for r in observations() if not a.basic or r['band'] == 'B']
        elif a.cmd == 'plan':
            out = db['plan']
        else:
            out = verify() if a.cmd == 'verify' else report()
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
