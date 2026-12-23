"""One-query cross-domain discovery over the v2.0 knowledge base.

Scope: problem bank (needs build/problems.sqlite), knowledge nodes,
inequality method sections, and algebra-inequality research cases.
All matches are literal/substring heuristics for discovery, never mathematical
proof or a claim of exhaustiveness.
"""
from __future__ import annotations

import os

from . import paths, store


def _clip(text, n=240):
    text = (text or "").strip().replace("\n", " ")
    return text if len(text) <= n else text[:n] + "…"


def search(query: str, limit: int = 10) -> dict:
    query = (query or "").strip()
    limit = max(1, min(int(limit), 50))
    if not query:
        raise ValueError("query must not be empty")
    q = query.casefold()
    out = {"query": query, "limit": limit,
           "notice": "字面检索的召回结果；不是数学分类、正确性认证或穷尽性声明。"}

    # --- knowledge nodes ---------------------------------------------------
    know = []
    for n in store.load_knowledge_nodes():
        hay = " ".join([n.get("name", ""), *n.get("aliases", []), n.get("definition", "")]).casefold()
        if q in hay:
            know.append({"id": n["id"], "name": n["name"], "domain": n.get("domain"),
                         "aliases": n.get("aliases", []),
                         "summary": _clip(n.get("definition"), 160)})
    out["knowledge"] = {"total": len(know), "items": know[:limit]}

    # --- method sections (merged v0.6/v1.5 catalogue) ---------------------
    sec = []
    for x in store.load_sections():
        hay = " ".join([x.get("title", ""), x.get("summary", ""), x.get("chapter_title", "")]).casefold()
        if q in hay:
            sec.append({"id": x["id"], "chapter": x.get("chapter_title"), "title": x.get("title"),
                        "researched": bool(x.get("research_case_ids")),
                        "research_case_ids": x.get("research_case_ids", [])[:limit]})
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

    # --- problem bank (derived SQLite; optional for this command) --------
    db_path = paths.Path(os.environ.get("OLYMPIAD_DB", paths.DEFAULT_DB))
    if db_path.exists():
        from . import problem_bank
        try:
            res = problem_bank.search_problems(question=query, limit=limit)
            out["problem_bank"] = {"total": res.get("records", 0),
                                   "items": [{"source_id": r.get("source_id"), "bank": r.get("bank"),
                                              "source": r.get("source"), "year": r.get("year"),
                                              "preview": r.get("preview")} for r in res.get("results", [])]}
        except Exception as exc:  # pragma: no cover - defensive
            out["problem_bank"] = {"error": str(exc)}
    else:
        out["problem_bank"] = {"total": None,
                               "note": "build/problems.sqlite 不存在；先运行 python3 tools/build_database.py"}
    return out
