# 代数不等式专题（research/algebra/inequalities）

来源：用户提供的《数竞史学之代数不等式》资料与《代数不等式校对用稿》。

## 现状（v2.0.0）

- 方法目录：**12 章 115 节**（`catalog/sections.json`；v0.6 来源字段 + v1.5 研究字段合并）。
  - 72 / 115 节已有代表题 `research_case_ids`。
  - `references` 共 879 行、741 个唯一出处标签；42 条 v0.6 flagged 标记保留。
- 研究案例：**152 道**（`cases/<id>.json`，一题一文件；`cases/index.json` 只记录顺序）。
  - 推导 170 条、操作 465 条（其中 387 条含详细数学标注）、换元/变换证书 66 条。
  - 来源链接：64 条（59 道题），bank aops / shuzhimi；有 1 条题面冲突显式记录。
- 专题：**52 个**跨题研究 `profiles.json`；增补 3 条 `supplements.json`。
- 审核/试点：`reviews/`（证明依赖试点 3 条；来源订正 v1.2–v1.5；statement-conflicts 1 条）。
- 历史：`history/`（55 页、927 条未核验索引候选）。
- 完整研究报告：`report.md`（v1.5 原文，266 KB）。

## 目录

| 路径 | 内容 |
|---|---|
| `catalog/sections.json` | 合并后的 115 节：来源信息、摘要、研究案例 ID、`references[]` |
| `cases/<id>.json` | 一题一文件；`id`、`title`、`sections`、`statement`、`solutions[]`、`operations[]`、`database_links[]` 等 |
| `cases/index.json` | `{"count": 152, "ids": [...]}`（仅顺序） |
| `profiles.json` | 跨题专题（id、name、tool、case_ids、research_insight、boundary） |
| `supplements.json` | 旧题增补（不重复计题） |
| `crosswalk/source-labels-v15.json` | v1.5 的 735 条出处标签索引 |
| `crosswalk/reference-crosswalk-v06.json` | v0.6 的 711 条出处-小节映射 |
| `crosswalk/aops-statement-matches-v06.json` | v0.6 的 1 条逐字核对过的 AoPS 匹配 |
| `reviews/` | 审核/勘误/冲突/证明依赖试点/来源订正 |
| `history/` | 历史索引候选（`index-candidates.json` 927 条 + `pages.json` 55 页） |
| `report.md` | v1.5 完整研究报告 |

## 查询

```bash
python3 kb.py research stats
python3 kb.py research catalog --chapter 1
python3 kb.py research section 1.1
python3 kb.py research case ineq.v15.korea2014p7
python3 kb.py research discover "柯西" --limit 5
python3 kb.py research search 柯西 --limit 5
python3 kb.py research profile 柯西
python3 kb.py research transformation ineq.v15.usamo2018p1
python3 kb.py research supplements --section 8.5
python3 kb.py research proof-research ineq.v14.cmo2017p6
python3 kb.py research history 二次方程 --limit 5
python3 kb.py research crosswalk "IMO 2012 P2"
python3 kb.py research bank-read aops:20260823205341805760_8427 --bank aops
python3 kb.py research verify-db --bank aops
python3 kb.py inequality catalog          # v0.6 风格目录视图
python3 kb.py inequality section 1.1      # 含 v0.6 crosswalk 状态
```

## 边界（请勿超读）

- `references` 中 `listed_unverified` / `needs_verification` / `source_label_only` 都是**来源标签**，不是逐字核对过的题面；`candidate_case_ids` 是候选。
- 只有 `crosswalk/aops-statement-matches-v06.json` 的 1 条与个别 `checked_links`（`statement_match`）做过题面核对。
- `math_review`、`teaching_review`、`annotation_status` 保留原状态；AI 推导不是官方解答；`student_evidence` 不存在。
- `application_level` 指操作的认知层次假设，不是难度测量。
- 历史索引只是**未核验候选**。
- `source` 字段的 `pdf_pages` / `printed_pages` 指向《代数不等式校对用稿》，每节 `summary_pdf_pages` 记录摘要来源页。
