"""Unified command line entry: ``python3 -m olympiad_kb`` or ``python3 kb.py``.

Groups (all read-only):
  problems   full problem-bank search/get/similar/scope/catalog
  ratings    archived 数之谜 ratings lookup
  teaching   teaching layer (knowledge / solutions / operations)
  inequality v0.6-style 115-section method catalogue + crosswalk over the bank
  research   v1.5-style inequality research (cases, profiles, supplements, ...)
  search     one query across all domains
  validate   repository data / fingerprint checks
  stats      compact dataset counts
"""
from __future__ import annotations

import json
import runpy
import sys

from . import paths, store, version

GROUPS = {
    "problems": "olympiad_kb.problem_bank",
    "ratings": "olympiad_kb.ratings",
    "teaching": "olympiad_kb.teaching",
    "inequality": "olympiad_kb.inequality",
    "research": "olympiad_kb.research",
}

HELP = """Olympiad-KB {version} — unified read-only CLI

Usage: python3 kb.py <group> [args...]

Groups:
  problems   考题库：search-problems / get-problem / similar-problems / scope-evidence / catalog
  ratings    数之谜评分查询：python3 kb.py ratings 高联2024AP1 ...
  teaching   教学层：search / profile / get / compare / ladder / audit-db / validate
  inequality 115 节方法目录与出处映射：catalog / section / crosswalk / search / problem / stats
  research   不等式研究档案：stats / catalog / section / case / discover / search / profile /
             compare / transformation / supplements / proof-research / history / crosswalk /
             bank-read / bank-search / verify-db
  search     跨板块统一检索：python3 kb.py search "柯西" [--limit N]
  validate   数据与指纹完整性检查（需先在仓库根目录运行 python3 tools/build_database.py）
  stats      数据规模

Each group also accepts --help, e.g.  python3 kb.py research --help
Derived data:   python3 tools/build_database.py   -> build/problems.sqlite
                python3 tools/build_ratings.py    -> build/ratings.jsonl (optional; ratings falls back to source DB)
""".format(version=version.__version__)


def _run_module(module: str, rest: list[str]):
    old = sys.argv
    sys.argv = [module.rsplit(".", 1)[-1], *rest]
    try:
        runpy.run_module(module, run_name="__main__", alter_sys=True)
    finally:
        sys.argv = old


def _cmd_stats():
    from . import validate
    return {"version": version.__version__, "counts": validate.collect_counts()}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(HELP)
        return 0
    group, rest = argv[0], argv[1:]

    if group in GROUPS:
        _run_module(GROUPS[group], rest)
        return 0

    if group == "search":
        import argparse
        p = argparse.ArgumentParser(prog="kb.py search", description="跨板块统一检索（字面匹配，只用于发现候选）")
        p.add_argument("query")
        p.add_argument("--limit", type=int, default=10)
        a = p.parse_args(rest)
        from . import unified
        print(json.dumps(unified.search(a.query, a.limit), ensure_ascii=False, indent=2))
        return 0

    if group == "validate":
        from . import validate
        result = validate.run()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    if group == "stats":
        print(json.dumps(_cmd_stats(), ensure_ascii=False, indent=2))
        return 0

    print(HELP)
    print("unknown group: " + group, file=sys.stderr)
    return 2
