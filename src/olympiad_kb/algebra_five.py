"""Staged classroom questions and teacher notes for Aster 五板斧."""
from __future__ import annotations

import re

from .algebra import read, resolve
from .paths import REPO_ROOT

ARTICLE = "docs/algebra-five.md"
INDEX = "research/algebra/five.json"
METHODS = ("调整", "归纳", "不妨设", "消元", "倒推")
FIELDS = ("提示", "第一行", "讲评", "再问")


def _split(text, heading):
    parts = re.split(heading, text, flags=re.MULTILINE)
    pairs = list(zip(parts[1::2], parts[2::2]))
    if len(dict(pairs)) != len(pairs):
        raise ValueError("五板斧题号或讲评字段重复")
    return {key: value.strip() for key, value in pairs}


def _load(root):
    index = read(root / INDEX)
    text = (root / ARTICLE).read_text(encoding="utf-8")
    parts = re.split(r"^## [五六七]、[^\n]*\n", text, flags=re.MULTILINE)
    if len(parts) != 4:
        raise ValueError("学生卷与讲评的边界缺失")
    questions = _split(parts[1], r"^### (\d{2})\n")
    answers = _split(parts[2], r"^### (\d{2}) [^\n]+\n")
    notes = {k: _split(body, r"^\*\*(提示|第一行|讲评|再问)\*\*　")
             for k, body in answers.items()}
    keys = [f"{i:02d}" for i in range(1, 11)]
    if (index["schema"] != "algebra-five-v1" or tuple(index["methods"]) != METHODS
            or [c["id"] for c in index["cards"]] != keys
            or list(questions) != keys or list(answers) != keys):
        raise ValueError("五板斧题号与索引不一致")
    for k in keys:
        if (not questions[k] or tuple(notes[k]) != FIELDS or not all(notes[k].values())
                or re.search(r"^#|\*\*(提示|第一行|讲评|再问)\*\*", questions[k], re.M)):
            raise ValueError("题面混入讲评或讲评缺失 " + k)
    return index, questions, notes, parts[3]


def verify_five(root=REPO_ROOT):
    index, _, _, appendix = _load(root)
    cards = index["cards"]
    if index["anchor"]["id"] != "main" or index["student_evidence"] != "none":
        raise ValueError("试讲稿的来源或证据状态需复核")
    linked = resolve([index["anchor"], *cards], root)
    if not linked["main"]:
        raise ValueError("缺少主例来源")
    methods = set()
    for card in cards:
        key, tags = card["id"], card["methods"]
        refs = " · ".join("`" + k + "`" for k in dict.fromkeys(r["case"] for r in linked[key]))
        if not refs or f'|{key}|{refs}|{card["note"]}|' not in appendix:
            raise ValueError("对应档案不一致 " + key)
        if not tags or len(tags) != len(set(tags)):
            raise ValueError("教学动作缺失或重复 " + key)
        methods.update(tags)
    if methods != set(METHODS):
        raise ValueError("教学动作未齐或未知")
    return dict(methods=len(methods), questions=len(cards), references=sum(map(len, linked.values())),
                source_cases=len({row["case"] for rows in linked.values() for row in rows}))


def five(key=None, *, method=None, stage="question", root=REPO_ROOT):
    if stage not in ("question", "hint", "solution", "teacher", "evidence", "paper"):
        raise ValueError("未知讲评阶段")
    if method is not None and method not in METHODS:
        raise ValueError("方法名须为 " + "、".join(METHODS))
    index, questions, notes, _ = _load(root)
    if key is not None:
        key = str(key).zfill(2)
        if key not in questions:
            raise ValueError("题号范围 01 至 10")
    cards = [c for c in index["cards"] if (key is None or c["id"] == key)
             and (method is None or method in c["methods"])]
    if not cards:
        raise ValueError("题号与所选方法不匹配")
    if stage == "paper":
        rows = ["# 竞赛代数 · 混合练习", "每题先写你准备做的第一步，说明这一步为什么可行，再完成解答。"]
        for c in cards:
            rows.extend(["## " + c["id"], questions[c["id"]]])
        return "\n\n".join(rows)
    linked = resolve(cards, root) if stage == "evidence" else {}
    items = []
    for c in cards:
        k = c["id"]
        row = dict(id=k, question=questions[k])
        if stage in ("hint", "solution"):
            row["hint"] = notes[k]["提示"]
        if stage == "solution":
            row.update(first_line=notes[k]["第一行"], solution=notes[k]["讲评"],
                       follow_up=notes[k]["再问"])
        if stage in ("teacher", "evidence"):
            row.update(methods=c["methods"], scope=c["note"], first_line=notes[k]["第一行"],
                       sources=[s["operation"] for s in c["sources"]])
        if stage == "evidence":
            row["evidence"] = linked[k]
        items.append(row)
    result = dict(count=len(cards), items=items)
    if stage in ("teacher", "evidence"):
        result.update(article=ARTICLE, student_evidence=index["student_evidence"],
                      teaching_review=index["teaching_review"], math_review=index["math_review"],
                      source_snapshot=index["source_snapshot"])
        if stage == "evidence" and key is None and method is None:
            result["main_evidence"] = resolve([index["anchor"]], root)["main"]
    return result


def add_parser(sub):
    p = sub.add_parser("five", help="Aster 五板斧混合练习与分步讲评")
    p.add_argument("key", nargs="?", help="题号 01 至 10，缺省时选择全部")
    p.add_argument("--method", choices=METHODS)
    group = p.add_mutually_exclusive_group()
    for name, help_text in (("paper", "输出无讲评的 Markdown 学生卷"), ("hint", "只加一句提示"),
                            ("solution", "讲评及追问"), ("teacher", "备课索引"),
                            ("evidence", "回查操作与引用范围")):
        group.add_argument("--" + name, dest="stage", action="store_const", const=name, help=help_text)
    p.set_defaults(stage="question")


def run(args):
    return five(args.key, method=args.method, stage=args.stage)
