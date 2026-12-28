"""Coverage must distinguish staged proofs, verified references and pending work."""
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import study, collection_stage as stage


class WangCoverage238(unittest.TestCase):
    def test_references_are_not_direct_proofs(self):
        stats = study.coverage()["wang400"]
        for key, row in [("all", stats["total"]), *stats["groups"].items()]:
            with self.subTest(volume=key):
                self.assertEqual(row["resolved_references"], 3 if key in ("all", "v1") else 0)
                self.assertEqual(row["positions_with_proof"],
                                 row["direct_proofs"] + row["resolved_references"])
                self.assertEqual(row["positions_with_proof"] + row["pending_without_record"],
                                 row["positions"])
                self.assertEqual(row["default_visible"], 0)

    def test_duplicate_and_stale_references(self):
        links = stage.load("links.json")
        ref = next(link for link in links
                   if link["relationship"] == "equivalent_via_bijective_substitution")
        original = study.load
        def substitute(name, root):
            return links if name == "links.json" else original(name, root)
        with patch.object(study, "load", substitute):
            links.append(ref)
            total = study.coverage()["wang400"]["total"]
            self.assertEqual(total["resolved_references"], 3)
            ref["target_proof_sha256"] = "0"*64
            changed = study.coverage()["wang400"]["total"]
        self.assertEqual(changed["resolved_references"], 2)
        self.assertEqual(changed["positions_with_proof"], total["positions_with_proof"]-1)
        self.assertEqual(changed["pending_without_record"], total["pending_without_record"])

    def test_new_proof_and_operation_binding(self):
        cases = {c["id"]: c for c in stage.load("cases.json")}
        rows = [r for r in stage.load("research.json")
                if r["learning_layers"].get("source_basis", "").startswith("v2.38.0 ")]
        by_id = {r["occurrence_id"]: r for r in rows}
        self.assertEqual(len(rows), len(by_id))
        self.assertEqual(Counter(cases[k]["volume"] for k in by_id),
                         {"v1": 24, "v2": 18, "v3": 18, "v4": 16})
        for key, r in by_id.items():
            c = cases[key]
            p, = c["approved_proofs"]
            layer = r["learning_layers"]
            with self.subTest(case=key):
                self.assertEqual(c["retrieval_scope"], "research_only")
                self.assertEqual(p["id"], r["proof_ref"])
                self.assertEqual(p["source_ids"], [c["source_id"]])
                self.assertEqual(r["source_ids"], p["source_ids"])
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
        for a, b in [("wang400.v2.053", "wang400.v3.096"), ("wang400.v3.096", "wang400.v2.053")]:
            self.assertIn(b, by_id[a]["transfer"])
            self.assertNotEqual(by_id[a]["proof_sha256"], by_id[b]["proof_sha256"])
