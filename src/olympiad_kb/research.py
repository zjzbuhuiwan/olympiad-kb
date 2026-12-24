#!/usr/bin/env python3
"""Read-only research and full problem bank retrieval. No external dependencies."""
import argparse, pathlib, json, hashlib, sqlite3, re, sys, collections
from contextlib import closing
from . import paths, store
ROOT=paths.REPO_ROOT; D=paths.INEQUALITIES; SOURCES=paths.SOURCES/'databases'
def load(n):
 if n=='cases':return store.load_cases()
 if n=='catalog':return store.load_sections()
 return json.loads((D/({'profiles':'profiles.json','proof-research-pilot-v14':'reviews/proof-research-pilot.json','research-supplements-v15':'supplements.json','supplements':'supplements.json','history-index-candidates':'history/index-candidates.json','history-pages':'history/pages.json','tools':'tools.json','crosswalk':'crosswalk/source-labels.json','methods':'method-research.json','audit':'audit/audit-v23.json','body-headings':'audit/body-headings-v23.json','method-relations':'method-relations.json'}[n])).read_text(encoding='utf-8'))
def output(v):print(json.dumps(v,ensure_ascii=False,indent=2))
def norm(s):return re.sub(r'\s+','',s.casefold().replace('–','-').replace('—','-'))
def hit(q,s):return norm(q) in norm(s if isinstance(s,str) else json.dumps(s,ensure_ascii=False))
ALIASES={
 '均值不等式':['平均值不等式','算术几何平均','AM-GM','AM–GM'], '柯西不等式':['Cauchy','Cauchy-Schwarz','Cauchy–Schwarz','柯西'],
 '切比雪夫':['Chebyshev','切比雪夫不等式'],'排序不等式':['重排不等式','rearrangement'],'舒尔不等式':['Schur','舒尔'],
 '米尔黑德不等式':['Muirhead','米尔黑德'],'闵可夫斯基不等式':['Minkowski','闵可夫斯基'],'奥采尔不等式':['Aczel','奥采尔'],
 '哈代':['Hardy','哈代型不等式'],'康托罗维奇不等式':['Kantorovich','康托罗维奇'],'伯努利':['Bernoulli','伯努利型放缩'],
 '平方回收':['平方回收法'],'补项拆项与配权':['补项与配权'],'主动选择平方分子':['平方分子选择'],
 'Hölder':['Holder','赫尔德不等式','霍尔德不等式'],'拉格朗日恒等式':['Lagrange identity','方差恒等式'],'阿贝尔变换':['Abel','summation by parts','离散分部求和'],'拉格朗日插值公式的衍生物':['拉格朗日插值','Lagrange interpolation'],'SOS-Schur 差分法':['SOS','SOS-Schur'],'部分和平方分解':['尾和平方','min核','离散平方核'],'配方法':['配方','完全平方'],'切线法':['切线'],'截线法':['截线','端点截线'],'调整归纳法':['调整归纳','制造可删除对象'],'优超关系与卡拉玛特不等式':['Karamata','优超','双随机均化','卡拉玛特'],'SMV 冻结变量':['SMV','冻结变量','冻结法'],'拉格朗日乘子法':['Lagrange multipliers','乘子法'],'切断归纳法':['切断归纳','递归切断'],'嫁接归纳法':['嫁接归纳'],'归纳再赋值':['再赋值','加强参数'],'海伦恒等式':['Heron','海伦公式'],'牛顿恒等式':['Newton恒等式','Newton identities'],'韦达定理':['Vieta','韦达'],'循环分式恒等式':['循环比例','循环归一'],'三元奇次幂差的因式分解':['奇次幂差','公共因子'],'三次曲线恒等式':['交错多项式','Vandermonde']}
def variants(q):
 nq=norm(q);v=[q]
 for k,vs in ALIASES.items():
  if nq in {norm(x) for x in [k]+vs}: v+= [k]+vs
 return list(dict.fromkeys(v))
def lookup_case(cases,q):return [r for r in cases if norm(q) in (norm(r['id']),norm(r['title'])) or r['id'].endswith('.'+q) or any(q==l['source_id'] for l in r['database_links'])]
def related_search(q,cases,cat,profiles):
 if not q:return [(c,[]) for c in cases]
 terms=variants(q); matched=collections.defaultdict(list)
 def match(val):return any(hit(t,val) for t in terms)
 for s in cat:
  if match(s['title']):
   for i in s['research_case_ids']:matched[i].append('section:'+str(s.get('id',s.get('section'))))
 for p in profiles:
  if match(p['name']) or match(p['tool']):
   for i in p['case_ids']:matched[i].append('profile:'+p['id'])
 # General tool names may be in chapter names rather than individual section titles.
 for t in terms:
  if norm(t) in [norm(z) for z in ['均值不等式','平均值不等式','AM-GM','AM–GM','算术几何平均']]:
   for c in cases:
    if any(s.startswith('1.') for s in c['sections']):matched[c['id']].append('chapter:1')
  if norm(t) in [norm(z) for z in ['柯西不等式','柯西','Cauchy','Cauchy-Schwarz','Cauchy–Schwarz']]:
   for c in cases:
    if any(s.startswith('2.') for s in c['sections']):matched[c['id']].append('chapter:2')
 for c in cases:
  # Avoid accidental hits from raw linked solution/statement snapshots or unresolved source fields.
  selected={k:c.get(k) for k in ('title','statement','solutions','operations','discovery','boundary','equality')}
  if match(selected):matched[c['id']].append('case/solution/operation')
 return [(c,list(dict.fromkeys(matched[c['id']]))) for c in cases if c['id'] in matched]
def connect(bank,dbpath=None):return sqlite3.connect(pathlib.Path(dbpath or SOURCES/(bank+'.db')).resolve().as_uri()+'?mode=ro',uri=True)
def fetch_rows(bank,source_id=None,keyword='',source='',ids=None,full=False,limit=20):
 with closing(connect(bank)) as conn:
  conn.row_factory=sqlite3.Row;where=[];args=[]
  if source_id is not None:where+=['source_id=?'];args+=[source_id]
  if keyword:where+=['(question LIKE ?)'];args+=['%'+keyword+'%']
  if source:where+=['source LIKE ?'];args+=['%'+source+'%']
  if ids is not None:
   if not ids:return []
   where+=['id IN ('+','.join('?' for _ in ids)+')'];args+=ids
  sql='SELECT * FROM questions'+(' WHERE '+' AND '.join(where) if where else '')+' ORDER BY id LIMIT ?'
  rows=[dict(r) for r in conn.execute(sql,args+[max(0,limit)])]
 for r in rows:
  r['bank_key']=bank;r.setdefault('raw_score',None);r.setdefault('calibrated_score',None)
  if not full:
   r['question_preview']=(r.get('question') or '')[:350];r['question_length']=len(r.get('question') or '');r['solution_length']=len(r.get('solution') or '');r.pop('question',None);r.pop('solution',None)
 return rows

def main(argv=None):
 p=argparse.ArgumentParser(description='olympiad-kb v2.0 inequality research (read-only)')
 sp=p.add_subparsers(dest='cmd',required=True)
 a=sp.add_parser('catalog');a.add_argument('--chapter',type=int)
 a=sp.add_parser('section');a.add_argument('id')
 a=sp.add_parser('case');a.add_argument('id')
 a=sp.add_parser('compare');a.add_argument('id')
 a=sp.add_parser('transformation');a.add_argument('id')
 a=sp.add_parser('proof-research');a.add_argument('id')
 a=sp.add_parser('supplements');a.add_argument('id',nargs='?',default='');a.add_argument('--section')
 a=sp.add_parser('tools');a.add_argument('--section');a.add_argument('--limit',type=int,default=100)
 a=sp.add_parser('tool');a.add_argument('id')
 a=sp.add_parser('methods');a.add_argument('--section');a.add_argument('--limit',type=int,default=100)
 a=sp.add_parser('method');a.add_argument('id')
 a=sp.add_parser('method-cases');a.add_argument('--section',required=True);a.add_argument('--relation',choices=['direct_application','auxiliary_application','alternative_solution','related_mechanism','source_section_only','all'],default='direct_application')
 a=sp.add_parser('audit')
 a=sp.add_parser('discover');a.add_argument('query',nargs='?',default='');a.add_argument('--section');a.add_argument('--limit',type=int,default=10)
 a=sp.add_parser('search');a.add_argument('query',nargs='?',default='');a.add_argument('--section');a.add_argument('--level',choices=['basic','fluent','strategic','constructive']);a.add_argument('--bank',choices=['aops','shuzhimi']);a.add_argument('--min-score',type=float);a.add_argument('--max-score',type=float);a.add_argument('--limit',type=int,default=100)
 a=sp.add_parser('profile');a.add_argument('query',nargs='?',default='')
 a=sp.add_parser('history');a.add_argument('query');a.add_argument('--limit',type=int,default=20)
 a=sp.add_parser('crosswalk');a.add_argument('query',nargs='?',default='');a.add_argument('--section');a.add_argument('--limit',type=int,default=30)
 a=sp.add_parser('bank-read');a.add_argument('source_id');a.add_argument('--bank',required=True,choices=['aops','shuzhimi'])
 a=sp.add_parser('bank-search');a.add_argument('--bank',required=True,choices=['aops','shuzhimi']);a.add_argument('--section');a.add_argument('--keyword',default='');a.add_argument('--source',default='');a.add_argument('--full',action='store_true');a.add_argument('--limit',type=int,default=20)
 a=sp.add_parser('verify-db');a.add_argument('--bank',required=True,choices=['aops','shuzhimi']);a.add_argument('--db')
 sp.add_parser('stats')
 a=p.parse_args(argv);cases=load('cases');cat=load('catalog');profiles=load('profiles');by={x['id']:x for x in cases}
 if a.cmd=='catalog':output([r for r in cat if a.chapter is None or r['id'].split('.')[0]==str(a.chapter)])
 elif a.cmd=='section':
  s=next((r for r in cat if r['id']==a.id),None)
  if s:
   tools=load('tools');supps=load('supplements')
   output({'catalog':s,'cases':[by[i] for i in s['research_case_ids']],'supplements':[x for x in supps if x.get('section')==s['id'] or x['id'] in s.get('supplement_ids',[])],'tools':[x for x in tools if x['id'] in s.get('tool_ids',[])],'methods':[x for x in load('methods') if x['section']==s['id']],'supplementary_cases':[by[i] for i in s.get('supplementary_case_ids',[]) if i in by]})
  else: output({'catalog':None,'cases':[]})
 elif a.cmd=='case':output(lookup_case(cases,a.id))
 elif a.cmd=='compare':
  out=[]
  for r in lookup_case(cases,a.id):
   o={k:r[k] for k in ('id','title','statement','solutions','equality','boundary','discovery')};o['comparison']=[{'solution_id':s['id'],'mechanism':s.get('mechanism'),'strategy_group':s.get('strategy_group'),'prerequisites':s.get('prerequisites'),'breakthroughs':[op['mathematical_content'] for op in r['operations'] if op.get('solution_id')==s['id'] and op.get('role')=='breakthrough'],'teaching_comparison':s.get('teaching_comparison'),'status':'detailed' if 'mechanism' in s else 'legacy; detailed comparison pending'} for s in r['solutions']];out.append(o)
  output(out)
 elif a.cmd=='transformation':
  output([{'case_id':r['id'],'title':r['title'],'solutions':[{'id':s['id'],'method':s['method'],'certificate':s.get('transformation_certificate'),'status':'annotated' if 'transformation_certificate' in s else 'not yet annotated'} for s in r['solutions']]} for r in lookup_case(cases,a.id)])
 elif a.cmd=='proof-research':
  ids={c['id'] for c in lookup_case(cases,a.id)}
  output({'status':'research pilot; not a scoring rubric','items':[r for r in load('proof-research-pilot-v14') if r['case_id'] in ids]})
 elif a.cmd=='supplements':
  ids={c['id'] for c in lookup_case(cases,a.id)} if a.id else None
  output([r for r in load('supplements') if (ids is None or r['case_id'] in ids or r['id']==a.id) and (not a.section or r['section']==a.section)])
 elif a.cmd=='tools':
  ts=load('tools');output([r for r in ts if not a.section or a.section in r.get('sections',[])][:max(0,a.limit)])
 elif a.cmd=='tool':
  output([r for r in load('tools') if r['id']==a.id])
 elif a.cmd=='methods':
  ms=load('methods');output([r for r in ms if not a.section or r['section']==a.section][:max(0,a.limit)])
 elif a.cmd=='method':
  output([r for r in load('methods') if r['id']==a.id])
 elif a.cmd=='method-cases':
  rows=[r for r in load('method-relations') if r['section']==a.section and (a.relation=='all' or r['relationship']==a.relation)]
  output({'section':a.section,'relation':a.relation,'items':rows,'note':'Only explicitly reviewed proof-level relations; absence is not proof of non-use. For broad discovery use search.'})
 elif a.cmd=='audit':
  output(load('audit'))
 elif a.cmd=='discover':
  out=[]
  for c,reasons in related_search(a.query,cases,cat,profiles):
   if a.section and a.section not in c['sections']:continue
   out.append({'id':c['id'],'title':c['title'],'sections':c['sections'],'mechanisms':[s.get('mechanism',s.get('method')) for s in c['solutions']],'discovery':c.get('discovery'),'boundary':c.get('boundary'),'source':c['source'],'match_reasons':reasons,'bank_links':[{'bank':l['bank'],'source_id':l['source_id'],'raw_score':l.get('raw_score')} for l in c['database_links']]})
  output(out[:max(0,a.limit)])
 elif a.cmd=='search':
  out=[]
  for c,reasons in related_search(a.query,cases,cat,profiles):
   if a.section and a.section not in c['sections']:continue
   if a.level and a.level!=c['application_level']:continue
   links=[l for l in c['database_links'] if not a.bank or l['bank']==a.bank]
   if a.bank and not links:continue
   if a.min_score is not None or a.max_score is not None:
    if not any(l['bank']=='shuzhimi' and l['raw_score'] is not None and (a.min_score is None or l['raw_score']>=a.min_score) and (a.max_score is None or l['raw_score']<=a.max_score) for l in links):continue
   out.append(dict(c,match_reasons=reasons))
  output(out[:max(0,a.limit)])
 elif a.cmd=='profile':output([r for r in profiles if any(hit(v,r) for v in variants(a.query))])
 elif a.cmd=='history':output({'status':'unverified historical index candidates','items':[r for r in load('history-index-candidates') if hit(a.query,r)][:max(0,a.limit)]})
 elif a.cmd=='crosswalk':
  rows=[r for r in load('crosswalk') if (not a.section or a.section in r['sections']) and (not a.query or hit(a.query,r['label']))]
  output({'total':len(rows),'items':rows[:max(0,a.limit)],'note':'source_label_candidates are not problem matches; only checked links are verified against statement snapshots'})
 elif a.cmd=='bank-read':output(fetch_rows(a.bank,source_id=a.source_id,full=True,limit=1))
 elif a.cmd=='bank-search':
  ids=None if not a.section else sorted({l['id'] for c in cases if a.section in c['sections'] for l in c['database_links'] if l['bank']==a.bank})
  output(fetch_rows(a.bank,keyword=a.keyword,source=a.source,ids=ids,full=a.full,limit=a.limit))
 elif a.cmd=='verify-db':
  out=[]
  with closing(connect(a.bank,a.db)) as conn:
   for c in cases:
    for l in c['database_links']:
     if l['bank']!=a.bank:continue
     row=conn.execute('SELECT * FROM questions WHERE id=?',(l['id'],));cols=[x[0] for x in row.description];r=row.fetchone();r=dict(zip(cols,r)) if r else None
     ok=bool(r and r['source_id']==l['source_id'] and hashlib.sha256(r['question'].encode()).hexdigest()==l['question_sha256'] and r.get('raw_score')==l['raw_score'] and r.get('calibrated_score')==l['calibrated_score']);out.append({'case':c['id'],'source_id':l['source_id'],'ok':ok})
  output(out);return 0 if all(r['ok'] for r in out) else 1
 elif a.cmd=='stats':
  cross=load('crosswalk')
  output({'cases':len(cases),'cases_by_series':dict(sorted(collections.Counter(re.match(r'ineq\.(v\d+)\.',c['id']).group(1) for c in cases).items(), key=lambda kv:int(kv[0][1:]))),'solutions':sum(len(c['solutions']) for c in cases),'operations':sum(len(c['operations']) for c in cases),'detailed_operations':sum('mathematical_content' in o for c in cases for o in c['operations']),'transformation_certificates':sum('transformation_certificate' in s for c in cases for s in c['solutions']),'profiles':len(profiles),'tools':len(load('tools')),'methods':len(load('methods')),'body_headings':len(load('body-headings')),'pending_cross_section':len(load('audit').get('pending_cross_section',[])),'supplementary_records':len(load('supplements')),'proof_research_pilot_cases':len(load('proof-research-pilot-v14')),'sections':len(cat),'researched_sections':sum(bool(r['research_case_ids']) for r in cat),'sections_with_tools':sum(bool(r.get('tool_ids')) for r in cat),'sections_with_supplementary_cases':sum(bool(r.get('supplementary_case_ids')) for r in cat),'bank_links':sum(len(c['database_links']) for c in cases),'linked_cases':sum(bool(c['database_links']) for c in cases),'bank_records':{b:len_db(b) for b in ('aops','shuzhimi')},'reference_candidate_lines':sum(len(r.get('references',r.get('reference_candidates',[]))) for r in cat),'reference_candidate_labels':len(cross),'checked_links_total':sum(len(r.get('checked_links',[])) for r in cross),'candidate_labels_with_exact_source':sum(bool(r['source_label_candidates']) for r in cross),'historical_pages':len(load('history-pages'))})
 return 0
def len_db(b):
 with closing(connect(b)) as c:return c.execute('SELECT count(*) FROM questions').fetchone()[0]
if __name__=='__main__':sys.exit(main())
