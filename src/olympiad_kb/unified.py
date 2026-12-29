"""One-query cross-domain discovery over the v2.1 knowledge base.

Groups: problem identity, knowledge nodes, pedagogy (problems / solutions /
operations), inequality method sections, research cases, research tools,
supplements, and the problem bank (question + source).  All matches are
literal substring heuristics for recall, never proof or exhaustiveness.
"""
from __future__ import annotations

import json
import os

from . import paths, store


def _clip(text, n=240):
    text = (text or "").strip().replace("\n", " ")
    return text if len(text) <= n else text[:n] + "…"


def _hay(obj):
    return json.dumps(obj, ensure_ascii=False).casefold()


def _bank_collect(kwargs, limit):
    """Collect up to ``limit`` bank rows, paginating past the per-call cap of 30."""
    from . import problem_bank
    rows, total, offset = [], None, 0
    while len(rows) < limit:
        page = min(30, limit - len(rows))
        res = problem_bank.search_problems(**kwargs, limit=page, offset=offset)
        if total is None:
            total = res.get("records", 0)
        batch = res.get("results", [])
        if not batch:
            break
        rows.extend(batch)
        offset += len(batch)
        if offset >= total:
            break
    return rows, (total or 0)


def search(query: str, limit: int = 10) -> dict:
    query = (query or "").strip()
    limit = max(1, min(int(limit), 50))
    if not query:
        raise ValueError("query must not be empty")
    q = query.casefold()
    out = {"query": query, "limit": limit,
           "notice": "字面检索的召回结果；不是数学分类、正确性认证或穷尽性声明。"}

    from . import titu
    out["titu_positions"] = titu.search(query, limit)
    from . import collection_stage
    out["staged_collection_candidates"] = collection_stage.search(query, limit)

    # --- identity index: knows every alias / module id ---------------------
    from . import identity
    ids, id_total = identity.find(query, limit=limit)
    out["identity"] = {"total": id_total,
                       "items": [{"id": x["id"], "label": x.get("label"), "status": x.get("status"),
                                  "teaching_problem_ids": x.get("teaching_problem_ids", []),
                                  "research_case_ids": x.get("research_case_ids", []),
                                  "bank_records": [r["source_id"] for r in x.get("bank_records", [])]}
                                 for x in ids]}

    # --- knowledge nodes ---------------------------------------------------
    know = []
    for n in store.load_knowledge_nodes():
        hay = " ".join([n.get("name", ""), *n.get("aliases", []), n.get("definition", "")]).casefold()
        if q in hay:
            know.append({"id": n["id"], "name": n["name"], "domain": n.get("domain"),
                         "aliases": n.get("aliases", []),
                         "summary": _clip(n.get("definition"), 160)})
    out["knowledge"] = {"total": len(know), "items": know[:limit]}

    # --- pedagogy layer ----------------------------------------------------
    tp = [x for x in store.load_teaching_problems() if q in _hay(x)]
    ts = [x for x in store.load_solutions() if q in _hay(x)]
    to = [x for x in store.load_operations() if q in _hay(x)]
    out["teaching"] = {
        "problems": {"total": len(tp), "items": [{"id": x["id"], "source": x.get("source"),
                                                     "contest": x.get("contest")} for x in tp[:limit]]},
        "solutions": {"total": len(ts), "items": [{"id": x["id"], "problem_id": x.get("problem_id")} for x in ts[:limit]]},
        "operations": {"total": len(to), "items": [{"id": x["id"], "solution_id": x.get("solution_id"),
                                                       "name": x.get("name")} for x in to[:limit]]},
    }

    # --- method sections (merged v0.6/v1.5/v1.6 catalogue) -----------------
    sec = []
    for x in store.load_sections():
        hay = " ".join([x.get("id", ""), x.get("title", ""), x.get("summary", ""),
                        x.get("chapter_title", "")]).casefold()
        if q in hay or x.get("id") == query.strip():
            sec.append({"id": x["id"], "chapter": x.get("chapter_title"), "title": x.get("title"),
                        "status": x.get("status"),
                        "research_case_ids": x.get("research_case_ids", []),
                        "supplementary_case_ids": x.get("supplementary_case_ids", []),
                        "supplement_ids": x.get("supplement_ids", []),
                        "tool_ids": x.get("tool_ids", [])})
    out["sections"] = {"total": len(sec), "items": sec[:limit]}

    # --- inequality research cases ----------------------------------------
    from . import research
    cases, cat, profiles = store.load_cases(), store.load_sections(), store.load_profiles()
    hits = research.related_search(query, cases, cat, profiles)
    items = []
    for c, reasons in hits[:limit]:
        items.append({"id": c["id"], "title": c.get("title"),
                      "sections": c.get("sections"), "match_reasons": reasons,
                      "statement": _clip(c.get("statement"), 200)})
    out["research_cases"] = {"total": len(hits), "items": items}

    # --- mathematical tools (lemmas) --------------------------------------
    tools = [t for t in store.read_json(paths.INEQUALITIES / "tools.json") if q in _hay(t)]
    out["research_tools"] = {"total": len(tools),
                              "items": [{"id": t["id"], "title": t.get("title"), "kind": t.get("kind"),
                                         "sections": t.get("sections", [])} for t in tools[:limit]]}

    # Independent method research, with typed evidence rather than section membership alone.
    methods = [m for m in store.read_json(paths.INEQUALITIES / "method-research.json")
               if any(research.hit(v, m) for v in research.variants(query))]
    out["research_methods"] = {"total": len(methods), "items": methods[:limit],
                               "note": "case_relations distinguish proof use from source-section membership"}
    # --- supplements -------------------------------------------------------
    supps = [s for s in store.load_supplements() if q in _hay(s)]
    out["supplements"] = {"total": len(supps),
                           "items": [{"id": s["id"], "case_id": s.get("case_id"), "section": s.get("section"),
                                      "type": s.get("type"), "mechanism": _clip(s.get("mechanism"), 160),
                                      "proof": _clip(s.get("proof"), 200)} for s in supps[:limit]]}

    # --- problem bank (derived SQLite; optional for this command) --------
    db_path = paths.Path(os.environ.get("OLYMPIAD_DB", paths.DEFAULT_DB))
    if db_path.exists():
        try:
            qrows, qtotal = _bank_collect({"question": query}, limit)
            srows, stotal = _bank_collect({"source": query}, limit)
            merged, order = {}, []
            for r in qrows:
                sid = r.get("source_id")
                if sid not in merged:
                    merged[sid] = dict(r, matched_by=["question"])
                    order.append(sid)
            for r in srows:
                sid = r.get("source_id")
                if sid in merged:
                    if "source" not in merged[sid]["matched_by"]:
                        merged[sid]["matched_by"].append("source")
                elif sid not in merged:
                    merged[sid] = dict(r, matched_by=["source"])
                    order.append(sid)
            out["problem_bank"] = {"totals": {"question": qtotal, "source": stotal},
                                   "items": [{"source_id": merged[s].get("source_id"),
                                              "bank": merged[s].get("bank"),
                                              "source": merged[s].get("source"),
                                              "year": merged[s].get("year"),
                                              "raw_score": merged[s].get("raw_score"),
                                              "difficulty": merged[s].get("difficulty"),
                                              "matched_by": merged[s]["matched_by"],
                                              **{k: merged[s][k] for k in
                                                 ("tags", "exam_excluded", "exam_reason", "exam_review", "titu_links")
                                                 if k in merged[s]},
                                              "preview": merged[s].get("preview")}
                                             for s in order[:limit]]}
        except Exception as exc:  # pragma: no cover - defensive
            out["problem_bank"] = {"error": str(exc)}
    else:
        out["problem_bank"] = {"totals": None,
                               "note": "build/problems.sqlite 不存在；先运行 python3 tools/build_database.py"}
    # --- lecture-import candidates (default view only) -------------------
    from . import lecture as _lecture
    _lhits = _lecture.search_cases(query, research=False, limit=None)
    out["lecture_imports"] = {"total": len(_lhits), "items": _lhits[:limit],
                              "note": "讲义导入候选，默认仅 approved_proofs / reviewed_ai；未跨库去重。research 用 kb.py lecture search --research"}

    # --- v2.17 lecture-imports discovery research layer -------------------
    try:
        _dd = paths.RESEARCH / "lecture-imports" / "discovery"
        _recs = json.loads((_dd / "cases.json").read_text(encoding="utf-8"))
        _meths = json.loads((_dd / "methods.json").read_text(encoding="utf-8"))
        _tax = json.loads((_dd / "taxonomy.json").read_text(encoding="utf-8"))
        _cidx = json.loads((_dd / "canonical-tag-index.json").read_text(encoding="utf-8"))
        _nodes = {n["id"]: n for n in _tax["nodes"]}
        _qcid = _tax.get("query_aliases", {}).get(query, _tax["raw_tag_to_canonical"].get(query, query))
        _tag_hits = [n for n in _tax["nodes"] if q in n["id"].casefold() or any(q in a.casefold() for a in n.get("aliases", [])) or n["id"] == _qcid]
        _ids = {rid for n in _tag_hits for rid in _cidx.get(n["id"], [])}
        _dr = [r for r in _recs if r["id"] in _ids or q in json.dumps(r, ensure_ascii=False).casefold()]
        out["discovery_records"] = {"total": len(_dr), "items": [
            {"id": r["id"], "occurrence_id": r["occurrence_id"], "title": r["title"],
             "statement_scope": r.get("statement_scope"), "proof_ref": r["proof_ref"],
             "canonical_tags": r.get("canonical_tags", []), "tag_themes": r.get("tag_themes", [])} for r in _dr[:limit]],
            "note": "v2.17：discovery research layer; literal/tag/alias recall，不替代证明验证"}
        _dm = [m for m in _meths if q in json.dumps(m, ensure_ascii=False).casefold()]
        out["discovery_methods"] = {"total": len(_dm), "items": [
            {"id": m["id"], "title": m["title"], "case_refs": m.get("case_refs", []),
             "mechanism": _clip(m.get("mechanism"), 180)} for m in _dm[:limit]]}
        out["discovery_tags"] = {"total": len(_tag_hits), "items": [
            {"id": n["id"], "kind": n["kind"], "theme": n["theme"],
             "records": len(_cidx.get(n["id"], []))} for n in _tag_hits[:limit]],
            "note": "canonical tags; use kb.py search / research_lecture.py tag-info for aliases"}
    except Exception as exc:  # pragma: no cover - defensive
        out["discovery_records"] = {"error": str(exc)}

    return out
