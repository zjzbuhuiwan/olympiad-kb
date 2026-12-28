#!/usr/bin/env python3
"""Read and verify version-bound mathematical discovery research."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(root, rel):
    return json.loads((root / rel).read_text(encoding="utf-8"))
PREFIX="research/lecture-imports/"
D=PREFIX+"discovery/"
def assets(root=ROOT):
    return load(root,D+"cases.json"),load(root,D+"methods.json"),load(root,D+"tag-index.json")
def taxonomy_assets(root=ROOT):
    return load(root,D+"taxonomy.json"),load(root,D+"canonical-tag-index.json"),load(root,D+"tag-theme-index.json")
def proof_index(root=ROOT):
    out={}
    for batch in ("lecture24","lecture25"):
        for c in load(root,PREFIX+batch+"/data/cases.json"):
            for p in c.get("approved_proofs",[]):
                out[p["id"]]=(c["id"],p.get("variant","as_stated"),p["proof"],c.get("canonical_candidate_id",c["id"]),set(p["source_ids"]))
            if batch=="lecture25" and c.get("status")=="reviewed_ai" and c.get("proof"):
                out[c["id"]]=(c["id"],"as_stated",c["proof"],c.get("canonical_candidate_id",c["id"]),{c["source_id"]})
    canonical={c["id"]:c.get("canonical_candidate_id",c["id"]) for batch in ("lecture24","lecture25") for c in load(root,PREFIX+batch+"/data/cases.json")}
    for v in load(root,PREFIX+"lecture25/data/variants.json")+load(root,D+"statement-versions.json"):
        if v["status"]=="reviewed_ai" and v.get("statement") and v.get("proof"):
            out[v["id"]]=(v["parent_id"],v["version_scope"],v["proof"],canonical[v["parent_id"]],{v["source_id"]})
    return out
def verify_batch_10(root, discovery):
    """Check stored source lines and separate direct proofs from restricted versions."""
    errors = []
    batch = load(root, PREFIX+"342-research-batch-10.json")
    cases = {c["id"]: c for c in load(root, PREFIX+"lecture24/data/cases.json")
             if c.get("research_batch") == batch["batch_id"]}
    versions = {v["id"]: v for v in load(root, D+"statement-versions.json")}
    raw = (root / PREFIX / "lecture24/sources/algebra_100_problems.tex").read_text(encoding="utf-8")
    lines = raw.splitlines()
    def digest(s):
        return hashlib.sha256(s.encode("utf-8")).hexdigest()
    if (not cases or len(cases) != len(batch["records"])
            or set(cases) != {i["case_id"] for i in batch["records"]}):
        return ["incomplete lecture research batch 10"]
    for item in batch["records"]:
        cid, ref = item["case_id"], item["proof_ref"]
        case = cases[cid]
        row = discovery.get(item["discovery_id"], {})
        loc = item["source_locator"]
        source = [s["text"] for s in case["source_records"]
                  if s["source_id"] == item["source_id"] and s["locator"] == loc]
        original = "\n".join(lines[loc["line_start"]-1:loc["line_end"]]).strip()
        if (len(source) != 1 or source[0].strip() != original or digest(source[0]) != item["source_record_sha256"]
                or row.get("proof_ref") != ref or row.get("occurrence_id") != cid
                or row.get("statement_scope") != item["statement_scope"]
                or row.get("source_ids") != [item["source_id"]]):
            errors.append("batch 10 source mismatch "+cid)
            continue
        if item["statement_scope"] == "as_stated":
            proof = next((p for p in case["approved_proofs"] if p["id"] == ref), {})
            if proof.get("statement") != original.partition("\\item")[2].strip():
                errors.append("batch 10 statement not extracted from source "+cid)
        else:
            proof = versions.get(ref, {})
            if (case["approved_proofs"] or case.get("primary_reference") or proof.get("parent_id") != cid
                    or proof.get("source_locator") != loc or proof.get("version_scope") != item["statement_scope"]):
                errors.append("batch 10 restricted scope mismatch "+cid)
        for field in ("proof", "statement"):
            fingerprint = digest(proof.get(field, ""))
            if any(x.get(field+"_sha256") != fingerprint for x in (row, item)):
                errors.append("batch 10 "+field+" mismatch "+ref)
    return errors


def verify(root=ROOT):
    records,methods,tags=assets(root)
    proofs=proof_index(root)
    errors=[]
    # Batches 07 to 09 bind the statement as well as the proof.
    direct = {p["id"]: (c, p) for c in load(root, PREFIX+"lecture24/data/cases.json")
              for p in c.get("approved_proofs", [])}
    discovery = {r["id"]: r for r in records}
    errors.extend(verify_batch_10(root, discovery))
    claimed = set()
    for number in ("07", "08", "09"):
        batch = load(root, PREFIX+"342-research-batch-"+number+".json")
        for item in batch["records"]:
            ref = item["proof_ref"]
            row = discovery.get(item["discovery_id"], {})
            if ref not in direct or ref in claimed or ref != row.get("proof_ref"):
                errors.append("batch reference mismatch "+ref)
                continue
            claimed.add(ref)
            case, proof = direct[ref]
            if (case["id"] != item["case_id"] or case.get("research_batch") != batch["batch_id"]
                    or item["source_id"] not in proof["source_ids"]
                    or item["statement_scope"] != row["statement_scope"]
                    or not any(s["source_id"] == item["source_id"] and s["locator"] == item["source_locator"]
                               for s in case["source_records"])):
                errors.append("batch provenance mismatch "+ref)
            for field in ("proof", "statement"):
                digest = hashlib.sha256(proof[field].encode("utf-8")).hexdigest()
                if item.get(field+"_sha256") != digest or row.get(field+"_sha256") != digest:
                    errors.append("batch "+field+" fingerprint mismatch "+ref)
        expected = {k for k, (c, _) in direct.items() if c.get("research_batch") == batch["batch_id"]}
        if not expected or expected != {i["proof_ref"] for i in batch["records"]}:
            errors.append("incomplete lecture research batch "+number)
    seen=set(); opids=set(); actual={}
    source_ids={s["id"] for b in ("lecture24","lecture25") for s in load(root,PREFIX+b+"/data/sources.json")}
    for r in records:
        rid=r["id"]; pref=r["proof_ref"]
        if rid in seen: errors.append("duplicate record "+rid)
        seen.add(rid)
        p=proofs.get(pref)
        if not p: errors.append("missing proof "+pref)
        elif (r["occurrence_id"],r["statement_scope"],r["proof_sha256"],r["canonical_id"],set(r["source_ids"]))!=(p[0],p[1],hashlib.sha256(p[2].encode()).hexdigest(),p[3],p[4]):
            errors.append("proof or scope mismatch "+rid)
        if not set(r["source_ids"])<=source_ids: errors.append("unknown source "+rid)
        if not r["tags"] or len(set(r["tags"]))!=len(r["tags"]): errors.append("invalid tags "+rid)
        for t in r["tags"]:actual.setdefault(t,[]).append(rid)
        if not all(r.get(k) for k in ("title","obstacle","transfer","boundary","exploration","operations")): errors.append("incomplete analysis "+rid)
        for op in r["operations"]:
            if op["id"] in opids: errors.append("duplicate operation "+op["id"])
            opids.add(op["id"])
            if op["role"] not in ("breakthrough","support","routine"): errors.append("bad role "+op["id"])
            dims=op["four_dimensions"]
            if set(dims)!={"knowledge","operation","discovery","understanding"} or not all(isinstance(v,str) and v.strip() for v in dims.values()): errors.append("incomplete dimensions "+op["id"])
    if actual!=tags: errors.append("tag index mismatch")
    # v2.17 canonical tags and themes
    tax,cidx,tidx=taxonomy_assets(root)
    nodes={n["id"]:n for n in tax["nodes"]}; rawmap=tax["raw_tag_to_canonical"]
    themes={t["id"] for t in tax["themes"]}
    if not set(rawmap)=={t for r in records for t in r["tags"]}: errors.append("taxonomy raw tag coverage mismatch")
    for n in tax["nodes"]:
        if n.get("theme") not in themes or n.get("kind") not in tax.get("kinds",{}): errors.append("taxonomy node invalid "+n["id"])
    actual_canon={}; actual_theme={}
    for r in records:
        cs=r.get("canonical_tags")
        if not isinstance(cs,list) or not cs or len(set(cs))!=len(cs): errors.append("invalid canonical_tags "+r["id"]); continue
        want={rawmap.get(t,t) for t in r["tags"]}
        if set(cs)!=want: errors.append("canonical tags not derived from raw "+r["id"]); continue
        for c in cs:
            if c not in nodes: errors.append("unknown canonical tag "+c)
            actual_canon.setdefault(c,[]).append(r["id"])
        ths=r.get("tag_themes"); exp=sorted({nodes[c]["theme"] for c in cs if c in nodes})
        if ths!=exp: errors.append("tag_themes mismatch "+r["id"])
        for th in (ths or []): actual_theme.setdefault(th,[]).append(r["id"])
    if actual_canon!=cidx: errors.append("canonical tag index mismatch")
    if {k:actual_theme.get(k,[]) for k in themes}!=tidx: errors.append("tag theme index mismatch")
    refs={r["proof_ref"] for r in records}
    methodids=set()
    for m in methods:
        if m["id"] in methodids or len(m["case_refs"])<2 or not set(m["case_refs"])<=refs:
            errors.append("invalid method "+m["id"])
        methodids.add(m["id"])
    declared=load(root,D+"manifest.json")["counts"]
    variant_rows = load(root,D+"statement-versions.json")+load(root,PREFIX+"lecture25/data/variants.json")
    vrefs = {v["id"] for v in variant_rows if v["status"]=="reviewed_ai" and v.get("proof")}
    if not vrefs <= refs: errors.append("unindexed statement version")
    by_ref = {r["proof_ref"]:r for r in records}
    for v in variant_rows:
        if "statement_sha256" in v:
            digest = hashlib.sha256(v["statement"].encode("utf-8")).hexdigest()
            if digest != v["statement_sha256"] or digest != by_ref.get(v["id"],{}).get("statement_sha256"):
                errors.append("version statement fingerprint mismatch "+v["id"])
        if "proof_sha256" in v and v["proof_sha256"]!=hashlib.sha256(v["proof"].encode("utf-8")).hexdigest():
            errors.append("version proof fingerprint mismatch "+v["id"])
    actual_counts={"research_records":len(records),"distinct_occurrences":len({r["occurrence_id"] for r in records}),"distinct_canonical_candidates":len({r["canonical_id"] for r in records}),"operations":len(opids),"tags":len(tags),"method_profiles":len(methods),"new_version_specific_proofs":len(vrefs)}
    if declared!=actual_counts: errors.append("research counts mismatch")
    return {"ok":not errors,"errors":errors,"counts":actual_counts}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command",choices=["verify","list","case","tag","tag-info","theme","taxonomy","methods","versions"])
    ap.add_argument("query",nargs="?",default="")
    a=ap.parse_args()
    if a.command=="verify":
        result=verify()
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return int(not result["ok"])
    records,methods,tags=assets()
    if a.command=="taxonomy":
        tax=load(ROOT,D+"taxonomy.json"); ti=load(ROOT,D+"tag-theme-index.json")
        print(json.dumps({"themes":[{"id":t["id"],"description":t["description"],"records":len(ti.get(t["id"],[]))} for t in tax["themes"]],"stats":tax["stats"]},ensure_ascii=False,indent=2)); return 0
    if a.command=="tag-info":
        tax=load(ROOT,D+"taxonomy.json"); cidx=load(ROOT,D+"canonical-tag-index.json")
        cid=tax["raw_tag_to_canonical"].get(a.query,a.query)
        node=next((n for n in tax["nodes"] if n["id"]==cid),None)
        print(json.dumps({"query":a.query,"canonical":cid,"node":node,"records":cidx.get(cid,[])},ensure_ascii=False,indent=2)); return 0
    if a.command=="theme":
        ti=load(ROOT,D+"tag-theme-index.json"); ids=set(ti.get(a.query,[]))
        result=[{"id":r["id"],"title":r["title"],"canonical_tags":r.get("canonical_tags",[])} for r in records if r["id"] in ids]
        print(json.dumps({"theme":a.query,"total":len(result),"items":result},ensure_ascii=False,indent=2)); return 0
    if a.command=="list": result=[{k:r[k] for k in ("id","title","statement_scope","tags")} for r in records]
    elif a.command=="case": result=[r for r in records if a.query in (r["id"],r["occurrence_id"],r["canonical_id"],r["proof_ref"])]
    elif a.command=="tag":
        tax=load(ROOT,D+"taxonomy.json"); cidx=load(ROOT,D+"canonical-tag-index.json")
        cid=tax["raw_tag_to_canonical"].get(a.query,a.query); ids=set(tags.get(a.query,[]))|set(cidx.get(cid,[]))
        result=[r for r in records if r["id"] in ids]
    elif a.command=="methods": result=[m for m in methods if not a.query or a.query==m["id"]]
    else: result=[v for v in load(ROOT,PREFIX+"lecture25/data/variants.json")+load(ROOT,D+"statement-versions.json") if v.get("status")=="reviewed_ai" and (not a.query or a.query in (v["id"],v["parent_id"]))]
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
