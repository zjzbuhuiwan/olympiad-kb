"""Rebuild the v2.47 rating review and provisional anchor panel (stdlib only)."""
import csv
import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'research/difficulty'
QUOTA = [10, 20, 20, 30, 40, 40, 40, 40, 30, 20, 10]


def theme(q, source):
    if source.startswith('IMOSL'):
        return source[5:7]
    for tag, words in [
        ('几何', '三角形|四边形|圆心|外接|内切|共线|垂直|直线|共圆|平行|射线|直角|相切|平分线'),
        ('代数', '多项式|函数|数列|不等式|递推|正实数|实数|正数'),
        ('数论', '整除|互质|质数|素数|倍数|同余|约数|因数|余数|完全平方'),
        ('组合', '染色|颜色|棋|游戏|顶点|集合|人数|子集|排列|图|比赛|个点|黑板')
    ]:
        if re.search(words, q):
            return tag
    return '未分'


def generate(out):
    key = json.loads((DATA/'holdout.json').read_text('utf8'))
    with closing(sqlite3.connect((ROOT/'build/problems.sqlite').as_uri()+'?mode=ro', uri=True)) as db:
        db.row_factory = sqlite3.Row
        rows = [dict(r) for r in db.execute("SELECT * FROM p WHERE bank='数之谜' ORDER BY source_id")]
    assert len(rows) == len({r['source_id'] for r in rows}) == 3321
    assert len(set(key.values())) == 20 and set(key.values()) <= {r['source_id'] for r in rows}
    for r in rows:
        q = unicodedata.normalize('NFKC', r['question'])
        r['norm'] = re.sub(r'[\s$]|\\(?:left|right|displaystyle)\b', '', q)
        r['slot'] = re.sub(r'(?:19|20)\d\d', '*', r['source'])
    names = Counter(r['source'] for r in rows)
    duplicates = Counter(r['norm'] for r in rows)
    lookup = {(r['year'],r['number']):r for r in rows if r['contest']=='俄罗斯数学奥林匹克'}
    missing, targets, aliases = set(), set(), []
    for r in rows:
        q = r['question']
        if not re.search('图片中?未|题目内容未在截图中显示', q):
            continue
        missing.add(r['source_id'])
        hint = re.search(r'同(九|十)年+级第 *([0-9]+) *题', q)
        other = lookup.get((r['year'], int(hint[2]) + (8 if hint[1]=='十' else 0))) if hint else None
        if other:
            targets.add(other['source_id'])
        aliases.append(dict(source_id=r['source_id'],source=r['source'],raw_score=r['raw_score'],
                            hint=hint[0] if hint else '',candidate=other['source_id'] if other else '',
                            candidate_score=other['raw_score'] if other else '',
                            delta=round(r['raw_score']-other['raw_score'],3) if other else '',
                            status='unverified' if other else 'unresolved'))
    slots = defaultdict(list)
    for r in rows:
        if r['source_id'] in missing:
            continue
        if r['raw_score'] == r['calibrated_score'] and names[r['source']] == 1 and r['source_id'] not in key.values():
            slots[r['slot']].append(r)
    pool = defaultdict(list)
    audit = []
    for r in rows:
        sid, s, c, d = (r[k] for k in ('source_id','raw_score','calibrated_score','difficulty'))
        assert r['score_status'] == 'done' and 1 <= s <= 7 and 1 <= c <= 7 and d in range(1, 6)
        flags = []
        if sid in missing:
            flags.append('statement_missing')
        if sid in targets:
            flags.append('alias_candidate')
        if s != c:
            flags.append('dual_score')
        if d != 1 + sum(s >= cut for cut in (1.6, 2, 2.5, 3.2)):
            flags.append('level_mismatch')
        if names[r['source']] > 1:
            flags.append('name_collision')
        if duplicates[r['norm']] > 1:
            flags.append('text_collision')
        if r['contest'] == '高联二试':
            flags.append('league')
        if r['solution_state'] != 'unreviewed':
            flags.append(r['solution_state'])
        if len((r['solution'] or '').strip()) < 80:
            flags.append('short')
        if r['figure_hint']:
            flags.append('figure')
        if sid in key.values():
            flags.append('holdout')
        peers = [p['raw_score'] for p in slots[r['slot']] if p['year'] != r['year']]
        m = median(peers) if len(peers) >= 8 else None
        if m is not None and abs(s-m) >= 1.5-1e-9:
            flags.append('slot_gap')
        record = {k:r[k] for k in ['source_id','source','contest','year','raw_score','calibrated_score',
                                   'difficulty','solution_state']}
        record.update(theme=theme(r['question'], r['source']), peers=len(peers),
                      peer_median=round(m, 3) if m is not None else '',
                      flags='|'.join(flags), anchor='')
        audit.append(record)
        if not flags and record['theme'] != '未分':
            band = max(3, min(13, int(s*2+.5)))
            pool[band].append(record)
    anchors = []
    for band, target in enumerate(QUOTA, 3):
        topic, contest, year = Counter(), Counter(), Counter()
        def cost(x):
            return (topic[x['theme']], contest[x['contest']], year[x['year']],
                    round(abs(x['raw_score'] - band/2), 4), x['source_id'])
        for _ in range(target):
            x = min(pool[band], key=cost)
            pool[band].remove(x)
            x['anchor'] = f'{band/2:.1f}'
            topic[x['theme']] += 1
            contest[x['contest']] += 1
            year[x['year']] += 1
            anchors.append(x)
    breakdown = []
    for name in sorted(set(r['contest'] for r in audit)):
        sub = [r for r in audit if r['contest']==name]
        scores = [r['raw_score'] for r in sub]
        breakdown.append(dict(contest=name,n=len(sub),low=min(scores),median=round(median(scores),4),
                              high=max(scores),level5=sum(r['difficulty']==5 for r in sub),
                              dual=sum('dual_score' in r['flags'] for r in sub),
                              slot_gaps=sum('slot_gap' in r['flags'] for r in sub),
                              anchors=sum(bool(r['anchor']) for r in sub)))
    for name, items in [('audit',audit),('anchors',anchors),('contests',breakdown),('aliases',aliases)]:
        with (out/(name+'.csv')).open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, list(items[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(items)
    return audit, anchors


if __name__ == '__main__':
    a, b = generate(DATA)
    print(len(a), Counter(x for r in a for x in r['flags'].split('|') if x))
    print(len(b), Counter(r['theme'] for r in b), Counter(r['anchor'] for r in b))
