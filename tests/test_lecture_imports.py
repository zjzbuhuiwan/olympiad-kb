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
        self.assertEqual(st["totals"], {"cases": 342, "sources": 38, "issues": 46,
                                         "variants": 8, "trusted_proofs": 21})
        self.assertEqual(st["batches"]["lecture24"]["cases"], 209)
        self.assertEqual(st["batches"]["lecture24"]["trusted_proofs"], 12)
        self.assertEqual(st["batches"]["lecture25"]["cases"], 133)
        self.assertEqual(st["batches"]["lecture25"]["trusted_proofs"], 9)
        self.assertEqual(st["batches"]["lecture25"]["variants"], 8)

    def test_verify_sources_and_text_hashes(self):
        r = lecture.verify()
        self.assertTrue(r["ok"], r["errors"][:10])
        self.assertEqual(r["batches"]["lecture24"]["cases"], 209)
        self.assertEqual(r["batches"]["lecture25"]["cases"], 133)

    def test_default_gate_and_research_view(self):
        default = lecture.list_cases()
        research = lecture.list_cases(research=True)
        self.assertEqual(len(default), 21)
        self.assertEqual(len(research), 342)
        self.assertTrue(all(x["default_proof_visible"] for x in default))
        self.assertEqual(sum(x["batch"] == "lecture24" for x in default), 12)
        self.assertEqual(sum(x["batch"] == "lecture25" for x in default), 9)
        ids = {x["id"] for x in default}
        self.assertNotIn("lecture24.algebra100.001", ids)
        self.assertNotIn("basic-ineq.170", ids)
        self.assertNotIn("algebra100.038", ids)  # replacement_candidate is not reviewed_ai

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
        self.assertEqual(len(rv), 46)
        self.assertEqual({x["batch"] for x in rv}, {"lecture24", "lecture25"})
        self.assertEqual(len(lecture.variants()), 8)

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
                self.assertEqual(db.execute("select count(*) from lecture_issues").fetchone()[0], 46)
                self.assertEqual(db.execute("select count(*) from lecture_variants").fetchone()[0], 8)
                n = db.execute("select count(*) from lecture_cases where batch='lecture25'").fetchone()[0]
                self.assertEqual(n, 133)
            finally:
                db.close()

    def test_cli_smoke(self):
        for args, check in ((["lecture", "stats"], lambda d: d["totals"]["cases"] == 342),
                            (["lecture", "list", "--limit", "3"], lambda d: len(d) == 3),
                            (["lecture", "verify"], lambda d: d["ok"] is True),
                            (["lecture", "variants"], lambda d: len(d) == 8)):
            r = subprocess.run([sys.executable, str(ROOT / "kb.py"), *args],
                               capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr[:500])
            self.assertTrue(check(json.loads(r.stdout)), args)


if __name__ == "__main__":
    unittest.main()
