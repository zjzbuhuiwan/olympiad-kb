# 王永喜400题 · 题源与相似候选核查（v0.3.1）

日期：2026-12-25；基线：本地 `olympiad-kb v2.29.1`。

本报告记录 v0.3.0 的 top-5 候选核对结果，并纳入 v2.28.1 review §2A 对 `wang400.v3.037` 的纠错。

## 结果总览

| 层级 | 数量 | 说明 |
|---|---:|---|
| 同题面来源候选 | **54** 题 | 题面假设、结论实质相同（排版/符号差异忽略）；v3.037 已纠错移出 |
| 同核心但题面有差异（待裁决） | **21** 题 | 常量、量词、指数、符号、条件或迭代层数不同；v3.037 在此 |
| 相似/同主题候选（待裁决） | **120** 题 | 只作检索线索，**不是同题源** |
| top-5 内仍未认出 | **205** 题 | 不代表没有题源 |

候选层面：same_statement 79 次、same_core_different_statement 26 次、related 243 次、unrelated 1652 次。

**v2.28.1 review §2A 纠错**：`wang400.v3.037` 与 `加试:1326`（IMOSL 2013 A4）不是同题面。王卷为 `a_{a_{a_i}}≤n+i−1`（三层），候选为 `a_{a_i}≤n+i−1`（两层）；反例 `n=2,(a1,a2)=(2,3)` 满足王题且和 `5>n²=4` 但不满足候选。已从同题面移到差异候选，保留原候选、分数与理由。

## 同题面来源候选 occurrence（54）

wang400.v1.021、wang400.v1.022、wang400.v1.025、wang400.v1.031、wang400.v1.040、wang400.v1.046、wang400.v1.062、wang400.v1.064、wang400.v1.072、wang400.v1.076、wang400.v1.081、wang400.v1.084、wang400.v1.091、wang400.v1.093、wang400.v1.097、wang400.v1.098、wang400.v2.033、wang400.v2.037、wang400.v2.040、wang400.v2.044、wang400.v2.052、wang400.v2.053、wang400.v2.061、wang400.v2.066、wang400.v2.068、wang400.v2.084、wang400.v2.089、wang400.v2.090、wang400.v3.002、wang400.v3.011、wang400.v3.016、wang400.v3.024、wang400.v3.052、wang400.v3.067、wang400.v3.068、wang400.v3.080、wang400.v3.093、wang400.v3.096、wang400.v4.001、wang400.v4.005、wang400.v4.007、wang400.v4.009、wang400.v4.010、wang400.v4.019、wang400.v4.028、wang400.v4.029、wang400.v4.033、wang400.v4.046、wang400.v4.047、wang400.v4.055、wang400.v4.068、wang400.v4.072、wang400.v4.093、wang400.v4.099

## 同核心·题面差异候选 occurrence（21，待裁决）

wang400.v1.008、wang400.v1.010、wang400.v1.015、wang400.v1.027、wang400.v1.033、wang400.v1.068、wang400.v1.075、wang400.v2.018、wang400.v2.025、wang400.v2.027、wang400.v2.048、wang400.v2.049、wang400.v2.074、wang400.v2.091、wang400.v3.037、wang400.v3.039、wang400.v3.059、wang400.v4.015、wang400.v4.024、wang400.v4.058、wang400.v4.059

逐题的候选 `source_id`、source/contest/year/number、分数与理由见 `source_provenance.json`。

## 候选分组

- `same_statement_groups`: 77 组；
- `statement_difference_groups`: 24 组（待裁决）；
- `related_pending_groups`: 165 组（相似/同主题待裁决，不是同题源）。

`research_queue.json` 的14个队列保留 `source_candidate_occurrences` / `source_candidate_count` 与 `related_pending_occurrences` / `related_pending_count`；v3.037 仍在 source candidate 合计中，只是从同题面降为差异候选。

## 边界

这些是 AI 题面对照候选，不是官方出处；未写回 `original_source` / `original_bank_id`，未合并 identity，未删除 occurrence。全部 2000 条候选判定保留。
## 产物

- `source_provenance.json` — v0.3.1，400 items，2000 条 top-5 判定与理由；
- `source_candidate_groups.json` — 同题面 / 差异待裁决 / 相似待裁决分组；
- `bank_similarity_candidates.json` — 400×top-5 原候选及分数；
- `research_queue.json` — 14队列与题源/待裁决计数。
