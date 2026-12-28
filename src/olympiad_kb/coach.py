"""Read-only teaching aid, used after independent solution."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from statistics import mean
from pathlib import Path

from . import algebra
from .paths import REPO_ROOT

BASE = REPO_ROOT / "research" / "coach"


def data(name):
    return algebra.read(BASE / (name + ".json"))


def links(rows):
    for _, r in rows:
        for link in r.get("database_links", []):
            yield link["source_id"], r["id"], "database_link"
    for r in algebra.read(REPO_ROOT / "research/lecture-imports/identity.json")["bank_matches"]:
        if r["match_scope"] == "same_statement":
            yield r["source_id"], r["occurrence_id"], "lecture_same_statement"
    src = REPO_ROOT / "wang400-classification/source_provenance.json"
    for r in algebra.read(src)["items"]:
        for link in r["reviewed_candidates"]:
            if link["verdict"] == "same_statement":
                yield link["source_id"], r["occurrence_id"], "wang400_candidate"


def lookup(query, *, exact=False, limit=5):
    terms = set(query.casefold().split())
    if not terms or limit < 1:
        raise ValueError("需要检索词和正数条数")
    rows = list(algebra.sources(REPO_ROOT))
    ids = {case: status for sid, case, status in links(rows) if sid == query} if exact else {}

    def match(value):
        content = str(value).casefold()
        return sorted(t for t in terms if t in content)

    hits = []
    for group, r in rows:
        case = r.get("occurrence_id", r["id"])
        if exact and case not in ids:
            continue
        fields = [r.get(x) for x in ("title", "obstacle", "tags", "boundary", "transfer")]
        ops = [{"id": o["id"], "role": o.get("role"), "cue": o["four_dimensions"],
                "matched": match(list(o["four_dimensions"].values()))} for o in r["operations"]]
        words = sorted(set(match(fields)).union(*(o["matched"] for o in ops)))
        if not (exact or words):
            continue
        ops.sort(key=lambda o: (-len(o["matched"]), o["role"] != "breakthrough"))
        hits.append(dict(case=case, record=r["id"], group=group, link=ids.get(case),
                         title=r.get("title"), scope=r.get("statement_scope"),
                         proof_ref=r.get("proof_ref"), matched=words, obstacle=r.get("obstacle"),
                         boundary=r.get("boundary"), operations=ops if exact else ops[:2]))
    hits.sort(key=lambda r: (-len(r["matched"]), r["record"]))
    return dict(use="解后备课线索，非学生证据。王永喜档案仅为研究候选。请核对版本和题面。",
                total=len(hits), results=hits[:limit])


def observe(row):
    keys = ("reached", "passed", "unknown", "hinted", "resumed")
    if not isinstance(row, dict) or set(row) != set(keys):
        raise ValueError("只收汇总计数 " + ", ".join(keys))
    if any(type(x) is not int or x < 0 for x in row.values()):
        raise ValueError("只允许非负整数")
    n, x, z, h, r = [row[k] for k in keys]
    stopped = n - z - x
    if not 0 <= r <= h <= stopped:
        raise ValueError("须满足 resumed ≤ hinted ≤ reached − unknown − passed")
    return dict(**row, stopped=stopped, stopped_share=stopped/(n-z) if n > z else None,
                resumed_share=r/h if h else None)


def report():
    p, e = data("pilot"), data("observed")
    estimates = []
    for row in p["exam"]:
        pts, possible = e["totals"][row["item"]]
        rates = [x["predicted_pct"] for x in row["predictions"]]
        estimates.append(dict(item=row["item"], observed=100*pts/possible, predicted=rates,
                              mean_pct=round(mean(rates), 2),
                              absolute_error_pp=round(abs(mean(rates)-100*pts/possible), 2)))
    grades = {}
    for arm in "ABC":
        group = [r for r in p["drafts"] if r["arm"] == arm]
        grades[arm] = []
        for suffix in ("", "2"):
            counts = [sum(r[d+suffix] for r in group) for d in "DHV"]
            grades[arm].append(dict(zip("DHV", counts), all_three=sum(
                all(r[d+suffix] for d in "DHV") for r in group)))
    agreement = sum(r[k] == r[k+"2"] for r in p["drafts"] for k in "DHV")
    return dict(source=e["origin"], n=e["n"], exam=estimates,
                arms=p["arms"], two_reviews=grades, agreement_out_of_72=agreement,
                warning="旧题仅看题面。新题评分对象是教学草稿，未测学生表现。")


def paper(change=False):
    return [dict(id=r["id"], question=r["question"],
                 **({"change": r["change"]} if change else {})) for r in data("proofs")]


def mock():
    questions = {q["id"]: q["question"] for q in paper()}
    return [dict(number=i, points=points, question=questions[key])
            for i, (key, points) in enumerate((("04", 12), ("02", 20), ("05", 28)), 1)]


def lesson(number):
    for proof in data("proofs"):
        if proof["id"] == number:
            row = next(t for t in data("lessons") if t["id"] == number)
            return dict(teaching=row, math=proof,
                        estimates=[r["estimate"] for r in sorted(data("pilot")["drafts"],
                                   key=lambda r: r["arm"]) if r["label"][:2] == number],
                        warning="原分只属母题。A/B/C 估值均未校准。")
    raise ValueError("题号应为 01 至 08")


def verify():
    rows = list(algebra.sources(REPO_ROOT))
    cases = {r.get("occurrence_id", r["id"]) for _, r in rows}
    pairs = {(sid, case) for sid, case, _ in links(rows) if case in cases}
    ids = [f"{i:02}" for i in range(1, 9)]
    for name in ("proofs", "lessons"):
        if [r["id"] for r in data(name)] != ids:
            raise ValueError(name)
    for row in data("proofs"):
        if (row["source_id"], row["target"]) not in pairs or not all(row.values()):
            raise ValueError(row["id"])
    for row in data("lessons"):
        if row["student_evidence"] is not None or row["origin"] != "AI_hypothesis":
            raise ValueError("教学预测与学生观测须隔离")
        if not all(row[k] for k in ("last", "probe", "if_blocked", "if_ready", "check", "design")):
            raise ValueError(row["id"])
    p = data("pilot")
    if Counter((r["label"][:2], r["arm"]) for r in p["drafts"]) != Counter(
            (i, a) for i in ids for a in "ABC"):
        raise ValueError("教学卷不配对")
    if len({r["label"] for r in p["drafts"]}) != 24 or any(
            r[k+s] not in (0, 1) for r in p["drafts"] for k in "DHV" for s in ("", "2")):
        raise ValueError("盲评记录有误")
    for stage in data("observed")["stages"]:
        observe({k: v for k, v in stage.items() if k not in ("item", "transition")})
    return report()


def main():
    parser = argparse.ArgumentParser(description="解题完成后的教学检索与匿名观察")
    sub = parser.add_subparsers(dest="action", required=True)
    for cmd in ("search", "source"):
        p = sub.add_parser(cmd)
        p.add_argument("query")
        p.add_argument("--limit", type=int, default=5)
    sub.add_parser("lesson").add_argument("id")
    options = sub.add_parser("paper").add_mutually_exclusive_group()
    options.add_argument("--change", action="store_true")
    options.add_argument("--mock", action="store_true")
    sub.add_parser("report")
    sub.add_parser("observe").add_argument("file", type=Path, help="仅含五个汇总计数的 JSON")
    a = parser.parse_args()
    try:
        if a.action in ("source", "search"):
            out = lookup(a.query, exact=a.action == "source", limit=a.limit)
        elif a.action == "lesson":
            out = lesson(a.id)
        elif a.action == "paper":
            out = mock() if a.mock else paper(a.change)
        elif a.action == "observe":
            out = observe(algebra.read(a.file))
        else:
            out = report()
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
