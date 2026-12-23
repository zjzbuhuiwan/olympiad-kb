# 代数不等式专题（research/algebra/inequalities）

来源：用户提供的《数竞史学之代数不等式》资料与《代数不等式校对用稿》。

## 现状（v2.1.0）

并入 v1.6（第 9 章）、v1.7（第 10 章）、v1.8（第 11–12 章）研究增量之后：

- 方法目录：**12 章 115 节**（`catalog/sections.json`）；**115 / 115 节均有研究案例**（`status: representative_case_researched`）。
  - `references` 879 行、741 个唯一出处标签；42 条 v0.6 flagged 标记保留。
- 研究案例：**246 道**（`cases/<id>.json`，一题一文件；`cases/index.json` 只记录顺序）。
  - 推导 **271** 条、操作 **702** 条（其中 **624** 条含详细数学标注）、换元/变换证书 **167** 条。
  - 来源链接 89 条（84 道题），bank aops / shuzhimi；1 条题面冲突显式记录。
- 专题：**87 个**跨题研究 `profiles.json`；增补 **15** 条 `supplements.json`；数学工具（引理）**9** 个 `tools.json`。
- 审核/试点：`reviews/`（证明依赖试点 3 条；来源订正 v1.2–v1.8；statement-conflicts 1 条）。
- 历史：`history/`（55 页、927 条未核验索引候选）。
- 覆盖率：`coverage.json`（逐节统计 + `docs/coverage.md`）。
- 完整研究报告：`report.md`（v1.6，截至第 9 章；v1.7/v1.8 的增量见原文与 cases）。

> 数学审核状态：`math_review` 目前全为 AI 自检/未独立审核；`teaching_review` 全为 `hypothesis_only`；没有学生实证（详见 coverage.json：独立数学审核 0、学生实证 0）。

## 目录

| 路径 | 内容 |
|---|---|
| `catalog/sections.json` | 合并后的 115 节：来源信息、摘要、研究案例 ID `research_case_ids`、补充案例 `supplementary_case_ids`、`supplement_ids`、`tool_ids`、`references[]` |
| `cases/<id>.json` | 一题一文件：`id`、`title`、`sections`、`statement`、`solutions[]`、`operations[]`、`database_links[]` 等 |
| `cases/index.json` | `{"count": 246, "ids": [...]}`（仅顺序） |
| `profiles.json` | 87 个跨题专题（id、name、tool、case_ids、research_insight、boundary） |
| `tools.json` | 9 个数学工具/引理（id、title、kind、sections、statement、proof、case_ids、review） |
| `supplements.json` | 15 条增补（旧题增补、跨章节关联、推广；不重复计题） |
| `coverage.json` | 逐节覆盖统计（出处数、已核题面链接、主档、推导、操作、工具、增补、独立审核、学生实证） |
| `crosswalk/source-labels.json` | 735 条出处标签索引（v1.5 起点 + v1.6 更新 + v1.7/v1.8 追加；checked_links 89） |
| `crosswalk/reference-crosswalk-v06.json` | v0.6 的 711 条出处-小节映射 |
| `crosswalk/aops-statement-matches-v06.json` | v0.6 的 1 条逐字核对过的 AoPS 匹配 |
| `reviews/` | 审核/勘误/冲突/证明依赖试点/来源订正（v12–v18） |
| `history/` | 历史索引候选（`index-candidates.json` 927 条 + `pages.json` 55 页） |
| `report.md` | v1.6 完整研究报告（v1.7/v1.8 章节增量未并入此文件） |

## 查询

```bash
python3 kb.py research stats
python3 kb.py research catalog --chapter 10
python3 kb.py research section 10.7        # 主档 + 相关增补 + 工具一次返回
python3 kb.py research case ineq.v18.korea2014p7
python3 kb.py research discover "柯西" --limit 5
python3 kb.py research tools --section 10.7
python3 kb.py research tool ineq.v17.tool.hf
python3 kb.py research supplements --section 9.5
python3 kb.py research proof-research ineq.v14.cmo2017p6
python3 kb.py research history 二次方程 --limit 5
python3 kb.py research crosswalk "IMO 2012 P2"
python3 kb.py research bank-read aops:20260823205341805760_8427 --bank aops
python3 kb.py research verify-db --bank aops
python3 kb.py inequality section 1.1       # v0.6 风格目录视图（含 crosswalk 状态）
python3 kb.py coverage --section 10.7       # 单节覆盖率
python3 kb.py lookup 加试:1025              # 跨模块身份联查
```

## 边界（请勿超读）

- `references` 中 `listed_unverified` / `needs_verification` / `source_label_only` 都是**来源标签**，不是逐字核对过的题面；`candidate_case_ids` 是候选。
- 只有 `crosswalk/aops-statement-matches-v06.json` 与 `checked_links`（89 条，`statement_match` 注明 AI 题面核对，非官方来源核验）做过题面核对。
- `math_review` 全为 AI 自检/未独立审核；`teaching_review` 是 `hypothesis_only`；`student_evidence` 不存在。
- `application_level` 指操作的认知层次假设，不是难度测量。
- 历史索引只是**未核验候选**。
- `tools.json` 中的数学工具是 AI 推导的研究引理（不是评分规则或官方结论）。
