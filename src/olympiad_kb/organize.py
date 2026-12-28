"""Three levels of help crossed with two endpoints. Observations are AI estimates."""
import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median

from . import ladder, split

ARMS = 'ABCDEF'


def records():
    base = {r['id']: r for r in split.records()}
    return [dict(r, subject=base[r['id']]['subject'], stem=base[r['id']]['stem'])
            for r in ladder.read('organize')]


def task(r, arm):
    text = r['stem']
    if arm in 'CDEF':
        text += '\n提示：'+r['method']+'。'
    if arm in 'EF':
        text += r['construction']
    return text


def assignment(form, pilot=False):
    rows = records()
    if pilot:
        return [(r, r['arms'][form-1]) for r in sorted(rows, key=lambda t: t['order'][form-1])]
    # Assign distinct rotations to the four items in each subject.
    offsets = [0, 1, 3, 4, 2, 5, 1, 2, 4, 3, 5, 0, 1, 4, 0, 3]
    items = [(r, ARMS[(form-1+k) % 6]) for r, k in zip(rows, offsets)]
    return sorted(items, key=lambda pair: ladder.digest('255/'+str(form)+'/'+pair[0]['id']))


def sheet(form, reveal, pilot=False):
    head = '仅在第一阶段交卷后分发。' if reveal else split.RULE
    lines = [head]
    for num, (r, arm) in enumerate(assignment(form, pilot), 1):
        text = (split.FINISH if arm in 'BDF' else split.STOP) if reveal else task(r, arm)
        lines.append(f'{num:02d} {text}')
    return '\n\n'.join(lines)+'\n'


def variants(row):
    return {arm: dict(first=task(row, arm), rule=split.RULE,
                      second=split.FINISH if arm in 'BDF' else split.STOP) for arm in ARMS}


def compare(rows):
    def summary(subset):
        def describe(xs):
            return dict(mean=round(mean(xs), 4), median=round(median(xs), 4),
                        positive=sum(v > 0 for v in xs), zero=xs.count(0),
                        negative=sum(v < 0 for v in xs), at_least_03=sum(v >= .3 for v in xs))
        return dict(n=len(subset), both_positive=sum(v['stop'] > 0 and v['continue'] > 0 for v in subset),
                    measures={key: describe([r[key] for r in subset]) for key in subset[0]})

    data = {}
    for fid, responses in sorted(rows.items()):
        a, b, c, d, e, f = [round(10*responses[k]['initial']) for k in ARMS]
        data[fid] = {'historical': (a+b)/20, 'name': (c+d)/20, 'construction': (e+f)/20,
                     'name_drop': (a+b-c-d)/20, 'organization': (c+d-e-f)/20,
                     'stop': (c-e)/10, 'continue': (d-f)/10,
                     'disagreement': (abs(c-d)+abs(e-f))/20,
                     'calc_name': (round(10*responses['D']['final'])-d)/10,
                     'calc_construction': (round(10*responses['F']['final'])-f)/10}
    return dict(core=summary([v for k, v in data.items() if k != 'F13']),
                all16=summary(list(data.values())), by_family=data)


def observations():
    archive = split.analyze(ladder.read('split-pilot')['rows'])['by_family']
    replies = {fid: {k: v[k] for k in 'AB'} for fid, v in archive.items()}
    data = ladder.read('organize-pilot')
    if (data['student_evidence'] is not None or data['annotation_origin'] != 'AI'
            or data['teaching_review'] != 'hypothesis' or data['math_review'] != 'ai_reviewed_with_notes'):
        raise ValueError('试评证据等级')
    keys = ('method','construction','first','remaining','prompt')
    texts = dict(plan=data['plan'], hints=''.join('|'.join(r[k] for k in keys)+'\n' for r in records()))
    if len(data['rows']) != 64:
        raise ValueError('应有 64 份同期作答')
    for form in range(1, 5):
        rows = sorted([r for r in data['rows'] if r['form'] == form], key=lambda r: r['no'])
        if [r['no'] for r in rows] != list(range(1, 17)):
            raise ValueError('试评卷内编号')
        texts[f'first{form}'] = sheet(form, False, True)
        texts[f'second{form}'] = sheet(form, True, True)
        texts[f'ans{form}'] = ''.join(r['first']+'\n' for r in rows)
        texts[f'end{form}'] = ''.join(r['second']+'\n' for r in rows if r['second'])
        for r, (target, arm) in zip(rows, assignment(form, True)):
            if r['id'] != target['id'] or r['arm'] != arm or arm in replies[r['id']]:
                raise ValueError('作答版本错配')
            if (bool(r['second']) != (arm in 'DF') or
                    (type(r['terminal_ok']) is bool) != bool(r['second'])):
                raise ValueError('续答任务错配')
            if (r['issue'] not in (None, 'organization', 'early_arithmetic', 'late_arithmetic')
                    or type(r['valid_entry']) is not bool or type(r['method_used']) is not bool):
                raise ValueError('复核字段异常')
            values = []
            for line in [r['first'], r['second'] or r['first']]:
                i, value, answer = line.split(maxsplit=2)
                if int(i) != r['no'] or not 0 < float(value) <= 7 or not answer:
                    raise ValueError('交卷内容异常')
                values.append(float(value))
            replies[r['id']][arm] = dict(r, initial=values[0], final=values[1])
    if data['sha256'] != {k: ladder.digest(v) for k, v in texts.items()}:
        raise ValueError('题目或作答发生变更')
    return replies


def report():
    replies = observations()
    out = compare(replies)
    for group, ids in [('core', sorted(set(replies)-{'F13'})), ('all16', sorted(replies))]:
        rates = {}
        for key in ('CD','EF'):
            rows = [replies[i][a] for i in ids for a in key]
            rates[key] = dict(n=len(rows), method_used=sum(r['method_used'] for r in rows),
                              entry=sum(r['valid_entry'] for r in rows),
                              ready=sum(r['issue'] in (None, 'late_arithmetic') for r in rows),
                              issues=dict(Counter(r['issue'] for r in rows if r['issue'])),
                              continued=sum(bool(r['second']) for r in rows),
                              terminal_correct=sum(r['terminal_ok'] is True for r in rows))
        out[group]['audit'] = rates
    out['sensitivity'] = check_sensitivity(replies, out['by_family'])
    out.update(student_evidence=None, annotation_origin='AI', historical_arms='AB')
    return out


def verify():
    rows = records()
    if [r['id'] for r in rows] != [r['id'] for r in split.records()]:
        raise ValueError('母题错配')
    for r in rows:
        if (sorted(r['arms']) != list('CDEF') or len(r['order']) != 4
                or r['student_evidence'] is not None or r['annotation_origin'] != 'AI'
                or r['math_review'] != 'ai_self_check' or r['teaching_review'] != 'hypothesis'):
            raise ValueError('分卷或证据等级不符')
    assigned = Counter()
    for f in range(1, 7):
        pairs = assignment(f)
        if sum(a in 'BDF' for _, a in pairs) != 8:
            raise ValueError('续算题数')
        assigned.update((r['id'], a) for r, a in pairs)
        if f <= 4:
            if sorted(r['order'][f-1] for r in rows) != list(range(1, 17)):
                raise ValueError('卷内题号')
            if Counter((r['subject'], a) for r, a in assignment(f, True)) != Counter(
                    (t, k) for t in 'ACNG' for k in 'CDEF'):
                raise ValueError('试评分科失衡')
    if len(assigned) != 96 or max(assigned.values()) != 1:
        raise ValueError('六版覆盖不足')
    observations()
    return dict(ok=True, families=16, variants=96, reused=32, new=64, new_continued=32)


def check_sensitivity(replies, table):
    core = {k: v for k, v in table.items() if k != 'F13'}
    band = [v['organization'] for v in core.values() if 3 <= v['historical'] <= 4.5]
    matched = [v['organization'] for k, v in core.items()
               if all(replies[k][a]['method_used'] for a in 'CDEF')]
    leave_out = {}
    for form in range(1, 5):
        differences = []
        for k in core:
            g = replies[k]

            def score(group):
                return mean(g[a]['initial'] for a in group if g[a]['form'] != form)

            differences.append(score('CD')-score('EF'))
        leave_out[str(form)] = round(mean(differences), 4)

    def detail(xs):
        return dict(n=len(xs), mean=round(mean(xs), 4), at_least_03=sum(x >= .3 for x in xs)) if xs else None

    return dict(drop_form=leave_out, historical_band=detail(band), same_method=detail(matched))


def key(fid):
    row = next(r for r in records() if r['id'] == fid)
    src = next(r for r in split.records() if r['id'] == fid)
    return dict({k: v for k, v in row.items() if k not in ('order','arms')},
                reference={k: src[k] for k in ('derivation','formula','calculation','answer','pitfall')},
                replies=observations()[fid], result=report()['by_family'][fid])


def classroom(fid, stage):
    """Each call emits a single card, so later help stays concealed."""
    row = next(r for r in records() if r['id'] == fid)
    if stage == 'method':
        return ('请用一般的数学语言说明下列方法可以在什么条件下使用，并举一个与试题无关的小例子。'
                '\n\n'+row['method']+'\n')
    if stage == 'name':
        return task(row, 'C')+'\n\n请尝试用提示的方法完成。如使用了其他方法，请注明。'+split.RULE+'\n'
    if stage in ('wait','bridge'):
        help_text = row['construction'] if stage == 'bridge' else ''
        return '保留首答，另纸继续。'+help_text+'写出新的关键关系及其理由。若未能推进，请写明卡在哪里。\n'
    return '保留前面的作答。'+row['prompt']+'\n'


def classroom_report(rows):
    """One anonymous record per response. Never imports student data into the archive."""
    known_ids = {r['id'] for r in records()}
    groups = {}
    fields = {'id','known','before','arm','after'}
    if not isinstance(rows, list) or not rows:
        raise ValueError('需要非空匿名记录数组')
    for r in rows:
        if (not isinstance(r, dict) or set(r) != fields or r['id'] not in known_ids
                or type(r['known']) is not bool or type(r['before']) is not int
                or r['before'] not in range(5)):
            raise ValueError('核对题号、先修检查、首答等级和匿名字段')
        if r['before'] >= 3:
            if r['arm'] is not None or r['after'] is not None:
                raise ValueError('首答成功者无需追加干预')
        elif (r['arm'] not in ('wait', 'bridge') or
              (r['after'] is not None and (type(r['after']) is not int or r['after'] not in range(5)))):
            raise ValueError('核对二次提示分组与等级')
        groups.setdefault(r['id'], []).append(r)
    out = {}
    for fid, group in groups.items():
        eligible = [r for r in group if r['known']]
        success = sum(r['before'] == 3 for r in eligible)
        info = dict(n=len(group), qualified=len(eligible), ready=success,
                    gap=(len(eligible)-success)/len(eligible) if eligible else None,
                    before_counts={str(i): sum(r['before'] == i for r in eligible) for i in range(5)})
        for arm in ('wait','bridge'):
            part = [r for r in eligible if r['arm'] == arm]
            num = sum(r['after'] == 3 for r in part)
            missing = sum(r['after'] is None for r in part)
            info[arm] = dict(n=len(part), success=num, alternative=sum(r['after'] == 4 for r in part), missing=missing,
                             rate=num/len(part) if part and not missing else None)
        x, y = info['bridge']['rate'], info['wait']['rate']
        info['extra_recovery'] = x-y if None not in (x, y) else None
        out[fid] = info
    return out


def main():
    p = argparse.ArgumentParser()
    cmds = p.add_subparsers(dest='command', required=True)
    for cmd in ('paper','reveal'):
        c = cmds.add_parser(cmd)
        c.add_argument('form', type=int, choices=range(1, 7))
        c.add_argument('--pilot', action='store_true', help='重放本次四份新卷，卷号为1至4')
    for cmd in ('variants','key','card'):
        c = cmds.add_parser(cmd)
        c.add_argument('id', type=str.upper, choices=[r['id'] for r in records()])
        if cmd == 'card':
            c.add_argument('stage', choices=('method','name','wait','bridge','prompt'))
    cmds.add_parser('classroom').add_argument('file', type=Path)
    cmds.add_parser('verify')
    cmds.add_parser('report')
    a = p.parse_args()
    if a.command in ('paper','reveal'):
        if a.pilot and a.form > 4:
            p.error('历史试评只有四份新卷')
        print(sheet(a.form, a.command == 'reveal', a.pilot), end='')
        return
    if a.command == 'card':
        print(classroom(a.id, a.stage), end='')
        return
    if a.command == 'report':
        result = report()
    elif a.command == 'verify':
        result = verify()
    elif a.command == 'variants':
        result = variants(next(r for r in records() if r['id'] == a.id))
    elif a.command == 'key':
        result = key(a.id)
    else:
        try:
            result = classroom_report(json.loads(a.file.read_text(encoding='utf-8-sig')))
        except (TypeError, ValueError, OSError) as exc:
            p.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
