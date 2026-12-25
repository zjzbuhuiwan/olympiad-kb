# Olympiad-KB v2.28.1：v2.28.0 增量与本地 v2.27.1 层合并

日期：2026-12-25。产物：v2.28.1。

## 合并内容

1. **v2.28.0 增量包**（基线为 v2.27.0，manifest sha256 `8e460e0ea8fc9bba26c22dba8f0f7807da591b30f5ae688ad506ce566d1811f6`，目标 manifest sha256 `14e52f6c2d85a26913b357654cc44ea7d17cd8f79ed29324b973b9d2ef0f6ee2`）：
   - 原342题新增4道深度研究：`algebra100.043`、`algebra100.044`、`complex-poly-l6.010`、`complex-poly-l6.011`；
   - 新增4份 AI 复导证明、4份数学发现档案、8条四维数学操作；
   - 更新 lecture25、taxonomy、discovery 三套索引、manifest、报告与专项测试。
2. **本地 v2.27.1**：在 v2.27.0 累积增量上已整合的 v2.25 review 修订、wang400 独立分类层、题源 top-5 候选/分组、相似题候选、SQLite 快照与 lookup 跨层关联继续保留。

## 冲突处理

- 采用 v2.28.0 的 discovery cases、taxonomy、三套索引、discovery/lecture25/lecture-imports manifests、lecture25 cases、342-research-batch-03、`docs/content-review-v228.md` 以及 v2.226/v2.227/v2.228 专项测试。
- 在 v2.28.0 的 discovery cases 上重新加入本地 review 的 22 条 `learning_layers`（合并前 v2.27.1 已存在，v2.28 的 cases 中不含这些字段）；不改变 v2.28 的统计、索引、题面或 proof 内容。
- 保留本地 `src/olympiad_kb/lecture.py`、`identity.py`、`collection_stage.py`、`build_release.py`、`wang400-classification/`、题源/相似题文件与 `tests/test_v227_review_fixes.py`。
- `version.py` 设为 `2.28.1`；README/SKILL 当前统计与测试版本/计数期望同步到 v2.28.1 实际值；根 manifest 重新生成。

## 合并后的验收数值

- 讲义导入：342 位置 / 38 来源 / 80 问题 / 9 变体 / **直接证明 185**（lecture24 97 + lecture25 88）/ 16 引用主解 / **默认可见 201**（lecture24 104 + lecture25 97）。
- 数学发现：**188** 档案 / **471** 四维操作 / **496** 标签 / **19** 跨题方法 / 3 版本级证明。
- 王永喜：400 题暂存层未变；独立分类层、题源 top-5 候选（55 同题面 + 20 题面差异 + 120 相似待裁决 + 205 unconfirmed）与相似题候选保留。
- 测试：全量 **177 tests OK**（含本地 review、v2.26/v2.27/v2.28 测试）。
- 校验：`kb.py validate --release`、`tools/research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、`wang400-classification/validate_classification.py` 全部 ok。

## 边界

v2.28.0 四道新研究及之前 v2.26/v2.27 研究均为 AI 独立复导，`independent_expert_review=false`。题源候选仍是 AI 题面对照候选，不是官方出处；未写回 `original_source`，未合并 identity。
