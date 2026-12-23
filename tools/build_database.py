#!/usr/bin/env python3
"""Rebuild the combined read-only query snapshot from the two source databases.

Default:  python3 tools/build_database.py
          sources/databases/aops.db + sources/databases/shuzhimi.db
          -> build/problems.sqlite  (22,798 rows, gitignored derived data)

The builder is deterministic; repeated runs over the same sources produce the
same rows.  The SQLite file is derived data and must not be committed.
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from olympiad_kb import paths  # noqa: E402


def classify(source, bank):
    years = set(re.findall(r"(?:19|20)\d\d", source))
    year = int(next(iter(years))) if len(years) == 1 else None
    no = re.search(r"第(\d+)题$", source)
    if bank == "数之谜":
        contest = re.split(r"\d", source)[0]
        if contest.startswith("IMOSL"):
            contest = "IMOSL"
    else:
        bits = [b.strip() for b in source.split("|")]
        labels = {"IMO": "IMO", "IMO Shortlist": "IMOSL", "IMO Longlists": "IMOLL",
                  "China Team Selection Test": "中国TST", "China National Olympiad": "CMO",
                  "USA TSTST": "美国TSTST", "USA Mathematical Olympiad": "美国数学奥林匹克",
                  "USA Team Selection Test": "美国TST"}
        contest = next((labels[s] for b in bits if (s := re.sub(r"^\d{4} +", "", b)) in labels), None)
        if not contest:
            contest = next((re.sub(r"^\d{4} +", "", b) for b in bits
                            if re.match(r"^\d{4} +", b) and "Contests" not in b), "未归类")
    return contest, year, int(no[1]) if no else None


def state(s):
    s = (s or "").strip()
    if not s:
        return "empty"
    if re.fullmatch(r"暂无解析[。.!！]?", s):
        return "placeholder"
    if re.search(r"暂无解析|图片中未|未提供解析|未显示.*解析|未给出解析", s[:80]):
        return "suspect"
    return "unreviewed"


def build(aops_path, shuzhimi_path, dest):
    """Build FROM the two source DBs; overwrite a previous derived snapshot."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_suffix(dest.suffix + ".tmp")
    if temp.exists():
        temp.unlink()
    out = sqlite3.connect(temp)
    out.execute("""create table p(
      source_id text primary key,bank text,original_id int,source text,contest text,
      year int, number int, difficulty int, solution_state text, figure_hint int,
      question text,solution text,raw_score real,calibrated_score real,score_status text,
      part text,type text,created_at text)""")
    for f in (Path(aops_path), Path(shuzhimi_path)):
        db = sqlite3.connect(f.resolve().as_uri() + "?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        for r in db.execute("select * from questions"):
            row = dict(r)
            out.execute("insert into p values(" + ",".join("?" * 18) + ")",
                        (r["source_id"], r["bank"], r["id"], r["source"], *classify(r["source"], r["bank"]),
                         row.get("difficulty"), state(r["solution"]),
                         int(bool(re.search(r"如图|下图|图中|见图|\[asy\]|<img", r["question"] or "", re.I))),
                         r["question"], r["solution"],
                         *(row.get(k) for k in ("raw_score", "calibrated_score", "score_status", "part", "type", "created_at"))))
        db.close()
    out.execute("create index event on p(contest,year,number)")
    out.execute("create index provider on p(bank,year)")
    out.commit()
    if out.execute("pragma integrity_check").fetchone()[0] != "ok":
        raise ValueError("integrity check failed")
    by = out.execute("select bank,solution_state,count(*) from p group by 1,2").fetchall()
    total = out.execute("select count(*) from p").fetchone()[0]
    out.close()
    if dest.exists():
        dest.unlink()
    temp.replace(dest)
    print(f"built {dest} ({total} rows)")
    for row in by:
        print(" ", row)
    return total


def main(argv=None):
    p = argparse.ArgumentParser(description="Rebuild build/problems.sqlite from the two read-only source databases.")
    p.add_argument("--aops", default=str(paths.SOURCES / "databases" / "aops.db"))
    p.add_argument("--shuzhimi", default=str(paths.SOURCES / "databases" / "shuzhimi.db"))
    p.add_argument("--out", default=str(paths.DEFAULT_DB))
    a = p.parse_args(argv)
    total = build(a.aops, a.shuzhimi, a.out)
    if total != 22798:
        raise SystemExit(f"unexpected row count: {total} (expected 22798 for v2.0.0 sources)")


if __name__ == "__main__":
    main()
