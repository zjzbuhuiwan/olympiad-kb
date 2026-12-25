# Olympiad-KB v2.19 架构

## 1. 一句话

**原始资料一份、研究成果按专题累积、派生索引自动重建、调用程序统一入口、版本由 Git 管理。**

## 2. 分层

```
┌────────────────────────────────────────────────────────────┐
│ skills/olympiad-kb/SKILL.md   轻量 Agent 入口（不含数据）   │
├────────────────────────────────────────────────────────────┤
│ src/olympiad_kb/             统一只读查询程序               │
│   kb.py (根目录 launcher) → problems / ratings / teaching /│
│   inequality / research / search / validate / stats         │
├────────────────────────────────────────────────────────────┤
│ research/                     专题研究（当前：algebra/inequalities）│
│ knowledge/                    通用数学知识节点               │
│ pedagogy/                     教学层：问题/解法/操作/证据      │
├────────────────────────────────────────────────────────────┤
│ sources/                      原始数据库 + 文献（只读、一份） │
└────────────────────────────────────────────────────────────┘
                   ▲                        │
          tools/*.py 构建              manifest.json 指纹
```

- **sources** 是事实来源（只读）。不做人工改写。
- **knowledge / pedagogy / research** 是有来源标注的研究成果。
- **src** 只读这些数据，不写入；唯一可写目录是 `build/`（派生数据，gitignore）。
- **manifest.json** 记录版本、计数与全文件 SHA-256；`kb.py validate` 负责校验。

## 3. 目录与数据合同

### 3.1 `sources/`

| 文件 | 说明 |
|---|---|
| `manifest.json` | 数据库与文献的 sha256、bytes、角色；`databases[]` + `literature[]` |
| `databases/aops.db` | AoPS 原始题库（19,477 条），无评分字段 |
| `databases/shuzhimi.db` | 数之谜原始题库（3,321 条），含 raw/calibrated/difficulty |
| `literature/*.pdf` | 6 份《数竞史学》系列/校对稿 + 《目录（数竞题史）》共 7 份 |
| `catalog/source_catalog.json` | 文献的领域、角色、页数、章节数等元数据（package_path 指向 literature/） |

原始数据库表名 `questions`。`bank` 取值：`aops` 或 `数之谜`（历史别名 `shuzhimi` 在 CLI 选项中使用）。

### 3.2 `knowledge/nodes.json` — 35 个知识节点

字段：`id`（如 `A.amgm`、`G.circle`）、`domain`（algebra/geometry/number_theory/combinatorics）、`name`、`aliases[]`、`prerequisites[]`（知识 id）、`definition`、`practice`、`diagnostic`、`annotation_origin`（`ai_teaching_hypothesis`）、`student_evidence`（`none`）、`review`（`pending_human`）、`operation_evidence_ids[]`、`coverage_status`、`related[]`、`construction_basis`，可选 `parent` / `broader_term`。

先修关系是**教学假设的先修链**，不是普适数学必要条件。

### 3.3 `pedagogy/` — 教学层（v0.6 继承）

| 文件 | 记录 | 主键与关系 |
|---|---:|---|
| `problems.json` | 39 | `id`（如 IMO2012P2）→ `source_id`、`source_kind`、`statement_evidence`、`structures` |
| `solutions.json` | 48 | `id` → `problem_id`、`methods[]`（知识 id）、`prerequisites[]`、`proof`、`tradeoff`、`alternatives`、`math_review`、`teaching_review` |
| `operations.json` | 82 | `id` → `solution_id`、`knowledge_id`、`application_level`（basic/fluent/strategic/constructive）、`role`（routine/support/breakthrough）、`cue`、`action`、`obstacle`、`scaffold`、`dimensions` |
| `evidence.json` | — | `references` / `examples` / `equivalent_statements`（评分与词面证据，保留原文） |

原 v0.6 的 `data/*.json` 与 `scripts/evidence.json` 原样保留，只改路径。**
教学层与原始题库的关联通过 `source_id`（如 `加试:1025`）双键核对；评分不复制进教学层，查询时从评分索引/原库读取。

### 3.4 `research/algebra/inequalities/` — 代数不等式专题

| 路径 | 内容 |
|---|---|
| `catalog/sections.json` | **115 节合并目录**（12 章）。`id`、`chapter_id`、`chapter_title`、`title`、`summary`、`summary_status`、`summary_pdf_pages`、`summary_kind`、`taxonomy_status`、`source{term,document,version,pdf_page,printed_page,earlier_edition_*}`、`status`、`research_case_ids[]`、`supplementary_case_ids[]`、`supplement_ids[]`、`tool_ids[]`、`references[]`、`reference_count`、`flagged_problem_refs[]`；4 节另有 `summary_v06`（保留 v0.6 旧文本） |
| `cases/<id>.json` | **一题一文件**（246 份）：`id`、`title`、`sections[]`、`source`、`statement`、`equality`、`discovery`、`boundary`、`application_level`、`application_level_scope`、`annotation_status`、`mathematical_review`、`teaching_review`、`teaching_evidence_status`、`solutions[]`、`operations[]`、`database_links[]` |
| `cases/index.json` | `{"count":246,"ids":[...]}`，仅记录顺序；不含数据内容 |
| `profiles.json` | 87 个跨题研究专题：`id`、`name`、`tool`、`case_ids[]`、`research_insight`、`boundary`、`evidence_status` |
| `supplements.json` | 15 条增补：`id`、`case_id`、`section`、`type`、`source`、`mechanism`、`proof`、`comparison`、`review` |
| `crosswalk/source-labels.json` | 735 条出处标签索引（v1.5 起；v1.6 更新，v1.7/v1.8 追加；checked_links 89） |
| `crosswalk/reference-crosswalk-v06.json` | v0.6 的 711 条出处-小节映射（match_status: unique/ambiguous/no_exact） |
| `crosswalk/aops-statement-matches-v06.json` | v0.6 的 1 条逐字核对过的 AoPS 匹配 |
| `history/pages.json`、`history/index-candidates.json` | 55 页 / 927 条**未核验**历史索引候选 |
| `reviews/statement-conflicts.json` | 题面冲突 1 条（显式标记，不参与已核链接） |
| `reviews/proof-research-pilot.json` | 3 个证明依赖试点（研究用，不是评分规则） |
| `reviews/v12…v18-source-notes.json` | v1.2–v1.8 来源订正/边界澄清记录 |
| `report.md` | v1.6 完整研究报告（截至第 9 章） |
| `tools.json` | 9 个数学工具/引理（`inequality.v17/v18.tool.*`；不计历史题） |
| `coverage.json` | 逐节覆盖统计（115 节；见 `docs/coverage.md`） |

**合并目录的规则**（相对 v0.6 + v1.5 两份）：

- `summary` 取 v1.5 的 `source_summary`（更完整）；若与 v0.6 `summary` 不同，保留 `summary_v06`（4 节）。
- `source` 字段来自 v0.6：`term`、`document`、`version`、`pdf_page`、`printed_page`、`earlier_edition_pdf_page`、`earlier_edition_match`。
- `references` 是并集（v2.2 审校删去 4 条伪出处后为 875 行、737 个唯一 label；v2.1 为 879/741）：`label`、`status`（v0.6 的 `listed_unverified` / `needs_verification`，仅 v1.5 有则 `source_label_only`）、`pdf_page`、`candidate_case_ids[]`（v1.5 候选）。
- `research_case_ids`、`status`、`supplement_ids` 来自 v1.5；`flagged_problem_refs`、`summary_kind`、`taxonomy_status` 来自 v0.6。

### 3.5 派生数据 `build/`（不入库）

| 产物 | 构建 | 记录 | 断言 |
|---|---|---|---:|
| `build/problems.sqlite` | `python3 tools/build_database.py` | 22,798 | bank/solution_state 与 v0.6 相同 |
| `build/ratings.jsonl` | `python3 tools/build_ratings.py` | 3,321 | 与 v0.6 ratings.jsonl 同集合同顺序 |

`build/` 在 `.gitignore` 中；`tools/update_manifest.py` 排除它。删除 `build/` 不影响 `validate`。

### 3.6 `src/olympiad_kb/`

| 模块 | 来源 | 作用 |
|---|---|---|
| `paths.py` | 新 | 所有路径的唯一来源（不依赖 CWD） |
| `store.py` | 新 | 只读 JSON 加载器（cases 由 index 顺序拼装） |
| `problem_bank.py` | v0.6 `kb.py` | 全库检索 / 取题 / 相似 / scope_evidence / catalog |
| `ratings.py` | v0.6 `ratings.py` | 评分查询（build/ratings.jsonl → 回退源 DB） |
| `teaching.py` | v0.6 `teaching.py` | 教学层 search/profile/get/compare/ladder/audit_db/validate |
| `inequality.py` | v0.6 `inequality.py` | 115 节目录的旧接口 + 出处映射 |
| `identity.py` | 新（v2.1） | 题目身份联查 lookup |
| `coverage.py` | 新（v2.1） | 覆盖率报告 |
| `research.py` | v1.5 `inequality_research.py` | 研究档案全部子命令（discover/case/…/verify-db） |
| `unified.py` | 新（v2.1 重写） | 跨板块一元检索：identity/知识/教学/方法小节/研究案例/工具/增补/题库 |
| `validate.py` | 新（v2.1 拆分） | `validate`（dev 结构）与 `validate --release`（counts+指纹） |
| `cli.py` | 新 | 统一命令行入口 |

## 4. 统一 CLI

```bash
python3 kb.py --help
python3 kb.py problems --help
python3 kb.py research --help
```

| 组 | 说明 | 例子 |
|---|---|---|
| `problems` | 题库只读查询（v0.6 kb.py 全套） | `problems search-problems --question "xyz=1"` |
| `ratings` | 数之谜评分精确查询（原 ratings.py） | `ratings 高联2024AP1` |
| `teaching` | 教学层查询（v0.6 teaching.py） | `teaching search --method 均值不等式` |
| `inequality` | 115 节目录 + 出处映射（v0.6 inequality.py） | `inequality section 1.1` |
| `lookup` | 跨模块题目身份联查（新） | `lookup 加试:1025`、`lookup "IMO 2012 P2" --full` |
| `coverage` | 逐节覆盖率/缺口统计（新） | `coverage --section 8.7` |
| `research` | 不等式研究全套（v1.5 inequality_research.py） | `research case ineq.v15.korea2014p7` |
| `search` | 跨板块统一检索（新） | `search "柯西" --limit 5` |
| `validate` | dev 结构 / release counts+指纹 | `validate`、`validate --release` |
| `stats` | 规模统计 | `stats` |

旧环境变量 `OLYMPIAD_DB` 仍被尊重（指向自建 sqlite）；`OLYMPIAD_KB_BUILD` 可覆盖 `build/` 位置。

## 5. 稳定 ID 约定

- 知识：`A.*`（代数）、`G.*`（几何）、`N.*`（数论）、`C.*`（组合）。
- 教学题目：`IMO2012P2` 这类；解法 `<题目>.<方法>`；操作 `op.*`。
- 不等式研究案例：`ineq.v1.*` … `ineq.v15.*`（含创建版本号）；解法 `<case-id>.s1`；操作 `<case-id>.op1`。
- 方法小节：`1.1` … `12.x`（115 个）。
- 出处映射标签保持来源文本原样（大小写、空格敏感）。

## 6. 证据层级（不得混用）

1. **来源事实**：原始题库题面/解答（未审核）、来源 PDF。
2. **数学结论**：研究记录中的证明/推导（`math_review` 标注 AI 自检或待审）。
3. **教学假设**：`application_level`、`role`、`teaching_review`（student_evidence=none 时只是假设）。
4. **真实学习证据**：目前没有。
5. **审核状态**：`public_statement_checked`、`statement_text_checked`、`listed_unverified`、`source_label_only`、`pending_human`、`human_approved`（两者不可互换）。

## 7. 扩展方式

- 新案例：在 `cases/` 添加 `<新 id>.json`，在 `cases/index.json` 的 `ids` 末尾追加；在 `catalog/sections.json` 对相应小节的 `research_case_ids` 追加。
- 新知识/教学记录：追加到 `knowledge/nodes.json` 或 `pedagogy/*.json`，保证引用成立。
- 新数据域：在 `research/<domain>/<topic>/` 下按相同结构新建，并在 `research/README.md` 与 `docs/architecture.md` 登记。
- 每次修改后：`python3 tools/update_manifest.py` → `python3 kb.py validate` → 测试。


## 8. v2.1.0 增量（研究 v1.6–v1.8 + 检索增强）

- 研究数据：并入 v1.6（第 9 章，+28 案）、v1.7（第 10 章，+22 案）、v1.8（第 11–12 章，+44 案）。
  总计 246 案 / 271 推导 / 702 操作 / 624 详细标注 / 167 变换证书 / 87 专题 / 9 工具 / 15 增补；
  方法小节 **115/115 有研究案例**。
- `catalog/sections.json` 新增可选字段 `tool_ids[]`、`supplementary_case_ids[]`，`supplement_ids[]` 覆盖 15 条增补；
  `solution` 可带 `operation_ids`、`mechanism`、`strategy_group`、`transformation_certificate` 等 v1.7/v1.8 字段（原样保留）。
- `identity/problems.json`（`tools/build_identity.py` 生成）：以教学 `source_id` 与研究 `database_links` 为显式关联，另以规范化标题匹配为候选证据。
  283 个身份簇：39 教学、246 研究、96 有题库记录；跨模块已关联 2 簇（`IMO2012P2`、`CMO2011P1`）。不替代各模块 ID。
  `python3 kb.py lookup <id|source_id|标题>` 联查；`--full` 展开。
- `unified.search`：新增 `identity`、`teaching`（题/解/操作）、`research_tools`、`supplements` 分组；
  题库同时按 `question` 与 `source` 检索并合并；修复 `--limit 40` 被底层 30 条上限截断（自动分页）。
- `coverage.json`（`tools/build_coverage.py`）：逐节统计见上；`coverage --section/--chapter`。
- 校验：`validate` 默认 dev（ID 唯一/引用/结构）；`validate --release` 加 manifest counts、全文件 SHA-256、source 指纹。
  不再有硬编码的 EXPECTED_COUNTS；数量由 `manifest.json` 的 counts 统一管理。
- `tools/build_release.py` + `.github/workflows/release.yml`：tag 触发后自动生成
  `Olympiad-KB-v<version>-offline.zip`（含根 SKILL.md，离线可用）、`Olympiad-KB-v<version>.sqlite`（结构化快照）与 `SHA256SUMS.txt` 并上传 Release。
- 验收：v1.6 的 180 案/201 推导/541 操作、v1.7 的 22/24/61/8专题/3工具、v1.8 的 44/46/100/18专题/6工具，合并后
  246/271/702/87/9/15 全部一致；115/115 节已覆盖；`kb.py validate --release` 与 40+ 测试通过。


## 9. v2.2.0 增量（v1.9 内容审校 第一批）

- 修订 12 份案例（`cases-updates.json` 全量替换；after-canonical-sha256 匹配）、11 条方法目录、89 条 crosswalk；改动前 sha256 与 v2.1.0 数据一致。
- 计数：推导 275、操作 709、详细标注 637、变换证书 171；database_links 91 条（86 案）；crosswalk 的 `checked_links_total` 仍为 89。
- 新增 `method-research.json`：8 个方法档案（3.7 加权均值、3.9 范数比较、3.10 闵可夫斯基、3.11 奥采尔、5.10 部分和平方核、7.2 根的位置比较、8.7 循环分式恒等式、8.9 三元交错多项式）。
  sections 新增 `method_research_ids[]`；`research section <id>` 返回 `methods`；`research methods [--section]` / `research method <id>`。
- 新增 `audit/`：`audit-v19.json`（`body_heading_count` 824、`pending_cross_section` 31、`reverse_label_only_added` 87、`unresolved_reverse_case_ids` 1、`heading_status_counts`）、`body-headings-v19.json`（824 行）。
- CLI：`research methods` / `research method` / `research audit`；`research stats` 新增 `methods` / `body_headings` / `pending_cross_section`，`solutions` 275、`operations` 709、`detailed_operations` 637、`bank_links` 91、`linked_cases` 86。
- coverage 重新生成：新增 `method_research_count` 与 totals.methods；`statement_checked_links` 随 crosswalk 更新。
- 未变的边界：`math_review` 仍为 AI 自检/未独立审核；学生实证 0；31 个 cross-section 候选未核验；audit 的 5 项 not_done 仍公开列出。


## 10. v2.2.0 的 v2.1 内容审稿应用

依据 `Olympiad-KB-v2.1-content-review.json` 与 `Olympiad-KB-v2.1-content-audit.md`（原文存档在 `audit/content-review-v21.json`、`docs/content-review-v21.md`）：

- 6 条 summary 改为 review `proposed` 文本（5.10、7.2、8.7、8.9、3.6、3.10）；v1.9 的旧文本保存在 `summary_v19_audited`；`prior_extracted_summary` 保留更早抽取摘要。3.6 的 `summary_status` 改为 AI 修订。
- `ineq.v16.polish1999.op1` 的 `mathematical_content` 与 4 维 operation 字段改为 review 公式：整数 L≤u,v≤U 时 `|u−v|=Σ_{t=L}^{U−1}|1_{u>t}−1_{v>t}|`。
- 删除 4 条非题名碎片（3.6 `i ≥(P4`、7.7 长句、9.10 `OPn 是单位向量…`、10.2 `j=1 xj = P1981`）的 section references，并重算 `reference_count`：879→875、唯一 label 741→737。
- 10 条 crosswalk 状态改为 `case_statement_links_checked`（如 USAMO 2009 P4、CMO 2023 P4、IMOSL 2021 A5）。
- 88 条主档反向 `case_ids` 已补入 crosswalk（87 条同名标签；1 条异名 `ineq.v15.me2017` → `Middle European 2017 Team 2`，section 8.8）。
- 28 条 cross-section 同名候选：v1.9 已将 3 条（1.3、3.5 高联2005P2；2.6 USAMO2017P6）列入主档；其余 25 条在 `audit/content-review-v21-followup.json` 中记为 `pending`，**不自动当作同题**。
- 6 条 `section_cases_without_same_local_heading` 原样记录在 followup。
- `audit-v19.json` 的 `not_done` 仍然保留：独立数学审核 0、学生实证 0、72 个旧简略操作缺四维；本次不对证明作独立认证。


## 11. v2.5.0 增量（v2.3 审校 + v2.4/v2.5 讲义导入）

### v2.3.0 内容审校
- 25 处跨节同名（24 案）由 AI 复导；推导 275→289、操作 709→723；723 条操作均有 four_dimensions（其中 468 条四维全非空，255 条 discovery 为 null）；方法档案 8→12，新增 `method-relations.json` 25 条关系；`audit/audit-v23.json`、`audit/body-headings-v23.json`（824 条：299 同节主档 / 25 跨节已处理 / 13 增补 / 511 未匹配）；`docs/content-review-v23.md`。
- `tools/build_release.py` 的 SQLite 快照导出 `inequality_methods`、`inequality_method_relations`、`body_headings`、`inequality_crosswalk`、`inequality_audit`；新增 `scripts/kb.py` 离线兼容入口；`tests/test_v23.py`。

### 讲义导入候选（research/lecture-imports）
- 两批独立导入：`lecture24`（209 案 / 18 来源 / 25 问题 / 12 `approved_proofs` 可见）与 `lecture25`（133 题号位置 / 20 来源 / 21 问题 / 8 variants / 9 `reviewed_ai` 可见）；合计 342 题号位置 / 38 来源 / 46 问题 / 8 变式 / 21 默认可见 AI 复导证明。
- 数据布局：`lecture24|lecture25/{data,sources,text,manifest.json,audit.md}`；`IMPORT_POLICY.md`、合并 `manifest.json`、`README.md`；原包派生 SQLite 与旧 kb.py 不入库。
- 统一 CLI：`kb.py lecture stats|verify|list|search|case|review|variants`；默认门控 lecture24=`approved_proofs` 非空、lecture25=`reviewed_ai`，`--research` 才显示 pending/false_original/missing_statement/replacement_candidate；`kb.py search` 新增 `lecture_imports` 组。
- SQLite 快照新增 `lecture_cases`、`lecture_sources`、`lecture_issues`、`lecture_variants` 四表，并保留原始 JSON 记录。
- Release 工作流在每个 `v*` tag 的 Release 同时上传带版本号和固定名称 `Olympiad-KB-latest-offline.zip` / `Olympiad-KB-latest.sqlite` / `SHA256SUMS-latest.txt` 的最新完整离线包别名。
- `validate.collect_counts()` 新增 `lecture_import_cases` 342、`lecture_import_sources` 38、`lecture_import_issues` 46、`lecture_import_variants` 8、`lecture_import_trusted_proofs` 21；`lecture.verify()` 校验来源 SHA-256、id 唯一、v2.5 页/行文本指纹。
- 边界：342 是导入题号位置，不是跨库去重后的净新增题数；不按编号/关键词合并；`reviewed_ai`/`approved_proofs` 非独立专家认证；旧主档不被 candidate 覆盖。


## 12. v2.12.0 自主研究推进（2026-12-25，用户睡眠期间）

- 数学发现层：`lecture-imports/discovery` records 23→76（75 occurrences / 75 canonical）、operations 50→201、tags 88→279、method_profiles 5→13；53 个新记录覆盖不等式（140/142/199/190/206/094）、函数方程（004/024/031/036）、多项式与复数（045/085/091/complex-poly-l6.012）。新增 8 个跨题方法：equality-config-weight、convex-endpoint-chord、normalization-iteration、zero-set-injectivity、centering-moments、root-rigidity、cyclic-quadratic-extreme、extremal-limit-constant。另含 batch4：141/145/197/198/187/202/213/218/220/035/039/088；batch5：065/072/078/082/025/032/143/144/146/203/092/complex-poly-l6.008。
- 核心不等式方法：`method-research.json` 12→20；新增第一轮 4.1 切线法、2.4 配权柯西、5.2 阿贝尔变换、3.5 Schur，第二轮 2.1 平方分子、4.2 截线法、5.9 舒尔差分、9.7 示性函数；`method-relations.json` 25→52（新增 27 条 `direct_application`，均有 solution_id）。catalog `method_research_ids` 覆盖 20 节。
- 工程：新 `proof_available`（primary_reference 递归/主档引用）使默认 `lecture list/search` 149→165；`unified.search` lecture_imports.total 改真总数；新增 `lecture source|page|text|proof-versions`；题集简称 lookup（易湃83 等）；`lecture.verify`/ratings 的 sqlite 连接用 contextlib.closing；`validate.collect_counts` 新增 `lecture_discovery_*`。
- 测试 88 项通过；`validate --release` ok；manifest 500 文件；全部新增研究 `independent_expert_review=false`，`discovery_status=AI reconstructed rationale; not historical attribution`。


## 13. v2.13.0 续作（2026-12-25）

- discovery：records 76→90（89 occurrences / 89 canonical）、operations 201→239、tags 279→329（+14 records / +38 ops / +50 tags）。batch6：functional.001/006/015/018、algebra100.007/021/022/025/036/039、basic-ineq.204/205/211/215。
- 核心方法：method-research 20→24；新增 1.1 补项拆项与配权 AM–GM、5.1 拉格朗日恒等式与成对差平方、11.8 奇圈交替破缺与删元配对、12.5 部分和的离散裂项：单调核与立方差分；method-relations 52→65（13 条 direct_application 带 solution_id）；catalog 覆盖 24 节。
- 校验：validate --release 2.13.0 ok（manifest 501 文件）；research_lecture verify 90 records；88 tests OK。
- 报告：docs/content-review-v213.md。


## 14. v2.14.0 续作（2026-12-25）

- discovery：records 90→104、operations 239→275、tags 329→377（+14 records / +36 ops / +48 tags）。batch7：algebra100.005/006/009/040/073、functional.002/023/038、polynomial.042/051/054、basic-ineq.164/201、lingyu-ineq.085。
- 核心方法：method-research 24→28；新增 4.5 依符号调整权重、6.2 切断归纳法、11.4 离散介值法、7.5 合并变量；method-relations 65→78；catalog 覆盖28节。
- validate --release 2.14.0 ok（manifest 501 文件）；research_lecture verify 104 records；88 tests OK。


## 15. v2.15.0 续作（2026-12-25）

- discovery：records 104→118、operations 275→309、tags 377→422（+14 records / +34 ops / +45 tags）。batch8：algebra100.054/059/064、functional.013/037、polynomial.048、inequality_training.132/191、complex61_80.061、basic-ineq.161/163/165、complex-poly-l6.003、lingyu-ineq.080。
- 核心方法：method-research 28→32；新增 3.2 排序不等式与逆序交换、5.7 配方法、6.1 只去证明最简命题、9.1 平方消去绝对值；method-relations 78→90；catalog 覆盖32节。
- validate --release 2.15.0 ok（manifest 502 文件）；research_lecture verify 118 records；88 tests OK。


## 16. v2.16.0 续作（2026-12-25）

- discovery：records 118→132、operations 309→341、tags 422→464（+14 records / +32 ops / +42 tags）。batch9：basic-ineq.167/171/174/176/181/188/208/219、complex-poly-l6.002/009、lingyu-ineq.092、yipai-algebra.081/082/089。
- 核心方法：method-research 32→36；新增 4.3 系数统一、7.1 缺元求导法、7.4 整体平移与降维、11.1 离散型组合极值；method-relations 90→108；catalog 覆盖36节。
- validate --release 2.16.0 ok（manifest 503 文件）；research_lecture verify 132 records；88 tests OK。


## 17. v2.17.0 标签治理与调用链（2026-12-25）

- 标签：保留 raw 464；canonical 371（23 个合并节点吸收119标签，净省93）；主题16覆盖全部371 canonical与132记录（440 record-theme pairs，每主题14–53条记录）。
- 新文件：discovery/taxonomy.json、canonical-tag-index.json、tag-theme-index.json；档案新增 canonical_tags/tag_themes。
- research_lecture CLI：verify 校验 taxonomy；新增 tag-info/theme/taxonomy；tag 支持别名。unified.search 新增 discovery_records/discovery_methods/discovery_tags。
- 修复：根 SKILL 同步与 build_release 自动使用规范 skill；proof_versions 读 variants（37/42）；038 boundary；073 draft；054 U+0008。
- validate 2.17.0 ok（manifest 509 files expected）；research_lecture verify ok；97 tests OK。


## 18-19. v2.18.0 → v2.19.0 标签工程 Stage1–Stage2（2026-12-25，本地两轮合并一个发布）

- Stage1：新增 operation-taxonomy/operation-tags/operation-type-index/operation-theme-index；723 条 core operations 全部归入22个受控操作类型（1585 type annotations, avg2.19）；prerequisite 540 raw→513 canonical。原 case operation 文本不改（overlay）。
- Stage2：新增 cross-layer-links.json；7 对 same_problem（文本确认同题）+2 对 related_mechanism（明确非同题）；9 lecture discovery id /9 core case id。方法：归一化题面 bigram Jaccard/SequenceMatcher+人工读题面。
- v2.18.0 为本地阶段，不单独 tag/release；最终发布 v2.19.0。validate --release ok；104 tests OK。
