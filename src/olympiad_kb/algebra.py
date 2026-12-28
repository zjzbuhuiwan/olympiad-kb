"""Offline algebra transfer guide and source-operation lookup."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import re
import sys

from .paths import REPO_ROOT

GUIDE = "docs/algebra-transfer.md"
INDEX = "research/algebra/transfer.json"
LEDGER = "research/algebra/discovery-v243.json"
GROUPS = ("inequalities", "lectures", "wang400")


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def sources(root):
    folder = root / "research"
    cases = folder / "algebra/inequalities/cases"
    for cid in read(cases / "index.json")["ids"]:
        yield GROUPS[0], read(cases / (cid + ".json"))
    for group, file in zip(GROUPS[1:], ("lecture-imports/discovery/cases.json",
                                       "collections/wang-inequalities-400/research.json")):
        for record in read(folder / file):
            yield group, record


def operations(root=REPO_ROOT):
    for group, record in sources(root):
        for op in record["operations"]:
            yield dict(group=group, case=record.get("occurrence_id", record["id"]),
                       record=record["id"], operation=op["id"],
                       proof_ref=record.get("proof_ref", op.get("solution_id")),
                       statement_scope=record.get("statement_scope"),
                       research_only=group == "wang400", role=op.get("role"),
                       detail=op)


def search(query=None, *, gaps=False, additions=False, group=None, role=None, limit=10, offset=0, root=REPO_ROOT):
    term = (query or "").strip().casefold()
    if gaps and additions:
        raise ValueError("查询类型冲突")
    added = read(root / LEDGER)["previous_sha256"] if additions else {}
    if not gaps and not additions and not term:
        raise ValueError("请输入检索词")
    if limit < 1 or offset < 0:
        raise ValueError("limit 须为正，offset 须非负")
    counts = {name: set() for name in GROUPS}
    results, roles = [], Counter()
    for row in operations(root):
        if group and row["group"] != group or role and row["role"] != role:
            continue
        d = row["detail"]["four_dimensions"]
        if additions:
            if row["operation"] not in added:
                continue
            row["discovery_origin"] = "v2.43.0 AI teaching hypothesis; no student evidence"
            row["previous_sha256"] = added[row["operation"]]
        elif gaps:
            if (d.get("discovery") or "").strip():
                continue
        elif not any(term in (d.get(k) or "").casefold() for k in ("operation", "discovery")):
            continue
        counts[row["group"]].add(row["record"])
        roles[row["role"]] += 1
        results.append(row)
    return dict(operations=len(results), records_by_group={k: len(v) for k,v in counts.items()},
                roles=dict(roles), items=results[offset:offset+limit],
                note="按档案去重统计，原操作逐条显示。检索命中不能证明方法适用，研究暂存题需检查题面版本。")


def sections(root):
    text = (root / GUIDE).read_text(encoding="utf-8")
    main, drills = text.split("\n## 混合练习\n")
    questions, answers = drills.split("\n## 分步提示与解答\n")

    def exercises(block):
        parts = re.split(r"(?m)^### ([A-Z])\n", block)
        rows = {key: body.strip() for key, body in zip(parts[1::2], parts[2::2])}
        if len(rows)*2+1 != len(parts):
            raise ValueError("练习编号重复")
        return rows

    bodies = {}
    for block in main.split("\n## ")[1:]:
        h = block.partition("\n")[0]
        if re.match(r"^\d\d ", h):
            if h[:2] in bodies:
                raise ValueError("章节编号重复")
            bodies[h[:2]] = block.strip()
    return bodies, exercises(questions), exercises(answers)


def practice(key, hint=False, solution=False, root=REPO_ROOT):
    _, questions, answers = sections(root)
    if key not in questions:
        raise ValueError("未知练习编号")
    item = dict(exercise=key, question=questions[key])
    if hint or solution:
        tip, answer = answers[key].split("**解答**")
        item["hint"] = tip.removeprefix("**提示**").strip()
        if solution:
            item["solution"] = answer.strip()
    return item


def resolve(cards, root):
    rows = {}
    for row in operations(root):
        oid = row["operation"]
        if oid in rows:
            raise ValueError("重复操作编号 " + oid)
        rows[oid] = row
    result = {}
    for card in cards:
        items = []
        for ref in card["sources"]:
            row = rows[ref["operation"]]
            raw = json.dumps(row["detail"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            if row["case"] != ref["case"] or hashlib.sha256(raw.encode()).hexdigest() != ref["digest"]:
                raise ValueError("原操作已变化，需复核引用 " + ref["operation"])
            items.append(row)
        result[card["id"]] = items
    return result


def contrasts(root=REPO_ROOT):
    source = (root / "docs/algebra-contrasts.md").read_text(encoding="utf-8")
    problems, teachers = source.split("\n## 题目\n")[1].split("\n## 讲评\n")
    teachers = teachers.split("\n## 试教记录\n")[0]

    def split_blocks(text, fields):
        blocks = re.split(r"(?m)^### (\d{2})\n", text)
        result = {}
        for label, text in zip(blocks[1::2], blocks[2::2]):
            parts = re.split(r"(?m)^\*\*([^*\n]+)\*\*　", text)
            if label in result or parts[0].strip() or tuple(parts[1::2]) != fields:
                raise ValueError("对照题分段有误 " + label)
            result[label] = dict(zip(fields, (v.strip() for v in parts[2::2])))
            if not all(result[label].values()):
                raise ValueError("对照题内容为空 " + label)
        return result

    prompts = split_blocks(problems, ("共用", "A", "B"))
    notes = split_blocks(teachers, ("提示 A", "提示 B", "证明 A", "证明 B", "分岔"))
    if not prompts or prompts.keys() != notes.keys():
        raise ValueError("对照题和讲评不匹配")
    return prompts, notes


def contrast(key, side=None, hint=False, solution=False, root=REPO_ROOT):
    prompts, notes = contrasts(root)
    if key not in prompts or side not in (None, "A", "B"):
        raise ValueError("请指定有效的组号和题目")
    row = dict(pair=key, common=prompts[key]["共用"], questions={})
    for name in (side,) if side else ("A", "B"):
        stage = {"text": prompts[key][name]}
        if hint or solution:
            stage["hint"] = notes[key]["提示 " + name]
        if solution:
            stage["solution"] = notes[key]["证明 " + name]
        row["questions"][name] = stage
    if solution and not side:
        row["comparison"] = notes[key]["分岔"]
        row["guide_section"] = key
        row["cases"] = browse(key=key, root=root)["items"][0]["cases"]
        row["notice"] = "本组为教学变式，关联题号供回查方法，未沿用原题评分。"
    return row


def paper(side, root=REPO_ROOT):
    if side not in ("A", "B"):
        raise ValueError("需指定 A 或 B")
    prompts, _ = contrasts(root)
    lines = [f"# 代数训练 · {side} 卷", "请写下第一步的理由，再给出完整解答。"]
    for key, prompt in prompts.items():
        lines.extend([f"## 第 {int(key)} 题", prompt["共用"], prompt[side]])
    return "\n\n".join(lines)


def check_additions(root):
    ledger = read(root / LEDGER)
    old = ledger["previous_sha256"]
    found = set()
    for row in operations(root):
        oid = row["operation"]
        if oid not in old:
            continue
        op = row["detail"]
        dims = op["four_dimensions"]
        if row["group"] != "inequalities" or not (dims["discovery"] or "").strip():
            raise ValueError("补写记录无效 " + oid)
        original = dict(op, four_dimensions=dict(dims, discovery=None))
        raw = json.dumps(original, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        if hashlib.sha256(raw.encode()).hexdigest() != old[oid]:
            raise ValueError("补写记录与原操作不匹配 " + oid)
        found.add(oid)
    if not found or found != set(old):
        raise ValueError("补写记录引用缺失")
    return len(found)


DERIVATIONS = "research/algebra/derivations.json"
ARTICLE = "docs/algebra-derivations.md"


def _relations(root):
    meta = read(root / DERIVATIONS)
    parts = re.split(r"(?m)^### ([A-Z]{2}) ([^\n]+)\n",
                     (root / ARTICLE).read_text(encoding="utf-8"))
    sections = {}
    for key, heading, body in zip(parts[1::3], parts[2::3], parts[3::3]):
        if key in sections:
            raise ValueError("重复推导编号 " + key)
        sections[key] = (heading, body.split("\n## ")[0].strip())
    return meta, sections


def verify_derivations(root=REPO_ROOT):
    from itertools import combinations

    meta, sections = _relations(root)
    cards = meta["relations"]
    keys = [c["id"] for c in cards]
    methods = meta["methods"]
    if (meta["schema"] != "algebra-derivations-v1" or set(methods) != set("CPTID")
            or len(set(methods.values())) != 5 or len(keys) != 10 or set(keys) != set(sections)
            or set(map(frozenset, keys)) != set(map(frozenset, combinations(methods, 2)))):
        raise ValueError("方法对或推导章节不一致")
    linked = resolve(cards, root)
    cases = set()
    for card in cards:
        key = card["id"]
        heading, body = sections[key]
        refs = list(dict.fromkeys(r["case"] for r in linked[key]))
        if (heading != card["title"] + "｜" + card["kind"]
                or re.findall(r"(?m)^\*\*(.+?)\*\*　", body) != ["出发点", "推导", "限制", "操作索引"]
                or len(refs) < 2 or refs != re.findall(r"`([^`]+)`", body.split("**操作索引**")[-1])):
            raise ValueError("推导标题、字段或证据不一致 " + key)
        cases.update(refs)
    return dict(pairs=len(cards), references=sum(map(len, linked.values())), source_cases=len(cases))


def derive(key=None, method=None, case=None, evidence=False, root=REPO_ROOT):
    """Index an unordered pair. Only the article specifies valid directions."""
    meta, sections = _relations(root)
    names = meta["methods"]
    if key is not None:
        key = key.strip().upper()
        if key not in sections:
            key = key[::-1]
        if key not in sections:
            raise ValueError("未知方法对，请先运行 algebra derive")
    if method is not None:
        aliases = {v: k for k, v in names.items()}
        aliases.update({"柯西": "C", "拉格朗日插值": "I", "切线法": "T", "差分": "D"})
        method = method.strip().upper()
        method = aliases.get(method, method)
        if method not in names:
            raise ValueError("未知方法，可选 " + "、".join(names.values()))
    cards = [c for c in meta["relations"]
             if (key is None or c["id"] == key) and (method is None or method in c["id"])
             and (case is None or any(case in (r["case"], r["operation"]) for r in c["sources"]))]
    linked = resolve(cards, root) if evidence else {}
    items = []
    for card in cards:
        k = card["id"]
        body = sections[k][1]
        entry = dict(id=k, title=card["title"], kind=card["kind"], methods=[names[x] for x in k],
                     cases=list(dict.fromkeys(r["case"] for r in card["sources"])),
                     limit=body.split("**限制**")[-1].split("**操作索引**")[0].strip())
        if key or evidence:
            entry["text"] = body
        if evidence:
            entry["evidence"] = linked[k]
        items.append(entry)
    return dict(article=ARTICLE, research_only=True, review=meta["review"],
                student_evidence=meta["student_evidence"], count=len(items), items=items)


def verify(root=REPO_ROOT):
    index = read(root / INDEX)
    cards = index["cards"]
    bodies, questions, answers = sections(root)
    if len(cards) != len(bodies) or {c["id"] for c in cards} != set(bodies):
        raise ValueError("章节索引不一致")
    if len(cards) != len(questions) or {c["practice"] for c in cards} != set(questions) or set(questions) != set(answers):
        raise ValueError("练习映射不一致")
    linked = resolve(cards, root)
    cases = set()
    for card in cards:
        key = card["id"]
        body = bodies[key]
        if body.splitlines()[0] != key + " " + card["title"]:
            raise ValueError("章节标题不一致 " + key)
        refs = [x["case"] for x in linked[key]]
        if len(set(refs)) < 2 or refs != re.findall(r"`([^`]+)`", body.split("**对照档案**")[-1]):
            raise ValueError("对照档案不一致 " + key)
        cases.update(refs)
        if not all(practice(card["practice"], solution=True, root=root).values()):
            raise ValueError("练习内容缺失 " + key)
    prompts, _ = contrasts(root)
    if prompts.keys() != bodies.keys():
        raise ValueError("对照题和方法章节不匹配")
    from .algebra_five import verify_five
    return dict(ok=True, five=verify_five(root), derivations=verify_derivations(root), contrast_pairs=len(prompts), additions=check_additions(root), chapters=len(cards), exercises=len(questions), source_cases=len(cases),
                references=sum(map(len, linked.values())), review=index["review"],
                student_evidence=index["student_evidence"])


def browse(key=None, case=None, evidence=False, root=REPO_ROOT):
    index = read(root / INDEX)
    cards = index["cards"]
    found = [c for c in cards if (not key or key == c["id"]) and
             (not case or any(case in (r["case"], r["operation"]) for r in c["sources"]))]
    if key and not found:
        raise ValueError("未知章节")
    out = dict(guide=GUIDE, review=index["review"], student_evidence=index["student_evidence"], items=[])
    linked = resolve(found, root) if evidence else {}
    for c in found:
        item = {k: c[k] for k in ("id", "title", "practice")}
        item["cases"] = [r["case"] for r in c["sources"]]
        if key:
            item["text"] = sections(root)[0][key]
        if evidence:
            item["sources"] = linked[c["id"]]
        out["items"].append(item)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("verify")
    from .algebra_five import add_parser, run
    add_parser(sub)
    q = sub.add_parser("derive", help="查询五种方法之间的推导与限制")
    q.add_argument("key", nargs="?")
    q.add_argument("--method")
    q.add_argument("--case")
    q.add_argument("--evidence", action="store_true")
    q = sub.add_parser("moments", help="固定总和、平方和下的倒数和最大值与零项数")
    q.add_argument("n", type=int)
    q.add_argument("total", type=int)
    q.add_argument("squares", type=int)
    q.add_argument("--shift", type=int, default=1)
    q = sub.add_parser("fit", help="有限有理节点上的最佳一致逼近")
    q.add_argument("degree", type=int)
    q.add_argument("--nodes", nargs="+", required=True)
    q.add_argument("--values", nargs="+", required=True)
    q = sub.add_parser("show")
    q.add_argument("key")
    q.add_argument("--evidence", action="store_true")
    sub.add_parser("trace").add_argument("case")
    sub.add_parser("paper").add_argument("--side", required=True, choices=("A", "B"))
    q = sub.add_parser("contrast")
    q.add_argument("key")
    q.add_argument("--side", choices=("A", "B"))
    stage = q.add_mutually_exclusive_group()
    stage.add_argument("--hint", action="store_true")
    stage.add_argument("--solution", action="store_true")
    q = sub.add_parser("practice")
    q.add_argument("key")
    stage = q.add_mutually_exclusive_group()
    stage.add_argument("--hint", action="store_true")
    stage.add_argument("--solution", action="store_true")
    for name in ("search", "gaps", "additions"):
        q = sub.add_parser(name)
        if name == "search":
            q.add_argument("query")
        q.add_argument("--group", choices=GROUPS)
        q.add_argument("--role")
        q.add_argument("--offset", type=int, default=0)
        q.add_argument("--limit", type=int, default=10)
    args = sys.argv[1:]
    if args[:1] == ["fit"]:
        # argparse treats negative fractions as options. The rational parser strips spaces.
        args = [" " + v if re.fullmatch(r"-[0-9]+/[0-9]+", v) else v for v in args]
    a = p.parse_args(args)
    try:
        if a.command == "verify":
            result = verify()
        elif a.command == "five":
            result = run(a)
            if isinstance(result, str):
                print(result)
                return
        elif a.command == "derive":
            result = derive(a.key, a.method, a.case, a.evidence)
        elif a.command == "moments":
            from .algebra_moments import moments
            result = moments(a.n, a.total, a.squares, a.shift)
        elif a.command == "fit":
            from .algebra_fit import fit
            result = fit(a.nodes, a.values, a.degree)
        elif a.command == "show":
            result = browse(key=a.key.zfill(2), evidence=a.evidence)
        elif a.command == "trace":
            result = browse(case=a.case)
        elif a.command == "paper":
            print(paper(a.side))
            return
        elif a.command == "contrast":
            result = contrast(a.key.zfill(2), a.side, a.hint, a.solution)
        elif a.command == "practice":
            result = practice(a.key.upper(), a.hint, a.solution)
        elif a.command in ("search", "gaps", "additions"):
            result = search(getattr(a, "query", None), gaps=a.command == "gaps",
                            additions=a.command == "additions", group=a.group,
                            role=a.role, limit=a.limit, offset=a.offset)
        else:
            result = browse()
    except (ValueError, KeyError) as exc:
        p.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
