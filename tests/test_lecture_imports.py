import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import lecture  # noqa: E402


class LectureImportTests(unittest.TestCase):
    def test_combined_manifest_counts(self):
        st = lecture.combined_stats()
        self.assertEqual(st["totals"], {"cases": 342, "sources": 38, "issues": 80,
                                         "variants": 9, "trusted_proofs": 264})
        self.assertEqual(st["batches"]["lecture24"]["cases"], 209)
        self.assertEqual(st["batches"]["lecture24"]["trusted_proofs"], 155)
        self.assertEqual(st["batches"]["lecture25"]["cases"], 133)
        self.assertEqual(st["batches"]["lecture25"]["trusted_proofs"], 109)
        self.assertEqual(st["batches"]["lecture25"]["variants"], 9)

    def test_verify_sources_and_text_hashes(self):
        r = lecture.verify()
        self.assertTrue(r["ok"], r["errors"][:10])
        self.assertEqual(r["batches"]["lecture24"]["cases"], 209)
        self.assertEqual(r["batches"]["lecture25"]["cases"], 133)

    def test_default_gate_and_research_view(self):
        default = lecture.list_cases()
        research = lecture.list_cases(research=True)
        self.assertEqual(len(default), 281)
        self.assertEqual(len(research), 342)
        self.assertTrue(all(x["proof_available"] for x in default))
        self.assertEqual(sum(x["default_proof_visible"] for x in default), 264)
        self.assertEqual(sum(x["batch"] == "lecture24" for x in default), 163)
        self.assertEqual(sum(x["batch"] == "lecture25" for x in default), 118)
        self.assertEqual(sum(x["proof_available"] and not x["default_proof_visible"] for x in default), 17)
        ids = {x["id"] for x in default}
        self.assertNotIn("lecture24.algebra100.001", ids)
        self.assertNotIn("basic-ineq.170", ids)
        # 17 records reuse a primary_reference and are now discoverable in the default view.
        self.assertIn("algebra100.038", ids)
        self.assertIn("yipai-algebra.083", ids)

    def test_search_and_case(self):
        a = lecture.search_cases("抽屉原理")
        self.assertIn("lecture24.polynomial.048", {x["id"] for x in a})
        with self.assertRaises(ValueError):
            lecture.get_case("lecture24.algebra100.001", research=False)
        c = lecture.get_case("lecture24.algebra100.001", research=True)
        self.assertEqual(c["batch"], "lecture24")
        self.assertEqual(c["case"]["review_status"], "pending")

    def test_review_and_variants(self):
        rv = lecture.review()
        self.assertEqual(len(rv), 80)
        self.assertEqual({x["batch"] for x in rv}, {"lecture24", "lecture25"})
        self.assertEqual(len(lecture.variants()), 9)

    def test_snapshot_exports_lecture_tables(self):
        import sqlite3
        import tempfile
        sys.path.insert(0, str(ROOT / "tools"))
        import build_release
        from olympiad_kb import paths
        if not paths.DEFAULT_DB.exists():
            self.skipTest("build/problems.sqlite missing (run tools/build_database.py)")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "snapshot.sqlite"
            build_release.build_snapshot(f)
            db = sqlite3.connect(f)
            try:
                self.assertEqual(db.execute("select count(*) from lecture_cases").fetchone()[0], 342)
                self.assertEqual(db.execute("select count(*) from lecture_sources").fetchone()[0], 38)
                self.assertEqual(db.execute("select count(*) from lecture_issues").fetchone()[0], 80)
                self.assertEqual(db.execute("select count(*) from lecture_variants").fetchone()[0], 9)
                n = db.execute("select count(*) from lecture_cases where batch='lecture25'").fetchone()[0]
                self.assertEqual(n, 133)
                self.assertEqual(db.execute("select count(*) from lecture_bank_matches").fetchone()[0], 85)
                self.assertEqual(db.execute("select count(*) from lecture_trusted_cases").fetchone()[0], 264)
                self.assertEqual(db.execute("select count(*) from lecture_external_source_evidence").fetchone()[0], 23)
                self.assertEqual(db.execute("select count(*) from lecture_related_bank_origins").fetchone()[0], 17)
                self.assertEqual(db.execute("select count(*) from lecture_corroborating_bank_records").fetchone()[0], 13)
            finally:
                db.close()

    def test_v26_identity_and_links(self):
        r = lecture.load_identity()
        self.assertEqual(len(r["memberships"]), 340)
        self.assertEqual(len(r["bank_matches"]), 85)
        self.assertEqual(len(r["canonical_problems"]), 325)
        self.assertEqual(lecture.get_case("lingyu-ineq.096")["case"]["resolved_primary"]["id"], "ineq.v18.usamo2009p4")
        self.assertEqual(lecture.get_case("algebra100.038")["case"]["resolved_primary"]["id"], "lecture24.algebra100.038")
        self.assertEqual(lecture.get_case("yipai-algebra.087")["case"]["resolved_primary"]["id"], "lecture24.polynomial.051")
        self.assertTrue(any("凌禹" in x["collection_tags"] for x in lecture.list_cases(collection="凌禹")))
        self.assertIsNone(lecture.get_case("basic-ineq.201", research=True)["case"]["original_bank_id"])

    def test_v27_bank_reverse_lookup(self):
        from olympiad_kb import identity
        d = lecture.lookup_identity("加试:596", full=True)
        self.assertEqual(d["total"], 1)
        r = d["results"][0]
        self.assertEqual(len(r["memberships"]), 2)
        self.assertEqual(len(r["approved_primary_proofs"]), 1)
        self.assertIn("易湃代数一百题", r["collection_tags"])
        self.assertEqual(lecture.lookup_identity("凌禹96")["results"][0]["canonical_id"], "ineq.v18.usamo2009p4")
        self.assertEqual(identity.lookup("加试:596")["results"][0]["identity"]["id"], "shuzhimi:加试:596")
        m = lecture.lookup_identity("加试:2519", full=True)["results"][0]
        self.assertEqual(m["bank_matches"][0]["match_scope"], "corrected_version")
        self.assertEqual(m["approved_primary_proofs"][0]["variant"], "bank_statement_corrected")
        self.assertEqual(lecture.lookup_identity("lecture24.functional.019", full=True)["results"][0]["approved_primary_proofs"], [])

    def test_v28_shared_unit_circle_proof(self):
        d = lecture.lookup_identity("yipai-algebra.083", full=True)
        r = d["results"][0]
        self.assertEqual(r["canonical_id"], "lecture24.algebra100.050")
        self.assertEqual(len(r["memberships"]), 2)
        self.assertEqual(len(r["approved_primary_proofs"]), 1)
        self.assertEqual(lecture.get_case("yipai-algebra.083")["case"]["resolved_primary"]["id"], "lecture24.algebra100.050")
        self.assertIsNone(lecture.get_case("lecture24.algebra100.014")["case"]["original_bank_id"])
        self.assertEqual(lecture.lookup_identity("basic-ineq.163", full=True)["results"][0]["bank_matches"][0]["source_id"], "aops:20260823205341743526_1340")

    def test_v29_provenance_boundaries(self):
        a = lecture.lookup_identity("IMO 2015 P5", full=True)
        b = lecture.lookup_identity("IMO Shortlist 2015 A4", full=True)
        self.assertEqual(a["total"], 1)
        self.assertEqual(a["results"][0]["canonical_id"], b["results"][0]["canonical_id"])
        self.assertEqual(a["results"][0]["bank_matches"], [])
        self.assertEqual(len(a["results"][0]["approved_primary_proofs"]), 1)
        p = lecture.provenance("lecture24.functional.006")
        self.assertEqual(p["bank_matches"], [])
        self.assertEqual(p["external_source_evidence"][0]["match_scope"], "restricted_variant")
        self.assertIsNone(lecture.get_case("lecture24.functional.006", research=True)["case"]["original_bank_id"])
        self.assertEqual(lecture.get_case("lecture24.inequality_training.134")["case"]["resolved_primary"]["id"], "ineq.v12.vietnam2008")
        with self.assertRaises(ValueError):
            lecture.get_case("lecture24.inequality_training.147")
        self.assertEqual(lecture.lookup_identity("加试:1305", full=True)["results"][0]["approved_primary_proofs"][0]["variant"], "bank_statement_corrected")
        self.assertEqual(len(lecture.provenance()["external_source_evidence"]), 23)
        self.assertEqual(len(lecture.provenance()["related_bank_origins"]), 17)

    def test_v210_sources_and_reuse(self):
        r = lecture.lookup_identity("加试:886", full=True)["results"][0]
        self.assertEqual(len(r["memberships"]), 2)
        self.assertEqual(len(r["approved_primary_proofs"]), 1)
        self.assertEqual(lecture.get_case("lecture24.complex61_80.064")["case"]["resolved_primary"]["id"], "lecture24.polynomial.054")
        self.assertEqual(lecture.lookup_identity("IMO Shortlist 2014 A4")["total"], 1)
        self.assertEqual(lecture.lookup_identity("aops:20260823205341758374_3077")["total"], 1)
        self.assertEqual(len(lecture.provenance()["corroborating_bank_records"]), 13)
        with self.assertRaises(ValueError):
            lecture.get_case("lecture24.algebra100.075")
        self.assertEqual(lecture.lookup_identity("lecture24.functional.031", full=True)["results"][0]["approved_primary_proofs"][0]["variant"], "as_stated")

    def test_cli_smoke(self):
        for args, check in ((["lecture", "stats"], lambda d: d["totals"]["cases"] == 342),
                            (["lecture", "list", "--limit", "3"], lambda d: len(d) == 3),
                            (["lecture", "verify"], lambda d: d["ok"] is True),
                            (["lecture", "variants"], lambda d: len(d) == 9)):
            r = subprocess.run([sys.executable, str(ROOT / "kb.py"), *args],
                               capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr[:500])
            self.assertTrue(check(json.loads(r.stdout)), args)


if __name__ == "__main__":
    unittest.main()
