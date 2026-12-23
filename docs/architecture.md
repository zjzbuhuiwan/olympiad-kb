# Olympiad-KB v2.1 架构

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
- `references` 是并集（879 行、741 个唯一 label）：`label`、`status`（v0.6 的 `listed_unverified` / `needs_verification`，仅 v1.5 有则 `source_label_only`）、`pdf_page`、`candidate_case_ids[]`（v1.5 候选）。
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
