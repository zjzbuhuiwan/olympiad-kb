# wang400-classification 验证报告

- 验证基线：本地 `olympiad-kb v2.26.0`（分类数据快照仍为 v2.25.0 的 wang400；v2.26.0 未改 wang400 数据）
- 验证日期：2026-12-25
- 性质：AI 分类层的结构与引用完整性验证；**不等于数学证明或独立专家审稿**

## 复现命令

```bash
python wang400-classification/validate_classification.py
python wang400-classification/query_classification.py --method 柯西不等式 --structure 循环 --json
python kb.py validate --release
python -m unittest discover -s tests
```

在本机（Python 3.12，stdlib）实际运行结果如下。

## 1. `validate_classification.py` 结果

```json
{
 "ok": true,
 "errors": [],
 "checked": {
  "items": 400,
  "occurrences": 400,
  "orig_occurrences": 342,
  "taxonomy_nodes": 117,
  "links": 114,
  "duplicate_clusters": 16,
  "issues": 43,
  "queue_groups": 14,
  "merge_decisions": 63,
  "baseline_manifest_files": 587,
  "query_tests": 10,
  "source_candidates": 75,
  "related_pending": 120,
  "source_candidate_groups": {"same_statement_groups": 78, "statement_difference_groups": 23, "related_pending_groups": 165},
  "bank_similarity_queries": 400
 },
 "coverage": {"domains": 400, "structures": 400, "methods": 400, "operations": 400, "problem_types": 400},
 "avg_tags": {"domains": 1.65, "structures": 3.29, "methods": 2.36, "operations": 3.38, "problem_types": 1.12}
}
```

## 2. 覆盖与有效性检查

| 检查 | 结果 |
|---|---|
| 400/400 occurrence 与 `cases.json` 的 id 完全一致 | 通过 |
| 五维标签覆盖率 | domains 400/400、structures 400/400、methods 400/400、operations 400/400、problem_types 400/400 |
| 非法标签引用 | 0 |
| 同题内重复标签 | 0 |
| 每个题各维度标签数范围 | domains 1–3；structures/methods/operations 1–5；problem_types 1–2 |
| evidence 是否为空 | 0 条空；每题 2–3 条 |
| confidence 范围 | 0.72–0.90；均值 0.81 |
| 原始标签保留 | `original_tags` 逐题保留；18 条有 research 标签的题非空，其余 382 条为空 |
| `tag_index.json` 与 `tag_assignments.json` 反向对应 | 0 不一致 |
| taxonomy 节点重复 | 0；117 个节点，五维分别为 12/27/30/34/14 |

## 3. 关联、重复、问题与队列的引用检查

| 文件 | 条数 | 检查结果 |
|---|---:|---|
| `cross_collection_links.json` | 114 | 源均为 400 occurrence，目标均为 342 occurrence；关系类型合法；`same_problem 15`、`mathematical_equivalence 1`、`method_similarity 91`、`structural_similarity 7`；verified 4、candidate 110 |
| `duplicate_clusters.json` | 16 簇 + 9 对 related_but_not_duplicate | 所有成员均为合法 occurrence；每个簇 ≥2 成员；未删除任何记录 |
| `issue_register.json` | 43 | occurrence 均存在；`original_excerpt`/`issue`/`suggested_clarification` 无空；`original_statement` 与 `cases.json` 原文逐字一致；existing 4 + candidate 39 |
| `research_queue.json` | 14 队列 | 所有 occurrence 存在；每队列 `count == len(occurrences)`；合计 622 条提及，344 个不同 occurrence |
| `tag_merge_log.json` | 63 决策 | 所有 `canonical_ids` / `into` 的 dimension+id 均在 taxonomy 中存在 |
| `source_provenance.json` | v0.3.1，400 items，top-5×400=2000条判定：54 same_statement题 +21 statement_difference +120 related_pending +205 unconfirmed | 每项有候选层面的 verdict+理由；未写回 `original_source` |
| `source_candidate_groups.json` | same_statement 77组 / statement_difference 24组 / related_pending 165组 | 所有成员 occurrence 合法；不合并 identity |
| `bank_similarity_candidates.json` | 400×top-5 | 每道王卷题有相似题候选（仅召回） |

补充：`cross_collection_links.json` 中只有旧 `links.json` 的 4 条标为 verified（1 条数学等价、3 条 related_mechanism），其余 110 条均 `candidate_unreviewed`；`duplicate_clusters.json` 只提出候选，不执行 identity 合并。v2.26.0 新增 6 条 discovery 记录后，标签重叠召回由 116 条变为 114 条（部分候选因词频权重变化低于阈值而退出）。

## 4. 基线完整性

- `manifest.json` 中 587 个文件的 sha256 全部与本地文件一致。
- `python kb.py validate --release`：`ok=true, version=2.33.1, errors=[], warnings=[]`
- `python -m unittest discover -s tests`：**203 tests OK**
- 新分类层位于 `wang400-classification/` 独立目录；分类层生成时未改 `cases.json`/原题面。后续 v2.25 review 修订只给 `research.json` 增补 review 字段/learning_layers/statement_sha256 与补证，未改原题面。
- 合并 v2.29.1 后运行了 `tools/update_manifest.py`，本分类层的 20 个文件已纳入本地 manifest 指纹；v2.27.1、v2.28.1 已推送 GitHub，v2.29.1 为上一发布版，v2.30.0 为深度研究归档，v2.30.1 修复派生索引；v2.31.0 为续篇 02 归档；v2.32.0 为续篇 03 归档；v2.33.0 为续篇 04 归档并勘误 03；当前为 v2.33.1（批次06十题AI复导入库，仅本地）。
- v2.26.0 delta 的 discovery 层有 3 类缺口已在本机修复（lecture25 新 discovery 的 `proof_ref` 后缀、6 条新记录的 `tag_themes`、4 个 raw tag 的 canonical 映射）；详见 `docs/` 外的本地整合记录（见工作区 `wang400-classification-work`）。

## 5. 组合查询测试（`query_tests.json`，10/10 通过）

运行 `query_classification.py --json`（AND 语义）：

| 查询 | 命中 |
|---|---:|
| domain=不等式 ∧ method=柯西不等式 ∧ structure=循环 | 11 |
| operation=约束配平 ∧ method=待定系数 | 54 |
| problem_type=最佳常数 ∧ method=单位根 | 3 |
| structure=整数离散 ∧ problem_type=求最值 | 41 |
| method=调整法 ∧ structure=对称 | 34 |
| method=概率方法 | 10 |
| operation=取整与离散化 ∧ domain=数论 | 28 |
| structure=图结构 | 10 |
| method=Hölder | 9 |
| domain=复数 ∧ problem_type=最佳常数 | 4 |

每条测试返回的 sample id 已保存在 `query_tests.json`。`query_classification.py` 只读 `tag_assignments.json`，不依赖第三方包。

## 6. 验证边界

- 上述“通过”只说明 JSON/schema/引用/指纹与查询结果一致，**不**说明标签在数学上已审定。
- 同题候选、tag 相似、quality_flags 与 Research Queue 均有 AI 推断；需按 `classification_report.md` 的局限说明做人工/数学复核。
- 原 342 题 discovery/identity 在分类生成时只读引用；v2.26.0 的 discovery 元数据修复不改题目身份或证明文本。
