#!/usr/bin/env python3
"""Build coverage.json (+ docs/coverage.md) — per-section research coverage.

Measures actual evidence in the repository; does not invent review or student
evidence.  ``independent_math_reviewed`` and ``student_evidence_records`` are
counted from explicit status fields and are currently 0.

Run:  python3 tools/build_coverage.py
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from olympiad_kb import paths, store, version  # noqa: E402


def build():
    sections = store.load_sections()
    cases = store.load_cases()
    by_id = {c["id"]: c for c in cases}
    tools = store.read_json(paths.INEQUALITIES / "tools.json")
    methods = store.read_json(paths.INEQUALITIES / "method-research.json")
    supps = store.load_supplements()
    xwalk = store.read_json(paths.INEQUALITIES / "crosswalk" / "source-labels.json")

    checked_by_section = defaultdict(int)
    labels_checked_by_section = defaultdict(int)
    for x in xwalk:
        n = len(x.get("checked_links", []))
        for sid in x.get("sections", []):
            checked_by_section[sid] += n
            if n:
                labels_checked_by_section[sid] += 1

    rows = []
    for s in sections:
        rcs = [by_id[i] for i in s.get("research_case_ids", []) if i in by_id]
        sols = [sol for c in rcs for sol in c.get("solutions", [])]
        ops = [op for c in rcs for op in c.get("operations", [])]
        indep_sol = sum(1 for x in sols if "independent" in str(x.get("math_review", "")).lower()
                        and "not independently" not in str(x.get("math_review", "")).lower()
                        and "not independent" not in str(x.get("math_review", "")).lower())
        rows.append({
            "id": s["id"], "chapter_id": s["chapter_id"], "chapter_title": s.get("chapter_title"),
            "title": s.get("title"), "status": s.get("status"),
            "reference_count": s.get("reference_count", len(s.get("references", []))),
            "candidate_case_links": len({x for r in s.get("references", []) for x in r.get("candidate_case_ids", [])}),
            "statement_checked_links": checked_by_section.get(s["id"], 0),
            "labels_with_checked_link": labels_checked_by_section.get(s["id"], 0),
            "research_case_count": len(rcs),
            "solution_count": len(sols),
            "operation_count": len(ops),
            "detailed_operation_count": sum(1 for o in ops if "mathematical_content" in o),
            "transformation_certificates": sum(1 for x in sols if "transformation_certificate" in x),
            "tool_count": len(s.get("tool_ids", [])),
            "method_research_count": sum(1 for m in methods if m.get("section") == s["id"]),
            "supplement_count": len(s.get("supplement_ids", [])),
            "supplementary_case_count": len(s.get("supplementary_case_ids", [])),
            "independent_math_review_count": indep_sol,
            "student_evidence_records": 0,  # no student evidence exists in the repository
            "has_research_case": bool(rcs),
        })

    with_case = sum(1 for r in rows if r["has_research_case"])
    chapters = []
    for ch in sorted({r["chapter_id"] for r in rows}):
        rs = [r for r in rows if r["chapter_id"] == ch]
        chapters.append({"chapter_id": ch, "chapter_title": rs[0]["chapter_title"], "sections": len(rs),
                         "with_research_case": sum(r["has_research_case"] for r in rs),
                         "solutions": sum(r["solution_count"] for r in rs),
                         "operations": sum(r["operation_count"] for r in rs),
                         "tools": sum(r["tool_count"] for r in rs),
                         "methods": sum(r["method_research_count"] for r in rs),
                         "supplements": sum(r["supplement_count"] for r in rs)})

    totals = {
        "sections": len(rows), "sections_with_research_case": with_case,
        "sections_with_tools": sum(bool(r["tool_count"]) for r in rows),
        "sections_with_supplements": sum(bool(r["supplement_count"]) for r in rows),
        "sections_with_supplementary_cases": sum(bool(r["supplementary_case_count"]) for r in rows),
        "research_cases": len(cases),
        "solutions": sum(len(c.get("solutions", [])) for c in cases),
        "operations": sum(len(c.get("operations", [])) for c in cases),
        "tools": len(tools), "methods": len(methods), "supplements": len(supps),
        "sections_with_methods": sum(bool(r["method_research_count"]) for r in rows),
        "independent_math_review_records": sum(r["independent_math_review_count"] for r in rows),
        "student_evidence_records": 0,
    }
    obj = {
        "schema": "olympiad-kb/coverage@2.1", "version": version.__version__, "generated": "2026-12-24",
        "definitions": {
            "reference_count": "来源文献中列出的出处标签数（原样，未核验）。",
            "statement_checked_links": "crosswalk 中经题面核对的 checked_links 按小节累计（可重复计同一链接）。",
            "independent_math_review_count": "math_review 明确为独立审核的解法数；当前全部为 AI 自检/待审，故为 0。",
            "student_evidence_records": "真实学生实证记录数；当前没有，故为 0。",
        },
        "totals": totals, "chapters": chapters, "sections": rows,
        "gaps": {"sections_without_research_case": [r["id"] for r in rows if not r["has_research_case"]],
                 "note": "独立数学审核与学生实证是全库共同缺口（overall 0），不作为单节扣分。"},
    }
    return obj


def write_markdown(obj):
    lines = [f"# 代数不等式方法覆盖率（v{version.__version__}）", "",
             "自动生成，请勿手改；运行 `python3 tools/build_coverage.py` 重新生成。", "",
             f"- 小节：**{obj['totals']['sections']}**；有研究案例：**{obj['totals']['sections_with_research_case']}**",
             f"- 研究案例 {obj['totals']['research_cases']}；推导 {obj['totals']['solutions']}；操作 {obj['totals']['operations']}；工具 {obj['totals']['tools']}；方法档案 {obj['totals']['methods']}；增补 {obj['totals']['supplements']}",
             f"- 独立数学审核记录：{obj['totals']['independent_math_review_records']}；学生实证记录：{obj['totals']['student_evidence_records']}（当前全库缺口）", "",
             "| 章 | 标题 | 小节 | 有案例 | 推导 | 操作 | 工具 | 方法 | 增补 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for c in obj["chapters"]:
        lines.append(f"| {c['chapter_id']} | {c['chapter_title']} | {c['sections']} | {c['with_research_case']} | {c['solutions']} | {c['operations']} | {c['tools']} | {c['methods']} | {c['supplements']} |")
    lines += ["", "## 逐节数据", "",
              "| 小节 | 标题 | 出处 | 已核题面链接 | 主档 | 推导 | 操作 | 工具 | 方法 | 增补 | 补充案例 | 独立数学审核 | 学生实证 |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in obj["sections"]:
        lines.append(f"| {r['id']} | {r['title']} | {r['reference_count']} | {r['statement_checked_links']} | {r['research_case_count']} | {r['solution_count']} | {r['operation_count']} | {r['tool_count']} | {r['method_research_count']} | {r['supplement_count']} | {r['supplementary_case_count']} | {r['independent_math_review_count']} | {r['student_evidence_records']} |")
    return "\n".join(lines) + "\n"


def main():
    obj = build()
    out = paths.INEQUALITIES / "coverage.json"
    out.write_bytes((json.dumps(obj, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    md = ROOT / "docs" / "coverage.md"
    md.write_bytes(write_markdown(obj).encode("utf-8"))
    print(f"wrote {out} and {md}; totals={obj['totals']}")


if __name__ == "__main__":
    main()
