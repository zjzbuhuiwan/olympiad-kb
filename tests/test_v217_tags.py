import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import lecture, unified  # noqa: E402

DISC = ROOT / "research" / "lecture-imports" / "discovery"


class V217TagTaxonomyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((DISC / "cases.json").read_text(encoding="utf-8"))
        cls.tax = json.loads((DISC / "taxonomy.json").read_text(encoding="utf-8"))
        cls.cidx = json.loads((DISC / "canonical-tag-index.json").read_text(encoding="utf-8"))
        cls.tidx = json.loads((DISC / "tag-theme-index.json").read_text(encoding="utf-8"))
        cls.nodes = {n["id"]: n for n in cls.tax["nodes"]}
        cls.raw = cls.tax["raw_tag_to_canonical"]

    def test_every_raw_tag_and_record_has_canonical_and_theme(self):
        raw = {t for r in self.cases for t in r["tags"]}
        self.assertEqual(set(self.raw), raw)
        themes = {t["id"] for t in self.tax["themes"]}
        for r in self.cases:
            self.assertTrue(r["canonical_tags"])
            self.assertEqual(set(r["canonical_tags"]), {self.raw[t] for t in r["tags"]})
            self.assertTrue(set(r["tag_themes"]))
            self.assertTrue(set(r["tag_themes"]) <= themes)
            self.assertEqual(set(r["tag_themes"]), {self.nodes[c]["theme"] for c in r["canonical_tags"]})

    def test_merge_statistics(self):
        s = self.tax["stats"]
        self.assertEqual(s["raw_unique_tags"], 502)
        self.assertEqual(s["raw_singleton_tags"], 223)
        self.assertEqual(s["canonical_unique_tags"], 402)
        self.assertEqual(s["canonical_singleton_tags"], 179)
        self.assertEqual(s["canonical_reused_tags"], 223)
        self.assertEqual(s["canonical_annotations"], 1210)
        self.assertEqual(s["theme_count"], 16)
        self.assertEqual(s["theme_record_annotations"], 965)
        self.assertEqual(len(self.tax["nodes"]), 402)
        self.assertEqual(len(self.raw), 502)

    def test_known_synonym_merges_improve_reuse(self):
        self.assertEqual(self.raw["柯西"], "柯西不等式")
        self.assertEqual(self.raw["分式柯西"], "柯西不等式")
        self.assertEqual(self.raw["加权柯西"], "柯西不等式")
        self.assertEqual(self.raw["两次柯西"], "柯西不等式")
        self.assertGreaterEqual(len(self.cidx["柯西不等式"]), 3)
        self.assertEqual(self.raw["AM–GM"], "AM–GM")
        self.assertEqual(self.raw["加权AM–GM"], "AM–GM")
        self.assertEqual(self.raw["双重AM–GM"], "AM–GM")
        self.assertEqual(self.raw["等号"], "等号条件")
        self.assertEqual(self.raw["端点取等"], "等号条件")
        self.assertEqual(self.raw["隐式递推"], "隐式递推")
        # Every canonical index entry is a node; counts are visible.
        self.assertEqual(set(self.cidx), {c for c in self.cidx if c in self.nodes})
        for c, ids in self.cidx.items():
            self.assertGreaterEqual(len(ids), 1)

    def test_theme_index(self):
        self.assertEqual(len(self.tax["themes"]), 16)
        self.assertEqual({t["id"] for t in self.tax["themes"]}, set(self.tidx))
        self.assertTrue(all(len(ids) >= 14 for ids in self.tidx.values()))
        self.assertEqual(sum(len(v) for v in self.tidx.values()), self.tax["stats"]["theme_record_annotations"])
        self.assertGreater(len(self.tidx["代数恒等式与平方结构"]), 40)

    def test_cli_alias_and_theme_queries(self):
        def run(*args):
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "research_lecture.py"), *args],
                               capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr[:300])
            return json.loads(r.stdout)
        info = run("tag-info", "分式柯西")
        self.assertEqual(info["canonical"], "柯西不等式")
        self.assertGreaterEqual(len(info["records"]), 3)
        theme = run("theme", "代数恒等式与平方结构")
        self.assertEqual(theme["total"], len(self.tidx["代数恒等式与平方结构"]))
        tagged = run("tag", "分式柯西")
        ids = {r["id"] for r in tagged}
        self.assertTrue(set(self.cidx["柯西不等式"]) <= ids)

    def test_proof_versions_includes_corrected_variants(self):
        for case_id, scope in (("algebra100.042", "corrected_theorem"), ("algebra100.037", "corrected_non_strict")):
            v = lecture.proof_versions(case_id)
            self.assertTrue(any(x.get("version_scope") == scope for x in v["statement_versions"]))
            self.assertTrue(any(x.get("variant") == scope for x in v["attached_proofs"]))
            self.assertTrue(v["discovery_records"])

    def test_root_skill_matches_canonical_skill(self):
        self.assertEqual((ROOT / "SKILL.md").read_text(encoding="utf-8"),
                         (ROOT / "skills" / "olympiad-kb" / "SKILL.md").read_text(encoding="utf-8"))

    def test_unified_search_includes_discovery(self):
        d = unified.search("离散消去证书", limit=2)
        self.assertGreaterEqual(d["discovery_methods"]["total"], 1)
        self.assertTrue(any("离散消去证书" in m["title"] for m in d["discovery_methods"]["items"]))
        d = unified.search("共同辅助变量", limit=2)
        self.assertGreaterEqual(d["discovery_records"]["total"], 1)
        self.assertGreaterEqual(d["discovery_tags"]["total"], 1)
        d = unified.search("柯西", limit=2)
        self.assertGreaterEqual(d["discovery_records"]["total"], 20)
        self.assertLessEqual(len(d["discovery_records"]["items"]), 2)

    def test_no_control_characters_or_unfinished_draft_phrase(self):
        def strings(x):
            if isinstance(x, str):
                yield x
            elif isinstance(x, list):
                for v in x:
                    yield from strings(v)
            elif isinstance(x, dict):
                for v in x.values():
                    yield from strings(v)
        for r in self.cases:
            for s in strings(r):
                self.assertFalse(any(ord(c) < 32 and c not in "\n\t\r" for c in s), r["id"])
                self.assertNotIn("We just state", s, r["id"])
        r38 = next(r for r in self.cases if r["id"] == "discovery.lecture24.functional.038.proof.01")
        self.assertIn("四循环", r38["boundary"])
        self.assertIn("偶数长度循环", r38["boundary"])


if __name__ == "__main__":
    unittest.main()
