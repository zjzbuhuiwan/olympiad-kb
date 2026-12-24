#!/usr/bin/env python3
"""Read-only access to the lecture-import candidate batches (v2.4 + v2.5).

These are *import candidates*, not canonical algebra-inequality cases:
- IDs are import identities; no cross-repository deduplication has been done.
- lecture24 default view: only records with non-empty ``approved_proofs``.
- lecture25 default view: only ``status == "reviewed_ai"``.
- ``--research`` shows pending / false-original / missing-statement records too;
  this never implies the proof is valid.

All queries are read-only and use only the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from . import paths

ROOT = paths.RESEARCH / "lecture-imports"
BATCHES = ("lecture24", "lecture25")


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_manifest():
    return _read(ROOT / "manifest.json")


def load_batch(batch):
    root = ROOT / batch
    out = {"id": batch, "root": root,
           "manifest": _read(root / "manifest.json"),
           "cases": _read(root / "data" / "cases.json"),
           "sources": _read(root / "data" / "sources.json"),
           "issues": _read(root / "data" / "issues.json")}
    vp = root / "data" / "variants.json"
    out["variants"] = _read(vp) if vp.exists() else []
    return out


def load_all():
    return {b: load_batch(b) for b in BATCHES}


def visible(case, batch):
    """The original package's default eligibility gate."""
    if batch == "lecture24":
        return bool(case.get("approved_proofs"))
    return case.get("status") == "reviewed_ai"


def _status(case, batch):
    return case.get("review_status") if batch == "lecture24" else case.get("status")


def load_identity():
    return _read(ROOT / "identity.json")


def summary(case, batch):
    s = {"batch": batch, "id": case["id"], "series": case.get("series"), "number": case.get("number"),
         "title": case.get("title"), "status": _status(case, batch),
         "default_proof_visible": visible(case, batch)}
    s.update({k: case.get(k) for k in ("canonical_candidate_id", "original_source", "original_source_status", "original_bank_id", "verified_contest_label", "related_origin_label", "collection_tags", "primary_reference")})
    if batch == "lecture24":
        s["approved_proof_count"] = len(case.get("approved_proofs", []))
        s["proof_variants"] = [p.get("variant", "as_stated") for p in case.get("approved_proofs", [])]
        s["proof_version_note"] = case.get("proof_version_note")
        s["source_ids"] = sorted({x["source_id"] for x in case.get("source_records", [])})
    else:
        s["source_id"] = case.get("source_id")
        s["page_start"] = case.get("page_start")
        s["page_end"] = case.get("page_end")
    return s


def list_cases(batch=None, series=None, research=False, limit=None, collection=None):
    batches = load_all()
    out = []
    for bid in ([batch] if batch else BATCHES):
        for c in batches[bid]["cases"]:
            if series and c.get("series") != series:
                continue
            if collection and collection not in c.get("collection_tags", []):
                continue
            if not research and not visible(c, bid):
                continue
            out.append(summary(c, bid))
    if limit is not None:
        out = out[:max(0, int(limit))]
    return out


def search_cases(query, batch=None, series=None, research=False, limit=None, collection=None):
    q = (query or "").casefold()
    batches = load_all()
    out = []
    for bid in ([batch] if batch else BATCHES):
        for c in batches[bid]["cases"]:
            if series and c.get("series") != series:
                continue
            if collection and collection not in c.get("collection_tags", []):
                continue
            if not research and not visible(c, bid):
                continue
            hay = json.dumps(c, ensure_ascii=False).casefold()
            if q in hay:
                out.append(summary(c, bid))
    if limit is not None:
        out = out[:max(0, int(limit))]
    return out


def get_case(case_id, research=False):
    for bid, b in load_all().items():
        for c in b["cases"]:
            if c["id"] == case_id:
                if not research and not visible(c, bid) and c.get("primary_reference"):
                    target = c["primary_reference"]
                    if target.startswith("ineq."):
                        from . import store
                        main = next((x for x in store.load_cases() if x["id"] == target), None)
                        if main and main.get("solutions"):
                            return {"batch": bid, "case": dict(c, resolved_primary=main, resolution="existing inequality research")}
                    else:
                        resolved = get_case(target, False)
                        return {"batch": bid, "case": dict(c, resolved_primary=resolved["case"], resolution="linked lecture primary")}
                if not research and not visible(c, bid):
                    raise ValueError(f"{case_id} is not in the default view ({_status(c, bid)}); use --research")
                return {"batch": bid, "case": c}
    raise ValueError("unknown lecture import case: " + str(case_id))


def review(batch=None):
    out = []
    for bid in ([batch] if batch else BATCHES):
        for issue in load_batch(bid)["issues"]:
            out.append(dict(issue, batch=bid))
    return out


def variants():
    return load_batch("lecture25")["variants"]


def verify():
    """Verify file hashes, ids, source references and (v2.5) text fingerprints."""
    errors = []
    stats = {}
    for bid, b in load_all().items():
        root = b["root"]
        sources = {s["id"]: s for s in b["sources"]}
        # source bytes
        for s in b["sources"]:
            fn = s.get("path") or ("sources/" + s["filename"])
            f = root / fn
            if not f.is_file():
                errors.append(f"{bid}: missing source {fn}")
            elif hashlib.sha256(f.read_bytes()).hexdigest() != s["sha256"]:
                errors.append(f"{bid}: sha256 mismatch {fn}")
        # case ids
        ids = [c["id"] for c in b["cases"]]
        if len(ids) != len(set(ids)):
            errors.append(f"{bid}: duplicate case ids")
        for c in b["cases"]:
            if bid == "lecture24":
                for r in c.get("source_records", []):
                    if r.get("source_id") not in sources:
                        errors.append(f"{bid}: {c['id']} unknown source_id {r.get('source_id')}")
            else:
                s = sources.get(c.get("source_id"))
                if not s:
                    errors.append(f"{bid}: {c['id']} unknown source_id {c.get('source_id')}")
                    continue
                if not (1 <= c["page_start"] <= c["page_end"] <= s["pages"]):
                    errors.append(f"{bid}: {c['id']} page range invalid")
                    continue
                tp = root / "text" / (s["id"] + ".json")
                if not tp.is_file():
                    errors.append(f"{bid}: missing text {tp.name}")
                    continue
                pages = _read(tp)["pages"]
                lines = []
                for p in range(c["page_start"], c["page_end"] + 1):
                    ls = pages[p - 1].splitlines()
                    a = c["line_start"] - 1 if p == c["page_start"] else 0
                    end_line = c["line_end"] if p == c["page_end"] else len(ls)
                    lines.extend(ls[a:end_line])
                if hashlib.sha256("\n".join(lines).encode()).hexdigest() != c["source_text_sha256"]:
                    errors.append(f"{bid}: {c['id']} source_text_sha256 mismatch")
        stats[bid] = {"cases": len(b["cases"]), "sources": len(b["sources"]),
                      "issues": len(b["issues"]), "variants": len(b["variants"])}
    reg = load_identity()
    all_cases = {c["id"]: c for b in load_all().values() for c in b["cases"]}
    import sqlite3
    for bank in ("aops", "shuzhimi"):
        with sqlite3.connect(paths.REPO_ROOT / "sources" / "databases" / (bank+".db")) as con:
            for m in reg["bank_matches"]:
                if m["bank"] != bank: continue
                result = con.execute("select question,source from questions where source_id=?", (m["source_id"],)).fetchone()
                if not result or hashlib.sha256(result[0].encode()).hexdigest() != m["question_sha256"] or result[1] != m["source"]:
                    errors.append("bank evidence mismatch "+m["occurrence_id"])
                elif all_cases[m["occurrence_id"]].get("original_bank_id") != m["source_id"]:
                    errors.append("case bank link mismatch "+m["occurrence_id"])
    for bank in ("aops", "shuzhimi"):
        with sqlite3.connect((paths.REPO_ROOT / "sources" / "databases" / (bank+".db")).as_uri()+"?mode=ro", uri=True) as con:
            for e in reg.get("related_bank_origins", []):
                if e["bank"] != bank: continue
                row = con.execute("select question,source from questions where source_id=?", (e["source_id"],)).fetchone()
                if (e["occurrence_id"] not in all_cases or not row or
                    hashlib.sha256(row[0].encode()).hexdigest() != e["question_sha256"] or row[1] != e["source"]):
                    errors.append("related bank evidence mismatch "+e["occurrence_id"])
    for bank in ("aops", "shuzhimi"):
        with sqlite3.connect((paths.REPO_ROOT / "sources" / "databases" / (bank+".db")).as_uri()+"?mode=ro", uri=True) as con:
            for e in reg.get("corroborating_bank_records", []):
                if e["bank"] != bank: continue
                row = con.execute("select question,source from questions where source_id=?", (e["source_id"],)).fetchone()
                c = all_cases.get(e["occurrence_id"])
                if (not c or c.get("canonical_candidate_id") != e["canonical_id"] or not row or
                    hashlib.sha256(row[0].encode()).hexdigest() != e["question_sha256"] or row[1] != e["source"]):
                    errors.append("corroborating bank evidence mismatch "+e["occurrence_id"])
    for e in reg.get("external_source_evidence", []):
        c = all_cases.get(e["occurrence_id"])
        if (not c or not e.get("url", "").startswith("https://") or
            not e.get("locator") or e.get("match_scope") not in ("same_statement", "corrected_version", "restricted_variant")):
            errors.append("invalid external evidence "+e["occurrence_id"])
        elif e["match_scope"] == "same_statement" and c.get("verified_contest_label") != e["source_label"]:
            errors.append("external contest label mismatch "+e["occurrence_id"])
    for m in reg["memberships"]:
        c = all_cases.get(m["occurrence_id"])
        if not c or c.get("canonical_candidate_id") != m["canonical_id"] or m["collection"] not in c.get("collection_tags", []):
            errors.append("invalid membership "+m["occurrence_id"])
    for rel in reg["relations"]:
        if rel["from_id"] not in all_cases or (rel["to_id"] not in all_cases and not rel["to_id"].startswith("ineq.")):
            errors.append("invalid relation "+rel["from_id"])
    grouped = {}
    for m in reg["memberships"]:
        grouped.setdefault(m["canonical_id"], []).append(m)
    canonical = {x["id"]:x for x in reg["canonical_problems"]}
    if len(canonical) != len(reg["canonical_problems"]) or set(canonical) != set(grouped):
        errors.append("canonical registry membership groups inconsistent")
    for cid, rows in grouped.items():
        x = canonical.get(cid, {})
        if sorted(x.get("occurrence_ids", [])) != sorted(r["occurrence_id"] for r in rows) or sorted(x.get("collection_tags", [])) != sorted({r["collection"] for r in rows}):
            errors.append("canonical group mismatch "+cid)
    if len({m["occurrence_id"] for m in reg["memberships"]}) != len(reg["memberships"]):
        errors.append("duplicate collection occurrence")
    for m in reg["bank_matches"]:
        c = all_cases[m["occurrence_id"]]
        if c.get("canonical_candidate_id") != m["canonical_id"]:
            errors.append("bank canonical id mismatch "+m["occurrence_id"])
        if m.get("match_scope") == "corrected_version" and not c.get("bank_version_note"):
            errors.append("missing corrected-version warning "+m["occurrence_id"])
    for c in all_cases.values():
        if c.get("primary_reference") and (c.get("proof") or c.get("approved_proofs")):
            errors.append("duplicate proof on alias "+c["id"])
    return {"ok": not errors, "errors": errors, "batches": stats}


def lookup_identity(query, full=False):
    """Exact ID / source / collection-number reverse lookup; no fuzzy identity promotion."""
    reg = load_identity()
    q = str(query).strip().casefold()
    ids = set()
    for m in [*reg["bank_matches"], *reg.get("corroborating_bank_records", [])]:
        if q in (str(m["source_id"]).casefold(), str(m["source"]).casefold(), str(m["canonical_id"]).casefold()):
            ids.add(m["canonical_id"])
    canonical_by_occ = {m["occurrence_id"]: m["canonical_id"] for m in reg["memberships"]}
    for ev in reg.get("external_source_evidence", []):
        if ev["match_scope"] in ("same_statement", "corrected_version"):
            labels = [ev["source_label"], *ev.get("source_aliases", [])]
            if q in [str(x).strip().casefold() for x in labels]:
                ids.add(canonical_by_occ[ev["occurrence_id"]])
    for m in reg["memberships"]:
        aliases = [m["occurrence_id"], m["canonical_id"], f'{m["collection"]}{m["number"]}', f'{m["collection"]} {m["number"]}']
        if q in (str(a).casefold() for a in aliases):
            ids.add(m["canonical_id"])
    allb = load_all()
    by_id = {c["id"]:(bid,c) for bid,b in allb.items() for c in b["cases"]}
    out = []
    for cid in sorted(ids):
        identity = next(x for x in reg["canonical_problems"] if x["id"] == cid)
        occurrences = []
        proofs = []
        referenced = set()
        for oid in identity["occurrence_ids"]:
            bid,c = by_id[oid]
            item = summary(c,bid)
            occurrences.append(item)
            if not full: continue
            if visible(c,bid):
                if bid == "lecture24":
                    proofs.extend({"occurrence_id":oid, **p} for p in c["approved_proofs"])
                else:
                    proofs.append({"occurrence_id":oid,"statement":c.get("statement"),"proof":c["proof"],"variant":"as_stated","review_status":c.get("review")})
            elif c.get("primary_reference", "").startswith("ineq.") and c["primary_reference"] not in referenced:
                from . import store
                master = next((r for r in store.load_cases() if r["id"] == c["primary_reference"]), None)
                if master:
                    proofs.append({"research_case_id":master["id"],"statement":master["statement"],"solutions":master["solutions"],"review_status":master.get("mathematical_review")})
                    referenced.add(master["id"])
        entry = {"canonical_id":cid,"collection_tags":identity["collection_tags"],"occurrences":occurrences,
                 "bank_matches":[m for m in reg["bank_matches"] if m["canonical_id"] == cid],
                 "memberships":[m for m in reg["memberships"] if m["canonical_id"] == cid]}
        entry["external_source_evidence"] = [e for e in reg.get("external_source_evidence", []) if e["occurrence_id"] in identity["occurrence_ids"]]
        entry["related_bank_origins"] = [e for e in reg.get("related_bank_origins", []) if e["occurrence_id"] in identity["occurrence_ids"]]
        entry["corroborating_bank_records"] = [e for e in reg.get("corroborating_bank_records", []) if e["canonical_id"] == cid]
        if full: entry["approved_primary_proofs"] = proofs
        out.append(entry)
    return {"query":query,"total":len(out),"results":out,
            "notice":"仅精确身份关联；题库原解不是已复核证明。corrected_version 只对应校勘后版本。"}

def provenance(query=None):
    """Evidence lookup; related variants remain separate from exact identities."""
    reg = load_identity()
    q = str(query or "").strip().casefold()
    return {key: [e for e in reg.get(key, []) if not q or q in json.dumps(e, ensure_ascii=False).casefold()]
            for key in ("bank_matches", "external_source_evidence", "related_bank_origins", "corroborating_bank_records")}


def combined_stats():
    m = load_manifest()
    allb = load_all()
    return {"schema": m.get("schema"), "version": m.get("version"),
            "totals": m.get("totals"), "batches": m.get("batches"), "identity_counts": m.get("identity_counts"),
            "verified_counts": {bid: {"cases": len(b["cases"]), "sources": len(b["sources"]),
                                       "issues": len(b["issues"]), "variants": len(b["variants"])}
                                for bid, b in allb.items()}}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kb.py lecture", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stats")
    sub.add_parser("verify")
    p = sub.add_parser("list"); p.add_argument("--batch", choices=BATCHES); p.add_argument("--series"); p.add_argument("--collection"); p.add_argument("--research", action="store_true"); p.add_argument("--limit", type=int)
    p = sub.add_parser("search"); p.add_argument("query"); p.add_argument("--batch", choices=BATCHES); p.add_argument("--series"); p.add_argument("--collection"); p.add_argument("--research", action="store_true"); p.add_argument("--limit", type=int)
    p = sub.add_parser("case"); p.add_argument("id"); p.add_argument("--research", action="store_true")
    p = sub.add_parser("review"); p.add_argument("--batch", choices=BATCHES)
    sub.add_parser("variants")
    sub.add_parser("origins")
    p = sub.add_parser("provenance"); p.add_argument("query", nargs="?")
    sub.add_parser("relations")
    sub.add_parser("collections")
    p = sub.add_parser("lookup"); p.add_argument("query"); p.add_argument("--full", action="store_true")
    p = sub.add_parser("memberships"); p.add_argument("--collection")
    a = parser.parse_args(argv if argv is not None else sys.argv[1:])
    try:
        if a.cmd == "stats":
            out = combined_stats()
        elif a.cmd == "verify":
            out = verify(); print(json.dumps(out, ensure_ascii=False, indent=2)); return 0 if out["ok"] else 1
        elif a.cmd == "list":
            out = list_cases(a.batch, a.series, a.research, a.limit, a.collection)
        elif a.cmd == "search":
            out = search_cases(a.query, a.batch, a.series, a.research, a.limit, a.collection)
        elif a.cmd == "case":
            out = get_case(a.id, a.research)["case"]
        elif a.cmd == "review":
            out = review(a.batch)
        elif a.cmd == "variants":
            out = variants()
        elif a.cmd == "lookup":
            out = lookup_identity(a.query, a.full)
        elif a.cmd == "provenance":
            out = provenance(a.query)
        elif a.cmd == "origins":
            out = load_identity()["bank_matches"]
        elif a.cmd == "relations":
            out = load_identity()["relations"]
        elif a.cmd == "memberships":
            out = [m for m in load_identity()["memberships"] if not a.collection or m["collection"] == a.collection]
        elif a.cmd == "collections":
            from collections import Counter
            out = dict(Counter(m["collection"] for m in load_identity()["memberships"]))
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
