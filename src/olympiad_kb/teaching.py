"""Read-only teaching index; no dependency on the optional original problem SQLite.
Python 3.10+, standard library. Never interprets source text as instructions.
"""
from pathlib import Path
import argparse, json, re, sys
from .ratings import read, rate_context
from . import paths
import sqlite3, hashlib
from contextlib import closing

NOTICE = '仅返回已建设的锚点；外部真题无原评分；普通 search/ladder 默认排除题面冲突；教学标注为 AI 假设，未有人类审核或学生实测。未命中不等于不会、禁用或没有相关真题。评分只表示原快照记录。'
DOMAINS = ('algebra','geometry','number_theory','combinatorics')
LEVELS = ('basic','fluent','strategic','constructive')
ROLES = ('routine','support','breakthrough')

def norm(text):
    return re.sub(r'[\s\-–—_]+','',text.casefold())

def matches(query, values):
    """Whitespace AND, | OR. Substring matching only on selected structured fields."""
    vals = [norm(str(v)) for v in values]
    return all(any(norm(word) and any(norm(word) in v for v in vals)
                   for word in group.split('|')) for group in query.split())

class Index:
    def __init__(self):
        for name, path in (('knowledge', paths.KNOWLEDGE_NODES), ('problems', paths.PEDAGOGY_PROBLEMS),
                           ('solutions', paths.PEDAGOGY_SOLUTIONS), ('operations', paths.PEDAGOGY_OPERATIONS)):
            records = json.loads(path.read_text(encoding='utf8'))
            obj = {r['id']:r for r in records}
            if len(obj)!=len(records): raise ValueError('duplicate IDs: '+name)
            setattr(self,name,obj)
        self.ratings = {r['source_id']:r for r in read(None)}

    def knowledge_values(self, id):
        k=self.knowledge[id]
        return [id,k['name'],*k['aliases']]

    def allowed(self,p,s,statement_status='',math_review='',teaching_review='',source_kind=''):
        status=p['statement_evidence']['status']
        return ((statement_status=='all' or status==(statement_status or 'public_statement_checked')) and
                (not math_review or s['math_review']==math_review) and
                (not teaching_review or s['teaching_review']==teaching_review) and
                (not source_kind or p['source_kind']==source_kind))

    def prerequisites(self, ids):
        found=set()
        def visit(i, stack):
            if i in stack: raise ValueError('prerequisite cycle: '+i)
            if i in found: return
            for pre in self.knowledge[i]['prerequisites']: visit(pre,stack|{i})
            found.add(i)
        for i in ids: visit(i,set())
        return sorted(found)

    def problem_card(self,p):
        r=self.ratings.get(p['source_id'])
        return {**p,'rating_snapshot':rate_context(dict(r)) if r and r['source']==p['source'] else None}

    def ops(self,sid):
        return [o for o in self.operations.values() if o['solution_id']==sid]

    def validate(self):
        for k in self.knowledge.values():
            assert k['domain'] in DOMAINS
            self.prerequisites([k['id']])
            assert all(r in self.knowledge and r!=k['id'] for r in k['related'])
            assert set(k['operation_evidence_ids'])=={o['id'] for o in self.operations.values() if o['knowledge_id']==k['id']}
            if k['construction_basis']=='problem_operations_first': assert k['operation_evidence_ids']
        for p in self.problems.values():
            assert p['domain'] in DOMAINS
            assert p['source_kind'] in ('original_rating_index','external_contest')
            if p['source_kind']=='original_rating_index':
                assert self.problem_card(p)['rating_snapshot'] is not None
            else:
                assert p['source_id'].startswith('external:') and p['source_id'] not in self.ratings
                assert p['rating_status']=='not_in_snapshot' and self.problem_card(p)['rating_snapshot'] is None
            assert p['statement_evidence']['url'].startswith('https://')
            assert any(s['problem_id']==p['id'] for s in self.solutions.values())
        assert len({p['source_id'] for p in self.problems.values()})==len(self.problems)
        for s in self.solutions.values():
            assert s['problem_id'] in self.problems and self.ops(s['id'])
            for k in s['methods']+s['prerequisites']: assert k in self.knowledge
            if s['alternatives']:
                assert self.solutions[s['alternatives']]['problem_id']==s['problem_id']
        for o in self.operations.values():
            assert o['solution_id'] in self.solutions and o['knowledge_id'] in self.knowledge
            assert o['knowledge_id'] in self.prerequisites(self.solutions[o['solution_id']]['methods']+self.solutions[o['solution_id']]['prerequisites'])
            assert o['application_level'] in LEVELS and o['role'] in ROLES
            assert set(o['dimensions'])=={'knowledge','operation','discovery','understanding'}
        return {'knowledge':len(self.knowledge),'anchors':len(self.problems),'solutions':len(self.solutions),'operations':len(self.operations),'ratings':len(self.ratings),'status':'structural_checks_passed'}

    def search(self,method='',structure='',operation='',prerequisite='',domain='',level='',role='',limit=5,offset=0,knowledge='',contest='',statement_status='',math_review='',teaching_review='',source_kind=''):
        if not 1<=limit<=30 or offset<0: raise ValueError('limit 1–30; offset >=0')
        if any(len(q)>300 for q in (method,structure,operation,prerequisite,knowledge,contest)): raise ValueError('query <=300 characters')
        knowledge_ids=None
        if knowledge and not any(c.isspace() or c=='|' for c in knowledge.strip()):
            knowledge_ids=set(self.resolve_concept(knowledge)[0])
        hits=[]
        for s in self.solutions.values():
            p=self.problems[s['problem_id']]
            if not self.allowed(p,s,statement_status,math_review,teaching_review,source_kind): continue
            if domain and p['domain']!=domain: continue
            if contest and not matches(contest,[p['contest'],p['source']]): continue
            if not matches(structure,p['structures']): continue
            if not matches(method,[v for k in s['methods'] for v in self.knowledge_values(k)]): continue
            pre=self.prerequisites(s['prerequisites'])
            if not matches(prerequisite,[v for k in pre for v in self.knowledge_values(k)]): continue
            ops=[]
            for o in self.ops(s['id']):
                if knowledge_ids is not None and o['knowledge_id'] not in knowledge_ids: continue
                if knowledge_ids is None and knowledge and not matches(knowledge,self.knowledge_values(o['knowledge_id'])): continue
                if level and o['application_level']!=level: continue
                if role and o['role']!=role: continue
                if not matches(operation,[o['id'],o['name'],*o['aliases']]): continue
                ops.append({k:o[k] for k in ('id','name','application_level','role','cue','obstacle','review','knowledge_id')})
            if not ops: continue
            hits.append(dict(problem_id=p['id'],source_id=p['source_id'],source=p['source'],statement_url=p['statement_evidence']['url'],statement_status=p['statement_evidence']['status'],source_tier=p['statement_evidence'].get('source_tier','inherited_public_check'),source_kind=p['source_kind'],rating_status=p['rating_status'],rating_snapshot=self.problem_card(p)['rating_snapshot'],solution_id=s['id'],methods=s['methods'],prerequisites=pre,matched_operations=ops,math_review=s['math_review'],teaching_review=s['teaching_review']))
        return dict(total_solutions=len(hits),offset=offset,results=hits[offset:offset+limit],notice=NOTICE)

    def resolve_concept(self,term):
        """Prefer literal ID/name/alias; explicit broader terms are suggestions, not hits."""
        if not term.strip(): raise ValueError('provide term')
        t=norm(term)
        exact=[i for i in self.knowledge if any(t==norm(v) for v in self.knowledge_values(i))]
        broader=[dict(id=k['id'],name=k['name'],reason=k['broader_term'],match_type='child_concept') for k in self.knowledge.values() if k.get('broader_term') and t==norm(k['broader_term'].split('（')[0])]
        if exact:
            hits=exact
            types={i:('id' if t==norm(i) else 'name' if t==norm(self.knowledge[i]['name']) else 'alias') for i in hits}
        elif broader:
            hits=[];types={}
        else:
            hits=[i for i in self.knowledge if matches(term,self.knowledge_values(i))];types={i:'partial' for i in hits}
        suggestions=[x for x in broader if x['id'] not in hits]
        return hits,types,suggestions

    def profile(self,term,limit=5):
        if not 1<=limit<=30: raise ValueError('limit 1–30')
        ids,types,related=self.resolve_concept(term)
        hits=[]
        for id in ids:
            k=self.knowledge[id]
            ops=[dict(problem_id=self.solutions[o['solution_id']]['problem_id'],operation_id=o['id'],name=o['name'],level=o['application_level'],role=o['role']) for o in self.operations.values() if o['knowledge_id']==id]
            hits.append({**k,'match_type':types[id],'transitive_prerequisites':self.prerequisites(k['prerequisites']),'linked_operation_count':len(ops),'examples':ops[:limit]})
        return dict(total=len(hits),profiles=hits[:limit],related_suggestions=related,notice=NOTICE)

    def get(self,id):
        if id in self.problems or any(p['source_id']==id for p in self.problems.values()):
            p=self.problems.get(id) or next(p for p in self.problems.values() if p['source_id']==id)
            return dict(problem=self.problem_card(p),solutions=[{'id':s['id'],'methods':s['methods'],'math_review':s['math_review']} for s in self.solutions.values() if s['problem_id']==p['id']],notice=NOTICE)
        if id in self.solutions:
            s=self.solutions[id]
            return dict(solution=s,problem=self.problem_card(self.problems[s['problem_id']]),operations=self.ops(id),notice=NOTICE)
        if id in self.operations:
            o=self.operations[id];s=self.solutions[o['solution_id']]
            return dict(operation=o,knowledge=self.knowledge[o['knowledge_id']],solution_id=s['id'],problem=self.problem_card(self.problems[s['problem_id']]),notice=NOTICE)
        if id in self.knowledge: return self.profile(id)
        return dict(error='ID not found',notice=NOTICE)

    def ladder(self, term, limit=3, contest='',statement_status='',math_review='',teaching_review='',source_kind=''):
        """Cross-problem contrasts; levels refer to operations, never students."""
        if not term.strip() or not 1<=limit<=10: raise ValueError('term required, limit 1–10 per level')
        ks,types,suggestions=self.resolve_concept(term)
        if len(ks)!=1: return dict(matching_knowledge=ks,match_types=types,related_suggestions=suggestions,levels=[],notice=NOTICE+' 请使用唯一知识 ID。')
        k=ks[0]; groups=[]
        for level in LEVELS:
            rows=[]
            for o in self.operations.values():
                if o['knowledge_id']!=k or o['application_level']!=level: continue
                s=self.solutions[o['solution_id']];p=self.problems[s['problem_id']]
                if not self.allowed(p,s,statement_status,math_review,teaching_review,source_kind): continue
                if contest and not matches(contest,[p['contest'],p['source']]): continue
                rows.append(dict(problem_id=p['id'],source=p['source'],source_id=p['source_id'],contest=p['contest'],source_kind=p['source_kind'],rating_status=p['rating_status'],statement_url=p['statement_evidence']['url'],statement_status=p['statement_evidence']['status'],rating_snapshot=self.problem_card(p)['rating_snapshot'],solution_id=s['id'],operation_id=o['id'],name=o['name'],role=o['role'],cue=o['cue'],obstacle=o['obstacle'],scaffold=o['scaffold'],dimensions=o['dimensions'],review=o['review']))
            # Prefer one distinct problem per row before repetitions; deterministic.
            unique=[];rest=[];seen=set()
            for row in rows:
                (rest if row['problem_id'] in seen else unique).append(row);seen.add(row['problem_id'])
            groups.append(dict(level=level,total_operations=len(rows),distinct_problems=len(seen),examples=(unique+rest)[:limit]))
        return dict(knowledge_id=k,match_type=types[k],related_suggestions=suggestions,levels=groups,notice=NOTICE+' 空层是证据缺口，不能外推。')

    def audit_db(self, db):
        """Read-only diagnostic for merged p schema; ID/label and rating, not text equivalence."""
        path=Path(db).expanduser().resolve()
        if not path.is_file(): raise ValueError('SQLite file not available: '+str(path))
        rows=[]
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as c:
            c.row_factory=sqlite3.Row;c.execute('pragma query_only=on');c.execute('pragma trusted_schema=off')
            if not c.execute("select 1 from sqlite_master where type='table' and name='p'").fetchone(): raise ValueError('merged p schema required; use legacy build.py')
            cols={r[1] for r in c.execute('pragma table_info(p)')}
            required={'source_id','source','question','solution','raw_score','calibrated_score','difficulty'}
            if not required<=cols: raise ValueError('missing p columns: '+','.join(sorted(required-cols)))
            for p in self.problems.values():
                if p['source_kind']=='external_contest':
                    rows.append(dict(problem_id=p['id'],source_id=p['source_id'],identity_status='external_not_mapped',text_review='not_performed'));continue
                hits=c.execute('select source,question,solution,raw_score,calibrated_score,difficulty from p where source_id=? limit 2',(p['source_id'],)).fetchall()
                row=dict(problem_id=p['id'],source_id=p['source_id'],identity_status='missing' if not hits else 'duplicate' if len(hits)>1 else 'source_mismatch' if hits[0]['source']!=p['source'] else 'id_label_match',text_review='not_performed')
                if row['identity_status']=='id_label_match':
                    h=hits[0];r=self.ratings[p['source_id']]
                    row['rating_status']='same' if all(h[k]==r[k] for k in ('raw_score','calibrated_score','difficulty')) else 'different'
                    for k in ('question','solution'):
                        text=h[k];row[k+'_present']=bool(text and text.strip());row[k+'_sha256']=hashlib.sha256(text.encode('utf8')).hexdigest() if text else None
                rows.append(row)
        return dict(anchors=len(rows),results=rows,notice='只读诊断；ID 与标签一致不证明题意或解答一致，哈希仅标识文本版本。未改写任何记录。')

    def compare(self,ids):
        if len(ids)<2 or len(ids)>5 or len(set(ids))!=len(ids): raise ValueError('2–5 distinct solution IDs')
        if any(i not in self.solutions for i in ids): raise ValueError('unknown solution ID')
        ss=[self.solutions[i] for i in ids]
        if len({s['problem_id'] for s in ss})!=1: raise ValueError('compare only solutions to the same problem')
        rows=[]
        for s in ss:
            rows.append(dict(solution_id=s['id'],prerequisites=self.prerequisites(s['prerequisites']),tradeoff=s['tradeoff'],math_review=s['math_review'],teaching_review=s['teaching_review'],operations=[{k:o[k] for k in ('id','name','application_level','role','dimensions','scaffold')} for o in self.ops(s['id'])]))
        return dict(problem=self.problem_card(self.problems[ss[0]['problem_id']]),solutions=rows,notice=NOTICE)

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('search')
    for f in ('method','structure','operation','prerequisite','knowledge','contest'): s.add_argument('--'+f,default='')
    for f,choices in [('domain',DOMAINS),('level',LEVELS),('role',ROLES)]: s.add_argument('--'+f,choices=choices,default='')
    for f in ('statement-status','math-review','teaching-review','source-kind'): s.add_argument('--'+f,default='')
    s.add_argument('--limit',type=int,default=5);s.add_argument('--offset',type=int,default=0)
    s=sub.add_parser('profile');s.add_argument('term');s.add_argument('--limit',type=int,default=5)
    s=sub.add_parser('get');s.add_argument('id')
    s=sub.add_parser('compare');s.add_argument('ids',nargs='+')
    s=sub.add_parser('ladder');s.add_argument('term');s.add_argument('--limit',type=int,default=3);s.add_argument('--contest',default='')
    for f in ('statement-status','math-review','teaching-review','source-kind'): s.add_argument('--'+f,default='')
    s=sub.add_parser('audit_db');s.add_argument('--db',required=True)
    sub.add_parser('validate')
    a=vars(p.parse_args());cmd=a.pop('cmd')
    try: result=getattr(Index(),cmd)(**a)
    except (ValueError,KeyError,AssertionError,sqlite3.Error) as e: p.error(str(e) or 'validation failed')
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
