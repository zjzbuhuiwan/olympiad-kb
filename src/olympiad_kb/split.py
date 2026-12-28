"""Matched four-version worksheets. Keep the second instruction hidden until hand-in."""
import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import mean

from . import execution, ladder, split_math

RULE = ('逐题写出关键理由和足以算出目标的具体式子，先停在无需再想方法、只剩数值运算的位置。'
        '递推须有初值、范围和终点，极值须有取到的理由。不能只复述原题或给出待解的方程组。'
        '可用等价方法。交卷后再读下一步要求，不得改写已交内容。')
STOP = '保留已交列式，到此结束。'
FINISH = '保留已交列式，另纸完成运算，写出关键中间值和最终整数或最简分数。'
ARMS = 'ABCD'


def records():
    return ladder.read('split')


def ordered(form):
    return sorted(records(), key=lambda r: r['order'][form-1])


def task(r, arm):
    return r['stem'] + (('\n提示：'+r['hint']) if arm in 'CD' else '')


def instruction(arm):
    return FINISH if arm in 'BD' else STOP


def paper(form, reveal=False):
    result = {'form': form, 'instructions': '仅在第一阶段交卷后分发。' if reveal else RULE, 'items': []}
    for n, r in enumerate(ordered(form), 1):
        arm = r['arms'][form-1]
        result['items'].append(dict(no=n, text=instruction(arm) if reveal else task(r, arm)))
    return result


def variants(r):
    return {arm: dict(first=task(r, arm), rule=RULE, second=instruction(arm)) for arm in ARMS}


def verify():
    rows = records()
    ref = {r['code']: r['source_id'] for r in execution.records() if r['status'] == 'F'}
    if len(rows) != 16 or len({r['stem'] for r in rows}) != 16:
        raise ValueError('题数或重复题面')
    for i, r in enumerate(rows, 1):
        if r['id'] != f'F{i:02}' or sorted(r['arms']) != list(ARMS) or len(r['order']) != 4:
            raise ValueError('分卷配置')
        if r['source_code'] is not None:
            if r['kind'] != 'adapted' or ref[r['source_code']] != r['source_id']:
                raise ValueError('题源不符')
        elif r['source_id'] is not None or r['kind'] != 'designed':
            raise ValueError('设计题来源')
        if (r['student_evidence'] is not None or r['teaching_review'] != 'hypothesis'
                or r['math_review'] != 'ai_self_check' or r['annotation_origin'] != 'AI'):
            raise ValueError('证据等级')
        if not all(r[k].strip() for k in ('stem','hint','formula','derivation','answer','calculation','pitfall')):
            raise ValueError('内容为空')
    for f in range(4):
        if sorted(r['order'][f] for r in rows) != list(range(1, 17)):
            raise ValueError('卷内题号')
        if Counter((r['subject'], r['arms'][f]) for r in rows) != Counter((s, a) for s in 'ACNG' for a in ARMS):
            raise ValueError('分科失衡')
    traces = split_math.traces()
    for r in rows:
        if any(v['answer'] != r['answer'] for v in traces[r['id']].values()):
            raise ValueError('参考计算不一致 '+r['id'])
    pilot()
    return dict(ok=True, families=len(rows), variants=4*len(rows), forms=4)


def template():
    return [dict(form=f, no=i, entry=None, setup=None, finish=None, reason=None, route='')
            for f in range(1, 5) for i in range(1, 17)]


def analyze(block):
    """One block contains four different respondents, each on one form."""
    if not isinstance(block, list) or len(block) != 64:
        raise ValueError('需一组四份完整记录，未作答也保留')
    index = {(f, n): (r['id'], r['arms'][f-1]) for f in range(1, 5)
             for n, r in enumerate(ordered(f), 1)}
    grouped = {}
    for row in block:
        key = row['form'], row['no']
        if any(type(i) is not int for i in key) or key not in index:
            raise ValueError('卷号、题号无效或重复')
        fid, arm = index.pop(key)
        entry, setup, finish, reason = (row[k] for k in ('entry','setup','finish','reason'))
        if type(entry) is not bool or type(setup) is not bool or setup > entry:
            raise ValueError(f'{key} 入口和列式状态不一致')
        if arm in 'AC' or not setup:
            if finish is not None or reason is not None:
                raise ValueError(f'{key} 无可判定的后续计算，应填 null')
        elif type(finish) is not bool or (finish and reason is not None) or (
                not finish and reason not in ('arithmetic','time','other','unknown')):
            raise ValueError(f'{key} 补齐完成状态和失误分类')
        if not isinstance(row['route'], str) or not row['route'].strip():
            raise ValueError(f'{key} 记录实际路线，未答填未答')
        grouped.setdefault(fid, {})[arm] = dict(row, arm=arm, family=fid)

    def summarize(families):
        rows = [r for fid in families for r in grouped[fid].values()]
        out = {}
        for arm in ARMS:
            part = [r for r in rows if r['arm'] == arm]
            eligible = [r for r in part if r['finish'] is not None]
            out[arm] = dict(n=len(part), entry=sum(r['entry'] for r in part),
                            setup=sum(r['setup'] for r in part), eligible=len(eligible),
                            success=sum(r['finish'] for r in eligible) if arm in 'BD'
                            else sum(r['setup'] for r in part),
                            losses=dict(Counter(r['reason'] for r in eligible if not r['finish'])))
        def delta(k):
            return mean((g['C'][k]+g['D'][k]-g['A'][k]-g['B'][k])/2
                        for g in (grouped[fid] for fid in families))
        return dict(arms=out, hint_entry=delta('entry'), hint_setup=delta('setup'),
                    loss_no_hint=(out['A']['success']-out['B']['success'])/len(families),
                    loss_hint=(out['C']['success']-out['D']['success'])/len(families))

    return dict(core=summarize(sorted(set(grouped)-{'F13'})),
                all16=summarize(sorted(grouped)), by_family=grouped)


def estimates(by_family):
    def summarize(items):
        def profile(values):
            return dict(mean=round(mean(values), 4), positive=sum(x > 0 for x in values),
                        negative=sum(x < 0 for x in values), zero=sum(x == 0 for x in values))
        return {k: profile([z[k] for z in items]) for k in items[0]}

    table = {}
    for fid, group in sorted(by_family.items()):
        a, b, c, d = [round(10*group[k]['initial']) for k in ARMS]
        db = round(10*group['B']['final'])-b
        dd = round(10*group['D']['final'])-d
        table[fid] = dict(hint_drop=(a+b-c-d)/20, calculation=(db+dd)/20,
                          without_hint=db/10, with_hint=dd/10, interaction=(dd-db)/10,
                          same_task_gap=(abs(a-b)+abs(c-d))/20)
    return dict(core=summarize([v for k, v in table.items() if k != 'F13']),
                all16=summarize(list(table.values())), by_family=table)


def sheet(form, reveal):
    d = paper(form, reveal)
    return d['instructions']+'\n\n'+'\n\n'.join(
        f"{v['no']:02d} {v['text']}" for v in d['items'])+'\n'


def pilot():
    study = ladder.read('split-pilot')
    if study['student_evidence'] is not None or study['annotation_origin'] != 'AI':
        raise ValueError('试评证据等级')
    block = study['rows']
    texts = dict(plan=study['plan'])
    for f in range(1, 5):
        rows = sorted((r for r in block if r['form'] == f), key=lambda r: r['no'])
        texts[f'first{f}'] = sheet(f, False)
        texts[f'second{f}'] = sheet(f, True)
        texts[f'ans{f}'] = ''.join(r['first_line']+'\n' for r in rows)
        texts[f'end{f}'] = ''.join(r['second_line']+'\n' for r in rows if r['second_line'])
        for r in rows:
            if r['route'] != r['first_line'].split(' ', 2)[2]:
                raise ValueError('首答与路线不一致')
            if int(r['first_line'].split()[0]) != r['no'] or float(r['first_line'].split()[1]) != r['initial']:
                raise ValueError('首估与原始记录不一致')
            required = ordered(f)[r['no']-1]['arms'][f-1] in 'BD'
            if bool(r['second_line']) != required:
                raise ValueError('续答任务不符')
            if required and (int(r['second_line'].split()[0]) != r['no'] or
                             float(r['second_line'].split()[1]) != r['final']):
                raise ValueError('终估与原始记录不一致')
            if not required and r['initial'] != r['final']:
                raise ValueError('停止题改分')
    if study['sha256'] != {k: ladder.digest(v) for k, v in texts.items()}:
        raise ValueError('分卷或交卷记录发生变更')
    result = analyze(block)
    return dict(ratings=estimates(result['by_family']), grading={k: result[k] for k in ('core','all16')},
                annotation_origin='AI', student_evidence=None)


def main():
    parser = argparse.ArgumentParser()
    cmds = parser.add_subparsers(dest='cmd', required=True)
    for name in ('paper', 'reveal'):
        sub = cmds.add_parser(name)
        sub.add_argument('form', type=int, choices=range(1, 5))
        sub.add_argument('--text', action='store_true')
    for name in ('key', 'variants'):
        cmds.add_parser(name).add_argument('id', type=str.upper, choices=[r['id'] for r in records()])
    for name in ('verify','report','template','pilot'):
        cmds.add_parser(name)
    cmds.add_parser('analyze').add_argument('file', type=Path)
    args = parser.parse_args()
    if args.cmd == 'pilot':
        out = pilot()
    elif args.cmd in ('paper','reveal'):
        if args.text:
            print(sheet(args.form, args.cmd == 'reveal'), end='')
            return
        out = paper(args.form, args.cmd == 'reveal')
    elif args.cmd in ('key','variants'):
        item = next(r for r in records() if r['id'] == args.id)
        out = variants(item) if args.cmd == 'variants' else item
    elif args.cmd == 'template':
        out = template()
    elif args.cmd == 'analyze':
        try:
            out = analyze(json.loads(args.file.read_text(encoding='utf-8-sig')))
        except (KeyError, TypeError, ValueError, OSError) as exc:
            parser.error(str(exc))
    elif args.cmd == 'report':
        out = dict(checks=verify(), traces=split_math.traces(), student_evidence=None)
    else:
        out = verify()
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
