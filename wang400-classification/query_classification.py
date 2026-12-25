#!/usr/bin/env python3
"""Simple AND query over wang400-classification/tag_assignments.json.

Examples:
  python query_classification.py --method 柯西不等式 --structure 循环
  python query_classification.py --problem-type 最佳常数 --method 单位根
  python query_classification.py --text 共轭
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "tag_assignments.json").read_text(encoding="utf-8"))
ITEMS = DATA["items"]
DIM_ARG = {
    "domain": "domains", "structure": "structures", "method": "methods",
    "operation": "operations", "problem_type": "problem_types",
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for arg in ("domain", "structure", "method", "operation"):
        ap.add_argument("--" + arg, action="append", default=[])
    ap.add_argument("--problem-type", action="append", default=[])
    ap.add_argument("--text", default="", help="case-insensitive substring in id/title/evidence")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--json", action="store_true", help="machine-readable result")
    a = ap.parse_args()
    filters = {"domain": a.domain, "structure": a.structure, "method": a.method,
               "operation": a.operation, "problem_type": a.problem_type}
    hits = []
    for it in ITEMS:
        ok = True
        for dim, vals in filters.items():
            field = DIM_ARG[dim]
            for v in vals:
                if v not in it[field]:
                    ok = False
                    break
            if not ok:
                break
        if ok and a.text:
            text = " ".join([it["occurrence_id"], it["title"]] + it.get("evidence", [])).lower()
            if a.text.lower() not in text:
                ok = False
        if ok:
            hits.append(it)
    selected = hits[:a.limit]
    if a.json:
        print(json.dumps({"count": len(hits), "items": [
            {"occurrence_id": x["occurrence_id"], "title": x["title"],
             "domains": x["domains"], "methods": x["methods"], "operations": x["operations"],
             "structures": x["structures"], "problem_types": x["problem_types"]}
            for x in selected]}, ensure_ascii=False, indent=1))
    else:
        print(f"count={len(hits)} (showing {len(selected)})")
        for x in selected:
            print(f"{x['occurrence_id']}\t{x['title']}")


if __name__ == "__main__":
    main()
