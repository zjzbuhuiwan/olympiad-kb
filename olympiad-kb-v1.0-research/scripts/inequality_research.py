#!/usr/bin/env python3
import argparse,json,pathlib,sqlite3,hashlib,sys
D=pathlib.Path(__file__).resolve().parents[1]/'data'
def load(name): return json.loads((D/(name+'.json')).read_text(encoding='utf-8'))
def output(x): print(json.dumps(x,ensure_ascii=False,indent=2))
def norm(x): return x.casefold().replace(' ','').replace('–','-').replace('—','-')
def hit(q,x): return norm(q) in norm(json.dumps(x,ensure_ascii=False))
def main(argv=None):
 p=argparse.ArgumentParser(description='olympiad-kb v1.0 inequality research supplement')
 sp=p.add_subparsers(dest='cmd',required=True)
 a=sp.add_parser('catalog');a.add_argument('--chapter',type=int)
 a=sp.add_parser('section');a.add_argument('id')
 a=sp.add_parser('case');a.add_argument('id')
 a=sp.add_parser('search');a.add_argument('query',nargs='?',default='');a.add_argument('--level',choices=['basic','fluent','strategic','constructive']);a.add_argument('--limit',type=int,default=20);a.add_argument('--bank',choices=['shuzhimi','aops'])
 a=sp.add_parser('profile');a.add_argument('query',nargs='?',default='')
 a=sp.add_parser('history');a.add_argument('query');a.add_argument('--limit',type=int,default=20)
 a=sp.add_parser('compare');a.add_argument('id')
 a=sp.add_parser('verify-db');a.add_argument('--bank',required=True,choices=['aops','shuzhimi']);a.add_argument('--db',required=True)
 sp.add_parser('stats')
 args=p.parse_args(argv);cases=load('cases');cat=load('catalog')
 if args.cmd=='catalog': output([r for r in cat if not args.chapter or r['section'].split('.')[0]==str(args.chapter)])
 elif args.cmd=='section':
  s=next((r for r in cat if r['section']==args.id),None)
  output({'catalog':s,'cases':[r for r in cases if args.id in r['sections']]})
 elif args.cmd in ('case','compare'):
  rows=[r for r in cases if norm(args.id)==norm(r['id']) or norm(args.id)==norm(r['title']) or r['id'].endswith('.'+args.id)]
  output(rows if args.cmd=='case' else [{k:r[k] for k in ('id','title','statement','solutions','discovery','boundary','equality')} for r in rows])
 elif args.cmd=='search':
  rows=[r for r in cases if hit(args.query,r) and (not args.level or r['application_level']==args.level) and (not args.bank or any(x['bank']==args.bank for x in r['database_links']))]
  output(rows[:max(0,args.limit)])
 elif args.cmd=='profile': output([r for r in load('profiles') if hit(args.query,r)])
 elif args.cmd=='history':
  output({'status':'unverified index candidates; not solved or verified problems','items':[r for r in load('history-index-candidates') if hit(args.query,r)][:max(0,args.limit)]})
 elif args.cmd=='verify-db':
  uri=pathlib.Path(args.db).resolve().as_uri()+'?mode=ro'
  with sqlite3.connect(uri,uri=True) as conn:
   out=[]
   for r in cases:
    for l in r['database_links']:
     if l['bank']!=args.bank: continue
     row=conn.execute('SELECT source_id,question FROM questions WHERE id=?',(l['id'],)).fetchone()
     ok=bool(row and row[0]==l['source_id'] and hashlib.sha256(row[1].encode()).hexdigest()==l['question_sha256'])
     out.append({'case':r['id'],'source_id':l['source_id'],'ok':ok})
  output(out);return 0 if all(r['ok'] for r in out) else 1
 elif args.cmd=='stats':
  output({'cases':len(cases),'solutions':sum(len(r['solutions']) for r in cases),'operations':sum(len(r['operations']) for r in cases),'bank_links':sum(len(r['database_links']) for r in cases),'catalog_sections':len(cat),'researched_sections':sum(bool(r['research_case_ids']) for r in cat),'profiles':len(load('profiles')),'historical_pages':len(load('history-pages')),'historical_candidate_groups':len(load('history-index-candidates'))})
 return 0
if __name__=='__main__':sys.exit(main())
