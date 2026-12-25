import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I = ROOT / "research" / "algebra" / "inequalities"
DISC = ROOT / "research" / "lecture-imports" / "discovery"


class V218OperationTaxonomyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tax = json.loads((I / "operation-taxonomy.json").read_text(encoding="utf-8"))
        cls.tags = json.loads((I / "operation-tags.json").read_text(encoding="utf-8"))["operations"]
        cls.tindex = json.loads((I / "operation-type-index.json").read_text(encoding="utf-8"))
        cls.thindex = json.loads((I / "operation-theme-index.json").read_text(encoding="utf-8"))
        cls.cases = json.loads((ROOT / "research" / "algebra" / "inequalities" / "cases" /
                                "ineq.v1.pol2001.json").read_text(encoding="utf-8"))
        cls.ops = []
        for p in sorted((I / "cases").glob("*.json")):
            c = json.loads(p.read_text(encoding="utf-8"))
            cls.ops.extend(c.get("operations", []))

    def test_all_723_operations_typed(self):
        s = self.tax["stats"]
        self.assertEqual(s["operations"], 723)
        self.assertEqual(s["operation_types"], 22)
        self.assertEqual(s["typed_operations"], 723)
        self.assertEqual(s["other_operations"], 0)
        self.assertEqual(s["type_annotations"], 1585)
        self.assertEqual(s["avg_types_per_operation"], 2.19)
        self.assertEqual(s["roles"], {"breakthrough": 406, "support": 259, "routine": 58})
        self.assertEqual(set(self.tags), {o["id"] for o in self.ops})
        types = {t["id"] for t in self.tax["types"]}
        for op in self.ops:
            v = self.tags[op["id"]]
            self.assertTrue(v["operation_types"])
            self.assertTrue(set(v["operation_types"]) <= types)
            self.assertIn(v["primary_type"], v["operation_types"])
            self.assertTrue(v["operation_themes"])

    def test_indices_are_exact_projections(self):
        import collections
        ti = collections.defaultdict(list)
        thi = collections.defaultdict(list)
        for op in self.ops:
            v = self.tags[op["id"]]
            for t in v["operation_types"]:
                ti[t].append(op["id"])
            for th in v["operation_themes"]:
                thi[th].append(op["id"])
        self.assertEqual({k: sorted(v) for k, v in ti.items()}, {k: sorted(v) for k, v in self.tindex.items()})
        self.assertEqual({k: sorted(v) for k, v in thi.items()}, {k: sorted(v) for k, v in self.thindex.items()})

    def test_prerequisite_light_normalization(self):
        s = self.tax["stats"]
        self.assertEqual(s["prerequisite_annotations"], 1184)
        self.assertEqual(s["prerequisite_unique_raw"], 540)
        self.assertEqual(s["prerequisite_unique_canonical"], 513)
        allcan = [p for v in self.tags.values() for p in v["prerequisites_canonical"]]
        self.assertIn("AM–GM", allcan)
        self.assertNotIn("AM-GM", allcan)

    def test_known_examples(self):
        self.assertIn("补项与配权", self.tags["ineq.v1.pol2001.op1"]["operation_types"])
        self.assertIn("放缩与估计", self.tags["ineq.v1.pol2001.op1"]["operation_types"])
        self.assertIn("端点与极值", self.tags["ineq.v1.pol2001.op1"]["operation_types"])


class V219CrossLayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.links = json.loads((I / "cross-layer-links.json").read_text(encoding="utf-8"))
        cls.disc = json.loads((DISC / "cases.json").read_text(encoding="utf-8"))

    def test_link_counts(self):
        s = self.links["stats"]
        self.assertEqual(s["same_problem"], 7)
        self.assertEqual(s["related_mechanism"], 2)
        self.assertEqual(s["lecture_ids"], 9)
        self.assertEqual(s["core_case_ids"], 9)
        self.assertEqual(len(self.links["links"]), 9)

    def test_every_link_has_valid_anchors(self):
        occ = {r["occurrence_id"] for r in self.disc}
        byid = {r["id"] for r in self.disc}
        core = {p.stem for p in (I / "cases").glob("*.json")}
        pairs = set()
        for x in self.links["links"]:
            self.assertIn(x["relation"], ("same_problem", "related_mechanism"))
            self.assertIn(x["lecture_id"], occ)
            self.assertIn(x["core_case_id"], core)
            self.assertTrue(x["lecture_discovery_ids"])
            self.assertTrue(set(x["lecture_discovery_ids"]) <= byid)
            self.assertTrue(x["lecture_proof_refs"])
            self.assertTrue(x["core_solution_ids"])
            self.assertIsInstance(x["similarity_sequence"], float)
            pair = (x["lecture_id"], x["core_case_id"])
            self.assertNotIn(pair, pairs)
            pairs.add(pair)

    def test_reviewer_example_and_related_mechanism(self):
        bypair = {(x["lecture_id"], x["core_case_id"]): x for x in self.links["links"]}
        x = bypair[("lecture24.functional.041", "ineq.v14.romania2016")]
        self.assertEqual(x["relation"], "same_problem")
        y = bypair[("lecture24.algebra100.006", "ineq.v12.baltic1990")]
        self.assertEqual(y["relation"], "related_mechanism")
        self.assertIn("不是同题", y["evidence"])
        self.assertTrue(any(x["relation"] == "related_mechanism" for x in self.links["links"]))


if __name__ == "__main__":
    unittest.main()
