> 说明（2026-12-24）：本文是 **v2.0.0 重构当时**的四阶段记录。之后的 v2.1.0 已并入研究 v1.6–v1.8 并增强检索，见 README / CHANGELOG / docs/architecture.md §8 / docs/coverage.md。

# Olympiad-KB v2.0 重构记录（四阶段）

日期：2026-12-24
基线：v0.6 合订讲义（`olympiad-kb-v06.zip`，2026-12-24 更新版）与 v1.5 skill 包（`olympiad-kb-v1.5-skill.zip`）。

---

## 第一阶段 — 合并 v0.6 与 v1.5

**目标：两个版本的有效功能全部保留。**

| 内容 | 来源 | v2.0 去向 | 数量 |
|---|---|---|---:|
| AoPS 原始数据库 | v0.6 / v1.5（相同） | `sources/databases/aops.db` | 19,477 |
| 数之谜原始数据库 | v0.6 / v1.5（相同） | `sources/databases/shuzhimi.db` | 3,321 |
| 数竞史学文献 | 6 份相同 + 1 份（目录） | `sources/literature/` | 7 PDF |
| 合并查询库 | v0.6（派生） | `build/problems.sqlite`（重建） | 22,798 |
| 评分索引 | v0.6（派生） | `build/ratings.jsonl`（重建） | 3,321 |
| 通用数学知识节点 | v0.6 | `knowledge/nodes.json` | 35 |
| 跨板块教学题目 | v0.6 | `pedagogy/problems.json` | 39 |
| 教学解法档案 | v0.6 | `pedagogy/solutions.json` | 48 |
| 教学操作档案 | v0.6 | `pedagogy/operations.json` | 82 |
| 证据（评分/词面） | v0.6 | `pedagogy/evidence.json` | — |
| 不等式方法目录 | v0.6（115 节） + v1.5（115 节） | `research/algebra/inequalities/catalog/sections.json` 合并 | 115 |
| 不等式研究案例 | v1.5 | `research/algebra/inequalities/cases/<id>.json` | 152 |
| 研究推导 / 操作 / 详细标注 | v1.5 | 同上 | 170 / 465 / 387 |
| 跨题专题 | v1.5 | `profiles.json` | 52 |
| 增补记录 | v1.5 | `supplements.json` | 3 |
| 证明依赖试点 | v1.5 | `reviews/proof-research-pilot.json` | 3 |
| 历史索引 | v1.5 | `history/` | 55 页 / 927 条 |
| v1.5 检验脚本的 legacy 基线 | v1.5 legacy | **不入主目录**，改为新测试的固定断言 | — |

### 保留功能的验收（实测）

- 用 v0.6 的 `build.py` 与 v1.5 的两份原始数据库重建：**22,798 条记录逐字段与 v0.6 `problems.sqlite` 完全一致（EXCEPT 双向 0 行）**。
- 从数之谜原库重建 3,321 条评分记录：**与 v0.6 `ratings.jsonl` 同集合、同顺序、同字段（0 差异）**。
- 6 份共有文献、2 份原始数据库在两版之间 SHA-256 完全相同；只保留一份。
- 115 个小节的 `id` 与 `title` 在两版完全一致（115/115）。
- v0.6 的目录字段（summary/summary_kind/taxonomy_status/source/page/flagged…）与 v1.5 的研究字段（research_case_ids/status/supplement_ids/reference_candidates…）并入同一条记录；`summary` 用 v1.5 较完整的版本，4 节旧摘要保存在 `summary_v06`。

## 第二阶段 — 数据去重与模块拆分

| 去重/拆分动作 | 结果 |
|---|---|
| 原始数据库 | 2 份，各 1 份，无副本；sha256 写入 `sources/manifest.json` |
| 文献 | 7 份，各 1 份；六份共有不再存两遍 |
| 合并 SQLite（48 MB） | 从主目录移出 → `build/`（gitignore），`tools/build_database.py` 重建 |
| 评分索引（395 KB） | 移出 → `build/ratings.jsonl`，`tools/build_ratings.py` 重建 |
| 115 节方法目录 | 两份 JSON 合并为一份 `catalog/sections.json`（115 条、879 条 references、741 个唯一标签） |
| 152 道研究题 | 从单个 `cases.json` 拆为 `cases/<id>.json`（152 个文件）+ 只含顺序的 `cases/index.json` |
| v1.0–v1.4 历史副本 | 不再放 `legacy/`：由 Git 历史与 `archive/pre-v2.0` 标签保管 |
| 旧交付压缩包 | 从 `main` 删除（见 docs/security-note.md） |
| 旧测试的 legacy 依赖 | 未迁移旧测试；新测试用固定基线 + 当前数据断言，不读取任何老目录 |

**目录映射（旧 → 新）**

```
olympiad-kb/data/knowledge.json                  → knowledge/nodes.json
olympiad-kb/data/{problems,solutions,operations}.json → pedagogy/*.json
olympiad-kb/scripts/evidence.json                → pedagogy/evidence.json
olympiad-kb/data/inequality_sections.json        ┐
v1.5/data/catalog.json                           ┴→ research/algebra/inequalities/catalog/sections.json
v1.5/data/cases.json                             → research/algebra/inequalities/cases/<id>.json (+ index.json)
v1.5/data/profiles.json                          → research/algebra/inequalities/profiles.json
v1.5/data/research-supplements-v15.json          → research/algebra/inequalities/supplements.json
v1.5/data/proof-research-pilot-v14.json          → research/algebra/inequalities/reviews/proof-research-pilot.json
v1.5/data/statement-conflicts.json               → research/algebra/inequalities/reviews/statement-conflicts.json
v1.5/data/v1[2-5]-source-notes.json              → research/algebra/inequalities/reviews/v1[2-5]-source-notes.json
v1.5/data/history-*.json                         → research/algebra/inequalities/history/{pages,index-candidates}.json
v1.5/data/crosswalk.json                         → .../crosswalk/source-labels-v15.json
v0.6/data/inequality_reference_crosswalk.json   → .../crosswalk/reference-crosswalk-v06.json
v0.6/data/inequality_aops_crosswalk.json         → .../crosswalk/aops-statement-matches-v06.json
v1.5/research-report.md                          → research/algebra/inequalities/report.md
v0.6/references/*.md                             → docs/archive/v06/
v1.5/research-{principles,paradigm}.md           → docs/archive/v15/
olympiad-kb/scripts/{build,prepare,ratings,inequality,teaching,kb}.py → src/olympiad_kb/*
olympiad-kb/scripts/ratings.jsonl                → build/ratings.jsonl (重建)
olympiad-kb/data/problems.sqlite                 → build/problems.sqlite (重建)
olympiad-kb/assets/icon.svg                      → skills/olympiad-kb/assets/icon.svg
olympiad-kb/agents/openai.yaml                   → skills/olympiad-kb/agents/openai.yaml
```

## 第三阶段 — 统一检索程序与 Skill

- `python3 kb.py` 为唯一入口；组：`problems / ratings / teaching / inequality / research / search / validate / stats`。
- 旧 v0.6 的 5 个工具（kb、ratings、teaching、inequality、build/prepare）与 v1.5 的 `inequality_research.py` 的全部子命令均可在新入口下运行（见 `src/olympiad_kb/` 与测试）。
- 新增 `python3 kb.py search "…"` —— 一次查询同时检索：题库题面、知识节点、方法小节、不等式研究案例。
- 新增 `python3 kb.py validate`：计数、ID 唯一、引用完整性、来源指纹、全文件指纹、旧目录残留检查。
- `skills/olympiad-kb/SKILL.md` 重写为**轻量入口**：只说明「读 manifest → 选命令 → 按需展开 → 证据边界」，不含数据、不复制旧版。
- `python3 tools/update_manifest.py` 生成 `manifest.json`：version / counts / files(sha256)。
- `.github/workflows/ci.yml`：checkout → build_db → validate → unittest。

## 第四阶段 — GitHub 重构与正式发布

- 在 `main` 上以单个重构提交完成目录重构（删除旧顶层 zip/目录，新增 v2.0 结构）。
- 打标签 `v2.0.0`，发布 GitHub Release **Olympiad-KB v2.0.0**（见仓库 Releases）。
- 旧版保留：`archive/pre-v2.0` 标签指向重构前的提交；旧内容可在历史中追溯。
- `main` 根目录只留下：README.md / AGENTS.md / CHANGELOG.md / manifest.json / kb.py / .gitignore / sources / knowledge / pedagogy / research / skills / src / schemas / tests / tools / docs / .github。
- 安全检查：
  - 旧 `olympiad-kb-v06.7z`（内含无关讲义 `operator_lecture05_final.pdf`）已从 main 删除；
  - 新 `sources/` 只含 2 个数据库 + 7 份文献；
  - 旧压缩包仍存在于历史提交/标签 → 见 `docs/security-note.md`。

## 验收命令

```bash
python3 tools/build_database.py
python3 kb.py validate
python3 -m unittest discover -s tests -v
python3 kb.py stats
```

验收标准（均已在本地通过）：

| 阶段 | 验收标准 | 结果 |
|---|---|---|
| 一 | 两版有效功能全部保留 | ✅ 35/39/48/82/115/152/170/465/52/3 全部在 |
| 二 | 原始资料仅一份，派生索引可重建 | ✅ 2 DB + 7 PDF 各一份；22,798 与 3,321 条重建一致 |
| 三 | 一个入口查询所有板块 | ✅ `kb.py` 8 组命令 + `search` |
| 四 | 发布 v2.0，旧版可追溯，主目录整洁 | ✅ v2.0.0 标签/Release；`archive/pre-v2.0`；main 无旧 zip/legacy |
