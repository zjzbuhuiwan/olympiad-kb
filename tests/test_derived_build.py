"""The derived database and ratings index must be reproducible from sources."""
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import shutil
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DerivedBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="olympiad-kb-derived-"))
        cls.db = cls.tmp / "problems.sqlite"
        cls.ratings = cls.tmp / "ratings.jsonl"
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_database.py"), "--out", str(cls.db)],
                       check=True, capture_output=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_ratings.py"),
                        "--out", str(cls.ratings)], check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_merged_database(self):
        c = sqlite3.connect(self.db)
        self.assertEqual(c.execute("select count(*) from p").fetchone()[0], 22798)
        banks = dict(c.execute("select bank,count(*) from p group by bank").fetchall())
        self.assertEqual(banks, {"aops": 19477, "数之谜": 3321})
        self.assertEqual(c.execute("select count(*) from p where source_id is null").fetchone()[0], 0)
        c.close()

    def test_ratings_index(self):
        rows = [json.loads(l) for l in self.ratings.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(rows), 3321)
        self.assertEqual(set(rows[0]), {"source", "source_id", "raw_score", "calibrated_score", "difficulty"})

    def test_combined_db_matches_source_totals(self):
        c = sqlite3.connect(self.db)
        self.assertEqual(c.execute("select count(*) from p where bank='数之谜'").fetchone()[0], 3321)
        self.assertEqual(c.execute("select count(*) from p where bank='aops'").fetchone()[0], 19477)
        c.close()


if __name__ == "__main__":
    unittest.main()
