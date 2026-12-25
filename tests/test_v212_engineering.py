import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import lecture, unified  # noqa: E402


class V212EngineeringTests(unittest.TestCase):
    def test_primary_reference_proof_available(self):
        d = lecture.list_cases()
        self.assertEqual(len(d), 165)
        self.assertEqual(sum(x["default_proof_visible"] for x in d), 149)
        via_ref = [x for x in d if x["proof_available"] and not x["default_proof_visible"]]
        self.assertEqual(len(via_ref), 16)
        self.assertIn("yipai-algebra.083", {x["id"] for x in via_ref})
        self.assertIn("algebra100.038", {x["id"] for x in via_ref})
        for q in ("易湃代数一百题83", "易湃83", "易湃代数83"):
            self.assertEqual(lecture.lookup_identity(q)["total"], 1, q)
        self.assertEqual(lecture.lookup_identity("基础训练135")["total"] >= 1, True)

    def test_unified_total_is_not_truncated(self):
        all_default = lecture.search_cases("柯西", research=False, limit=None)
        out = unified.search("柯西", limit=2)
        self.assertEqual(out["lecture_imports"]["total"], len(all_default))
        self.assertEqual(len(out["lecture_imports"]["items"]), 2)
        self.assertGreater(out["lecture_imports"]["total"], 2)

    def test_source_and_page_api(self):
        s = lecture.source_info("lecture-2774d807bcd8480c")
        self.assertEqual(s["batch"], "lecture24")
        self.assertTrue(s["text_file"].endswith(".tex"))
        p = lecture.page_text("pdf-ddfdb1d409c34a537f10", 1)
        self.assertEqual(p["pages"], 26)
        self.assertIn("Algebra 100 Problems", p["text"])
        with self.assertRaises(ValueError):
            lecture.page_text("pdf-ddfdb1d409c34a537f10", 999)
        with self.assertRaises(ValueError):
            lecture.source_info("does-not-exist")

    def test_case_text_api(self):
        old = lecture.case_text("lecture24.algebra100.001")
        self.assertIn("source_records", old)
        self.assertTrue(old["source_records"][0]["text"].startswith("% 1"))
        new = lecture.case_text("algebra100.038")
        self.assertEqual(new["batch"], "lecture25")
        self.assertEqual(new["source_id"], "pdf-6def0fe2eb5439b9d6eb")
        self.assertEqual(hashlib.sha256(new["extracted_text"].encode()).hexdigest(), new["source_text_sha256"])
        self.assertTrue(new["statement_raw"])

    def test_proof_versions_api(self):
        v = lecture.proof_versions("lecture24.functional.026")
        self.assertEqual(v["batch"], "lecture24")
        self.assertTrue(v["discovery_records"])
        self.assertTrue(any(x.get("version_scope") == "uploaded_as_stated_exp2" for x in v["statement_versions"]))
        rec = v["discovery_records"][0]
        self.assertIn("statement_scope", rec)
        self.assertIn("proof_ref", rec)
        self.assertRegex(rec["proof_sha256"], r"^[0-9a-f]{64}$")

    def test_schema_files_parse(self):
        import json
        for name in ("lecture-import-case.schema.json", "lecture-import-issue.schema.json", "lecture-discovery.schema.json"):
            s = json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))
            self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
            self.assertIn("required", s)
            self.assertIn("id" if "discovery" in name or "case" in name else "case_id", s["required"])

    def test_new_cli_smoke(self):
        cmds = (["lecture", "source", "lecture-2774d807bcd8480c"],
                ["lecture", "page", "pdf-ddfdb1d409c34a537f10", "1"],
                ["lecture", "text", "algebra100.038"],
                ["lecture", "proof-versions", "lecture24.functional.026"])
        for args in cmds:
            r = subprocess.run([sys.executable, str(ROOT / "kb.py"), *args],
                               capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr[:300])
            self.assertTrue(json.loads(r.stdout))


if __name__ == "__main__":
    unittest.main()
