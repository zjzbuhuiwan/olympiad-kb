import hashlib
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
L24 = ROOT / "research/lecture-imports/lecture24/data/cases.json"
L25 = ROOT / "research/lecture-imports/lecture25/data/cases.json"
DISC = ROOT / "research/lecture-imports/discovery/cases.json"
ROOT_MANIFEST = ROOT / "manifest.json"

class V226342ResearchTests(unittest.TestCase):
    def test_six_case_records_are_reviewed(self):
        a = json.loads(L24.read_text(encoding="utf-8"))
        b = json.loads(L25.read_text(encoding="utf-8"))
        m24 = {x["id"]: x for x in a}
        m25 = {x["id"]: x for x in b}
        for cid in [
            "lecture24.functional.003",
            "lecture24.functional.011",
            "lecture24.functional.012",
        ]:
            self.assertEqual(m24[cid]["review_status"], "AI_rederived_complete")
            self.assertTrue(m24[cid]["approved_proofs"])
            self.assertFalse(m24[cid]["approved_proofs"][-1]["independent_expert_review"])
        for cid in ["basic-ineq.209", "basic-ineq.210", "yipai-algebra.100"]:
            self.assertEqual(m25[cid]["status"], "reviewed_ai")
            self.assertTrue(m25[cid]["proof"])

    def test_discovery_proof_hashes(self):
        a = json.loads(L24.read_text(encoding="utf-8"))
        b = json.loads(L25.read_text(encoding="utf-8"))
        cases = {x["id"]: x for x in a + b}
        d = json.loads(DISC.read_text(encoding="utf-8"))
        for cid in [
            "lecture24.functional.003",
            "lecture24.functional.011",
            "lecture24.functional.012",
            "basic-ineq.209",
            "basic-ineq.210",
            "yipai-algebra.100",
        ]:
            rid = "discovery." + cid + ".proof.01"
            rec = next(x for x in d if x["id"] == rid)
            c = cases[cid]
            if cid.startswith("lecture24."):
                proof = c["approved_proofs"][-1]["proof"]
            else:
                proof = c["proof"]
            self.assertEqual(rec["proof_sha256"], hashlib.sha256(proof.encode("utf-8")).hexdigest())

    def test_manifest_counts(self):
        m = json.loads(ROOT_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(m["version"], "2.33.0")
        self.assertEqual(m["counts"]["lecture_import_cases"], 342)
        self.assertEqual(m["counts"]["lecture_import_trusted_proofs"], 190)
        self.assertEqual(m["counts"]["lecture_discovery_records"], 193)
        self.assertEqual(m["counts"]["lecture_discovery_operations"], 481)

if __name__ == "__main__":
    unittest.main()
