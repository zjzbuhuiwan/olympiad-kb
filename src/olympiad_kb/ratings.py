"""Exact lookup of archived ratings. Optionally use a different read-only source."""
import argparse, collections, json, sys, sqlite3, re
from contextlib import closing
from pathlib import Path
from . import paths, titu_bank

def read(db=None):
    """Read ratings from a merged/raw SQLite, build/ratings.jsonl, or the source DB."""
    if db is None and not paths.RATINGS_JSONL.exists():
        db = str(paths.SOURCES / "databases" / "shuzhimi.db")
    if db:
        with closing(sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True)) as c:
            c.row_factory=sqlite3.Row
            t="p" if c.execute("select 1 from sqlite_master where type='table' and name='p'").fetchone() else "questions"
            yield from (dict(r) for r in c.execute('select source,source_id,raw_score,calibrated_score,difficulty from '+t+" where bank='数之谜'"))
    else:
        with paths.RATINGS_JSONL.open(encoding='utf8') as stream:
            for line in stream:yield json.loads(line)

def key(s):
    s=re.sub(r'\s+','',s).upper()
    m=re.fullmatch(r'(?:IMOSL|ISL)(\d{4})([ACGN])(\d+)',s)
    if m:
        return 'IMOSL'+dict(A='代数',C='组合',G='几何',N='数论')[m[2]]+m[1]+'第'+str(int(m[3]))+'题'
    s=re.sub(r'^(高联(?:二试)?)(\d{4})([AB])卷?',r'高联二试\2\3',s)
    return re.sub(r'P(\d+)$',r'第\1题',s)

def rate_context(r):
    """Attach exam flags and league guidance. Keep the rating untouched."""
    if r.get('raw_score') is not None and (r.get('source') or '').startswith(
            ('高联','全国高中数学联赛','全国高中数学联合竞赛')):
        r['rating_note']='高联原始分可能偏高。仅作辅助参考，跨赛事比较优先参照其他赛事相近题，不自动扣分。'
    return titu_bank.annotate(r)

def lookup(labels,db=None):
    idx=collections.defaultdict(list)
    for r in read(db):idx[r['source'].upper()].append(rate_context(r))
    for label in labels:
        k=key(label)
        hits=idx.get(k,[])
        reason='direct' if hits else 'missing'
        if not hits and k=='IMOSL几何2022第1题':
            hits=idx.get('IMO2022第4题',[])
            if hits:reason='same_problem_under_IMO_2022_P4'
        yield dict(request=label,status=reason,records=hits)

if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
    p=argparse.ArgumentParser()
    p.add_argument('labels',nargs='+')
    p.add_argument('--db',help='当前数之谜原库或合并快照的路径')
    args=p.parse_args()
    for row in lookup(args.labels,args.db):print(json.dumps(row,ensure_ascii=False))
