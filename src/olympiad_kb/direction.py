"""Z036 four-form pilot. Replay recorded judgments, never compute a solution."""
import argparse
import json

from . import genesis, ladder

ARMS = 'ABCD'
MANUAL = '仅限独立手算，禁止使用计算器、编程、脚本、CAS、程序枚举或模拟，禁止任何编程验证，验算也只准手算。不得委托代算。'


def data():
    return ladder.read('direction-pilot')


def prompt(arm, stage=1):
    protocol = data()['protocol']
    if stage == 2:
        return protocol['second']
    return MANUAL + protocol['first'] + '\n\n' + genesis.paper(arm)


def verify(db=None):
    db = data() if db is None else db
    rows = db['arms']
    if (db['case'] != 'Z036' or db['source_id'] != '加试:567'
            or db['student_evidence'] is not None or db['annotation_origin'] != 'ai_blind_pilot'
            or set(rows) != set(ARMS)):
        raise ValueError('题目、分组或证据类别异常')
    if ('禁止使用任何工具' not in db['protocol']['first']
            or '编程验证' not in db['protocol']['second']):
        raise ValueError('缺少禁令')
    for arm in ARMS:
        r = rows[arm]
        if (ladder.digest(genesis.paper(arm)) != r['paper_sha256']
                or r['second']['manual'] is not True
                or r['math_review']['status'] != 'accepted_manual'
                or not r['math_review']['note'] or len(r['routes']) != 2
                or not set(r['routes']) <= {'模15配权', '模31配对'}):
            raise ValueError('题面、手算声明或复核记录异常 ' + arm)
    for key in ('first', 'second'):
        lines = ''.join(json.dumps(rows[a][key], ensure_ascii=False, separators=(',', ':'))
                        + '\n' for a in ARMS)
        if ladder.digest(lines) != db['reply_sha256'][key]:
            raise ValueError('原始记录摘要异常 ' + key)
    return dict(case='Z036', forms=len(rows), student_evidence=None,
                scope='仅核对记录一致性，不验证数学或监控工具使用。')


def contrasts(scores):
    a, b, c, d = (round(s * 10) for s in scores)
    return dict(source_open=(c-a)/10, source_given=(d-b)/10,
                given_anonymous=(b-a)/10, given_named=(d-c)/10,
                source_mean=(c-a+d-b)/20, given_mean=(b-a+d-c)/20,
                interaction=(d-c-b+a)/10)


def report():
    db = data()
    verify(db)
    rows = db['arms']
    summary = {}
    for a in ARMS:
        r = rows[a]
        first, second = r['first'], r['second']
        summary[a] = dict(named=a in 'CD', given=a in 'BD',
                          familiarity=first['familiarity'], ai=first['direction'],
                          predicted_student=first['student_direction'], routes=r['routes'],
                          scores=[first['difficulty'], second['difficulty']],
                          change=round(second['difficulty']-first['difficulty'], 1))
    effects = {k: contrasts(rows[a][k]['difficulty'] for a in ARMS)
               for k in ('first', 'second')}
    return dict(case=db['case'], observations=summary, differences=effects,
                warning='每版一人，差值只描述本次对照。' + db['teaching_review'],
                student_evidence=None)


def main():
    parser = argparse.ArgumentParser(prog='kb.py direction', description='Z036 独立分卷记录')
    sub = parser.add_subparsers(dest='cmd', required=True)
    for name in ('show', 'prompt', 'report', 'verify'):
        p = sub.add_parser(name)
        if name in ('show', 'prompt'):
            p.add_argument('arm', choices=list(ARMS))
        if name == 'prompt':
            p.add_argument('--stage', type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    if args.cmd == 'prompt':
        print(prompt(args.arm, args.stage))
        return
    if args.cmd == 'show':
        db = data()
        verify(db)
        result = dict(paper=genesis.paper(args.arm), **db['arms'][args.arm],
                      teaching_review=db['teaching_review'], student_evidence=None)
    else:
        result = report() if args.cmd == 'report' else verify()
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
