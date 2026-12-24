#!/usr/bin/env python3
"""Build identity/problems.json — the cross-module problem identity index.

The index never replaces module-local IDs.  It only clusters the records that
already point at the same problem:

* teaching ``problems.json``: ``source_id`` is a key of the problem bank;
* research ``cases/*.json``: every ``database_links[]`` entry names a bank
  ``source_id`` (statement hash checked when the link was recorded);
* a normalised-title equality between a teaching id and a research title is
  recorded as extra candidate evidence (never silently promoted to a fact).

Run after changing teaching/research links:

    python3 tools/build_database.py        # needed: bank metadata is read from it
    python3 tools/build_identity.py
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import paths, store, version  # noqa: E402


def norm_key(text: str) -> str:
    text = unicodedata.normalize("NFKC", str(text)).casefold()
    return re.sub(r"[\s_\-–—()（）\[\]【】·.．,，、:：]+", "", text)


def bank_norm(bank: str) -> str:
    return "shuzhimi" if bank in ("数之谜", "shuzhimi") else bank


def build(db_path=None):
    db_path = Path(db_path or paths.DEFAULT_DB)
    if not db_path.exists():
        raise SystemExit("build/problems.sqlite not found; run python3 tools/build_database.py first")
    con = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    bank_rows = {r["source_id"]: dict(r) for r in con.execute(
        "select source_id,bank,source,contest,year,number,raw_score,calibrated_score,difficulty,solution_state from p")}
    con.close()

    teaching = store.load_teaching_problems()
    cases = store.load_cases()

    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    t_node = {p["id"]: "teaching:" + p["id"] for p in teaching}
    r_node = {c["id"]: "research:" + c["id"] for c in cases}
    b_node = {}

    def bank_node(bank, source_id):
        key = "bank:" + bank_norm(bank) + "|" + source_id
        b_node[(bank_norm(bank), source_id)] = key
        return key

    for p in teaching:
        find(t_node[p["id"]])
        src = p.get("source_id", "")
        if src and src in bank_rows:
            union(t_node[p["id"]], bank_node(bank_rows[src]["bank"], src))
    for c in cases:
        find(r_node[c["id"]])
        for link in c.get("database_links", []):
            union(r_node[c["id"]], bank_node(link["bank"], link["source_id"]))

    # Candidate evidence: identical normalised title between a teaching id and
    # a research title.  This does not create a cluster unless a real id/link
    # already connects them (in the current data it only corroborates).
    title_candidates = []
    r_by_norm = {}
    for c in cases:
        r_by_norm.setdefault(norm_key(c["title"]), []).append(c["id"])
    for p in teaching:
        for rid in r_by_norm.get(norm_key(p["id"]), []):
            title_candidates.append({"teaching_id": p["id"], "research_case_id": rid})

    groups = {}
    for node in list(parent):
        groups.setdefault(find(node), []).append(node)

    identities = []
    for nodes in groups.values():
        tids = sorted(n[9:] for n in nodes if n.startswith("teaching:"))
        rids = sorted(n[9:] for n in nodes if n.startswith("research:"))
        banks = sorted((n[5:].split("|", 1)) for n in nodes if n.startswith("bank:"))
        bank_records = []
        for bank, sid in banks:
            r = bank_rows.get(sid, {})
            bank_records.append({"bank": bank, "source_id": sid, "source": r.get("source"),
                                 "contest": r.get("contest"), "year": r.get("year"),
                                 "number": r.get("number"), "raw_score": r.get("raw_score"),
                                 "difficulty": r.get("difficulty")})
        tps = [p for p in teaching if p["id"] in tids]
        rcs = [c for c in cases if c["id"] in rids]
        aliases = []
        for p in tps:
            aliases += [p["id"], p.get("source", ""), p.get("source_id", "")]
        for c in rcs:
            aliases += [c["id"], c.get("title", "")]
            aliases.append(c.get("source", {}).get("source_label", ""))
        for b in bank_records:
            aliases += [b["source_id"], b.get("source") or ""]
            # Explicit A/B paper alias derived from the verified bank source title.
            match = re.fullmatch(r"高联二试(\d{4})([AB])第(\d+)题", b.get("source") or "")
            if match:
                aliases.append(f"高联{match[1]}{match[2]}P{match[3]}")
        aliases = [a for i, a in enumerate(aliases) if a and a not in aliases[:i]]

        if tids:
            ident_id = tids[0]
        elif rids:
            ident_id = rids[0]
        else:
            ident_id = "bank:" + banks[0][0] + ":" + banks[0][1]
        label = (rcs[0].get("title") if rcs else None) or (tps[0].get("source") if tps else None) \
            or (bank_records[0].get("source") if bank_records else ident_id)

        evidence = []
        for p in tps:
            src = p.get("source_id", "")
            if src in bank_rows:
                evidence.append({"kind": "teaching_source_id_in_bank", "teaching_id": p["id"], "source_id": src})
            elif src.startswith("external:"):
                evidence.append({"kind": "teaching_external_source_id", "teaching_id": p["id"], "source_id": src})
        for c in rcs:
            for link in c.get("database_links", []):
                evidence.append({"kind": "research_database_link", "research_case_id": c["id"],
                                 "bank": bank_norm(link["bank"]), "source_id": link["source_id"],
                                 "statement_match": link.get("statement_match"),
                                 "question_sha256": link.get("question_sha256")})
        for tc in title_candidates:
            if tc["teaching_id"] in tids and tc["research_case_id"] in rids:
                evidence.append({"kind": "normalized_title_match", **tc})

        if tids and rids:
            status = "cross_module_linked"
        elif (tids or rids) and bank_records:
            status = "module_linked_to_bank"
        else:
            status = "single_module"

        identities.append({"id": ident_id, "label": label, "aliases": aliases,
                           "teaching_problem_ids": tids, "research_case_ids": rids,
                           "bank_records": bank_records,
                           "external_source_ids": [p["source_id"] for p in tps if p.get("source_id", "").startswith("external:")],
                           "status": status, "evidence": evidence})

    identities.sort(key=lambda x: x["id"])
    counts = {"identities": len(identities),
              "with_teaching": sum(bool(x["teaching_problem_ids"]) for x in identities),
              "with_research": sum(bool(x["research_case_ids"]) for x in identities),
              "with_bank_record": sum(bool(x["bank_records"]) for x in identities),
              "cross_module_linked": sum(x["status"] == "cross_module_linked" for x in identities),
              "module_linked_to_bank": sum(x["status"] == "module_linked_to_bank" for x in identities),
              "single_module": sum(x["status"] == "single_module" for x in identities)}
    return {"schema": "olympiad-kb/problem-identity@2.1", "version": version.__version__,
            "generated": "2026-12-24", "counts": counts,
            "notice": "身份索引仅汇拢既有显式关联（教学 source_id / 研究 database_links）与规范化标题匹配；不替代各模块 ID，也不重新核验题面。",
            "identities": identities}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    result = build()
    out = paths.REPO_ROOT / "identity" / "problems.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(f"wrote {out} ({len(result['identities'])} identities)")


if __name__ == "__main__":
    main()
