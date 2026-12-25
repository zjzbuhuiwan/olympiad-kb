"""Tests for mathematical discovery data and proof-version links."""
import copy, json, runpy, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=runpy.run_path(str(ROOT/"tools"/"research_lecture.py"))
class DiscoveryTests(unittest.TestCase):
    def test_integrity(self):
        result=D["verify"](ROOT)
        self.assertTrue(result["ok"],result)
        self.assertEqual(result["counts"],{"research_records":23,"distinct_occurrences":22,"distinct_canonical_candidates":22,"operations":50,"tags":88,"method_profiles":5,"new_version_specific_proofs":3})
    def test_separate_fe26_versions(self):
        rows,_,_=D["assets"](ROOT)
        found=[r for r in rows if r["occurrence_id"]=="lecture24.functional.026"]
        self.assertEqual(len(found),2)
        self.assertEqual({r["statement_scope"] for r in found},{"bank_statement_corrected","uploaded_as_stated_exp2"})
        self.assertNotEqual(found[0]["proof_sha256"],found[1]["proof_sha256"])
    def test_repaired_theorems_are_separate(self):
        index=D["proof_index"](ROOT)
        self.assertEqual(index["algebra100.037.variant01"][1],"corrected_non_strict")
        self.assertEqual(index["algebra100.042.variant01"][1],"corrected_theorem")
        self.assertNotIn("algebra100.037",index)
        self.assertNotIn("algebra100.042",index)
if __name__=="__main__": unittest.main()
