# Olympiad-KB v2.27.1：v2.27.0 累积增量与本地 review/分类层合并

日期：2026-12-25。产物：v2.27.1。基线：GitHub main 的 v2.25.0（manifest sha256 `598d7ac4384975a95edfcb673a3a37993ef6e7379caca55912e6a6a80a6968c8`，commit `56a9aa84f60c4b432906aacdc803fd539ecafa96`）。

## 合并的两条线

1. `Olympiad-KB-v2.27.0-delta.zip`：以真实 v2.25.0 完整包为基线的累积增量。
   - 包含 v2.26.0 的六道原342题复导与发现档案；
   - 修复 proof_ref、taxonomy raw-tag coverage、tag_themes、三套索引和 discovery 统计；
   - 新增 v2.27.0 四道研究（有限差分 L1 极值、循环二值极值、有限域函数方程、两矩乘积极值），并把讲义直接证明提升到 181、发现档案提升到 184。
   - 目标 manifest sha256：`8e460e0ea8fc9bba26c22dba8f0f7807da591b30f5ae688ad506ce566d1811f6`。
2. 本地未推送的 v2.26.0 + v2.25 review 修订：
   - 数学记录 017/005/008/011/021 的边界与补证、18条 statement_sha256；
   - `proof_versions` 同簇和 `primary_reference` 引用主解查询、`attached_proofs` 统一结构；
   - wang400 SQLite 快照表与动态 meta；
   - `identity.lookup` 的 cross-layer 只读关联和 wang400 hint；
   - 40条解法级 `learning_layers`；
   - 王永喜400题的独立分类层、400×top-5 本地题库相似题、top-5 题源候选与候选分组；
   - SKILL/README v2.26 review 说明与回归测试。

## 冲突处理

- 取 v2.27.0 的 discovery cases/index/taxonomy、lecture25 cases/manifest、lecture-imports manifest、342-research-batch-01/02、v2.26/v2.27 报告、v2.27 测试作为权威修复版；没有用本地旧的 v2.26 discovery 覆盖修复。
- 在 v2.27.0 的 discovery cases 上重新加入本地 review 的 22 条 `learning_layers`（旧22条记录；不改 v2.27 的统计/索引）。
- 保留本地的 `lecture.py`、`identity.py`、`collection_stage.py`、`build_release.py`、`wang400-classification/`、题源/相似题文件和 `tests/test_v227_review_fixes.py`。
- `version.py` → `2.27.1`；根 manifest 重新生成；相关测试中的版本/计数期望同步到合并后的实际值。
- 旧 v2.26.0 的 manifest/count 不再作为当前值；文档中的 v2.26 历史段落保留为历史记录，当前数在 v2.27.1 的数据规模与 README/SKILL 中。

## 合并后的验收数值

- 讲义导入：342 位置 / 38 来源 / 80 问题 / 9 变体 / **直接证明 181**（lecture24 97 + lecture25 84）/ 16 引用主解 / **默认可见 197**（lecture24 104 + lecture25 93）。
- 数学发现：**184** 档案 / **463** 四维操作 / **492** 标签 / **19** 跨题方法 / 3 版本级证明。
- 王永喜暂存层：400 收录 / 18 复导与研究记录 / 43 操作 / 18 复导证明 / 381 pending；独立分类层 19+ 个文件、题源 top-5 候选 55 同题面 + 20 题面差异 + 120 相似待裁决 + 205 unconfirmed。
- 测试：合并后全量 **170 tests OK**（本地 review 新增测试 + v2.26/v2.27 测试）。
- 校验：`kb.py validate --release`、`tools/research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、`wang400-classification/validate_classification.py` 全部 ok。

## 证据边界

v2.27.0 四道新研究及 v2.26 六道均为 AI 独立复导；`independent_expert_review=false`。题源候选是 AI 题面对照，不是官方出处，未写回 `original_source`，未合并 identity；`same_core_different_statement` 与 `related_pending` 均保留待裁决。
