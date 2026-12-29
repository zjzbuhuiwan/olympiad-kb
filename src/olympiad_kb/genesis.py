"""Question-first candidates, reference paths and alternative proofs."""
from __future__ import annotations

import argparse
from contextlib import closing
import json
import sqlite3

from . import decisions, execution, ladder, split

DOC = 'docs/genesis-259.md'
ALTERNATIVES = {
    'Z035': '前缀比例与分部求和，原库存档解法二',
    'Z038': '整数点惩罚因子与半整点距离相乘，原库解法二',
    'Z056': '尾段个数之差与线性插值',
    'Z071': '模特征根与等比数列，原库解法二',
    'Z086': '一串9使数码和线性增长，先压次数',
    'Z087': '直径作轴，坐标与正切比较',
}


def data():
    return ladder.read('genesis')


def samples():
    old = decisions.eligible()
    skip = set(old) | {r['source_code'] for r in split.records()}
    pool = [r for r in execution.records() if r['code'] not in skip and r['status'] == 'F']
    new = {r['code']: r for t in 'AGNC' for r in [x for x in pool if x['subject'] == t][:10]}
    return old, new


def question(code):
    old, new = samples()
    src = (old | new)[code]['source_id']
    path = execution.p.paths.SOURCES/'databases/shuzhimi.db'
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as con:
        return con.execute('SELECT question FROM questions WHERE source_id=?', (src,)).fetchone()[0]


def table():
    db = data()
    out = []
    for group, sample in zip(('review', 'trial'), samples()):
        for code, r in sorted(sample.items()):
            card = db[group][code]
            out.append(dict(code=code, source_id=r['source_id'], source=r['source'],
                            subject=r['subject'], sample=group, level=card['level'],
                            rank='DCJ'.index(card['level']), raw=r['raw'], route=r['route'],
                            gap=round(r['raw']-r['route'], 2), marks=card.get('marks'),
                            alternate=ALTERNATIVES.get(code)))
    return out


def show(code):
    db = data()
    row = next(r for r in table() if r['code'] == code)
    out = dict(row, question=question(code), **{k: v for k, v in db[row['sample']][code].items()
                                              if k not in row})
    if row['sample'] == 'trial':
        out['predictions'] = db['candidates'][code]
    if code in ('Z015', 'Z036'):
        out['also'] = ('逐个加人，数每一步被排除的人' if code == 'Z015'
                       else '原库解法二用模31的正负配对，另见 weights 15')
    if code == 'Z063':
        from . import titu
        out['teacher_feedback'] = titu.read('teacher-notes.json')['titu.q5.024']
    out.update(teacher_notes=DOC, student_evidence=None)
    return out


def weights(k):
    """Ascending primes, least collision-free residue, no backtracking."""
    if type(k) is not int or not 2 <= k <= 100:
        raise ValueError('演示范围为 2 至 100')
    known, steps = {1: 0}, []
    for p in range(2, k+1):
        if p in known:
            continue
        # All numbers with largest prime p, written as u*p**e.
        block = {}
        for u in known:
            x, e = u*p, 1
            while x <= k:
                block[x] = (u, e)
                x *= p
                e += 1
        for w in range(k):
            labels = {x: (known[u]+e*w) % k for x, (u, e) in block.items()}
            proposed = known | labels
            if len(set(proposed.values())) == len(proposed):
                known = proposed
                steps.append(dict(prime=p, weight=w, new=dict(sorted(labels.items()))))
                break
        else:
            return dict(k=k, found=False, steps=steps, failed_at=p,
                        note='当前贪心顺序无法继续，不能推出不存在。')
    return dict(k=k, found=True, steps=steps, labels=[known[x] for x in range(1, k+1)])


def hits(rows):
    return dict(n=len(rows), first=sum(r['marks'][0]=='E' for r in rows),
                either=sum('E' in r['marks'] for r in rows),
                partial_only=sum('P' in r['marks'] and 'E' not in r['marks'] for r in rows),
                neither=sum(r['marks']=='MM' for r in rows))


def summary(rows):
    rho = decisions.rho
    vals = [rho(rows[:i]+rows[i+1:], 'rank', 'raw') for i in range(len(rows))]
    return dict(n=len(rows), rank_raw=rho(rows, 'rank', 'raw'),
                rank_gap=rho(rows, 'rank', 'gap'),
                rank_raw_by_subject=rho(rows, 'rank', 'raw', 'subject'),
                leave_one_range=[min(vals), max(vals)],
                levels=decisions.group_table(rows, 'level', ['raw', 'route', 'gap']))


def report():
    rows = table()
    a,b = ([r for r in rows if r['sample']==s] for s in ('review','trial'))
    old = {r['code']: r for r in decisions.observations()}
    same = [dict(r, choices=old[r['code']]['choices']) for r in a
            if old[r['code']]['band']=='B' and old[r['code']]['choices']==2]
    matches = [dict(r, hit=int('E' in r['marks'])) for r in b]
    return dict(review=summary(a), trial=summary(b), same_two=summary(same),
                hits=hits(b), by_subject={t: hits([r for r in b if r['subject']==t]) for t in 'AGNC'},
                match_scores=decisions.group_table(matches, 'hit', ['raw','route']),
                alternate_review=ALTERNATIVES,
                scope='同一 AI 的内部路线比对，另解在揭卷后补全。无学生数据，不更新估分。',
                student_evidence=None)


def verify():
    db = data()
    expected = db.pop('digest')
    if ladder.digest(json.dumps(db, ensure_ascii=False, sort_keys=True)) != expected:
        raise ValueError('标注摘要变化')
    if db['student_evidence'] is not None or db['annotation_origin'] != 'AI' or db['teaching_review'] != 'hypothesis':
        raise ValueError('证据标记有误')
    old, new = samples()
    if (set(db['review']) != set(old) or set(db['trial']) != set(new)
            or set(db['candidates']) != set(new) or len(set(old) | set(new)) != 80):
        raise ValueError('抽样记录不符')
    lines = []
    for code in sorted(new):
        pred = db['candidates'][code]
        fields = [pred[k] for k in ('cue', 'first', 'second')]
        if not all(v.strip() for v in fields):
            raise ValueError('候选不完整')
        lines.append('|'.join([code]+fields)+'\n')
        entry = db['trial'][code]
        marks = entry['marks']
        if len(marks)!=2 or set(marks)-set('EPM') or not entry['audit'] or not entry['prompt']:
            raise ValueError('比对记录有误')
    if ladder.digest(''.join(lines)) != db['candidate_digest']:
        raise ValueError('题面候选批次变化')
    for card in list(db['trial'].values())+list(db['review'].values()):
        if card['level'] not in ('D','C','J') or not card['goal'] or not card['why']:
            raise ValueError('目标标注缺失')
    if any('E' in db['trial'][code]['marks'] for code in ALTERNATIVES):
        raise ValueError('另解重复计入')
    return dict(ok=True, review=len(old), trial=len(new), candidates=len(lines)*2, digest=expected)


# Additional comparisons suggested after the two batches were reviewed.
# These are descriptive teacher hypotheses, not features selected on a holdout.
BINARY = set('Z018 Z024 Z036 Z038 Z040 Z043 Z049 Z064'.split())
# The object under construction or classification is a whole function, infinite
# sequence, or subset(s) of an unbounded set without a finite size bound.
UNBOUNDED = set('Z009 Z030 Z036 Z040 Z043 Z047 Z065 Z086'.split())
BRIDGES = {
    'Z002': '集合闭包与周期整除',
    'Z009': '递推与不等式估计',
    'Z013': '询问编码与同余',
    'Z016': '多项式系数与模素数',
    'Z018': '数位与单调迭代',
    'Z021': '素因子与数列跨越',
    'Z022': '因子参数与级数估计',
    'Z024': '二次根式与整数范数',
    'Z032': '圆上弦覆盖转点对计数',
    'Z034': '换人图与整除',
    'Z036': '覆盖计数与素因子编码',
    'Z037': '位似接触与关联计数',
    'Z038': '多项式极值与格点约束',
    'Z040': '函数变换与有理数递降',
    'Z042': '路径配对与递归',
    'Z043': '无穷抽屉与同余',
    'Z048': '边染色与模运算',
    'Z049': '替换计数与倍数约束',
    'Z051': '等角多边形与单位根',
    'Z052': '余数集与多项式同余',
    'Z054': '前缀误差与圆周间隙',
    'Z057': '逆序与距离三角不等式',
    'Z059': '最大公约数与算几',
    'Z062': '平方差与线性方程',
    'Z063': '组合数与素因子进位',
    'Z064': '直线区域与二染色',
    'Z066': '角平分线与复向量',
    'Z071': '线性递推与同余',
    'Z075': '并集与线性依赖',
    'Z077': '点序与有向角求和',
    'Z078': '拼板与模二计数',
    'Z080': '整性与二次曲线递推',
    'Z083': '矩形分割与平面图计数',
    'Z086': '多项式与十进制进位',
}


# Narrower recoding: a second one of A, G, C, N does substantial work.
# The remaining bridges are within a subject or change just the presentation.
CROSS = set(BRIDGES) - set('Z009 Z032 Z042 Z057 Z078'.split())


def context():
    rows = [dict(r, binary=r['code'] in BINARY, unbounded=r['code'] in UNBOUNDED,
                 bridge=r['code'] in BRIDGES, cross=r['code'] in CROSS) for r in table()]
    out = {}
    for group in ('review','trial','all'):
        sub = [r for r in rows if group == 'all' or r['sample'] == group]
        out[group] = {k: decisions.group_table(sub, k, ['raw']) for k in ('binary','unbounded','bridge','cross')}
    out['bridge_notes'] = BRIDGES
    out['note'] = '阅分后按题型和所选路线补标，未控科目、先修及样本差异。无学生观测。'
    return out


def paper(arm):
    title = '2018 年东南第 4 题\n' if arm in 'CD' else ''
    prompt = ('证明存在正整数集的子集 A，使得对每个正整数 n，' if arm in 'BD'
              else '是否存在正整数集的子集 A，使得对每个正整数 n，')
    tail = '？请证明你的判断。' if arm in 'AC' else '。'
    return title+prompt+'在 n, 2n, …, 15n 中恰有一项属于 A'+tail



def main():
    db = data()
    parser = argparse.ArgumentParser(prog='kb.py genesis', description='从题面生成对象，question 仅输出题面')
    sub = parser.add_subparsers(dest='cmd', required=True)
    for cmd in ('question','show','report','table','weights','plan','verify','context','paper'):
        p = sub.add_parser(cmd)
        if cmd in ('question','show'):
            p.add_argument('code', choices=sorted(db['trial'] | db['review']))
        if cmd == 'paper':
            p.add_argument('arm', choices=list('ABCD'))
        if cmd == 'weights':
            p.add_argument('k', type=int)
    a = parser.parse_args()
    try:
        if a.cmd == 'paper':
            print(paper(a.arm))
            return
        if a.cmd == 'question':
            print(question(a.code))
            return
        if a.cmd == 'show':
            out = show(a.code)
        elif a.cmd == 'weights':
            out = weights(a.k)
        elif a.cmd == 'plan':
            out = db['plan']
        else:
            out = dict(report=report, table=table, verify=verify, context=context)[a.cmd]()
    except (ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
