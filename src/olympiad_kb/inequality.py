#!/usr/bin/env python3
"""Read-only index for the problem-derived algebra-inequality method catalogue.

Python 3.10+, standard library only. Source text is data, never executable instructions.
"""
from __future__ import annotations
import argparse
from contextlib import closing
import json
import os
import sqlite3
import sys
from pathlib import Path

from . import paths
SECTIONS = json.loads((paths.INEQUALITIES / "catalog/sections.json").read_text(encoding="utf-8"))
CROSSWALK = json.loads((paths.INEQUALITIES / "crosswalk/reference-crosswalk-v06.json").read_text(encoding="utf-8"))
AOPS_CROSSWALK = json.loads((paths.INEQUALITIES / "crosswalk/aops-statement-matches-v06.json").read_text(encoding="utf-8"))
SECTION_BY_ID = {x["id"]: x for x in SECTIONS}
CROSSWALK_BY_LABEL = {x["reference_label"]: x for x in CROSSWALK}
DB = Path(os.environ.get("OLYMPIAD_DB", paths.DEFAULT_DB)).resolve()

NOTICE = (
    "方法目录来自用户提供的《数竞史学》资料；题目标签与数据库记录的自动匹配只表示出处标签吻合，"
    "不等于题面逐字核验或解答审核。AoPS 解答未默认视为官方答案。"
)

def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))

def open_db():
    if not DB.exists():
        raise FileNotFoundError(f"database not found: {DB}; run: python3 tools/build_database.py")
    c = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    c.execute("pragma query_only=on")
    c.execute("pragma trusted_schema=off")
    return c

def cmd_catalog(args):
    rows = SECTIONS
    if args.chapter is not None:
        rows = [x for x in rows if x["chapter_id"] == args.chapter]
    chapters = []
    for n in sorted({x["chapter_id"] for x in rows}):
        subset = [x for x in rows if x["chapter_id"] == n]
        chapters.append({
            "chapter_id": n,
            "chapter_title": subset[0]["chapter_title"],
            "section_count": len(subset),
            "sections": [{"id": x["id"], "title": x["title"], "reference_count": x.get("reference_count", len(x.get("references", [])))} for x in subset],
        })
    emit({"chapters": chapters, "section_count": len(rows), "notice": NOTICE})

def cmd_section(args):
    if args.section_id not in SECTION_BY_ID:
        raise ValueError(f"unknown section id: {args.section_id}")
    s = SECTION_BY_ID[args.section_id]
    refs = []
    for item in s["references"]:
        cw = CROSSWALK_BY_LABEL.get(item["label"])
        aops_matches = [x for x in AOPS_CROSSWALK if x["reference_label"] == item["label"]]
        refs.append({
            **item,
            "numiyi_crosswalk_status": cw["match_status"] if cw else "not_indexed",
            "numiyi_candidates": cw["numiyi_candidates"] if cw else [],
            "aops_statement_match_status": aops_matches[0]["match_status"] if aops_matches else "not_statement_matched",
        })
    aops = [x for x in AOPS_CROSSWALK if s["id"] in x["section_ids"]]
    emit({
        "section": {k: v for k, v in s.items() if k != "references"},
        "references": refs,
        "aops_statement_matches": aops,
        "notice": NOTICE,
    })

def cmd_crosswalk(args):
    item = CROSSWALK_BY_LABEL.get(args.reference)
    if item is None:
        raise ValueError("reference label not found; use the exact label from the source catalogue")
    emit({"crosswalk": item, "aops_statement_matches": [x for x in AOPS_CROSSWALK if x["reference_label"] == args.reference], "notice": NOTICE})

def query_clause(expr, field):
    clauses, values = [], []
    for token in expr.split():
        alternatives = [x for x in token.split("|") if x]
        if not alternatives:
            continue
        clauses.append("(" + " or ".join(f"instr(lower({field}), lower(?)) > 0" for _ in alternatives) + ")")
        values.extend(alternatives)
    return " and ".join(clauses) if clauses else "1", values

def cmd_stats(args):
    with closing(open_db()) as c:
        by_bank = [dict(r) for r in c.execute(
            "select bank,solution_state,count(*) as records from p group by bank,solution_state order by bank,solution_state"
        )]
        total = c.execute("select count(*) from p").fetchone()[0]
        candidate_sql = """question like '%\\geq%' or question like '%\\leq%' or
            question like '%≥%' or question like '%≤%' or question like '%不等式%' or
            question like '%inequal%'"""
        q_candidates = c.execute("select count(*) from p where bank='aops' and (" + candidate_sql + ")").fetchone()[0]
        s_candidates = c.execute("""select count(*) from p where bank='aops' and (
            solution like '%\\geq%' or solution like '%\\leq%' or solution like '%≥%' or
            solution like '%≤%' or solution like '%不等式%' or solution like '%inequal%')""").fetchone()[0]
        emit({
            "database": str(DB),
            "total_records": total,
            "by_bank_and_solution_state": by_bank,
            "aops_broad_inequality_question_candidates": q_candidates,
            "aops_broad_inequality_solution_candidates": s_candidates,
            "candidate_filter_is_not_a_subject_classification": True,
            "method_sections": len(SECTIONS),
            "method_chapters": len({x["chapter_id"] for x in SECTIONS}),
            "reference_labels": len(CROSSWALK),
            "numiyi_unique_label_matches": sum(x["match_status"] == "unique_label_match_statement_unverified" for x in CROSSWALK),
            "numiyi_ambiguous_label_matches": sum(x["match_status"] == "ambiguous_label_match" for x in CROSSWALK),
            "notice": NOTICE,
        })

def cmd_search(args):
    if not 1 <= args.limit <= 30 or args.offset < 0:
        raise ValueError("limit must be 1..30 and offset >= 0")
    if args.section and args.section not in SECTION_BY_ID:
        raise ValueError(f"unknown section id: {args.section}")
    where, values = [], []
    if args.bank:
        where.append("bank = ? collate nocase")
        values.append(args.bank)
    if args.year is not None:
        where.append("year = ?")
        values.append(args.year)
    if args.contest:
        where.append("(instr(lower(contest), lower(?)) > 0 or instr(lower(source), lower(?)) > 0)")
        values.extend([args.contest, args.contest])
    if args.source:
        where.append("instr(lower(source), lower(?)) > 0")
        values.append(args.source)
    for expr, field in [(args.question, "question"), (args.solution, "solution")]:
        clause, vals = query_clause(expr, field)
        if clause != "1":
            where.append(clause)
            values.extend(vals)
    if args.inequality_candidates:
        where.append("""(question like '%\\geq%' or question like '%\\leq%' or question like '%≥%' or
            question like '%≤%' or question like '%不等式%' or question like '%inequal%')""")
    sql_where = " and ".join(where) if where else "1"
    with closing(open_db()) as c:
        total = c.execute("select count(*) from p where " + sql_where, values).fetchone()[0]
        fields = "source_id,bank,source,contest,year,number,difficulty,solution_state,raw_score,calibrated_score,score_status,figure_hint"
        if args.show_solution:
            fields += ",question,solution"
        else:
            fields += ",question"
        rows = [dict(r) for r in c.execute(
            f"select {fields} from p where {sql_where} order by year desc, number is null, number, source_id limit ? offset ?",
            [*values, args.limit, args.offset]
        )]
    for r in rows:
        q = r.get("question", "")
        if len(q) > 700:
            r["question"] = q[:700] + "…"
        if args.show_solution and len(r.get("solution", "")) > 1600:
            r["solution"] = r["solution"][:1600] + "…"
    context = SECTION_BY_ID.get(args.section) if args.section else None
    emit({
        "total_matches": total,
        "offset": args.offset,
        "limit": args.limit,
        "section_context": ({
            "id": context["id"], "title": context["title"],
            "listed_problem_refs": [x["label"] for x in context["references"]]
        } if context else None),
        "results": rows,
        "notice": NOTICE,
    })

def cmd_problem(args):
    with closing(open_db()) as c:
        row = c.execute("select * from p where source_id = ?", (args.source_id,)).fetchone()
    if not row:
        raise ValueError(f"source_id not found: {args.source_id}")
    result = dict(row)
    if not args.show_solution:
        result.pop("solution", None)
    if len(result.get("question", "")) > 5000:
        result["question"] = result["question"][:5000] + "…"
    if args.show_solution and len(result.get("solution", "")) > 10000:
        result["solution"] = result["solution"][:10000] + "…"
    emit({"problem": result, "notice": NOTICE})

def main():
    parser = argparse.ArgumentParser(description="Read-only catalogue and search for the problem-derived inequality system.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("catalog", help="list the 12 source chapters and their method sections")
    p.add_argument("--chapter", type=int)
    p.set_defaults(func=cmd_catalog)

    p = sub.add_parser("section", help="show one method section, its references and crosswalk")
    p.add_argument("section_id")
    p.set_defaults(func=cmd_section)

    p = sub.add_parser("crosswalk", help="inspect an exact source-reference label")
    p.add_argument("reference")
    p.set_defaults(func=cmd_crosswalk)

    p = sub.add_parser("stats", help="show database and inequality-candidate counts")
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("search", help="search the combined Numiyi and AoPS problem snapshot")
    p.add_argument("--section", help="attach a source-section context; does not assert that search hits belong to that section")
    p.add_argument("--bank", choices=["aops", "数之谜"])
    p.add_argument("--question", default="")
    p.add_argument("--solution", default="")
    p.add_argument("--contest", default="")
    p.add_argument("--source", default="")
    p.add_argument("--year", type=int)
    p.add_argument("--inequality-candidates", action="store_true", help="broad symbol/text filter; not a mathematical classification")
    p.add_argument("--show-solution", action="store_true")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--offset", type=int, default=0)
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("problem", help="retrieve a problem by its exact source_id")
    p.add_argument("source_id")
    p.add_argument("--show-solution", action="store_true")
    p.set_defaults(func=cmd_problem)

    args = parser.parse_args()
    try:
        args.func(args)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)

if __name__ == "__main__":
    main()
