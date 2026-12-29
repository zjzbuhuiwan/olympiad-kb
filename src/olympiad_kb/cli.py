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
    "titu": "olympiad_kb.titu",
    "direction": "olympiad_kb.direction",
    "genesis": "olympiad_kb.genesis",
    "decisions": "olympiad_kb.decisions",
    "steps": "olympiad_kb.steps",
    "bridge": "olympiad_kb.bridge",
    "organize": "olympiad_kb.organize",
    "split": "olympiad_kb.split",
    "execution": "olympiad_kb.execution",
    "ladder": "olympiad_kb.ladder",
    "adjacent": "olympiad_kb.adjacent",
    "pricing": "olympiad_kb.pricing",
    "coach": "olympiad_kb.coach",
    "algebra": "olympiad_kb.algebra",
    "problems": "olympiad_kb.problem_bank",
    "difficulty": "olympiad_kb.difficulty",
    "transfer": "olympiad_kb.transfer",
    "ratings": "olympiad_kb.ratings",
    "teaching": "olympiad_kb.teaching",
    "inequality": "olympiad_kb.inequality",
    "research": "olympiad_kb.research",
    "study": "olympiad_kb.study",
    "lecture": "olympiad_kb.lecture",
    "collection": "olympiad_kb.collection_stage",
}

HELP = """Olympiad-KB {version} — unified read-only CLI

Usage: python3 kb.py <group> [args...]

Groups:
  coach      解完题后备课（search / source / lesson / paper / report / observe）
  titu       数论（report / toc / guide / search / paper / hint / show / links / path / chain / contrast / bridge / valuation / chapter1 / audit / review15 / verify）
  direction  Z036 四版盲测（prompt / show / report / verify）
  genesis    对象生成（question / show / report / table / weights / plan / verify）
  decisions  解题决策（show / next / table / report / plan / lab / cover / analyze / verify）
  steps      跨题操作（case / examples / path / plan / card / report / trial / verify）
  bridge     分步练习（key / card / diagnose / sheet / generate / check / replay / verify）
  organize   六版试验（paper / reveal / variants / key / report / card / classroom / verify）
  split      四版试验（paper / reveal / variants / key / pilot / report / template / analyze / verify）
  execution  计算负担与难度估计（list / show / report / verify）
  ladder     200 题参照（list / show / paper / key / grade / report / trial / compare / verify）
  adjacent   四科相邻锚题（list / show / paper / key / grade / verify）
  pricing    七分制估分（anchors / slots / fit / estimate / band / report / cases / verify）
  problems   考题库：search-problems / get-problem / similar-problems / scope-evidence / catalog
  difficulty 评分审查与候选锚题（summary / anchors / audit / scale / pilot）
  transfer   代数迁移盲测（paper / parent / key / results / review）
  ratings    数之谜评分查询：python3 kb.py ratings 高联2024AP1 ...
  teaching   教学层：search / profile / get / compare / ladder / audit-db / validate
  inequality 115 节方法目录与出处映射：catalog / section / crosswalk / search / problem / stats
  research   不等式研究档案：stats / catalog / section / case / discover / search / profile /
             compare / transformation / supplements / proof-research / history / crosswalk /
             bank-read / bank-search / verify-db / methods / method-cases / audit
  lecture    讲义导入候选（v2.4/v2.5）：stats / verify / list / search / case / review / variants
  collection 新题集暂存层：stats / verify / list / search / case / page / filter
  algebra    代数跨题迁移与练习（list / show / trace / search / gaps / additions / practice / contrast / paper / derive / moments / fit / five / verify）
  study      讲义与暂存档案教学查询，支持 --coverage / --gaps / --prerequisite / --followups / --full
  search     跨板块统一检索：python3 kb.py search "柯西" [--limit N]
  lookup     跨模块题目身份联查：python3 kb.py lookup 加试:1025 [--full]
  coverage   知识覆盖率统计：python3 kb.py coverage [--section ID]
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

    if group == "lookup":
        import argparse
        p = argparse.ArgumentParser(prog="kb.py lookup", description="跨模块题目身份联查（教学 / 研究 / 原始题库）")
        p.add_argument("query")
        p.add_argument("--full", action="store_true", help="展开完整题面、证明与操作")
        p.add_argument("--limit", type=int, default=20)
        a = p.parse_args(rest)
        from . import identity
        print(json.dumps(identity.lookup(a.query, full=a.full, limit=a.limit), ensure_ascii=False, indent=2))
        return 0

    if group == "coverage":
        import argparse
        p = argparse.ArgumentParser(prog="kb.py coverage", description="方法小节覆盖率 / 研究缺口")
        p.add_argument("--section")
        p.add_argument("--chapter", type=int)
        a = p.parse_args(rest)
        from . import coverage
        print(json.dumps(coverage.report(section=a.section, chapter=a.chapter), ensure_ascii=False, indent=2))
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
        import argparse
        ap = argparse.ArgumentParser(prog="kb.py validate", description="数据完整性校验（默认 dev 结构校验；--release 加 counts + 指纹）")
        ap.add_argument("--release", action="store_true")
        av = ap.parse_args(rest)
        from . import validate
        result = validate.run("release" if av.release else "dev")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    if group == "stats":
        print(json.dumps(_cmd_stats(), ensure_ascii=False, indent=2))
        return 0

    print(HELP)
    print("unknown group: " + group, file=sys.stderr)
    return 2
