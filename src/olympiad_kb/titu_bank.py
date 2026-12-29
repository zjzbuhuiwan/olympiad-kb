"""Titu crosswalk. Attach flags without rewriting the source databases."""
from collections import defaultdict
from contextlib import closing
from functools import lru_cache
from hashlib import sha256
import json
import sqlite3
from statistics import mean
from itertools import combinations

from .paths import RESEARCH, SOURCES

ROOT = RESEARCH / 'number-theory' / 'titu'
COMPARABLE = {'same', 'equivalent'}
EXCLUDE = COMPARABLE | {'contains', 'scope_warning'}
REASON = 'Titu 教材收录或重合，熟题风险高，禁止用于考试。可用于教学。未统计学生做过的人数。'


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf8'))


@lru_cache(maxsize=1)
def index():
    result = defaultdict(list)
    for link in links():
        result[link['source_id']].append(link)
    return dict(result)


def excluded_ids():
    return {k for k, links in index().items() if any(v['exam_excluded'] for v in links)}


def book_flags():
    return dict(tags=['Titu'], exam_excluded=True, exam_reason=REASON)


def annotate(r):
    links = index().get(r.get('source_id'), ())
    if not links:
        return r
    r['titu_links'] = [{k: x[k] for k in ('position', 'relation', 'reason')} for x in links]
    if any(x['exam_excluded'] for x in links):
        flags = book_flags()
        flags['tags'] = list(dict.fromkeys([*r.get('tags', []), 'Titu']))
        r.update(flags)
    else:
        r['exam_review'] = 'Titu 相关变式，命题前复核关键步骤是否重合。'
    return r


BATCHES = ('all', 'new', 'chapter1', 'chapter2', 'supplement')


def links():
    return read('bank1.json') + read('bank64.json')


def estimates():
    return dict(read('chapter1.json')['nodes'], **read('estimates64.json')['nodes'])


def metrics(rows):
    # Do not round a prediction before testing interval boundaries.
    if not rows:
        return dict(n=0)
    errors = [mean(r['estimates']) - r['raw_score'] for r in rows]
    individual = [mean(abs(r['estimates'][i] - r['raw_score']) for r in rows) for i in range(3)]
    pairs = wins = ties = 0
    for a, b in combinations(rows, 2):
        gap = a['raw_score'] - b['raw_score']
        if abs(gap) < .3 - 1e-9:
            continue
        pairs += 1
        sign = gap * (sum(a['estimates']) - sum(b['estimates']))
        wins += sign > 1e-9
        ties += abs(sign) < 1e-9
    return dict(n=len(rows), bias=round(mean(errors), 4), mae=round(mean(map(abs, errors)), 4),
                high=sum(x > 1e-9 for x in errors), low=sum(x < -1e-9 for x in errors),
                within_03=sum(abs(x) <= .3 + 1e-9 for x in errors),
                within_05=sum(abs(x) <= .5 + 1e-9 for x in errors),
                individual_mae=[round(x, 4) for x in individual],
                average_individual_mae=round(mean(individual), 4),
                constant_4_mae=round(mean(abs(4-r['raw_score']) for r in rows), 4),
                pairs_gap_03=dict(total=pairs, correct=wins, tied=ties,
                                  accuracy=round((wins + ties/2)/pairs, 4) if pairs else None))


def heldout(rows):
    """Use only other chapters to estimate an additive bias. Diagnostic only."""
    folds = {}
    residuals, target = [], []
    for chapter in sorted({r['position'][6] for r in rows}):
        train = [r for r in rows if r['position'][6] != chapter]
        if not train:
            return None
        test = [r for r in rows if r['position'][6] == chapter]
        offset = mean(mean(r['estimates'])-r['raw_score'] for r in train)
        errors = [mean(r['estimates'])-r['raw_score']-offset for r in test]
        residuals.extend(errors)
        target.extend(e for r, e in zip(test, errors) if 3 <= r['raw_score'] <= 4.5)
        folds[chapter] = dict(n=len(test), subtract=round(offset, 4), before=metrics(test)['mae'],
                              after=round(mean(map(abs, errors)), 4))
    return dict(folds=folds, mae=round(mean(map(abs, residuals)), 4) if residuals else None,
                target_mae=round(mean(map(abs, target)), 4) if target else None)


def report(batch='all'):
    if batch not in BATCHES:
        raise ValueError('unknown batch')
    nodes = estimates()
    def include(uid):
        group = nodes.get(uid, {}).get('group', 'chapter1' if uid[6] == '1' else 'extra')
        return batch == 'all' or batch == group or (batch == 'new' and uid[6] != '1')
    entries = [r for r in links() if include(r['position'])]
    matched = [r for r in entries if r['relation'] in COMPARABLE]
    flagged = [r for r in entries if r['exam_excluded']]
    scores = []
    for r in matched:
        if 'raw_score' not in r:
            continue
        uid = r['position']
        values = nodes[uid]['estimates']
        scores.append(dict(position=uid, source_id=r['source_id'], source=r['source'],
                           relation=r['relation'], estimates=values, estimate=round(mean(values), 2),
                           raw_score=r['raw_score'], delta=round(mean(values)-r['raw_score'], 2)))
    target = [r for r in scores if 3 <= r['raw_score'] <= 4.5]
    chosen = [r for r in scores if 3 <= mean(r['estimates']) <= 4.5]
    return dict(batch=batch, estimated_positions=sum(include(k) for k in nodes),
                matched_positions=len({x['position'] for x in matched}),
                matched_records=len({x['source_id'] for x in matched}),
                excluded_positions=len({x['position'] for x in flagged}),
                excluded_records=len({x['source_id'] for x in flagged}),
                stats=metrics(scores), target=metrics(target), heldout=heldout(scores),
                lower_target=metrics([r for r in target if r['raw_score'] <= 3.5]),
                upper_target=metrics([r for r in target if r['raw_score'] > 3.5]),
                target_same=metrics([r for r in target if r['relation'] == 'same']),
                selected=metrics(chosen), hits=sum(r in target for r in chosen),
                scores=scores, note='均值减数之谜原分。target 按原分、selected 按初估均值取 3.0–4.5。'
                '第三至六章定向抽样，Q5.18 只查重未初评。详见 docs/titu-264.md。')


def check_estimates():
    nodes = read('estimates64.json')['nodes']
    positions = {json.loads(line)['id'] for line in
                 (ROOT / 'positions.jsonl').read_text(encoding='utf8').splitlines()}
    if (not nodes.keys() <= positions or {k for k in positions if k[6]=='2'} !=
            {k for k in nodes if k[6]=='2'} or sorted(v['order'] for v in nodes.values()) != list(range(1, 173))):
        raise ValueError('Titu 64 coverage')
    for k, v in nodes.items():
        if (k[6]=='1' or v['group'] != ('chapter2' if k[6]=='2' else 'supplement')
                or len(v['estimates']) != 3 or not all(0 <= z <= 7 for z in v['estimates'])):
            raise ValueError('Titu 64 estimates ' + k)
    return positions


def verify():
    positions = check_estimates()
    nodes = estimates()
    groups = defaultdict(list)
    seen = set()
    rated = set()
    for link in links():
        uid, sid = link['position'], link['source_id']
        rel = link['relation']
        if uid not in positions or (uid, sid) in seen or rel not in EXCLUDE | {'related'}:
            raise ValueError((uid, sid, rel))
        seen.add((uid, sid))
        flag = rel in EXCLUDE
        if (link['exam_excluded'] is not flag or link['tags'] != (['Titu'] if flag else [])
                or not link['reason'].strip()):
            raise ValueError('Titu exam policy ' + sid)
        score_required = link['bank'] == '数之谜' and rel in COMPARABLE
        if score_required != ('raw_score' in link) or (score_required and (uid in rated or uid not in nodes)):
            raise ValueError('Titu rating ' + sid)
        if score_required:
            rated.add(uid)
        groups[link['bank']].append(link)
    for bank, rows in groups.items():
        path = SOURCES / 'databases' / {'aops': 'aops.db', '数之谜': 'shuzhimi.db'}[bank]
        with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as db:
            db.row_factory = sqlite3.Row
            for v in rows:
                rec = db.execute('select * from questions where source_id=?', (v['source_id'],)).fetchone()
                if (not rec or rec['bank'] != bank or rec['source'] != v['source']
                        or sha256(rec['question'].encode()).hexdigest() != v['question_sha256']
                        or ('raw_score' in v and v['raw_score'] != rec['raw_score'])):
                    raise ValueError('Titu source mismatch ' + v['source_id'])
    return len(seen)
