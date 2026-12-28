"""Scoped queries, coverage accounting, and provenance checks."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from olympiad_kb import study, collection_stage as stage


def cli(*args, fail=False):
    r = subprocess.run([sys.executable, "-B", str(ROOT/"kb.py"), "study", *args],
                       cwd=ROOT, capture_output=True, encoding="utf-8")
    if fail:
        if r.returncode != 2:
            raise AssertionError(r.stderr)
        return r.stderr
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


class Filters240(unittest.TestCase):
    def test_pending_pages(self):
        cases = stage.load("cases.json")
        for volume in ("v1", "v2", "v3", "v4"):
            want = [x for x in cases if x["review_status"] == "pending" and x["volume"] == volume]
            params = ["--gaps", "pending", "--volume", volume]
            first = cli(*params, "--limit", "3")
            rest = cli(*params, "--offset", "3", "--limit", "100")
            self.assertEqual(first["total"], len(want))
            self.assertEqual(first["total"], rest["total"])
            rows = first["items"] + rest["items"]
            self.assertEqual([x["occurrence_id"] for x in rows], [x["id"] for x in want])
            for a,b in zip(rows,want):
                self.assertEqual(a["sources"][0]["locator"], b["locator"])
                self.assertEqual(a["sources"][0]["source_id"], b["source_id"])
                self.assertEqual(a["scope"], "research_only")
                self.assertIsInstance(a["screening_flags"], list)

    def test_profiles_and_composition(self):
        params = ["--volume","v1","--scope","research_only"]
        rows = cli(*params,"--limit","1000")
        self.assertEqual(rows["total"],97)
        self.assertEqual(cli(*params,"--offset","5","--limit","3")["items"], rows["items"][5:8])
        self.assertTrue(all(r["occurrence_id"].startswith("wang400.v1.") for r in rows["items"]))
        self.assertEqual(cli(*params,"--offset","9999")["items"],[])
        self.assertEqual(cli("--id","wang400.v1.032","--volume","v2")["total"],0)
        self.assertEqual(cli("--gaps","prerequisites","--volume","v2")["total"],0)

    def test_incompatible_options(self):
        for args in [("--volume","v5"),("--volume","v2","--scope","lecture_discovery"),
                     ("--offset","-1"),("--volume","v3","--coverage"),("--coverage","--offset","3")]:
            self.assertIn("usage:",cli(*args, fail=True))

    def test_proof_bindings(self):
        cases = {c["id"]: c for c in stage.load("cases.json")}
        for r in stage.load("research.json"):
            layer = r["learning_layers"]
            if not layer.get("source_basis","").startswith(("v2.39.0 ", "v2.40.0 ")):
                continue
            c = cases[r["occurrence_id"]]
            p, = c["approved_proofs"]
            with self.subTest(case=c["id"]):
                self.assertEqual(c["retrieval_scope"], "research_only")
                self.assertEqual(p["id"], r["proof_ref"])
                self.assertEqual(p["source_ids"], [c["source_id"]])
                self.assertIn(f"第{c['locator']['page_start']}页", p["proof_origin"])
                self.assertEqual(r["statement_sha256"], stage.digest(p["statement"]))
                self.assertEqual(r["proof_sha256"], stage.digest(p["proof"]))
                self.assertFalse(r["independent_expert_review"] or p["independent_expert_review"])
                self.assertEqual(layer["student_evidence"], "none")
                self.assertEqual(layer["minimal_prerequisites"], p["prerequisites"])
                self.assertFalse(set(p["prerequisites"]) & set(layer["optional_theory"]))
                self.assertEqual(len(r["operations"]), 2)
                self.assertEqual(layer["target_operations"], [
                    dict(operation_id=o["id"], operation=o["four_dimensions"]["operation"],
                         discovery=o["four_dimensions"]["discovery"]) for o in r["operations"]])
        for suffix in ("v2.063","v3.005","v3.010","v3.029","v3.063","v3.066"):
            self.assertEqual(cases["wang400."+suffix]["approved_proofs"][0]["variant"],"clarified_domain")

    def test_bounds_are_not_maxima(self):
        for cid in ("wang400.v3.091","wang400.v4.032"):
            r = stage.case(cid)
            self.assertTrue(any(i["kind"].startswith("unattained") for i in r["issues"]))
            self.assertIn("上确界",r["case"]["approved_proofs"][0]["proof"])

    def test_coverage_reconciles(self):
        stats = study.coverage()["wang400"]
        for row in [stats["total"], *stats["groups"].values()]:
            self.assertEqual(row["research_positions"], sum(row[k] for k in (
                "as_stated","clarified_domain","counterexample_and_corrected_statement")))
            self.assertEqual(row["positions"],row["positions_with_proof"]+row["pending_without_record"])
            self.assertEqual(row["default_visible"],0)

    def test_pending_screening_flags(self):
        flagged = cli("--gaps","pending","--flagged","--limit","400")
        want = [row for row in study.gaps("pending") if row.get("screening_flags")]
        self.assertEqual(flagged["items"],want)
        self.assertEqual(flagged["total"],len({r["occurrence_id"] for r in want}))
        for r in want:
            self.assertEqual(r["batch"],"wang400")
        page = cli("--gaps","pending","--flagged","--volume","v2","--limit","2","--offset","1")
        self.assertEqual(page["items"],[r for r in want if r["group"]=="v2"][1:3])
        self.assertIn("usage:",cli("--flagged",fail=True))
