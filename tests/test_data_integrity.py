"""Data-contract and integrity tests for Olympiad-KB v2.1.0 (standard library only)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from olympiad_kb import paths, store, validate, version  # noqa: E402


class DataIntegrityTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(version.__version__, "2.30.0")
        self.assertEqual(store.load_manifest()["version"], "2.30.0")

    def test_validate_ok(self):
        result = validate.run("release")
        self.assertTrue(result["ok"], "\n".join(result["errors"][:20]))

    def test_manifest_counts_and_fingerprints(self):
        m = store.load_manifest()
        self.assertEqual(m["counts"], validate.collect_counts())
        for rel, digest in m["files"].items():
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_sources_are_read_only_and_fingerprinted(self):
        sm = store.load_sources_manifest()
        self.assertEqual(len(sm["databases"]), 2)
        self.assertEqual(len(sm["literature"]), 8)
        self.assertEqual({d["id"] for d in sm["databases"]}, {"aops", "shuzhimi"})
        for group in ("databases", "literature"):
            for item in sm[group]:
                self.assertTrue((paths.SOURCES / item["path"]).is_file())

    def test_merged_catalog_keeps_both_versions(self):
        sec = store.load_sections()
        self.assertEqual(len(sec), 115)
        self.assertEqual(len({s["id"] for s in sec}), 115)
        self.assertEqual(sum(s["reference_count"] for s in sec), 875)
        labels = {r["label"] for s in sec for r in s["references"]}
        self.assertEqual(len(labels), 737)
        self.assertEqual(sum(len(s["flagged_problem_refs"]) for s in sec), 42)
        self.assertTrue(any("summary_v06" in s for s in sec))
        self.assertEqual(sum(bool(s["research_case_ids"]) for s in sec), 115)
        self.assertEqual(sum(bool(s.get("supplement_ids")) for s in sec), 14)
        self.assertTrue(all(s["status"] == "representative_case_researched" for s in sec))
        self.assertEqual(sum(bool(s.get("tool_ids")) for s in sec), 11)

    def test_one_case_per_file(self):
        ids = store.load_case_ids()
        self.assertEqual(len(ids), 246)
        on_disk = sorted(p.stem for p in paths.CASES_DIR.glob("*.json") if p.name != "index.json")
        self.assertEqual(sorted(ids), on_disk)
        cases = store.load_cases()
        self.assertEqual([c["id"] for c in cases], ids)
        self.assertTrue(all(c["id"] + ".json" in {p.name for p in paths.CASES_DIR.glob("*.json")} for c in cases))

    def test_research_counts(self):
        cases = store.load_cases()
        self.assertEqual(sum(len(c["solutions"]) for c in cases), 289)
        self.assertEqual(sum(len(c["operations"]) for c in cases), 723)
        self.assertEqual(sum(1 for c in cases for o in c["operations"] if "mathematical_content" in o), 723)
        self.assertEqual(len(store.load_profiles()), 87)
        self.assertEqual(len(store.load_supplements()), 15)
        self.assertEqual(len(store.read_json(paths.INEQUALITIES / "tools.json")), 9)
        self.assertEqual(len(store.read_json(paths.INEQUALITIES / "method-research.json")), 36)
        self.assertEqual(len(store.read_json(paths.INEQUALITIES / "audit" / "body-headings-v19.json")), 824)

    def test_v21_content_review_applied(self):
        sec = {s["id"]: s for s in store.load_sections()}
        # review proposed summary adopted
        self.assertTrue(sec["3.6"]["summary"].startswith("在非负变量上比较次数相同的对称单项式平均"))
        self.assertTrue(sec["3.10"]["summary"].startswith("尝试将每一项写成向量长度"))
        # fragments are not section references anymore
        for sid, label in (("3.6", "i ≥(P4"),
                           ("7.7", "而p 有界时，三个变量都介于1/p2 与p 之间。因此F 在正数约束面上能取得最小值。"),
                           ("9.10", "OPn 是单位向量，其中P1, P2, · · · , Pn 与l 在同一平"),
                           ("10.2", "j=1 xj = P1981")):
            self.assertNotIn(label, [r["label"] for r in sec[sid]["references"]])
        # operation formula restored with indicator conditions
        c = store.read_json(paths.CASES_DIR / "ineq.v16.polish1999.json")
        op = next(o for o in c["operations"] if o["id"] == "ineq.v16.polish1999.op1")
        self.assertIn("1_{u>t}", op["mathematical_content"])
        self.assertIn("1_{v>t}", op["four_dimensions"]["operation"])
        # crosswalk statuses changed + all 88 reverse case ids exist
        xw = store.read_json(paths.INEQUALITIES / "crosswalk" / "source-labels.json")
        xm = {x["label"]: x for x in xw}
        self.assertEqual(xm["USAMO 2009 P4"]["status"], "case_statement_links_checked")
        allids = {c for x in xw for c in (x.get("case_ids") or [])}
        for cid in ("ineq.v12.bulgaria2009", "ineq.v15.me2017"):
            self.assertIn(cid, allids)
        self.assertTrue((paths.INEQUALITIES / "audit" / "content-review-v21-followup.json").is_file())

    def test_pedagogy_layer_present(self):
        self.assertEqual(len(store.load_knowledge_nodes()), 35)
        self.assertEqual(len(store.load_teaching_problems()), 39)
        self.assertEqual(len(store.load_solutions()), 48)
        self.assertEqual(len(store.load_operations()), 82)

    def test_identity_index(self):
        from olympiad_kb import identity
        data = store.read_json(paths.IDENTITY_INDEX)
        self.assertEqual(data["counts"]["identities"], len(data["identities"]))
        self.assertEqual(data["counts"]["identities"], 283)
        self.assertEqual(data["counts"]["cross_module_linked"], 2)
        hits, n = identity.find("加试:1025")
        self.assertEqual(n, 1)
        self.assertEqual(hits[0]["id"], "IMO2012P2")
        self.assertIn("ineq.v1.imo2012p2", hits[0]["research_case_ids"])
        self.assertIn("IMO2012P2", hits[0]["teaching_problem_ids"])

    def test_coverage(self):
        from olympiad_kb import coverage
        data = coverage.load()
        self.assertEqual(data["totals"]["sections"], 115)
        self.assertEqual(data["totals"]["sections_with_research_case"], 115)
        self.assertEqual(data["totals"]["independent_math_review_records"], 0)
        self.assertEqual(data["totals"]["student_evidence_records"], 0)

    def test_main_tree_is_clean(self):
        names = [p.name for p in ROOT.iterdir()]
        self.assertFalse(any(n.endswith(".zip") or n.endswith(".7z") for n in names), names)
        self.assertNotIn("olympiad-kb-v1.0-research", names)
        self.assertFalse(any(p.is_dir() and p.name == "legacy" for p in ROOT.rglob("*")))
        self.assertFalse(any("operator_" in p.name.lower() for p in ROOT.rglob("*") if p.is_file()))


if __name__ == "__main__":
    unittest.main()
