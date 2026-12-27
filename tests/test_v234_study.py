import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from olympiad_kb import study


def cli(*args):
    result = subprocess.run([sys.executable, "kb.py", *args], cwd=ROOT,
                            text=True, encoding="utf-8", capture_output=True, check=True)
    return json.loads(result.stdout)


class StudyTests(unittest.TestCase):
    def test_record_versions_remain_separate(self):
        result = cli("study", "--id", "lecture24.functional.026")
        self.assertEqual(result["total"], 2)
        self.assertEqual(len({i["statement_scope"] for i in result["items"]}), 2)
        self.assertEqual(cli("study", "--id", "lecture24.functional.02")["total"], 0)

    def test_profiles(self):
        rows = list(study.profiles())
        self.assertEqual(len(rows), 393)
        self.assertEqual(sum(i["prerequisite_status"]=="ai_proposed" for i,_ in rows), 393)
        self.assertEqual(sum(i["scope"]=="research_only" for i,_ in rows), 122)
        self.assertEqual([len(i["followups"]) for i,_ in rows if i["followups"]], [5,5,5])
        self.assertEqual(cli("study","--status","unknown","--prerequisite","均值")["total"], 0)
        self.assertTrue(cli("study","--prerequisite","均值")["total"])
        study.verify()

    def test_staged_filter_intersection(self):
        expected = set.intersection(*({i["id"] for i in study.candidates([t])} for t in ("对称","分式")))
        actual = cli("collection","filter","--tag","对称","--tag","分式","--limit","400")
        self.assertEqual({i["id"] for i in actual["items"]}, expected)
        self.assertTrue(expected)
        self.assertEqual(len(study.candidates(researched=True)),122)
        self.assertEqual(len(study.candidates(researched=False)),278)

    def test_reverse_candidate_does_not_change_identity(self):
        row = study.candidates(source_id="加试:418",verdict="same_statement")[0]
        self.assertEqual(row["id"],"wang400.v1.021")
        self.assertEqual(row["source_status"],"candidate_same_statement")
        self.assertFalse(study.candidates(source_id="加试:418",verdict="unrelated"))
        self.assertIn("similarity_score",row["matches"][0])
        self.assertNotIn("score",row["matches"][0])
        full = cli("collection","case",row["id"])
        self.assertEqual(full["case"]["retrieval_scope"],"research_only")
        self.assertEqual(len(full["classification"]["provenance"]["reviewed_candidates"]),5)

    def test_batch_fingerprints(self):
        batch = study.read(ROOT/"research/lecture-imports/342-research-batch-05.json")
        self.assertEqual(len(batch["records"]),6)
        records = {i["id"]:r for i,r in study.profiles()}
        for item in batch["records"]:
            record = records[item["discovery_id"]]
            self.assertEqual(item["proof_sha256"],record["proof_sha256"])
            self.assertEqual(item["case_id"],record["occurrence_id"])
            self.assertIn(item["source_id"],record["source_ids"])
