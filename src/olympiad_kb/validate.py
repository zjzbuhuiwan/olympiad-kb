"""Read-only integrity checks for the Olympiad-KB 2.0 repository tree."""
from __future__ import annotations

import hashlib
import json
from collections import Counter

from . import paths, store, version

# Counts that define the v2.0.0 baseline.  New data releases update this and
# manifest.json together; the checker itself never edits anything.
EXPECTED_COUNTS = {
    "knowledge_nodes": 35,
    "pedagogy_problems": 39,
    "pedagogy_solutions": 48,
    "pedagogy_operations": 82,
    "method_sections": 115,
    "method_chapters": 12,
    "research_cases": 152,
    "research_solutions": 170,
    "research_operations": 465,
    "research_profiles": 52,
    "research_supplements": 3,
    "history_pages": 55,
    "history_index_entries": 927,
}


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def collect_counts():
    """Actual counts computed from the data tree (no manifest involved)."""
    k = store.load_knowledge_nodes()
    op = store.load_operations()
    p = store.load_teaching_problems()
    s = store.load_solutions()
    sec = store.load_sections()
    cases = store.load_cases()
    prof = store.load_profiles()
    supp = store.load_supplements()
    hp = store.read_json(paths.INEQUALITIES / "history" / "pages.json")
    hi = store.read_json(paths.INEQUALITIES / "history" / "index-candidates.json")
    return {
        "knowledge_nodes": len(k),
        "pedagogy_problems": len(p),
        "pedagogy_solutions": len(s),
        "pedagogy_operations": len(op),
        "method_sections": len(sec),
        "method_chapters": len({x["chapter_id"] for x in sec}),
        "research_cases": len(cases),
        "research_solutions": sum(len(c["solutions"]) for c in cases),
        "research_operations": sum(len(c["operations"]) for c in cases),
        "research_profiles": len(prof),
        "research_supplements": len(supp),
        "history_pages": len(hp),
        "history_index_entries": len(hi),
    }


def run():
    errors = []
    warnings = []

    def check(cond, message):
        if not cond:
            errors.append(message)

    # ---- counts ---------------------------------------------------------
    counts = collect_counts()
    check(counts == EXPECTED_COUNTS,
          "counts differ from the v2.0.0 baseline: " +
          json.dumps({k: [counts.get(k), v] for k, v in EXPECTED_COUNTS.items() if counts.get(k) != v},
                     ensure_ascii=False))
    manifest = store.load_manifest()
    check(manifest.get("version") == version.__version__,
          "manifest.version != package version")
    check(manifest.get("counts") == counts,
          "manifest.counts is stale; run python3 tools/update_manifest.py")

    # ---- id uniqueness --------------------------------------------------
    k = store.load_knowledge_nodes()
    op = store.load_operations()
    p = store.load_teaching_problems()
    s = store.load_solutions()
    sec = store.load_sections()
    cases = store.load_cases()
    prof = store.load_profiles()
    for name, rows in (("knowledge", k), ("pedagogy_operations", op),
                       ("pedagogy_problems", p), ("pedagogy_solutions", s)):
        ids = [r["id"] for r in rows]
        check(len(ids) == len(set(ids)), "duplicate ids in " + name)
    check(len({x["id"] for x in sec}) == len(sec), "duplicate section ids")
    check([x["id"] for x in sec] == [x["id"] for x in sorted(sec, key=lambda x: [int(y) for y in x["id"].split(".")])],
          "sections are not in natural id order")
    check(len({c["id"] for c in cases}) == len(cases), "duplicate case ids")
    check([c["id"] for c in cases] == store.load_case_ids(), "case index out of date")
    for c in cases:
        check(len({x["id"] for x in c["solutions"]}) == len(c["solutions"]), "duplicate solution id in " + c["id"])
        check(len({x["id"] for x in c["operations"]}) == len(c["operations"]), "duplicate operation id in " + c["id"])
    all_sol = [x["id"] for c in cases for x in c["solutions"]]
    all_op = [x["id"] for c in cases for x in c["operations"]]
    check(len(all_sol) == len(set(all_sol)), "duplicate research solution ids")
    check(len(all_op) == len(set(all_op)), "duplicate research operation ids")

    # ---- referential integrity: pedagogy/knowledge ---------------------
    kid, oid, sid, pid = ({x["id"] for x in k}, {x["id"] for x in op},
                          {x["id"] for x in s}, {x["id"] for x in p})
    check(all(x.get("knowledge_id") in kid for x in op), "pedagogy operation -> unknown knowledge")
    check(all(x.get("solution_id") in sid for x in op), "pedagogy operation -> unknown solution")
    check(all(x.get("problem_id") in pid for x in s), "pedagogy solution -> unknown problem")
    check(all(pr in kid for x in k for pr in x.get("prerequisites", [])), "knowledge prerequisite unknown")
    check(all(o in oid for x in k for o in x.get("operation_evidence_ids", [])), "knowledge operation_evidence unknown")
    check(all(m in kid for x in s for m in x.get("methods", []) + x.get("prerequisites", [])),
          "pedagogy solution method/prerequisite unknown")

    # ---- referential integrity: inequality research --------------------
    cid = {c["id"] for c in cases}
    secids = {x["id"] for x in sec}
    check(all(x in cid for x in store.load_case_ids()), "case index lists missing file")
    check(all(c in cid for x in sec for c in x.get("research_case_ids", [])), "section -> unknown case id")
    check(all(x in secids for c in cases for x in c["sections"]), "case -> unknown section id")
    check(all(c in cid for x in prof for c in x.get("case_ids", [])), "profile -> unknown case id")
    supp = store.load_supplements()
    suppids = {x["id"] for x in supp}
    check(all(x["case_id"] in cid for x in supp), "supplement -> unknown case id")
    check(all(x in suppids for x in sec for x in x.get("supplement_ids", [])), "section -> unknown supplement id")
    check(all(x in cid for x in sec for r in x.get("references", []) for x in r.get("candidate_case_ids", [])),
          "section reference candidate -> unknown case id")
    for c in cases:
        sols = {x["id"] for x in c["solutions"]}
        check(all(o.get("solution_id") in sols for o in c["operations"] if "solution_id" in o),
              "research operation -> unknown solution in " + c["id"])
    for name, rel in (("history pages", "history/pages.json"),
                      ("history index", "history/index-candidates.json"),
                      ("source-label crosswalk", "crosswalk/source-labels-v15.json"),
                      ("reference crosswalk", "crosswalk/reference-crosswalk-v06.json")):
        check(isinstance(store.load_json_relative(rel), list), name + " is not a list")

    # ---- source fingerprints --------------------------------------------
    sm = store.load_sources_manifest()
    for group in ("databases", "literature"):
        for item in sm.get(group, []):
            f = paths.SOURCES / item["path"]
            check(f.exists(), "missing source file " + item["path"])
            if f.exists():
                check(f.stat().st_size == item["bytes"] and _sha256(f) == item["sha256"],
                      "source fingerprint mismatch: " + item["path"])

    # ---- repository-level manifest fingerprints -------------------------
    files = manifest.get("files") or {}
    check(bool(files), "manifest.files is empty")
    for rel, digest in files.items():
        f = paths.REPO_ROOT / rel
        check(f.exists(), "fingerprinted file missing: " + rel)
        if f.exists():
            check(_sha256(f) == digest, "fingerprint mismatch: " + rel)

    # ---- main tree cleanliness ------------------------------------------
    legacy_like = []
    for entry in paths.REPO_ROOT.iterdir():
        if entry.name.lower().startswith("olympiad-kb-v") and entry.suffix in (".zip", ".7z"):
            legacy_like.append(entry.name)
    check(not legacy_like, "old delivery archives remain in the root: " + ", ".join(legacy_like))
    check(not (paths.REPO_ROOT / "olympiad-kb-v1.0-research").exists(), "old v1.0 directory remains")
    check(not any(p.name == "legacy" for p in paths.REPO_ROOT.rglob("legacy") if p.is_dir()),
          "a legacy/ directory remains in the main tree")
    w = paths.REPO_ROOT / ".github" / "workflows"
    check(w.is_dir() and any(w.glob("*.yml")), "no GitHub Actions workflow")
    for required in ("README.md", "AGENTS.md", "CHANGELOG.md", "manifest.json", "schemas", "tests", "tools", "docs"):
        check((paths.REPO_ROOT / required).exists(), "missing required path: " + required)

    return {"ok": not errors, "version": version.__version__, "counts": counts,
            "errors": errors, "warnings": warnings}


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    result = run()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)
