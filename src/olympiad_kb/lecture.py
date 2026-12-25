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
from contextlib import closing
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


def _proof_index(allb=None):
    allb = allb if allb is not None else load_all()
    return {c["id"]: (bid, c) for bid, b in allb.items() for c in b["cases"]}


def proof_available(case, batch, by_id=None, _seen=None):
    """True when the occurrence has a directly visible proof or a verified primary_reference to one.

    The legacy default view only checked direct records, hiding alias records that reuse the
    same canonical primary proof (v2.9 review 6.2).  This keeps the direct flag separate.
    """
    if visible(case, batch):
        return True
    ref = case.get("primary_reference")
    if not ref:
        return False
    if ref.startswith("ineq."):
        from . import store
        main = next((x for x in store.load_cases() if x["id"] == ref), None)
        return bool(main and main.get("solutions"))
    if by_id is None:
        by_id = _proof_index()
    hit = by_id.get(ref)
    if not hit:
        return False
    _seen = set() if _seen is None else _seen
    if case["id"] in _seen or ref in _seen:
        return False
    _seen.add(case["id"]); _seen.add(ref)
    return proof_available(hit[1], hit[0], by_id, _seen)


def _status(case, batch):
    return case.get("review_status") if batch == "lecture24" else case.get("status")


def load_identity():
    return _read(ROOT / "identity.json")


def summary(case, batch, by_id=None):
    s = {"batch": batch, "id": case["id"], "series": case.get("series"), "number": case.get("number"),
         "title": case.get("title"), "status": _status(case, batch),
         "default_proof_visible": visible(case, batch),
         "proof_available": proof_available(case, batch, by_id)}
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
    by_id = _proof_index(batches)
    out = []
    for bid in ([batch] if batch else BATCHES):
        for c in batches[bid]["cases"]:
            if series and c.get("series") != series:
                continue
            if collection and collection not in c.get("collection_tags", []):
                continue
            if not research and not proof_available(c, bid, by_id):
                continue
            out.append(summary(c, bid, by_id))
    if limit is not None:
        out = out[:max(0, int(limit))]
    return out


def search_cases(query, batch=None, series=None, research=False, limit=None, collection=None):
    q = (query or "").casefold()
    batches = load_all()
    by_id = _proof_index(batches)
    out = []
    for bid in ([batch] if batch else BATCHES):
        for c in batches[bid]["cases"]:
            if series and c.get("series") != series:
                continue
            if collection and collection not in c.get("collection_tags", []):
                continue
            if not research and not proof_available(c, bid, by_id):
                continue
            hay = json.dumps(c, ensure_ascii=False).casefold()
            if q in hay:
                out.append(summary(c, bid, by_id))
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
        with closing(sqlite3.connect(paths.REPO_ROOT / "sources" / "databases" / (bank+".db"))) as con:
            for m in reg["bank_matches"]:
                if m["bank"] != bank: continue
                result = con.execute("select question,source from questions where source_id=?", (m["source_id"],)).fetchone()
                if not result or hashlib.sha256(result[0].encode()).hexdigest() != m["question_sha256"] or result[1] != m["source"]:
                    errors.append("bank evidence mismatch "+m["occurrence_id"])
                elif all_cases[m["occurrence_id"]].get("original_bank_id") != m["source_id"]:
                    errors.append("case bank link mismatch "+m["occurrence_id"])
    for bank in ("aops", "shuzhimi"):
        with closing(sqlite3.connect((paths.REPO_ROOT / "sources" / "databases" / (bank+".db")).as_uri()+"?mode=ro", uri=True)) as con:
            for e in reg.get("related_bank_origins", []):
                if e["bank"] != bank: continue
                row = con.execute("select question,source from questions where source_id=?", (e["source_id"],)).fetchone()
                if (e["occurrence_id"] not in all_cases or not row or
                    hashlib.sha256(row[0].encode()).hexdigest() != e["question_sha256"] or row[1] != e["source"]):
                    errors.append("related bank evidence mismatch "+e["occurrence_id"])
    for bank in ("aops", "shuzhimi"):
        with closing(sqlite3.connect((paths.REPO_ROOT / "sources" / "databases" / (bank+".db")).as_uri()+"?mode=ro", uri=True)) as con:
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


# Short collection labels used in the v2.9 review (e.g. "易湃83").  These are
# lookup aliases only; retrieved identities still come from the exact membership table.
COLLECTION_SHORT_ALIASES = {
    "易湃代数一百题": ("易湃", "易湃代数", "易湃代数一百题"),
    "不等式基础真题训练": ("基础训练", "基础不等式", "不等式基础真题训练"),
    "函数方程专题讲义": ("函数方程", "函数方程专题"),
    "多项式专题讲义": ("多项式专题", "多项式专题讲义"),
    "复数与多项式2025版·第六讲": ("复数与多项式第六讲", "复数与多项式2025版第六讲"),
    "第61–80题讲义": ("第61–80题", "第61-80题"),
    "20261031不等式专题测试": ("不等式专题测试", "20261031不等式测试"),
    "20261031代数专题测试": ("代数专题测试", "20261031代数测试"),
    "代数竞赛四题（2026-11）": ("代数竞赛四题",),
    "20261107模拟联赛加试": ("模拟联赛加试", "20261107模拟联赛"),
}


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
        for short in COLLECTION_SHORT_ALIASES.get(m["collection"], ()):
            aliases.extend([f'{short}{m["number"]}', f'{short} {m["number"]}'])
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


def source_info(source_id):
    """Original lecture source metadata (lecture24 TeX/PDF or lecture25 PDF)."""
    for bid, b in load_all().items():
        for s in b["sources"]:
            if s["id"] == source_id:
                out = dict(s); out["batch"] = bid
                root = ROOT / bid
                for suffix in (".json", ".tex"):
                    cand = root / "text" / (source_id + suffix)
                    if cand.is_file():
                        out["text_file"] = "text/" + cand.name; break
                if "pages" not in out and out.get("text_file", "").endswith(".json"):
                    d = _read(root / out["text_file"]); out["pages"] = len(d.get("pages", []))
                return out
    raise ValueError("unknown lecture source: " + str(source_id))


def page_text(source_id, page):
    """Return one page of the original source text extraction (read-only).

    lecture24 paged text uses a list of {page,text} objects; lecture25 uses strings.
    """
    s = source_info(source_id); page = int(page)
    root = ROOT / s["batch"]
    tp = root / "text" / (source_id + ".json")
    if not tp.is_file():
        raise ValueError("source has no paged text: " + source_id)
    pages = _read(tp).get("pages", [])
    if not (1 <= page <= len(pages)):
        raise ValueError("page out of range 1..%d: %s" % (len(pages), page))
    item = pages[page - 1]
    txt = item.get("text", "") if isinstance(item, dict) else item
    return {"source_id": source_id, "batch": s["batch"], "page": page,
            "pages": len(pages), "text": txt}


def case_text(case_id):
    """Original lecture statement text with its source/page/line locator."""
    batches = load_all()
    for bid, b in batches.items():
        for c in b["cases"]:
            if c["id"] != case_id:
                continue
            if bid == "lecture24":
                return {"case_id": case_id, "batch": bid,
                        "source_records": c.get("source_records", []),
                        "source_ids": sorted({r["source_id"] for r in c.get("source_records", [])}),
                        "note": "lecture24 statements are exact TeX source excerpts; line locators point into text/source files."}
            s = next((x for x in b["sources"] if x["id"] == c.get("source_id")), None)
            if not s:
                raise ValueError("source missing for " + case_id)
            pages = _read(ROOT / bid / "text" / (s["id"] + ".json"))["pages"]
            lines = []
            for pg in range(c["page_start"], c["page_end"] + 1):
                ls = pages[pg - 1].splitlines()
                a = c["line_start"] - 1 if pg == c["page_start"] else 0
                end_line = c["line_end"] if pg == c["page_end"] else len(ls)
                lines.extend(ls[a:end_line])
            return {"case_id": case_id, "batch": bid, "source_id": s["id"],
                    "page_start": c["page_start"], "page_end": c["page_end"],
                    "line_start": c["line_start"], "line_end": c["line_end"],
                    "statement_raw": c.get("statement_raw"), "extracted_text": "\n".join(lines),
                    "source_text_sha256": c.get("source_text_sha256"),
                    "note": "PDF text layer is a locator, not a canonical formula transcription; check the original PDF page."}
    raise ValueError("unknown lecture case: " + str(case_id))


def proof_versions(case_id):
    """Version-level proof applicability view (v2.11 statement versions + proofs).

    v2.26 review additions:
    * resolve the whole identity cluster of the requested occurrence (e.g. both
      algebra100.042 and lecture24.algebra100.042 see the same corrected version);
    * expose direct proofs from all occurrences in the cluster;
    * attach proof records of statement versions / reviewed corrected variants using
      the same proof_id/variant/proof_sha256 fields;
    * follow primary_reference links (lecture occurrence or ineq.* core case) and
      return the reference target and traceable proof ids separately from direct proofs.
    """
    allb = load_all()
    by_id = {c["id"]: (bid, c) for bid, b in allb.items() for c in b["cases"]}

    def _cluster(q):
        reg = load_identity()
        canon = None
        for m in reg.get("memberships", []):
            if m.get("occurrence_id") == q:
                canon = m.get("canonical_id")
                break
        if canon is None:
            for m in reg.get("memberships", []):
                if m.get("canonical_id") == q:
                    canon = q
                    break
        if canon is None:
            return [q] if q in by_id else [], None
        ids = [m["occurrence_id"] for m in reg["memberships"]
               if m.get("canonical_id") == canon and m.get("occurrence_id") in by_id]
        if canon in by_id and canon not in ids:
            ids.append(canon)
        return ids, canon

    cluster_ids, canon = _cluster(case_id)
    if not cluster_ids:
        raise ValueError("unknown lecture case: " + str(case_id))
    if case_id in by_id:
        base_id = case_id
    else:
        base_id = cluster_ids[0]
    base_bid = by_id[base_id][0]
    cluster_set = set(cluster_ids)

    disc = _read(ROOT / "discovery" / "cases.json")
    recs = [r for r in disc
            if r.get("occurrence_id") in cluster_set
            or r.get("canonical_id") in cluster_set
            or (canon is not None and r.get("canonical_id") == canon)]
    # preserve first-seen order without duplicating records
    seen_rec = set()
    recs = [r for r in recs if not (r.get("id") in seen_rec or seen_rec.add(r.get("id")))]

    raw_versions = [v for v in _read(ROOT / "discovery" / "statement-versions.json")
                    if v.get("parent_id") in cluster_set]
    raw_variants = [v for v in _read(ROOT / "lecture25" / "data" / "variants.json")
                    if v.get("parent_id") in cluster_set]
    versions = []
    seen_ver = set()
    for v in raw_versions:
        vv = dict(v)
        if vv.get("version_scope") and not vv.get("statement_scope"):
            vv["statement_scope"] = vv.get("version_scope")
        if vv.get("proof"):
            vv.setdefault("proof_sha256", hashlib.sha256(vv["proof"].encode()).hexdigest())
        if vv.get("statement"):
            vv.setdefault("statement_sha256", hashlib.sha256(vv["statement"].encode()).hexdigest())
        if vv.get("id") not in seen_ver:
            versions.append(vv); seen_ver.add(vv.get("id"))
    for v in raw_variants:
        if v.get("version_scope") or v.get("statement") or v.get("proof"):
            vv = dict(v)
            vv["statement_scope"] = vv.get("version_scope") or vv.get("status")
            if vv.get("proof"):
                vv["proof_sha256"] = hashlib.sha256(vv["proof"].encode()).hexdigest()
            if vv.get("statement"):
                vv["statement_sha256"] = hashlib.sha256(vv["statement"].encode()).hexdigest()
            if vv.get("id") not in seen_ver:
                versions.append(vv); seen_ver.add(vv.get("id"))

    def _proof_entry(oid, proof_id, variant, origin, proof, statement, kind):
        e = {"proof_id": proof_id, "variant": variant, "proof_origin": origin,
             "occurrence_id": oid, "statement_scope": variant, "source_kind": kind}
        if proof is not None:
            e["proof_sha256"] = hashlib.sha256(proof.encode("utf-8")).hexdigest()
        if statement is not None:
            e["statement_sha256"] = hashlib.sha256(statement.encode("utf-8")).hexdigest()
        return e

    attached = []
    seen_pid = set()

    def _add_attached(e):
        if e["proof_id"] in seen_pid:
            return
        seen_pid.add(e["proof_id"]); attached.append(e)

    for oid in cluster_ids:
        bid, c = by_id[oid]
        if bid == "lecture24":
            for pr in c.get("approved_proofs", []):
                _add_attached(_proof_entry(oid, pr["id"], pr.get("variant", "as_stated"),
                                           pr.get("proof_origin"), pr.get("proof"),
                                           pr.get("statement"), "direct"))
        else:
            if c.get("proof"):
                variant = "as_stated" if c.get("status") == "reviewed_ai" else c.get("status")
                _add_attached(_proof_entry(oid, oid, variant, c.get("review"), c.get("proof"),
                                           c.get("statement") or c.get("statement_raw"), "direct"))
    for v in versions:
        if v.get("proof"):
            _add_attached(_proof_entry(v.get("parent_id"), v["id"],
                                       v.get("version_scope") or v.get("status"),
                                       v.get("proof_origin"), v.get("proof"),
                                       v.get("statement"), "statement_version"))

    # identity-cluster occurrence table (keeps original occurrence ids and statuses)
    occurrences = []
    for oid in cluster_ids:
        bid, c = by_id[oid]
        occurrences.append({"occurrence_id": oid, "batch": bid, "title": c.get("title"),
                            "status": _status(c, bid), "default_proof_visible": visible(c, bid),
                            "proof_available": proof_available(c, bid, by_id),
                            "primary_reference": c.get("primary_reference"),
                            "proof_version_note": c.get("proof_version_note"),
                            "canonical_candidate_id": c.get("canonical_candidate_id")})

    # primary_reference resolution (lecture occurrence or ineq.* core case)
    core_cases = None
    references = []
    ref_proofs = []
    ref_discovery_ids = []
    for oid in cluster_ids:
        bid, c = by_id[oid]
        ref = c.get("primary_reference")
        if not ref:
            continue
        item = {"from_occurrence": oid, "reference_target": ref}
        if ref in by_id:
            tbid, tc = by_id[ref]
            # find target cluster ids from identity
            treg = load_identity()
            tcanon = next((m.get("canonical_id") for m in treg["memberships"]
                           if m.get("occurrence_id") == ref), None)
            tids = {m["occurrence_id"] for m in treg["memberships"] if m.get("canonical_id") == tcanon}
            t_proofs = [p for p in attached if p.get("occurrence_id") in tids]
            t_recs = [r for r in recs if r.get("occurrence_id") in tids or r.get("canonical_id") in tids or r.get("canonical_id") == tcanon]
            item.update({"target_kind": "lecture_occurrence", "target_batch": tbid,
                         "target_title": tc.get("title"), "target_in_same_identity_cluster": ref in cluster_set,
                         "target_direct_proof_ids": [p["proof_id"] for p in t_proofs],
                         "target_discovery_record_ids": [r.get("id") for r in t_recs],
                         "resolution": "resolved lecture occurrence"})
            if not (ref in cluster_set):
                # target outside cluster: include its direct proofs as referenced proof entries
                for p in t_proofs:
                    ref_proofs.append(dict(p, from_occurrence=oid, reference_target=ref))
            ref_discovery_ids.extend(r.get("id") for r in t_recs)
        else:
            if core_cases is None:
                from . import store
                core_cases = {x["id"]: x for x in store.load_cases()}
            core = core_cases.get(ref)
            if core:
                sols = []
                for s in core.get("solutions", []):
                    sol = {"solution_id": s.get("id"), "method": s.get("method"),
                           "proof_sha256": hashlib.sha256(s.get("proof", "").encode()).hexdigest(),
                           "prerequisites": s.get("prerequisites", []),
                           "origin": s.get("origin"), "proof": s.get("proof")}
                    sols.append(sol)
                    ref_proofs.append(dict(sol, from_occurrence=oid, reference_target=ref,
                                           proof_id=s.get("id"), variant="core_research_solution",
                                           proof_origin=s.get("origin"), source_kind="referenced_core_solution"))
                item.update({"target_kind": "core_research_case", "target_title": core.get("title"),
                             "target_statement": core.get("statement"),
                             "target_solution_ids": [s.get("id") for s in sols],
                             "target_solutions": sols,
                             "target_discovery": core.get("discovery"),
                             "target_sections": core.get("sections"),
                             "resolution": "resolved existing inequality research case"})
            else:
                item.update({"target_kind": "unknown", "resolution": "primary_reference target not found"})
        references.append(item)

    return {"case_id": case_id, "batch": base_bid,
            "canonical_id": canon, "cluster_occurrence_ids": cluster_ids,
            "occurrences": occurrences,
            "discovery_records": recs,
            "statement_versions": versions,
            "attached_proofs": attached,
            "referenced_proofs": ref_proofs,
            "referenced_discovery_record_ids": sorted(set(x for x in ref_discovery_ids if x)),
            "references": references,
            "counts": {"discovery_records": len(recs), "statement_versions": len(versions),
                       "attached_proofs": len(attached), "referenced_proofs": len(ref_proofs),
                       "references": len(references)},
            "notice": "Only records whose statement_scope/variant matches the requested statement version may be cited; corrected versions are not proofs of the original statement. primary_reference proofs are referenced, not direct proofs."}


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
    p = sub.add_parser("source"); p.add_argument("id")
    p = sub.add_parser("page"); p.add_argument("id"); p.add_argument("page", type=int)
    p = sub.add_parser("text"); p.add_argument("id")
    p = sub.add_parser("proof-versions"); p.add_argument("id")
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
        elif a.cmd == "source":
            out = source_info(a.id)
        elif a.cmd == "page":
            out = page_text(a.id, a.page)
        elif a.cmd == "text":
            out = case_text(a.id)
        elif a.cmd == "proof-versions":
            out = proof_versions(a.id)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
