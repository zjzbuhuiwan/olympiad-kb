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
        self.assertEqual(st["cases"], 246)
        self.assertEqual(st["solutions"], 289)
        self.assertEqual(st["operations"], 723)
        self.assertEqual(st["profiles"], 87)
        self.assertEqual(st["tools"], 9)
        self.assertEqual(st["methods"], 36)
        self.assertEqual(st["body_headings"], 824)
        self.assertEqual(st["pending_cross_section"], 0)
        self.assertEqual(st["supplementary_records"], 15)
        self.assertEqual(st["sections"], 115)
        self.assertEqual(st["researched_sections"], 115)
        self.assertEqual(st["sections_with_tools"], 11)
        self.assertEqual(st["checked_links_total"], 91)

    def test_research_tools_and_rich_section(self):
        tools = self.jcli("research", "tools", "--section", "10.7")
        self.assertTrue(any(x["id"] == "ineq.v17.tool.radius_discriminant" for x in tools))
        sec = self.jcli("research", "section", "8.7")
        self.assertEqual(len(sec["cases"]), 3)
        self.assertEqual(len(sec["supplements"]), 1)
        self.assertIn("supplements", sec)
        self.assertEqual(len(sec["methods"]), 1)

    def test_v19_methods_and_audit(self):
        ms = self.jcli("research", "methods", "--section", "8.7")
        self.assertEqual(len(ms), 1)
        self.assertEqual(ms[0]["id"], "ineq.v19.method.8.7")
        m = self.jcli("research", "method", "ineq.v19.method.8.7")
        self.assertTrue(m and m[0]["principle"])
        audit = self.jcli("research", "audit")
        self.assertEqual(audit["body_heading_count"], 824)
        self.assertEqual(len(audit["pending_cross_section"]), 0)
        sec = self.jcli("research", "section", "8.7")
        self.assertEqual(sec["methods"][0]["name"], "循环分式恒等式")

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
        for key in ("identity", "knowledge", "teaching", "sections", "research_cases",
                    "research_tools", "supplements", "problem_bank"):
            self.assertIn(key, res)
        self.assertIn("totals", res["problem_bank"])

    def test_unified_search_review_regressions(self):
        # 1) bank source_id -> identity cluster -> teaching + research
        res = self.jcli("search", "加试:1025")
        self.assertGreaterEqual(res["identity"]["total"], 1)
        hit = next(x for x in res["identity"]["items"] if x["id"] == "IMO2012P2")
        self.assertIn("IMO2012P2", hit["teaching_problem_ids"])
        self.assertIn("ineq.v1.imo2012p2", hit["research_case_ids"])
        # 2) supplement text
        res = self.jcli("search", "最佳系数")
        self.assertTrue(any("supp.cgmo2005" in x["id"] for x in res["supplements"]["items"]))
        # 3) bank source title in Chinese
        res = self.jcli("search", "美国数学奥林匹克2018第1题")
        self.assertTrue(any(x["source_id"] == "加试:2649" for x in res["problem_bank"]["items"]))
        # 4) section id 8.7 lists main cases + supplement
        res = self.jcli("search", "8.7")
        sec = next(x for x in res["sections"]["items"] if x["id"] == "8.7")
        self.assertEqual(len(sec["research_case_ids"]), 3)
        self.assertIn("ineq.v15.supp.ctst2005p6", sec["supplement_ids"])
        # 5) limit 40 must page past the 30-per-call bank cap
        res = self.jcli("search", "正数", "--limit", "40")
        self.assertEqual(len(res["problem_bank"]["items"]), 40)

    def test_identity_lookup_cli(self):
        for q in ("IMO2012P2", "加试:1025", "IMO 2012 P2"):
            res = self.jcli("lookup", q)
            self.assertEqual(res["total_matches"], 1, q)
            entry = res["results"][0]
            self.assertEqual(entry["identity"]["id"], "IMO2012P2")
            self.assertEqual(len(entry["teaching"]), 1)
            self.assertEqual(len(entry["research"]), 1)
            self.assertEqual(len(entry["bank"]), 1)
        full = self.jcli("lookup", "IMO2012P2", "--full")
        self.assertIn("proof", full["results"][0]["research"][0]["solutions"][0])

    def test_coverage_cli(self):
        res = self.jcli("coverage")
        self.assertEqual(res["totals"]["sections_with_research_case"], 115)
        sec = self.jcli("coverage", "--section", "8.7")
        self.assertEqual(sec["section"]["research_case_count"], 3)
        self.assertEqual(sec["section"]["student_evidence_records"], 0)

    def test_validate_command(self):
        res = self.jcli("validate")
        self.assertTrue(res["ok"], res["errors"][:5])
        self.assertEqual(res["mode"], "dev")
        rel = self.jcli("validate", "--release")
        self.assertTrue(rel["ok"], rel["errors"][:5])
        self.assertEqual(rel["mode"], "release")

    def test_stats_command(self):
        st = self.jcli("stats")
        self.assertEqual(st["version"], "2.27.1")


if __name__ == "__main__":
    unittest.main()
