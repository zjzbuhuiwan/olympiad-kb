"""Route from observable work to a small exercise. No student records stored."""
import argparse
from fractions import Fraction
import json
from math import comb
import re

from . import ladder, organize, split

STEPS = ('entry', 'link', 'calc')
GENERATORS = ('F01', 'F06', 'F11', 'F14')
FOCUS = ('F07', 'F11', 'F12', 'F15')


def records():
    return ladder.read('bridge')


def lookup(fid):
    return {c['step']: c for c in records() if c['family'] == fid}


def key(fid):
    family = next(r for r in split.records() if r['id'] == fid)
    method = next(r for r in organize.records() if r['id'] == fid)
    return dict(family=fid, source_id=family['source_id'], problem=family['stem'],
                method=method['method'], checkpoints=lookup(fid),
                reference={k: family[k] for k in ('derivation','formula','calculation','answer')})


def diagnose(fid, entry='unknown', link='unknown', calc='unknown', other=False):
    family = key(fid)
    if other:
        return dict(action='review_other', message='先核对另解的等价关系和适用条件，不强制换回参考路径。')
    for step, status in zip(STEPS, (entry, link, calc)):
        if status not in ('pass', 'fail', 'unknown'):
            raise ValueError('检查状态应为 pass、fail 或 unknown')
        if status == 'pass':
            continue
        card = family['checkpoints'].get(step)
        if card is None:
            return dict(action='check_work', step=step,
                        message='请仅复算列式后的第一处数值分歧，不补讲已掌握的方法。')
        mode = 'probe' if status == 'unknown' else 'practice'
        return dict(action=mode, step=step, card=card['id'], question=card[mode])
    return dict(action='complete', message='本题所列检查点均已通过。')


def generate(fid, index):
    if fid not in GENERATORS or not 1 <= index <= 8:
        raise ValueError('变式仅支持 F01、F06、F11、F14 的 link，编号 1 至 8')
    if fid == 'F01':
        a, b, c = 1+index, 4+index, 2+index
        q = (f'次数至多二的多项式 $P$ 在 {a} 和 {b} 处为零，且 $P(0)={c}$。'
             f'求 $P({a+1})$，说明怎样确定比例常数。')
        result = Fraction(-2*c, a*b)
        solution = (f'写成 $P(x)=k(x-{a})(x-{b})$，代零得 $k={c}/{a*b}$，'
                    f'所以 $P({a+1})=-2k={result}$。')
    elif fid == 'F06':
        n = index+6
        total, difference = 2**(n-1), 2**(n//2)
        q = (f'和为 {n} 的正整数有序列有 {total} 个。已知交换不等首对能抵消逆序奇偶差。'
             '请算出没有抵消的净贡献，再求逆序数为偶数的序列个数。')
        result = (total+difference)//2
        solution = (r'相等首对删去后奇偶不变，单项贡献 1。故 $D_0=D_1=1$，'
                    r'$D_m=1+\sum_{j=1}^{\lfloor m/2\rfloor}D_{m-2j}=2D_{m-2}$（$m\ge2$，'
                    r'$m=2$ 直接验，其余相减）。'
                    f'所以 $D_{{{n}}}={difference}$，所求为 $({total}+{difference})/2={result}$。')
    elif fid == 'F11':
        p, t = [(5,2),(7,2),(11,3),(13,2),(17,4),(19,3),(23,5),(29,12)][index-1]
        special = (t*t+1) % p == 0
        count = 1 if special else p-1
        result = ((p-1)//2, count)
        q = (f'从 1 至 {p-1} 取两个不同的数构成无序对。模 {p}，比值和它的逆元算同一类，'
             f'比值类互为负的两个不同无序对禁止同选。分别只在 $-1$ 类和比值 {t} 所在类中选，'
             '各自最多选几对？请解释两个上界为何能达到。')
        solution = (f'$-1$ 类为互补对，负类 1 不存在，可取 {result[0]} 对。'
                    f'{t} 的平方模 {p} 余 {t*t%p}。'
                    + (f'因此该类与自身冲突，最多取 1 对，例如 $\\{{1,{t}\\}}$。' if special else
                       f'该类与自身不冲突。固定比值为 {t}，遍历非零分母不会重复，因比值不自逆，可全取 {count} 对。'))
    else:
        n, k = [(5,2),(6,3),(7,3),(7,4),(8,4),(8,5),(9,3),(9,5)][index-1]
        size, common, total = comb(n-1,k-1), comb(n-2,k-2), comb(n,k)
        q = (f'有 {n} 个社团，每个有 {size} 人，两两共有 {common} 人。'
             f'构造一个方案使每人恰好参加 {k} 个社团，说明总人数并核验两个条件。')
        result = total
        solution = (f'每个 {k} 元社团编号组配一人，共 {total} 人。固定一个或两个编号时，'
                    f'可选的其余编号组数分别为 $\\binom{{{n-1}}}{{{k-1}}}={size}$、'
                    f'$\\binom{{{n-2}}}{{{k-2}}}={common}$。')
    return dict(card=f'{fid}.link', index=index, question=q, solution=solution, result=str(result))


def check_claim(fid, text):
    """Check one explicitly stated checkpoint. This does not grade a proof."""
    s = re.sub(r'\s+', '', text).replace('−','-')
    if re.search(r'\d{50}', s):
        return dict(status='unresolved', label='数字过长，需单独核对')
    if fid == 'F07':
        found = re.findall(r'(?:2026=\(([012]{7})\)₃|三进制为([012]{7})(?=[，。；,;]|$))', s)
        values = {int(x or y, 3) for x, y in found}
        expected, label, step = 2026, '三进制按位还原', 'calc'
    elif fid == 'F11':
        found = re.findall(r'-1类(?:仅取|可取|有|取)(一|\d+(?:/[1-9]\d*)?)对', s)
        values = {Fraction(v.replace('一','1')) for v in found}
        expected, label, step = sum(i < 43-i for i in range(1,43)), '负一类可容纳对数', 'link'
    elif fid == 'F12':
        found = re.findall(r'xyz=(\d+/[1-9]\d*)(?=[，。；,;]|$)', s)
        values = {Fraction(v) for v in found}
        expected, label, step = Fraction(2,3)*Fraction(3,5)*Fraction(4,7), '三个分点比之积', 'calc'
    elif fid == 'F15':
        found = re.findall(r'(?:e₃=|v_3=)(?:[^，。；,;=]*=)?(\d+)(?=[，。；,;]|$)', s)
        values = set(map(int, found))
        def valuation(n):
            return sum(n//3**i for i in range(1, 7))
        expected = valuation(2026)-sum(valuation(n) for n in (714,628,684))
        label, step = '阶乘商中 3 的指数', 'calc'
    else:
        raise ValueError('该题没有自动数值检查')
    if len(values) != 1:
        return dict(status='unresolved', label=label)
    actual = values.pop()
    return dict(status='match' if actual == expected else 'conflict', label=label,
                actual=str(actual), expected=str(expected), card=None if actual == expected else f'{fid}.{step}')


def replay():
    rows = organize.observations()
    out = {}
    for fid in FOCUS:
        for arm in 'ABCDEF':
            r = rows[fid][arm]
            original = (r['first_line'], r['second_line']) if arm in 'AB' else (r['first'], r['second'])
            out[fid+'.'+arm] = check_claim(fid, '。'.join(x for x in original if x))
    return dict(counts={k: sum(v['status'] == k for v in out.values())
                        for k in ('match','conflict','unresolved')}, details=out, student_evidence=None)


def verify():
    cards = records()
    families = {r['id'] for r in organize.records()}
    expected = {f'{fid}.{k}' for fid in families for k in ('entry','link')}
    expected.update({'F07.calc','F12.calc','F15.calc'})
    if {r['id'] for r in cards} != expected or len(cards) != len(expected):
        raise ValueError('练习编号缺失或重复')
    questions = set()
    for r in cards:
        if (r['id'] != r['family']+'.'+r['step'] or r['annotation_origin'] != 'AI'
                or r['math_review'] != 'ai_self_check' or r['teaching_review'] != 'hypothesis'
                or r['student_evidence'] is not None):
            raise ValueError('母题映射或证据等级不符')
        for name in ('probe','criterion','practice','practice_key','transfer','transfer_key'):
            if not r[name].strip() or r[name].count('$') % 2:
                raise ValueError('空字段或公式定界符错误：'+r['id'])
        questions.update([r['practice'],r['transfer']])
    for fid in GENERATORS:
        for i in range(1,9):
            questions.add(generate(fid, i)['question'])
    if len(questions) != 2*len(cards)+32:
        raise ValueError('练习题面重复')
    conflicts = {k: v['card'] for k, v in replay()['details'].items() if v['status'] == 'conflict'}
    if conflicts != {'F07.C':'F07.calc', 'F11.C':'F11.link', 'F12.B':'F12.calc', 'F15.F':'F15.calc'}:
        raise ValueError('历史答卷回放不符，请复核原文及变更')
    return dict(ok=True, families=len(families), checkpoints=len(cards), pairs=len(cards),
                generated=32, distinct_questions=len(questions))


def worksheet(cards, stage, teacher=False):
    """Print only one stage. No family or method labels on student sheets."""
    lines = ['# '+('教师核对页' if teacher else '请写出关键理由，保留中间步骤')]
    for n, c in enumerate(cards, 1):
        lines.append(f"**{n}.** "+c[stage])
        if teacher:
            lines.append(c['id']+' · '+c[stage+'_key'])
    return '\n\n'.join(lines)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='cmd', required=True)
    ids = sorted(r['id'] for r in organize.records())
    for cmd in ('key','card','diagnose','generate','check'):
        p = sub.add_parser(cmd)
        choices = GENERATORS if cmd == 'generate' else FOCUS if cmd == 'check' else ids
        p.add_argument('family', type=str.upper, choices=choices)
        if cmd == 'card':
            p.add_argument('step', choices=STEPS)
            p.add_argument('stage', choices=['probe','practice','transfer'])
        elif cmd == 'diagnose':
            for step in STEPS:
                p.add_argument('--'+step, choices=['unknown','pass','fail'], default='unknown')
            p.add_argument('--other', action='store_true')
        elif cmd == 'generate':
            p.add_argument('index', type=int, choices=range(1,9))
            p.add_argument('--teacher', action='store_true')
        elif cmd == 'check':
            p.add_argument('claim', help='仅传单条无身份信息的断言，不对全文评分')
    p = sub.add_parser('sheet')
    p.add_argument('stage', choices=('practice','transfer'))
    p.add_argument('ids', nargs='+', choices=[r['id'] for r in records()])
    p.add_argument('--teacher', action='store_true')
    for cmd in ('verify','replay'):
        sub.add_parser(cmd)
    a = parser.parse_args()
    if a.cmd == 'sheet':
        by_id = {r['id']: r for r in records()}
        print(worksheet([by_id[i] for i in a.ids], a.stage, a.teacher))
        return
    if a.cmd == 'key':
        out = key(a.family)
    elif a.cmd == 'card':
        c = lookup(a.family).get(a.step)
        if not c:
            parser.error('本题未设专项计算练习')
        print(c[a.stage])
        return
    elif a.cmd == 'diagnose':
        out = diagnose(a.family, a.entry, a.link, a.calc, a.other)
    elif a.cmd == 'generate':
        out = generate(a.family, a.index)
        if not a.teacher:
            print(out['question'])
            return
    elif a.cmd == 'check':
        out = check_claim(a.family, a.claim)
    elif a.cmd == 'replay':
        out = replay()
    else:
        out = verify()
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
