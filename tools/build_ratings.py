#!/usr/bin/env python3
"""Rebuild the derived ratings index (build/ratings.jsonl) from the 数之谜 source DB.

The 3,321 records are identical to the ratings index distributed with v0.6;
they are derived data and need not be committed.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from olympiad_kb import paths  # noqa: E402


def build(source_db=None, out=None):
    source_db = Path(source_db or (paths.SOURCES / "databases" / "shuzhimi.db"))
    out = Path(out or paths.RATINGS_JSONL)
    out.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(source_db.resolve().as_uri() + "?mode=ro", uri=True) as c:
        rows = c.execute(
            "select source,source_id,raw_score,calibrated_score,difficulty from questions where bank='数之谜'"
        ).fetchall()
    with out.open("w", encoding="utf-8", newline="\n") as stream:
        for source, source_id, raw, calibrated, difficulty in rows:
            stream.write(json.dumps({"source": source, "source_id": source_id,
                                     "raw_score": raw, "calibrated_score": calibrated,
                                     "difficulty": difficulty}, ensure_ascii=False) + "\n")
    print(f"built {out} ({len(rows)} rows)")
    return len(rows)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default=None)
    p.add_argument("--out", default=None)
    a = p.parse_args(argv)
    n = build(a.db, a.out)
    if n != 3321:
        raise SystemExit(f"unexpected rating count: {n} (expected 3321)")


if __name__ == "__main__":
    main()
