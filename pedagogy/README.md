# pedagogy/ — 教学研究层（v0.6 继承）

| 文件 | 记录 | 说明 |
|---|---:|---|
| `problems.json` | 39 | 跨板块教学题目（锚点），含 `statement_evidence`、`structures`、`selection_reason` |
| `solutions.json` | 48 | 教学解法，含证明、先修、取舍、审核状态 |
| `operations.json` | 82 | 最小教学操作（四维分析：knowledge / operation / discovery / understanding） |
| `evidence.json` | — | 评分与词面证据（原 v0.6 scripts/evidence.json） |

关系：`problem → solutions → operations → knowledge`；`solutions.methods/prerequisites` 与 `operations.knowledge_id` 引用 `knowledge/nodes.json` 的 id。

证据状态（例）：`annotation_origin: ai_teaching_hypothesis`、`student_evidence: none`、`math_review: ai_self_checked_not_independent`、`teaching_review: pending_human`。
这些是**教学假设**，不是学生实测或独立认证。`application_level`（basic/fluent/strategic/constructive）是操作的应用层次假设，不是学生等级或赛事要求。

查询入口：

```bash
python3 kb.py teaching --help
python3 kb.py teaching search --method 均值不等式 --role breakthrough
python3 kb.py teaching profile AM-GM
python3 kb.py teaching get op.amgm.split
python3 kb.py teaching ladder G.circle
```

`problems.json` 通过 `source_id` 关联原始题库（`build/problems.sqlite` / 原库）与评分；教学层的题意摘要不能代替原库全文，核对原题请用 `python3 kb.py problems get-problem --source-id ...`。
