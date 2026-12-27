"""Read-only learning profiles. Candidate sources and proofs never change status here."""
import argparse
from collections import defaultdict
import json
from . import paths
from .collection_stage import load

DISC = "research/lecture-imports/discovery"
FIELDS = ("domains", "structures", "methods", "operations", "problem_types")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def classification(root=paths.REPO_ROOT):
    folder = root / "wang400-classification"
    tags = read(folder / "tag_assignments.json")["items"]
    provenance = read(folder / "source_provenance.json")["items"]
    ix = {r["occurrence_id"]: {"tags": r, "links": [], "issues": []} for r in tags}
    if len(ix) != len(tags) or len(provenance) != len(tags):
        raise ValueError("classification cardinality mismatch")
    for r in provenance:
        key = r["occurrence_id"]
        if "provenance" in ix[key]:
            raise ValueError("duplicate provenance " + key)
        ix[key]["provenance"] = r
    for name, field, ref in (("issue_register", "issues", "occurrence_id"),
                              ("cross_collection_links", "links", "source_occurrence")):
        for item in read(folder / (name + ".json"))[field]:
            ix[item[ref]][field].append(item)
    return ix


def candidates(tags=(), source_id=None, verdict=None, researched=None, root=paths.REPO_ROOT):
    rows = []
    for key, entry in classification(root).items():
        data = entry["tags"]
        if researched is not None and data["has_research_record"] != researched:
            continue
        if not set(tags).issubset(t for f in FIELDS for t in data[f]):
            continue
        hits = [c for c in entry["provenance"]["reviewed_candidates"]
                if (not source_id or c["source_id"] == source_id)
                and (not verdict or c["verdict"] == verdict)]
        if (source_id or verdict) and not hits:
            continue
        rows.append({"id": key, "title": data["title"], "has_research_record": data["has_research_record"],
                     "source_status": entry["provenance"]["status"],
                     "matches": hits if source_id or verdict else [],
                     "issue_count": len(entry["issues"]), "link_count": len(entry["links"])})
    return rows


def profiles(root=paths.REPO_ROOT):
    records = read(root / DISC / "cases.json")
    methods = defaultdict(list)
    for method in read(root / DISC / "methods.json"):
        for ref in method["case_refs"]:
            methods[ref].append({"id": method["id"], "title": method["title"]})
    for scope, group in (("lecture_discovery", records), ("research_only", load("research.json",root))):
        for row in group:
            layer = row.get("learning_layers") or {}
            prereq = layer.get("minimal_prerequisites")
            yield {"id": row["id"], "occurrence_id": row["occurrence_id"],
                   "proof_ref": row["proof_ref"], "statement_scope": row["statement_scope"],
                   "scope": scope, "title": row["title"], "tags": row["tags"],
                   "methods": methods.get(row["proof_ref"], []),
                   "prerequisite_status": "ai_proposed" if prereq else "unknown",
                   "minimal_prerequisites": prereq or None,
                   "followups": [f["id"] for f in row.get("deep_research_followups", [])]}, row


def verify(root=paths.REPO_ROOT):
    ix = classification(root)
    refs = {r["occurrence_id"]: r["id"] for r in load("research.json", root)}
    if set(ix) != {c["id"] for c in load("cases.json", root)}:
        raise ValueError("classification coverage")
    seen = set()
    for key, item in ix.items():
        data = item["tags"]
        if data["has_research_record"] != (key in refs) or data.get("research_record_id") != refs.get(key):
            raise ValueError("stale classification reference: " + key)
        if key in refs and not data.get("original_tags"):
            raise ValueError("missing original tags: " + key)
    for profile, row in profiles(root):
        if profile["id"] in seen:
            raise ValueError("duplicate study record " + profile["id"])
        seen.add(profile["id"])
        if "research_extension_v234" in row:
            ext = row["research_extension_v234"]
            if ext["section"] not in (root/ext["document"]).read_text(encoding="utf-8"):
                raise ValueError("missing research section " + profile["id"])
        for f in row.get("deep_research_followups", []):
            doc = f["source_document"].split(" §")[0]
            if f["id"] in seen or not (root / doc).is_file():
                raise ValueError("invalid follow-up " + f["id"])
            seen.add(f["id"])


def coverage(root=paths.REPO_ROOT):
    """Count positions once, including when one occurrence has two proof versions."""
    by_occ = defaultdict(list)
    for p, _ in profiles(root):
        by_occ[p["occurrence_id"]].append(p)
    result = {}
    for batch in ("lecture24","lecture25","wang400"):
        staged = batch == "wang400"
        rows = load("cases.json",root) if staged else read(
            root/"research/lecture-imports"/batch/"data/cases.json")
        groups = defaultdict(list)
        for c in rows:
            groups[c["volume" if staged else "series"]].append(c)
        def counts(cases):
            direct = {c["id"] for c in cases if c.get("approved_proofs") or
                      (batch=="lecture25" and c["status"]=="reviewed_ai")}
            refs = {c["id"] for c in cases if c.get("primary_reference")}
            ids = {c["id"] for c in cases}
            records = [p for k in ids for p in by_occ.get(k,[])]
            covered = {p["occurrence_id"] for p in records}
            return {"positions":len(cases),"direct_proofs":len(direct),
                    "default_visible":0 if staged else len(direct|refs),
                    "research_positions":len(covered),
                    "version_only":len(covered-direct-refs),
                    "records":len(records),
                    "prerequisites_proposed":sum(p["prerequisite_status"]=="ai_proposed" for p in records),
                    "pending_without_record":sum(c.get("review_status",c.get("status")) in
                        ("pending","pending_review") and c["id"] not in covered for c in cases)}
        result[batch] = {"total":counts(rows),"groups":{k:counts(v) for k,v in groups.items()}}
    return result


def gaps(kind, root=paths.REPO_ROOT):
    """Return only unresolved positions or individual profiles without prerequisite proposals."""
    records = [p for p, _ in profiles(root)]
    if kind == "prerequisites":
        return [p for p in records if p["prerequisite_status"] == "unknown"]
    if kind != "pending":
        raise ValueError("unknown gap type")
    covered = {p["occurrence_id"] for p in records}
    for_review = []
    for batch in ("lecture24", "lecture25", "wang400"):
        staged = batch == "wang400"
        cases = load("cases.json", root) if staged else read(
            root / "research/lecture-imports" / batch / "data/cases.json")
        for c in cases:
            status = c.get("review_status", c.get("status"))
            if status not in ("pending", "pending_review") or c["id"] in covered:
                continue
            group = c["volume" if staged else "series"]
            row = {"occurrence_id": c["id"], "batch": batch, "group": group,
                   "status": status, "title": c.get("title"), "scope":
                   "research_only" if staged else "lecture_discovery"}
            if batch == "lecture24":
                row["sources"] = [{"source_id": s["source_id"], "locator": s["locator"]}
                                  for s in c["source_records"]]
                if c.get("review_check"):
                    row["check"] = c["review_check"]
                if group in ("algebra_test_20261031", "inequality_test_20261031"):
                    row["check"] = "解答稿，先核对独立题面"
            for_review.append(row)
    return for_review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gaps", choices=["pending", "prerequisites"],
                        help="待审且无研究档案的位置，或缺先修标注的档案，可按关键词、--id、--scope 筛选")
    parser.add_argument("--coverage",action="store_true",help="分讲义、题集及分册统计。单独使用")
    parser.add_argument("query", nargs="?", default="", help="档案、题号、证明或方法 ID，也可输入关键词")
    parser.add_argument("--id", help="精确匹配档案、收录位置或证明 ID")
    parser.add_argument("--scope", choices=["lecture_discovery","research_only"])
    parser.add_argument("--prerequisite", help="只在明确提出的先修中查找")
    parser.add_argument("--status", choices=["ai_proposed","unknown"])
    parser.add_argument("--followups", action="store_true")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    if args.coverage:
        if any((args.gaps,args.query,args.id,args.scope,args.prerequisite,args.status,args.followups,args.full)):
            parser.error("--coverage 不接受检索条件")
        print(json.dumps(coverage(),ensure_ascii=False,indent=2))
        return
    q = args.query.strip().casefold()
    if args.gaps:
        if args.prerequisite or args.status or args.followups or args.full:
            parser.error("--gaps 只支持关键词、--id、--scope、--limit")
        rows = [r for r in gaps(args.gaps)
                if (not args.scope or r["scope"] == args.scope)
                and (not args.id or args.id in (r["occurrence_id"], r.get("id"), r.get("proof_ref")))
                and q in json.dumps(r, ensure_ascii=False).casefold()]
        print(json.dumps({"kind": args.gaps, "total": len(rows),
                          "items": rows[:max(1, min(args.limit, 1000))]}, ensure_ascii=False, indent=2))
        return
    items = []
    for item, row in profiles():
        if args.id and args.id not in (item["id"],item["occurrence_id"],item["proof_ref"]):
            continue
        if (args.scope and item["scope"] != args.scope) or (args.followups and not item["followups"]):
            continue
        if args.status and item["prerequisite_status"] != args.status:
            continue
        if args.prerequisite and not any(args.prerequisite.casefold() in t.casefold()
                                         for t in item["minimal_prerequisites"] or []):
            continue
        if q and q not in json.dumps([item,row],ensure_ascii=False).casefold():
            continue
        if args.full:
            item["record"] = row
        items.append(item)
    items.sort(key=lambda r: q not in [r[f].casefold() for f in ("id","occurrence_id","proof_ref")])
    print(json.dumps({"total":len(items),"items":items[:max(1,min(args.limit,1000))],
                      "notice":"教学层为 AI 假设。unknown 表示未标注。暂存证明仅供研究，引用前须核对版本及题面。"},
                     ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
