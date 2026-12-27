"""Regression tests for the v2.33.1 batch-06 research integration (local-only release)."""
import hashlib
import json
import math
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

TARGETS = [
    "algebra100.096", "algebra100.097",
    "basic-ineq.168", "basic-ineq.169", "basic-ineq.172",
    "basic-ineq.182", "basic-ineq.189",
    "lingyu-ineq.077", "lingyu-ineq.079", "lingyu-ineq.083",
]


def loadj(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


class V234Batch06Tests(unittest.TestCase):
    def test_ten_cases_are_reviewed_ai_with_bound_discovery(self):
        cases = {c["id"]: c for c in loadj("research/lecture-imports/lecture25/data/cases.json")}
        discoveries = {d["occurrence_id"]: d for d in loadj("research/lecture-imports/discovery/cases.json")}
        for cid in TARGETS:
            c = cases[cid]
            self.assertEqual(c["status"], "reviewed_ai", cid)
            self.assertTrue(c.get("proof"), cid)
            self.assertEqual(c.get("research_batch"), "v2.33.1-342-batch-06", cid)
            self.assertTrue(c.get("source_pages_reviewed"), cid)
            self.assertEqual(c.get("proof_dependencies"), c.get("prerequisites"))
            self.assertIn("非独立专家审稿", c.get("review", ""))
            d = discoveries[cid]
            self.assertEqual(d["proof_ref"], cid)
            self.assertEqual(d["proof_sha256"], hashlib.sha256(c["proof"].encode()).hexdigest())
            self.assertEqual(d["statement_scope"], "as_stated")
            self.assertEqual(d["source_ids"], [c["source_id"]])
            self.assertEqual(d["canonical_id"], c.get("canonical_candidate_id", cid))
            self.assertFalse(d["independent_expert_review"])
            self.assertGreaterEqual(len(d["operations"]), 2)
            self.assertEqual(c["tags"], d["tags"])
            for op in d["operations"]:
                self.assertEqual(set(op["four_dimensions"]), {"knowledge", "operation", "discovery", "understanding"})
                self.assertTrue(all(v.strip() for v in op["four_dimensions"].values()))

    def test_manifest_and_discovery_counts_added_by_ten(self):
        m = loadj("manifest.json")
        c = m["counts"]
        self.assertEqual(m["version"], "2.33.1")
        self.assertEqual(c["lecture_import_trusted_proofs"], 200)
        self.assertEqual(c["lecture_discovery_records"], 203)
        self.assertEqual(c["lecture_discovery_operations"], 501)
        self.assertEqual(c["lecture_discovery_tags"], 502)
        dm = loadj("research/lecture-imports/discovery/manifest.json")
        self.assertEqual(dm["version"], "2.33.1")
        self.assertEqual(dm["counts"], {
            "research_records": 203, "distinct_occurrences": 202,
            "distinct_canonical_candidates": 202, "operations": 501,
            "tags": 502, "method_profiles": 19, "new_version_specific_proofs": 3,
        })
        cases = loadj("research/lecture-imports/lecture25/data/cases.json")
        self.assertEqual(sum(c["status"] == "reviewed_ai" for c in cases), 103)

    def test_batch06_structured_delivery_is_present(self):
        b = loadj("research/lecture-imports/342-research-batch-06.json")
        self.assertEqual(b["batch_id"], "v2.33.1-342-batch-06")
        self.assertEqual(b["base_version"], "2.33.0")
        self.assertEqual(b["target_version"], "2.33.1")
        self.assertEqual([r["case_id"] for r in b["records"]], TARGETS)
        self.assertEqual({d["occurrence_id"] for d in b["discovery_records"]}, set(TARGETS))
        self.assertEqual(len(b["discovery_records"]), 10)
        self.assertIn("尚未经过独立数学专家", (ROOT / "docs/research-batch-06.md").read_text(encoding="utf-8"))

    def test_am_gm_variance_two_sided_bound_small_sample(self):
        vals = [1.0, 1.5, 2.0, 3.0, 7.0]
        n = len(vals)
        A = sum(vals) / n
        G = math.exp(sum(math.log(x) for x in vals) / n)
        V = sum((x - A) ** 2 for x in vals) / n
        m, M = min(vals), max(vals)
        self.assertLessEqual(V / (2 * M), A - G + 1e-15)
        self.assertLessEqual(A - G, V / (2 * m) + 1e-15)

    def test_basic_ineq_168_numeric_chain(self):
        for x, y, z in [(1.0, 2.0, 3.0), (0.4, 1.7, 8.0), (2.0, 1.0, 0.5)]:
            pairs = [(x, y), (y, z), (z, x)]
            left = sum(a / math.sqrt(2 * (a * a + b * b)) for a, b in pairs)
            mid = sum((4 * a * a + b * b) / (a * a + 4 * b * b) for a, b in pairs)
            self.assertLess(left, mid)
            self.assertLess(mid, 9.0)


if __name__ == "__main__":
    unittest.main()
