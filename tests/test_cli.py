"""End-to-end CLI smoke tests.  Builds a temporary derived DB from sources."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="olympiad-kb-test-"))
        cls.db = cls.tmp / "problems.sqlite"
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_database.py"), "--out", str(cls.db)],
                       check=True, capture_output=True)
        cls.env = os.environ.copy()
        cls.env["OLYMPIAD_DB"] = str(cls.db)
        cls.env["PYTHONIOENCODING"] = "utf-8"
        cls.env.pop("OLYMPIAD_KB_BUILD", None)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def cli(self, *args, expect=0):
        r = subprocess.run([sys.executable, str(ROOT / "kb.py"), *args], cwd=ROOT, env=self.env,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, expect, msg=(r.stdout[:500] + "\n" + r.stderr[:800]))
        return r

    def jcli(self, *args):
        r = self.cli(*args)
        return json.loads(r.stdout)

    def test_help(self):
        out = self.cli("--help").stdout
        for group in ("problems", "ratings", "teaching", "inequality", "research", "search", "validate", "stats"):
            self.assertIn(group, out)

    def test_problem_bank_search(self):
        res = self.jcli("problems", "search-problems", "--contest", "IMO", "--year", "2012", "--limit", "2")
        self.assertEqual(res["records"], 6)
        self.assertEqual(len(res["results"]), 2)

    def test_problem_get(self):
        res = self.jcli("problems", "get-problem", "--source-id", "加试:1025")
        self.assertEqual(res["source"], "IMO2012第2题")

    def test_ratings(self):
        r = self.cli("ratings", "高联2024AP1")
        row = json.loads(r.stdout.strip().splitlines()[0])
        self.assertEqual(row["status"], "direct")
        self.assertTrue(row["records"])

    def test_teaching_search_and_validate(self):
        res = self.jcli("teaching", "search", "--method", "均值不等式", "--role", "breakthrough", "--limit", "1")
        self.assertGreaterEqual(res["total_solutions"], 1)
        v = self.jcli("teaching", "validate")
        self.assertEqual(v["knowledge"], 35)

    def test_teaching_get(self):
        res = self.jcli("teaching", "get", "op.amgm.split")
        self.assertEqual(res["operation"]["id"], "op.amgm.split")

    def test_inequality_catalog_and_section(self):
        cat = self.jcli("inequality", "catalog")
        self.assertEqual(cat["section_count"], 115)
        self.assertEqual(len(cat["chapters"]), 12)
        sec = self.jcli("inequality", "section", "1.1")
        self.assertEqual(sec["section"]["id"], "1.1")
        self.assertTrue(sec["references"])

    def test_research_stats(self):
        st = self.jcli("research", "stats")
        self.assertEqual(st["cases"], 152)
        self.assertEqual(st["solutions"], 170)
        self.assertEqual(st["operations"], 465)
        self.assertEqual(st["profiles"], 52)
        self.assertEqual(st["sections"], 115)
        self.assertEqual(st["researched_sections"], 72)

    def test_research_case_catalog_section(self):
        case = self.jcli("research", "case", "ineq.v15.korea2014p7")
        self.assertEqual(case[0]["id"], "ineq.v15.korea2014p7")
        cat = self.jcli("research", "catalog", "--chapter", "1")
        self.assertTrue(cat and all(x["id"].startswith("1.") for x in cat))
        sec = self.jcli("research", "section", "1.1")
        self.assertEqual(sec["catalog"]["id"], "1.1")

    def test_research_discover_and_profiles(self):
        hits = self.jcli("research", "discover", "柯西", "--limit", "3")
        self.assertTrue(hits)
        self.assertIn("match_reasons", hits[0])

    def test_research_verify_db(self):
        self.cli("research", "verify-db", "--bank", "aops")
        self.cli("research", "verify-db", "--bank", "shuzhimi")

    def test_unified_search(self):
        res = self.jcli("search", "柯西", "--limit", "3")
        self.assertIn("knowledge", res)
        self.assertIn("sections", res)
        self.assertIn("research_cases", res)
        self.assertIn("problem_bank", res)
        self.assertIsNotNone(res["problem_bank"]["total"])

    def test_validate_command(self):
        res = self.jcli("validate")
        self.assertTrue(res["ok"], res["errors"][:5])

    def test_stats_command(self):
        st = self.jcli("stats")
        self.assertEqual(st["version"], "2.0.0")


if __name__ == "__main__":
    unittest.main()
