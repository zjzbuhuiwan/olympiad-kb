"""Read-only integrity checks for the Olympiad-KB 2.1 repository tree.

Two levels:

* ``dev`` (default): ID uniqueness, field/reference integrity, structural checks.
  Fast, no whole-repository hashing.  Counts are NOT hardcoded here — the
  single source of truth for release counts is manifest.json.
* ``release``: everything in dev plus exact manifest counts, all-file SHA-256
  fingerprints, source fingerprints and required-release-file checks.

The checker never edits anything.
"""
from __future__ import annotations

import hashlib
import json

from . import paths, store, version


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
    tools = store.read_json(paths.INEQUALITIES / "tools.json")
    methods = store.read_json(paths.INEQUALITIES / "method-research.json")
    headings = store.read_json(paths.INEQUALITIES / "audit" / "body-headings-v23.json")
    hp = store.read_json(paths.INEQUALITIES / "history" / "pages.json")
    hi = store.read_json(paths.INEQUALITIES / "history" / "index-candidates.json")
    from . import lecture as _lecture
    _lb = _lecture.load_all()
    lec_counts = {"cases": sum(len(b["cases"]) for b in _lb.values()),
                  "sources": sum(len(b["sources"]) for b in _lb.values()),
                  "issues": sum(len(b["issues"]) for b in _lb.values()),
                  "variants": sum(len(b["variants"]) for b in _lb.values()),
                  "trusted_proofs": sum(_lecture.visible(c, bid) for bid, b in _lb.items() for c in b["cases"])}
    _disc = store.read_json(paths.RESEARCH / "lecture-imports" / "discovery" / "manifest.json")["counts"]
    from . import collection_stage
    staged = collection_stage.stats()
    from . import titu
    staged_nt = titu.counts()
    from .study import profiles
    study_rows = [p for p,_ in profiles()]
    return {
        **{"staged_collection_" + k: v for k,v in staged.items()},
        **staged_nt,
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
        "research_tools": len(tools),
        "research_methods": len(methods),
        "audit_body_headings": len(headings),
        "research_supplements": len(supp),
        "history_pages": len(hp),
        "history_index_entries": len(hi),
        "study_records": len(study_rows),
        "study_prerequisites_proposed": sum(p["prerequisite_status"]=="ai_proposed" for p in study_rows),
        "study_followups": sum(len(p["followups"]) for p in study_rows),
        "lecture_import_cases": lec_counts["cases"],
        "lecture_import_sources": lec_counts["sources"],
        "lecture_import_issues": lec_counts["issues"],
        "lecture_import_variants": lec_counts["variants"],
        "lecture_import_trusted_proofs": lec_counts["trusted_proofs"],
        "lecture_discovery_records": _disc["research_records"],
        "lecture_discovery_operations": _disc["operations"],
        "lecture_discovery_tags": _disc["tags"],
        "lecture_discovery_methods": _disc["method_profiles"],
        "lecture_discovery_version_proofs": _disc["new_version_specific_proofs"],
    }


def run(mode: str = "dev"):
    if mode not in ("dev", "release"):
        raise ValueError("mode must be 'dev' or 'release'")
    release = mode == "release"
    errors = []
    warnings = []

    def check(cond, message):
        if not cond:
            errors.append(message)

    counts = collect_counts()
    manifest = store.load_manifest()
    if release:
        check(manifest.get("version") == version.__version__, "manifest.version != package version")
        check(manifest.get("counts") == counts, "manifest.counts is stale; run python3 tools/update_manifest.py")
    elif manifest.get("counts") != counts:
        warnings.append("manifest.counts is stale (dev check only warns); run python3 tools/update_manifest.py")

    # ---- id uniqueness --------------------------------------------------
    k = store.load_knowledge_nodes()
    op = store.load_operations()
    p = store.load_teaching_problems()
    s = store.load_solutions()
    sec = store.load_sections()
    cases = store.load_cases()
    prof = store.load_profiles()
    tools = store.read_json(paths.INEQUALITIES / "tools.json")
    methods = store.read_json(paths.INEQUALITIES / "method-research.json")
    headings = store.read_json(paths.INEQUALITIES / "audit" / "body-headings-v23.json")
    for name, rows in (("knowledge", k), ("pedagogy_operations", op),
                       ("pedagogy_problems", p), ("pedagogy_solutions", s),
                       ("research_profiles", prof), ("research_tools", tools),
                       ("research_methods", methods)):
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
        for sol in c["solutions"]:
            ops = {o["id"]: o for o in c["operations"]}
            check(all(op_id in ops and ops[op_id]["solution_id"] == sol["id"] for op_id in sol.get("operation_ids", [])),
                  "research solution -> operation relation broken in " + c["id"])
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
    tids = {x["id"] for x in tools}
    mids = {x["id"] for x in methods}
    check(all(x in cid for x in store.load_case_ids()), "case index lists missing file")
    check(all(c in cid for x in sec for c in x.get("research_case_ids", [])), "section -> unknown case id")
    check(all(c in cid for x in sec for c in x.get("supplementary_case_ids", [])), "section -> unknown supplementary case id")
    check(all(x in secids for c in cases for x in c["sections"]), "case -> unknown section id")
    check(all(c in cid for x in prof for c in x.get("case_ids", [])), "profile -> unknown case id")
    supp = store.load_supplements()
    suppids = {x["id"] for x in supp}
    check(all(x["case_id"] in cid for x in supp), "supplement -> unknown case id")
    check(all(x.get("section") in secids for x in supp), "supplement -> unknown section id")
    check(all(x in suppids for x in sec for x in x.get("supplement_ids", [])), "section -> unknown supplement id")
    check(all(x in tids for x in sec for x in x.get("tool_ids", [])), "section -> unknown tool id")
    check(all(x in mids for x in sec for x in x.get("method_research_ids", [])), "section -> unknown method id")
    for m in methods:
        check(m.get("section") in secids, "method -> unknown section id: " + m["id"])
        check(all(x in cid for x in m.get("case_ids", [])), "method -> unknown case id: " + m["id"])
        check(bool(m.get("principle")) and bool(m.get("proof")), "method missing principle/proof: " + m["id"])
    check(len(headings) == 824, "body-headings-v23.json count != 824")
    check(all(h.get("section") in secids for h in headings), "body heading -> unknown section")
    check(all(x in cid for h in headings for x in h.get("case_ids", [])), "body heading -> unknown case id")
    audit = store.read_json(paths.INEQUALITIES / "audit" / "audit-v23.json")
    check(audit.get("body_heading_count") == len(headings), "audit body_heading_count mismatch")
    check(sum(audit.get("heading_status_counts", {}).values()) == len(headings), "audit heading status counts mismatch")
    for t in tools:
        check(all(x in secids for x in t.get("sections", [])), "tool -> unknown section id: " + t["id"])
        check(all(x in cid for x in t.get("case_ids", [])), "tool -> unknown case id: " + t["id"])
        check(bool(t.get("statement")) and bool(t.get("proof")), "tool missing statement/proof: " + t["id"])
    check(all(x in cid for x in sec for r in x.get("references", []) for x in r.get("candidate_case_ids", [])),
          "section reference candidate -> unknown case id")
    for c in cases:
        sols = {x["id"] for x in c["solutions"]}
        check(all(o.get("solution_id") in sols for o in c["operations"] if "solution_id" in o),
              "research operation -> unknown solution in " + c["id"])
    for name, rel in (("history pages", "history/pages.json"),
                      ("history index", "history/index-candidates.json"),
                      ("source-label crosswalk", "crosswalk/source-labels.json"),
                      ("reference crosswalk", "crosswalk/reference-crosswalk-v06.json")):
        check(isinstance(store.load_json_relative(rel), list), name + " is not a list")

    xwalk = store.load_json_relative("crosswalk/source-labels.json")
    check(all(c in cid for x in xwalk for c in x.get("case_ids", [])), "crosswalk -> unknown case id")

    # v2.3: compare exact bank-link identities, not totals.
    case_links = {(c["id"], l["bank"], l["source_id"]) for c in cases for l in c.get("database_links", [])}
    cross_links = {(i, l["bank"], l["source_id"]) for r in xwalk for i in r.get("case_ids", [])
                   for l in r.get("checked_links", [])}
    check(case_links == cross_links, "case/crosswalk checked link identity mismatch")
    check(all(bool(r.get("checked_links")) == (r.get("status") == "case_statement_links_checked") for r in xwalk),
          "crosswalk checked status mismatch")
    from collections import Counter
    check(dict(Counter(h["status"] for h in headings)) == audit["heading_status_counts"], "current heading status mismatch")
    relations = store.read_json(paths.INEQUALITIES / "method-relations.json")
    types = {"direct_application", "auxiliary_application", "alternative_solution", "related_mechanism", "source_section_only"}
    solmap = {s["id"]: c["id"] for c in cases for s in c["solutions"]}
    check(all(r["case_id"] in cid and r["section"] in secids and r["relationship"] in types
              and (not r.get("solution_id") or solmap.get(r["solution_id"]) == r["case_id"])
              for r in relations), "typed method relation invalid")
    check(all(r.get("solution_id") for r in relations if r["relationship"] in
              {"direct_application","auxiliary_application","alternative_solution"}), "method application missing proof")
    check(all(m.get("case_relations") == [r for r in relations if r["section"] == m["section"]]
              for m in methods), "method relation projection stale")
    check(all(all(k in o.get("four_dimensions", {}) for k in ("knowledge","operation","discovery","understanding"))
              for c in cases for o in c["operations"]), "incomplete four-dimensional operation")
    # ---- identity index ---------------------------------------------------
    if paths.IDENTITY_INDEX.exists():
        ident = store.read_json(paths.IDENTITY_INDEX)
        idents = ident.get("identities", [])
        check(len({x["id"] for x in idents}) == len(idents), "duplicate identity ids")
        for x in idents:
            check(all(t in pid for t in x.get("teaching_problem_ids", [])), "identity -> unknown teaching id: " + x["id"])
            check(all(r in cid for r in x.get("research_case_ids", [])), "identity -> unknown research id: " + x["id"])
        check(ident.get("counts", {}).get("identities") == len(idents), "identity counts stale")
    else:
        check(False, "identity/problems.json missing; run python3 tools/build_identity.py")

    # ---- coverage ---------------------------------------------------------
    covp = paths.INEQUALITIES / "coverage.json"
    if covp.exists():
        cov = store.read_json(covp)
        rows = cov.get("sections", [])
        check(len(rows) == len(sec), "coverage.json section count mismatch")
        check(cov.get("totals", {}).get("research_cases") == len(cases), "coverage.json stale; run tools/build_coverage.py")
        check(cov.get("totals", {}).get("sections_with_research_case") == sum(bool(x.get("research_case_ids")) for x in sec),
              "coverage.json researched count mismatch")
    else:
        check(False, "coverage.json missing; run python3 tools/build_coverage.py")
    check(any(r.get("research_case_ids") for r in sec), "no researched sections")

    if release:
        # ---- source fingerprints ----------------------------------------
        sm = store.load_sources_manifest()
        for group in ("databases", "literature"):
            for item in sm.get(group, []):
                f = paths.SOURCES / item["path"]
                check(f.exists(), "missing source file " + item["path"])
                if f.exists():
                    check(f.stat().st_size == item["bytes"] and _sha256(f) == item["sha256"],
                          "source fingerprint mismatch: " + item["path"])

        # ---- repository-level manifest fingerprints ---------------------
        files = manifest.get("files") or {}
        check(bool(files), "manifest.files is empty")
        for rel, digest in files.items():
            f = paths.REPO_ROOT / rel
            check(f.exists(), "fingerprinted file missing: " + rel)
            if f.exists():
                check(_sha256(f) == digest, "fingerprint mismatch: " + rel)

    # ---- lecture imports (v2.4/v2.5) ------------------------------------
    from . import lecture as _lecture
    _lv = _lecture.verify()
    if not _lv["ok"]:
        errors.extend("lecture import: " + e for e in _lv["errors"][:20])

    # ---- Version-bound mathematical discovery research --------------------
    import runpy
    _discovery_verify = runpy.run_path(str(paths.REPO_ROOT / "tools" / "research_lecture.py"))["verify"]
    _dv = _discovery_verify(paths.REPO_ROOT)
    if not _dv["ok"]:
        errors.extend("lecture discovery: " + e for e in _dv["errors"][:20])

    from . import collection_stage
    from . import study
    try:
        study.verify()
    except (KeyError, ValueError, OSError) as exc:
        errors.append("study cross-reference: " + str(exc))
    from . import algebra
    try:
        algebra.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError) as exc:
        errors.append("algebra transfer: " + str(exc))
    from . import coach
    try:
        coach.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError) as exc:
        errors.append("coach: " + str(exc))
    from . import pricing
    try:
        pricing.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, ArithmeticError) as exc:
        errors.append("pricing: " + str(exc))
    from . import adjacent
    try:
        adjacent.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("adjacent: " + str(exc))
    from . import ladder
    try:
        ladder.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("ladder: " + str(exc))
    from . import execution
    try:
        execution.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("execution: " + str(exc))
    from . import split
    try:
        split.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("split: " + str(exc))
    from . import organize
    try:
        organize.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("organize: " + str(exc))
    from . import bridge
    try:
        bridge.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("bridge: " + str(exc))
    from . import steps
    try:
        steps.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("steps: " + str(exc))
    from . import decisions
    try:
        decisions.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("decisions: " + str(exc))
    from . import genesis
    try:
        genesis.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("genesis: " + str(exc))
    from . import direction
    try:
        direction.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("direction: " + str(exc))
    from . import titu
    try:
        titu.verify()
    except (KeyError, ValueError, OSError, TypeError, IndexError, AttributeError) as exc:
        errors.append("titu: " + str(exc))
    _cv = collection_stage.verify()
    if not _cv["ok"]:
        errors.extend("staged collection: " + e for e in _cv["errors"][:20])

    # ---- main tree cleanliness (both modes, cheap) ----------------------
    legacy_like = []
    for entry in paths.REPO_ROOT.iterdir():
        if entry.name.lower().startswith("olympiad-kb-v") and entry.suffix in (".zip", ".7z"):
            legacy_like.append(entry.name)
    check(not legacy_like, "old delivery archives remain in the root: " + ", ".join(legacy_like))
    check(not any(p.name == "legacy" for p in paths.REPO_ROOT.rglob("legacy") if p.is_dir()),
          "a legacy/ directory remains in the main tree")
    w = paths.REPO_ROOT / ".github" / "workflows"
    check(w.is_dir() and any(w.glob("*.yml")), "no GitHub Actions workflow")
    if release:
        for required in ("README.md", "AGENTS.md", "CHANGELOG.md", "manifest.json", "schemas",
                         "tests", "tools", "docs", "identity"):
            check((paths.REPO_ROOT / required).exists(), "missing required path: " + required)

    return {"ok": not errors, "mode": mode, "version": version.__version__, "counts": counts,
            "errors": errors, "warnings": warnings}


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    result = run("release" if "--release" in sys.argv[1:] else "dev")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["ok"] else 1)
