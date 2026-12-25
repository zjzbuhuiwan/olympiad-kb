"""Cross-module problem identity lookup (v2.1).

Reads identity/problems.json (built by tools/build_identity.py) and enriches a
match with records from the teaching layer, the inequality research module and
the problem bank.  Module-local IDs are always preserved alongside the cluster.
"""
from __future__ import annotations

import os
import re
import unicodedata

from . import paths, store


def norm_key(text) -> str:
    text = unicodedata.normalize("NFKC", str(text)).casefold()
    return re.sub(r"[\s_\-–—()（）\[\]【】·.．,，、:：]+", "", text)


def load_index():
    if not paths.IDENTITY_INDEX.exists():
        return {"identities": [], "counts": {}}
    return store.read_json(paths.IDENTITY_INDEX)


def find(query: str, limit: int = 20):
    """Return (matches, total). Exact normalised alias matches win over substring."""
    query = (query or "").strip()
    if not query:
        raise ValueError("query must not be empty")
    qn = norm_key(query)
    q_lower = query.casefold()
    index = load_index()["identities"]
    exact, partial = [], []
    for it in index:
        keys = [it.get("id", ""), it.get("label", ""), *it.get("aliases", [])]
        nkeys = [norm_key(k) for k in keys if k]
        if any(k.casefold() == q_lower for k in keys if k) or qn in nkeys:
            exact.append(it)
        elif len(qn) >= 4 and any(qn in nk for nk in nkeys):
            partial.append(it)
    matched = exact if exact else partial
    return matched[:max(0, int(limit))], len(matched)


def _clip(s, n=300):
    s = (s or "").strip()
    return s if len(s) <= n else s[:n] + "…"


def lookup(query: str, full: bool = False, limit: int = 20):
    """Look up every module's records for a problem identity."""
    hits, total = find(query, limit)
    teaching = store.load_teaching_problems()
    solutions = store.load_solutions()
    operations = store.load_operations()
    cases = store.load_cases()
    tp = {x["id"]: x for x in teaching}
    cm = {x["id"]: x for x in cases}

    from . import lecture
    lecture_hits = lecture.lookup_identity(query, full=full)
    out = []
    for it in hits:
        entry = {"identity": {k: v for k, v in it.items() if k != "evidence"},
                 "evidence": it.get("evidence", []),
                 "teaching": [], "research": [], "bank": [], "bank_note": None}

        for pid in it.get("teaching_problem_ids", []):
            p = tp.get(pid)
            if not p:
                continue
            sols = [s for s in solutions if s.get("problem_id") == pid]
            ops = [o for o in operations if o.get("solution_id") in {s["id"] for s in sols}]
            if full:
                entry["teaching"].append({"problem": p, "solutions": sols, "operations": ops})
            else:
                entry["teaching"].append({
                    "id": p["id"], "source_id": p.get("source_id"), "source": p.get("source"),
                    "contest": p.get("contest"), "domain": p.get("domain"),
                    "statement_summary": _clip(p.get("statement_evidence", {}).get("summary"), 220),
                    "solution_count": len(sols), "operation_count": len(ops),
                    "solutions": [{"id": s["id"], "methods": s.get("methods", [])} for s in sols],
                })

        for cid in it.get("research_case_ids", []):
            c = cm.get(cid)
            if not c:
                continue
            if full:
                entry["research"].append(c)
            else:
                entry["research"].append({
                    "id": c["id"], "title": c.get("title"), "sections": c.get("sections", []),
                    "statement": _clip(c.get("statement"), 240),
                    "solution_count": len(c.get("solutions", [])),
                    "operation_count": len(c.get("operations", [])),
                })

        if it.get("bank_records"):
            from . import problem_bank
            if problem_bank.DB.exists():
                for br in it["bank_records"]:
                    try:
                        rec = problem_bank.get_problem(br["source_id"], include_solution=full)
                        if full:
                            entry["bank"].append(rec)
                        else:
                            r = dict(rec)
                            r["question"] = _clip(r.get("question"), 260)
                            r.pop("solution", None)
                            entry["bank"].append(r)
                    except Exception as exc:  # pragma: no cover
                        entry["bank_note"] = "bank lookup failed: " + str(exc)
            else:
                entry["bank_note"] = ("build/problems.sqlite 不存在；先运行 python3 tools/build_database.py"
                                      "（身份簇仍然返回）")
        entry["lecture"] = lecture.lookup_identity(it["id"], full=full)["results"]
        out.append(entry)
    # New lecture/bank identities need not be pre-existing teaching or inequality identities.
    seen = {e["identity"]["id"] for e in out}
    for lh in lecture_hits["results"]:
        cid = lh["canonical_id"]
        if cid in seen: continue
        if len(out) >= max(0,int(limit)): break
        bank_records = list({(m["bank"],m["source_id"]):{"source_id":m["source_id"],"bank":m["bank"],"source":m["source"]} for m in lh["bank_matches"]}.values())
        entry = {"identity":{"id":cid,"label":bank_records[0]["source"] if bank_records else cid,
                              "status":"lecture_registry_identity","bank_records":bank_records,
                              "collection_tags":lh["collection_tags"]},
                 "evidence":lh["bank_matches"],"teaching":[],"research":[],"bank":[],
                 "bank_note":None,"lecture":[lh]}
        from . import problem_bank
        if problem_bank.DB.exists():
            for b in bank_records:
                try:
                    rec = problem_bank.get_problem(b["source_id"], include_solution=False)
                    if not full: rec["question"] = _clip(rec.get("question"),260)
                    entry["bank"].append(rec)
                except Exception as exc: entry["bank_note"] = str(exc)
        out.append(entry)
        seen.add(cid)
    # v2.26 review: expose already-recorded cross-layer links in lookup
    # results as read-only associations. They never merge identity clusters.
    try:
        xlinks = store.read_json(paths.INEQUALITIES / "cross-layer-links.json").get("links", [])
    except Exception:
        xlinks = []

    def _entry_ids(e):
        ids = {e.get("identity", {}).get("id")}
        for t in e.get("teaching", []):
            ids.add(t.get("id"))
        for r in e.get("research", []):
            ids.add(r.get("id"))
        for b in e.get("bank", []):
            ids.add(b.get("source_id"))
        for lh in e.get("lecture", []):
            ids.add(lh.get("canonical_id"))
            for o in lh.get("occurrences", []):
                ids.add(o.get("id"))
        return {x for x in ids if x}

    matched_links = []
    seen_links = set()
    for e in out:
        ids = _entry_ids(e)
        matched = []
        for lk in xlinks:
            if lk.get("lecture_id") in ids or lk.get("core_case_id") in ids:
                mk = (lk.get("lecture_id"), lk.get("core_case_id"), lk.get("relation"))
                item = dict(lk, read_only=True, identity_merged=False,
                            note="已登记的跨层只读关联；不合并 identity，也不是新增证明。")
                matched.append(item)
                if mk not in seen_links:
                    seen_links.add(mk); matched_links.append(item)
        if matched:
            e["cross_layer_links"] = matched
    total = total + len({x["canonical_id"] for x in lecture_hits["results"]} - {h["id"] for h in hits})
    result = {"query": query, "total_matches": total, "full": bool(full), "results": out,
              "cross_layer_links": matched_links,
              "notice": "lookup 汇拢各模块已有记录及其显式关联；不替代模块原 ID，也不重新证明数学命题。"
                        "跨模块关联的核验状态见 cross_layer_links / evidence。"}
    if not out and query.strip().lower().startswith("wang400."):
        try:
            from . import collection_stage
            cs = collection_stage.case(query.strip())
            c = cs["case"]
            result["hint"] = {
                "kind": "staged_collection_research_only",
                "collection": "wang-inequalities-400",
                "occurrence_id": c["id"],
                "title": c.get("title"),
                "redirect_command": f"python kb.py collection case {c['id']}",
                "notice": "wang400 是 independent staged classification layer / research_only，尚未并入主 identity；请用 collection case 查看。",
            }
        except Exception:
            pass
    return result
