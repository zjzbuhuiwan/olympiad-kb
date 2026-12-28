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
    notes = {}
    for issue in load('issues.json', root):
        notes.setdefault(issue['occurrence_id'], []).append(issue)
    items = []
    for c in load('cases.json', root):
        row = research.get(c['id'])
        flags = notes.get(c['id'], [])
        if q in json.dumps([c, row, flags], ensure_ascii=False).casefold():
            items.append(dict(summary(c), statement_scope=row['statement_scope'] if row else None,
                              review_notes=[item['description'] for item in flags]))
    return {'total':len(items),'items':items[:max(1,min(int(limit),100))], 'notice':'仅研究候选；原书证明及暂存复导不进入默认可信证明检索。'}

def _lecture_targets(root):
    base = root / "research/lecture-imports"
    targets = {}
    for batch in ("lecture24", "lecture25"):
        cases = json.loads((base / batch / "data/cases.json").read_text(encoding="utf-8"))
        for item in cases:
            if batch == "lecture25" and item.get("status") == "reviewed_ai" and item.get("proof"):
                targets[item["id"]] = {item["id"]: item}
            elif item.get("approved_proofs") and item.get("retrieval_scope") == "trusted_proof":
                targets[item["id"]] = {p["id"]: p for p in item["approved_proofs"]}
    return targets


def _resolve(link, source, targets):
    cid = link["target_occurrence"]
    ref = link.get("target_proof_ref", cid)
    proof = targets.get(cid, {}).get(ref)
    if (not proof or digest(proof["proof"]) != link["target_proof_sha256"]
            or source["approved_proofs"] or source["review_status"] != "equivalent_proof_reference_staged"):
        return None
    if ref != cid and (digest(proof["statement"]) != link.get("target_statement_sha256")
                       or proof["statement"] != link.get("target_statement")
                       or source["source_record"]["sha256"] != link.get("source_text_sha256")):
        return None
    return {"target_occurrence": cid, "proof_ref": ref, "statement": link["target_statement"],
            "proof": proof["proof"], "scope": "research_only", "via": link["id"],
            "independent_expert_review": False}


def case(case_id,root=paths.REPO_ROOT):
    c=next((c for c in load('cases.json',root) if c['id']==case_id),None)
    if c is None: raise ValueError('unknown collection occurrence '+case_id)
    from .study import classification
    links = [r for r in load("links.json",root) if r["source_occurrence"] == case_id]
    resolved = []
    for link in links:
        if link["relationship"] == "equivalent_via_bijective_substitution":
            hit = _resolve(link, c, _lecture_targets(root))
            if hit is None:
                raise ValueError("stale proof reference "+case_id)
            resolved.append(hit)
    return {'referenced_proofs':resolved, 'classification':classification(root)[case_id],'case':c,'research':[r for r in load('research.json',root) if r['occurrence_id']==case_id],
            'links':links, 'issues':[r for r in load('issues.json',root) if r['occurrence_id']==case_id],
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
    targets = _lecture_targets(root)
    linked = []
    for link in links:
        sid = link["source_occurrence"]
        check(sid in ix and link["target_occurrence"] in targets, "missing link endpoint "+link["id"])
        if link["relationship"] == "equivalent_via_bijective_substitution":
            linked.append(sid)
            check(sid in ix and _resolve(link, ix[sid], targets) is not None,"reuse proof mismatch "+link["id"])
    check(sorted(linked) == sorted(c["id"] for c in rows if c["review_status"]=="equivalent_proof_reference_staged"),
          "incomplete or duplicate equivalent proof links")
    check(all(i['occurrence_id'] in ix and ix[i['occurrence_id']]['locator']['page_start']==i['source_page'] for i in issues),'issue locator mismatch')
    note_ids = {i['id']: i['occurrence_id'] for i in issues}
    check(len(note_ids) == len(issues), 'duplicate review note id')
    check(set(note_ids.values()) <= {r['occurrence_id'] for r in research}, 'review without research')
    for flag in _screening(root):
        cid = flag['occurrence_id']
        check(cid in note_ids.values(), 'missing review note '+cid)
        check(note_ids.get(flag['id'], cid) == cid, 'mismatched screening id '+flag['id'])
    return {'ok':not errors,'errors':errors,'counts':stats(root)}

def _screening(root):
    file = root / "wang400-classification/issue_register.json"
    return json.loads(file.read_text(encoding="utf-8"))["issues"]


def review(volume=None, scope=None, flagged=False, limit=100, root=paths.REPO_ROOT):
    """Join the frozen screening snapshot and later notes by source position."""
    notes, flags = {}, {}
    for item in load("issues.json", root):
        notes.setdefault(item["occurrence_id"], []).append(item)
    for item in _screening(root):
        flags.setdefault(item["occurrence_id"], []).append(
            {k: item[k] for k in ("id", "kind", "issue")})
    records = {r["occurrence_id"]: r for r in load("research.json", root)}
    items = []
    for c in load("cases.json", root):
        cid = c["id"]
        if cid not in notes or (flagged and cid not in flags):
            continue
        record = records[cid]
        if volume and volume != c["volume"]:
            continue
        if scope and scope != record["statement_scope"]:
            continue
        items.append(dict(occurrence_id=cid, volume=c["volume"], locator=c["locator"],
                          source_sha256=c["source_record"]["sha256"], title=record["title"],
                          statement_scope=record["statement_scope"], proof_ref=record["proof_ref"],
                          screening_flags=flags.get(cid, []), review_notes=notes[cid],
                          retrieval_scope=c["retrieval_scope"],
                          independent_expert_review=record["independent_expert_review"]))
    return dict(total=len(items), historical_flags=sum(len(i["screening_flags"]) for i in items),
                by_scope=dict(Counter(i["statement_scope"] for i in items)),
                items=items[:max(1, min(int(limit), 400))],
                notice="按题号合并。历史筛查仅作线索，复导说明见 review_notes，未获独立专家审核。")


def main():
    ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='command',required=True)
    for n in ('stats','verify','list'): sub.add_parser(n)
    q=sub.add_parser('search');q.add_argument('query');q.add_argument('--limit',type=int,default=20)
    q=sub.add_parser('case');q.add_argument('id')
    q=sub.add_parser('page');q.add_argument('number',type=int)
    q=sub.add_parser('filter')
    q.add_argument('--tag',action='append',default=[],help='重复传入表示同时满足')
    q.add_argument('--source-id')
    q.add_argument('--verdict',choices=['unrelated','related','same_statement','same_core_different_statement'])
    q.add_argument('--research',choices=['yes','no'])
    q.add_argument('--limit',type=int,default=20)
    q=sub.add_parser('review',help='按题号联查暂存复核说明和历史筛查记录')
    q.add_argument('--volume',choices=['v1','v2','v3','v4'])
    q.add_argument('--scope',choices=['as_stated','clarified_domain','counterexample_and_corrected_statement'])
    q.add_argument('--flagged',action='store_true',help='只列有历史筛查记录的位置')
    q.add_argument('--limit',type=int,default=100)
    a=ap.parse_args()
    if a.command=='stats':r=load('manifest.json')
    elif a.command=='verify':r=verify()
    elif a.command=='review':r=review(a.volume,a.scope,a.flagged,a.limit)
    elif a.command=='list':r=[summary(c) for c in load('cases.json')]
    elif a.command=='search':r=search(a.query,a.limit)
    elif a.command=='filter':
        from .study import candidates
        rows=candidates(a.tag,a.source_id,a.verdict,{'yes':True,'no':False}.get(a.research))
        r={'total':len(rows),'items':rows[:max(1,min(400,a.limit))],
           'notice':'仅研究候选。题源筛查含排除项，匹配分数表示相似度，不能作为出处、难度或主解依据。'}
    elif a.command=='case':r=case(a.id)
    else:
        pages=load('pages.json');
        if not 1<=a.number<=len(pages):ap.error('page out of range')
        r=pages[a.number-1]
    print(json.dumps(r,ensure_ascii=False,indent=2));return int(a.command=='verify' and not r['ok'])

if __name__=='__main__':raise SystemExit(main())
