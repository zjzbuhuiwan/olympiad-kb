#!/usr/bin/env python3
"""Validate the independent wang400-classification layer (no changes to source data).

Checks cover:
- 400/400 tag coverage, valid tag references, uniqueness
- tag index consistency
- cross-collection link/duplicate/issue/queue referential integrity
- original manifest fingerprints unchanged
- query tests
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
COLL = REPO / "research" / "collections" / "wang-inequalities-400"


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def main():
    errors = []
    tax = load("taxonomy_proposal.json")
    dims = {"domains": "domain", "structures": "structure", "methods": "method",
            "operations": "operation", "problem_types": "problem_type"}
    allowed = {d: set() for d in dims.values()}
    for n in tax["nodes"]:
        if n["dimension"] not in allowed:
            errors.append("unknown dimension in taxonomy: " + str(n["dimension"]))
            continue
        if n["id"] in allowed[n["dimension"]]:
            errors.append("duplicate taxonomy id: " + n["id"])
        allowed[n["dimension"]].add(n["id"])
    a = load("tag_assignments.json")
    items = a["items"]
    cases = json.loads((COLL / "cases.json").read_text(encoding="utf-8"))
    case_ids = {c["id"] for c in cases}
    if len(items) != 400:
        errors.append(f"expected 400 items, got {len(items)}")
    if {x["occurrence_id"] for x in items} != case_ids:
        errors.append("occurrence ids do not match cases.json")
    for x in items:
        for field, dim in dims.items():
            vals = x.get(field, [])
            if not vals:
                errors.append(f"{x['occurrence_id']}: empty {field}")
            if len(vals) != len(set(vals)):
                errors.append(f"{x['occurrence_id']}: duplicate tags in {field}")
            for t in vals:
                if t not in allowed[dim]:
                    errors.append(f"{x['occurrence_id']}: invalid {field} tag {t}")
        if not isinstance(x.get("confidence"), (int, float)) or not (0 <= x["confidence"] <= 1):
            errors.append(f"{x['occurrence_id']}: bad confidence")
        if not (1 <= len(x.get("evidence", [])) <= 3):
            errors.append(f"{x['occurrence_id']}: evidence count")

    # tag index consistency
    idx = load("tag_index.json")
    for field, dim in dims.items():
        idxmap = idx["by_dimension"][dim]
        for t, rec in idxmap.items():
            ids = [x["occurrence_id"] for x in items if t in x[field]]
            if set(ids) != set(rec["occurrences"]) or rec["count"] != len(ids):
                errors.append("tag index mismatch: " + t)

    # cross-collection links
    links = load("cross_collection_links.json")
    orig_ids = {c["id"] for c in json.loads((REPO / "research" / "lecture-imports" / "lecture24" / "data" / "cases.json").read_text(encoding="utf-8"))}
    orig_ids |= {c["id"] for c in json.loads((REPO / "research" / "lecture-imports" / "lecture25" / "data" / "cases.json").read_text(encoding="utf-8"))}
    if len(orig_ids) != 342:
        errors.append("original count != 342")
    rels = {"same_problem", "mathematical_equivalence", "method_similarity", "structural_similarity"}
    for l in links["links"]:
        if l["source_occurrence"] not in case_ids:
            errors.append("bad link source: " + str(l.get("source_occurrence")))
        if l["target_occurrence"] not in orig_ids:
            errors.append("bad link target: " + str(l.get("target_occurrence")))
        if l["relationship"] not in rels:
            errors.append("bad relationship: " + str(l.get("relationship")))
    if links["counts"]["total"] != len(links["links"]):
        errors.append("link count mismatch")

    # duplicates
    dups = load("duplicate_clusters.json")
    for c in dups["clusters"]:
        if len(c["members"]) < 2:
            errors.append("cluster <2 members: " + c["cluster_id"])
        for m in c["members"]:
            if m not in case_ids and m not in orig_ids:
                errors.append("bad cluster member: " + m)
    for r in dups["related_but_not_duplicate"]:
        for m in r["pair"]:
            if m not in case_ids and m not in orig_ids:
                errors.append("bad related pair member: " + m)

    # issues
    ir = load("issue_register.json")
    for x in ir["issues"]:
        if x["occurrence_id"] not in case_ids:
            errors.append("bad issue occurrence: " + x["id"])
        if not x.get("original_excerpt") or not x.get("issue") or not x.get("suggested_clarification"):
            errors.append("issue missing required field: " + x["id"])
        if x.get("original_statement") != next(c for c in cases if c["id"] == x["occurrence_id"])["source_record"]["statement_text"]:
            errors.append("issue original_statement mismatch: " + x["id"])

    # queue
    q = load("research_queue.json")
    for c in q["queues"]:
        for oid in c["occurrences"]:
            if oid not in case_ids:
                errors.append("bad queue occurrence: " + oid)
        if c["count"] != len(c["occurrences"]):
            errors.append("queue count mismatch: " + c["id"])

    # merge log canonical ids
    m = load("tag_merge_log.json")
    for d in m["decisions"]:
        for c in d.get("canonical_ids", []):
            if c["id"] not in allowed.get(c["dimension"], set()):
                errors.append("bad merge canonical: " + str(c))
    for s in m.get("splits", []):
        for c in s.get("into", []):
            if c["id"] not in allowed.get(c["dimension"], set()):
                errors.append("bad split canonical: " + str(c))
    # top-level splits in decisions have "into"
    for d in m["decisions"]:
        for c in d.get("into", []):
            if c["id"] not in allowed.get(c["dimension"], set()):
                errors.append("bad split canonical: " + str(c))

    # baseline manifest still valid
    import hashlib
    mf = json.loads((REPO / "manifest.json").read_text(encoding="utf-8"))
    baseline_bad = []
    for rel, h in mf["files"].items():
        p = REPO / rel
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != h:
            baseline_bad.append(rel)
    if baseline_bad:
        errors.append("baseline manifest files changed: " + ", ".join(baseline_bad[:5]))

    qt = load("query_tests.json")
    if not qt["all_pass"] or any(not x["pass"] for x in qt["queries"]):
        errors.append("query tests not all passing")

    # v0.1.1: source provenance + bank similarity candidate layer
    sp = load("source_provenance.json")
    bs = load("bank_similarity_candidates.json")
    if {x["occurrence_id"] for x in sp["items"]} != case_ids:
        errors.append("source provenance occurrence set mismatch")
    if len(bs) != 400 or {x["occurrence_id"] for x in bs} != case_ids:
        errors.append("bank similarity occurrence set mismatch")
    for x in sp["items"]:
        if x["status"] == "candidate_same_statement" or x["status"] == "candidate_statement_difference":
            for key in ("source_id", "source", "evidence"):
                if not x.get(key):
                    errors.append("source candidate missing field: " + x["occurrence_id"])
    for x in bs:
        if not x.get("results"):
            errors.append("bank similarity has no candidate: " + x["occurrence_id"])
    if sp["counts"]["candidate_same_statement"] != sum(x["status"] == "candidate_same_statement" for x in sp["items"]):
        errors.append("source provenance count mismatch")
    for status in ("candidate_statement_difference", "related_pending", "unconfirmed"):
        if sp["counts"].get(status) != sum(x["status"] == status for x in sp["items"]):
            errors.append("source provenance status count mismatch: " + status)
    groups = load("source_candidate_groups.json")
    grouped_occurrences = set()
    for name in ("same_statement_groups", "statement_difference_groups", "related_pending_groups"):
        for g in groups.get(name, []):
            if not g.get("members"):
                errors.append("empty source candidate group in " + name)
            for member in g.get("members", []):
                grouped_occurrences.add(member["occurrence_id"])
    if not grouped_occurrences <= case_ids:
        errors.append("source candidate group has invalid occurrence")
    if sp["counts"].get("candidate_pairs_reviewed") != 2000:
        errors.append("source candidate review count != 2000")

    summary = {
        "ok": not errors,
        "errors": errors[:30],
        "checked": {
            "items": len(items), "occurrences": len(case_ids), "orig_occurrences": len(orig_ids),
            "taxonomy_nodes": len(tax["nodes"]),
            "links": len(links["links"]), "duplicate_clusters": len(dups["clusters"]),
            "issues": len(ir["issues"]), "queue_groups": len(q["queues"]),
            "merge_decisions": len(m["decisions"]),
            "baseline_manifest_files": len(mf["files"]),
            "query_tests": len(qt["queries"]),
            "source_candidates": sp["counts"]["candidate_same_statement"] + sp["counts"]["candidate_statement_difference"],
            "related_pending": sp["counts"].get("related_pending"),
            "source_candidate_groups": {k: len(groups.get(k, [])) for k in ("same_statement_groups", "statement_difference_groups", "related_pending_groups")},
            "bank_similarity_queries": len(bs),
        },
        "coverage": {f: sum(bool(x[f]) for x in items) for f in dims},
        "avg_tags": a["stats"]["avg_tags_per_item"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
