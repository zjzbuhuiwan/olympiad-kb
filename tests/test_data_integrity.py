"""Data-contract and integrity tests for Olympiad-KB v2.0.0 (standard library only)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from olympiad_kb import paths, store, validate, version  # noqa: E402


class DataIntegrityTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(version.__version__, "2.0.0")
        self.assertEqual(store.load_manifest()["version"], "2.0.0")

    def test_baseline_counts(self):
        self.assertEqual(validate.collect_counts(), validate.EXPECTED_COUNTS)

    def test_validate_ok(self):
        result = validate.run()
        self.assertTrue(result["ok"], "\n".join(result["errors"][:20]))

    def test_manifest_counts_and_fingerprints(self):
        m = store.load_manifest()
        self.assertEqual(m["counts"], validate.collect_counts())
        for rel, digest in m["files"].items():
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_sources_are_read_only_and_fingerprinted(self):
        sm = store.load_sources_manifest()
        self.assertEqual(len(sm["databases"]), 2)
        self.assertEqual(len(sm["literature"]), 7)
        self.assertEqual({d["id"] for d in sm["databases"]}, {"aops", "shuzhimi"})
        for group in ("databases", "literature"):
            for item in sm[group]:
                self.assertTrue((paths.SOURCES / item["path"]).is_file())

    def test_merged_catalog_keeps_both_versions(self):
        sec = store.load_sections()
        self.assertEqual(len(sec), 115)
        self.assertEqual(len({s["id"] for s in sec}), 115)
        self.assertEqual(sum(s["reference_count"] for s in sec), 879)
        labels = {r["label"] for s in sec for r in s["references"]}
        self.assertEqual(len(labels), 741)
        self.assertEqual(sum(len(s["flagged_problem_refs"]) for s in sec), 42)
        self.assertTrue(any("summary_v06" in s for s in sec))
        self.assertEqual(sum(bool(s["research_case_ids"]) for s in sec), 72)
        self.assertEqual(sum(bool(s.get("supplement_ids")) for s in sec), 3)

    def test_one_case_per_file(self):
        ids = store.load_case_ids()
        self.assertEqual(len(ids), 152)
        on_disk = sorted(p.stem for p in paths.CASES_DIR.glob("*.json") if p.name != "index.json")
        self.assertEqual(sorted(ids), on_disk)
        cases = store.load_cases()
        self.assertEqual([c["id"] for c in cases], ids)
        self.assertTrue(all(c["id"] + ".json" in {p.name for p in paths.CASES_DIR.glob("*.json")} for c in cases))

    def test_research_counts(self):
        cases = store.load_cases()
        self.assertEqual(sum(len(c["solutions"]) for c in cases), 170)
        self.assertEqual(sum(len(c["operations"]) for c in cases), 465)
        self.assertEqual(sum(1 for c in cases for o in c["operations"] if "mathematical_content" in o), 387)
        self.assertEqual(len(store.load_profiles()), 52)
        self.assertEqual(len(store.load_supplements()), 3)

    def test_pedagogy_layer_present(self):
        self.assertEqual(len(store.load_knowledge_nodes()), 35)
        self.assertEqual(len(store.load_teaching_problems()), 39)
        self.assertEqual(len(store.load_solutions()), 48)
        self.assertEqual(len(store.load_operations()), 82)

    def test_main_tree_is_clean(self):
        names = [p.name for p in ROOT.iterdir()]
        self.assertFalse(any(n.endswith(".zip") or n.endswith(".7z") for n in names), names)
        self.assertNotIn("olympiad-kb-v1.0-research", names)
        self.assertFalse(any(p.is_dir() and p.name == "legacy" for p in ROOT.rglob("*")))
        self.assertFalse(any("operator_" in p.name.lower() for p in ROOT.rglob("*") if p.is_file()))


if __name__ == "__main__":
    unittest.main()
