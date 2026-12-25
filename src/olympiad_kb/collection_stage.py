"""Read-only staged source collection. Candidate search, not trusted proof search."""
from __future__ import annotations
import argparse, bisect, hashlib, json, re
from collections import Counter
from pathlib import Path
from . import paths

REL=Path('research/collections/wang-inequalities-400')

def load(name, root=paths.REPO_ROOT):
    return json.loads((root/REL/name).read_text(encoding='utf-8'))

def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def stats(root=paths.REPO_ROOT):
    rows=load('cases.json',root);rs=load('research.json',root);links=load('links.json',root)
    return {'occurrences':len(rows),'pages':len(load('pages.json',root)),'source_files':1,
            'reviewed_staged_proofs':sum(len(c['approved_proofs']) for c in rows),'research_records':len(rs),
            'operations':sum(len(r['operations']) for r in rs),'equivalent_proof_references':sum(x['relationship']=='equivalent_via_bijective_substitution' for x in links),
            'related_mechanism_links':sum(x['relationship']=='related_mechanism_not_same_problem' for x in links),
            'issues':len(load('issues.json',root)), 'pending_occurrences':sum(c['review_status']=='pending' for c in rows)}

def summary(c):
    return {k:c[k] for k in ('id','title','volume','number','locator','collection_tags','review_status','retrieval_scope','original_source_status')}

def search(query,limit=20,root=paths.REPO_ROOT):
    q=query.strip().casefold()
    if not q: raise ValueError('query is empty')
    research={r['occurrence_id']:r for r in load('research.json',root)}
    items=[summary(c) for c in load('cases.json',root) if q in json.dumps([c,research.get(c['id'])],ensure_ascii=False).casefold()]
    return {'total':len(items),'items':items[:max(1,min(int(limit),100))], 'notice':'仅研究候选；原书证明及暂存复导不进入默认可信证明检索。'}

def case(case_id,root=paths.REPO_ROOT):
    c=next((c for c in load('cases.json',root) if c['id']==case_id),None)
    if c is None: raise ValueError('unknown collection occurrence '+case_id)
    return {'case':c,'research':[r for r in load('research.json',root) if r['occurrence_id']==case_id],
            'links':[r for r in load('links.json',root) if r['source_occurrence']==case_id], 'issues':[r for r in load('issues.json',root) if r['occurrence_id']==case_id],
            'source_path':load('manifest.json',root)['source_path'],'notice':'公式以原PDF页为准；暂存复导尚未并入主档。'}

def verify(root=paths.REPO_ROOT):
    m=load('manifest.json',root);rows=load('cases.json',root);pages=load('pages.json',root);research=load('research.json',root);links=load('links.json',root);issues=load('issues.json',root)
    errors=[]
    def check(ok,msg):
        if not ok:errors.append(msg)
    src=root/m['source_path'];check(src.is_file() and src.stat().st_size==m['bytes'] and hashlib.sha256(src.read_bytes()).hexdigest()==m['sha256'],'source fingerprint')
    check([p['page'] for p in pages]==list(range(1,m['pdf_pages']+1)),'page sequence')
    check(m['counts']==stats(root),'collection count mismatch')
    check(len({r['id'] for r in rows})==len(rows)==400,'duplicate or missing occurrence')
    ix={r['id']:r for r in rows};proofs={p['id']:(r,p) for r in rows for p in r['approved_proofs']}
    # Reconstruct each source block from page text to ensure headings, boundaries and all three sections agree.
    for vi,vol in enumerate(m['volumes']):
        start=vol['index_page']+2;end=m['volumes'][vi+1]['index_page']-1 if vi+1<len(m['volumes']) else len(pages)
        body=[]; offsets=[];total=0
        for p in range(start,end+1):
            s=pages[p-1]['text'];s=re.sub(r'^王永喜代数不等式400 题详解\n[^\n]+\n/\n题目索引\n','',s);s=re.sub(r'\n代数不等式/ [^\n]+\n第\s*\d+\n页\s*$','\n',s)
            offsets.append(total);body.append(s);total+=len(s)
        full=''.join(body);vr=[r for r in rows if r['volume']==vol['id']];check([r['number'] for r in vr]==list(range(1,101)),vol['id']+' number sequence');heads=[]
        for c in vr:
            pg=c['locator']['page_start'];n=c['number'];title=c['title']
            pat=rf'(?m)^{n:03}\s*\n{re.escape(title)}\s*\n原题\s*\n'
            if not start<=pg<=end:check(False,c['id']+' page out of range');continue
            hits=list(re.finditer(pat,body[pg-start]));check(len(hits)==1,c['id']+' heading mismatch')
            if len(hits)==1:heads.append((offsets[pg-start]+hits[0].start(),offsets[pg-start]+hits[0].end(),c))
        check(len(heads)==100 and all(a[0]<b[0] for a,b in zip(heads,heads[1:])),vol['id']+' heading order')
        for j,(pos,content,c) in enumerate(heads):
            stop=heads[j+1][0] if j+1<len(heads) else len(full);raw=full[content:stop].strip();last=start+bisect.bisect_right(offsets,stop-1)-1
            parts=[x.strip() for x in re.split(r'(?m)^思路\s*$|^证明(?:[ \t]*\n|(?=（))',raw,maxsplit=2)]
            sr=c['source_record'];expected=[sr[k] for k in ('statement_text','motivation_text','proof_text')]
            check(parts==expected and all(expected),c['id']+' source segments mismatch')
            check(c['locator']['page_end']==last,c['id']+' page_end mismatch')
            check(digest('\n'.join(expected))==sr['sha256'],c['id']+' text fingerprint mismatch')
    check(all(c['retrieval_scope']=='research_only' and c['original_source'] is None and c['original_bank_id'] is None and c['canonical_candidate_id'] is None and c['source_id']==m['source_id'] for c in rows),'staged identity or proof gate')
    check({r['proof_ref'] for r in research}==set(proofs) and len(research)==len(proofs),'research/proof coverage')
    opids=set()
    for r in research:
        c,p=proofs[r['proof_ref']];check(r['occurrence_id']==c['id'] and r['statement_scope']==p['variant'] and digest(p['proof'])==r['proof_sha256'],'proof version mismatch '+r['id'])
        check(r.get('statement_sha256')==digest(p['statement']),'statement fingerprint mismatch '+r['id'])
        check(not r['independent_expert_review'] and not p['independent_expert_review'] and bool(p['statement']) and bool(p['proof']),'review status '+r['id'])
        for o in r['operations']:
            check(o['id'] not in opids and set(o['four_dimensions'])=={'knowledge','operation','discovery','understanding'} and all(o['four_dimensions'].values()),'operation '+o['id']);opids.add(o['id'])
    old={c['id']:c for c in json.loads((root/'research/lecture-imports/lecture25/data/cases.json').read_text(encoding='utf-8'))}
    for link in links:
        check(link['source_occurrence'] in ix and link['target_occurrence'] in old,'missing link endpoint '+link['id'])
        if link['relationship']=='equivalent_via_bijective_substitution':
            check(digest(old[link['target_occurrence']]['proof'])==link['target_proof_sha256'] and not ix[link['source_occurrence']]['approved_proofs'],'reuse proof mismatch '+link['id'])
    check(all(i['occurrence_id'] in ix and ix[i['occurrence_id']]['locator']['page_start']==i['source_page'] for i in issues),'issue locator mismatch')
    return {'ok':not errors,'errors':errors,'counts':stats(root)}

def main():
    ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='command',required=True)
    for n in ('stats','verify','list'): sub.add_parser(n)
    q=sub.add_parser('search');q.add_argument('query');q.add_argument('--limit',type=int,default=20)
    q=sub.add_parser('case');q.add_argument('id')
    q=sub.add_parser('page');q.add_argument('number',type=int)
    a=ap.parse_args()
    if a.command=='stats':r=load('manifest.json')
    elif a.command=='verify':r=verify()
    elif a.command=='list':r=[summary(c) for c in load('cases.json')]
    elif a.command=='search':r=search(a.query,a.limit)
    elif a.command=='case':r=case(a.id)
    else:
        pages=load('pages.json');
        if not 1<=a.number<=len(pages):ap.error('page out of range')
        r=pages[a.number-1]
    print(json.dumps(r,ensure_ascii=False,indent=2));return int(a.command=='verify' and not r['ok'])

if __name__=='__main__':raise SystemExit(main())
