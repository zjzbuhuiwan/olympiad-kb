# wang400-classification

王永喜代数不等式400题（`wang400.v1.001`…`wang400.v4.100`）的**独立分类层**（AI 提议草案 v0.1.0，分类数据快照 `olympiad-kb v2.25.0`；已随本地 `v2.26.0` 更新纳入 manifest）。

- 不修改原始题面、`cases.json`、`research.json`、`identity/problems.json` 或既有 taxonomy。
- 所有标签是 AI 提议（未独立专家审定）；confidence/evidence 是检索线索，不是数学结论。
- 所有同题/等价/重复都是 **候选**，不删除或合并任何 occurrence。

快速查看：

```bash
python wang400-classification/query_classification.py --method 柯西不等式 --structure 循环
python wang400-classification/query_classification.py --problem-type 最佳常数 --method 单位根 --json
python wang400-classification/validate_classification.py
```

主要文件：

- `classification_report.md` — 总报告与关键观察
- `validation_report.md` — 检查结果
- `tag_assignments.json` — 400 题逐题五维标签、原始标签、confidence、evidence、quality_flags
- `taxonomy_proposal.json` — 五维受控词表（117 节点）
- `tag_index.json` — 标签→occurrence 倒排索引
- `tag_merge_log.json` — 合并/别名/拆分决策
- `cross_collection_links.json` — 400→342 候选关联（114 条）
- `bank_similarity_candidates.json` — 400×top-5 本地题库相似题（字符ngram召回）
- `source_provenance.json` — 逐题题源候选（top-5逐条判定；55同题面+20题面差异+120相似待裁决+205未认出）
- `source_candidate_groups.json` — 同题面/差异/相似候选分组
- `source_finding_report.md` — 题源查找报告与拒绝候选
- `duplicate_clusters.json` — 同题/复收录候选簇与不合并的变体
- `issue_register.json` — 题面/定义域/公式问题登记（43 条）
- `research_queue.json` — 14 个研究优先级队列
- `query_tests.json` — 10 个组合查询测试
- `query_classification.py` / `validate_classification.py` — 查询与验证脚本

建议阅读顺序：`classification_report.md` → `validation_report.md` → `duplicate_clusters.json` / `issue_register.json` → `research_queue.json`。
