# 代数不等式专题（research/algebra/inequalities）

来源：用户提供的《数竞史学之代数不等式》资料与《代数不等式校对用稿》。

## 现状（v2.5.0）

并入 v1.6（第 9 章）、v1.7（第 10 章）、v1.8（第 11–12 章）研究增量，以及 v1.9 内容审校（第一批）之后：

- 方法目录：**12 章 115 节**（`catalog/sections.json`）；**115 / 115 节均有研究案例**（`status: representative_case_researched`）。
  - `references` 875 行、737 个唯一出处标签（v2.1 为 879/741；v2.2 审校删去 4 条伪出处碎片）；42 条 v0.6 flagged 标记保留。
- 研究案例：**246 道**（`cases/<id>.json`，一题一文件；`cases/index.json` 只记录顺序）。
  - 推导 **289** 条、操作 **723** 条（全部含四维字段；其中255条 discovery 为 null，非缺失操作）、换元/变换证书 **171** 条。
  - 来源链接 91 条（86 道题），bank aops / shuzhimi；1 条题面冲突显式记录。
- 专题：**87 个**跨题研究 `profiles.json`；增补 **15** 条 `supplements.json`；数学工具（引理）**9** 个 `tools.json`；方法档案 **12** 份 `method-research.json`；类型化方法关系 **25** 条 `method-relations.json`。
- 审校：v1.9 内容审校（第一批）修订 12 案 / 11 条目录 / 89 条 crosswalk；新增 824 行题头索引与 audit 待核清单（`audit/`）。v2.3 内容审校处理 25 处跨节同名（24 案），新增 14 条推导，补齐 72 条旧操作，总操作 723 条均含四维字段（255 条 discovery 为 null）；新增 4 份方法档案与 25 条方法关系。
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
| `coverage.json` | 逐节覆盖统计（出处数、已核题面链接、主档、推导、操作、工具、方法档案、增补、独立审核、学生实证） |
| `method-research.json` | 12 份方法档案（新增1.8/3.12/4.4/7.6）：原理、证明、识别、失败边界、案例引用 |
| `audit/audit-v19.json` | v1.9 审计清单：31 个跨节待核候选、87 个反向题名关联、1 个未决、5 项 not_done |
| `audit/content-review-v21.json` / `docs/content-review-v21.md` | 对 v2.1.0 的完整内容审稿（review JSON + 报告原文） |
| `audit/content-review-v21-followup.json` | 本轮审稿的应用记录：已改项 + 25 条 cross-section 待审候选（不自动当成同题） |
| `audit/body-headings-v19.json` | 824 行题头索引（115 节；状态：same_section_case_label 269 / unmatched 511 / cross_section_candidate_only 31 / same_section_supplement 13） |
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
python3 kb.py research methods --section 8.7   # v1.9 方法档案
python3 kb.py research audit                    # v1.9 审计清单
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
- 只有 `crosswalk/aops-statement-matches-v06.json` 与 `checked_links`（91 条，`statement_match` 注明 AI 题面核对，非官方来源核验）做过题面核对。
- `math_review` 全为 AI 自检/未独立审核；`teaching_review` 是 `hypothesis_only`；`student_evidence` 不存在。
- `application_level` 指操作的认知层次假设，不是难度测量。
- 历史索引只是**未核验候选**。
- `tools.json` 中的数学工具是 AI 推导的研究引理（不是评分规则或官方结论）。

当前审校：`audit/audit-v23.json` 与 `audit/body-headings-v23.json`；v19 为历史定位快照。`method-relations.json` 仅含25条经本轮明确分类的关系；其余章节归属不推定直接应用。