# Changelog

<!-- 采用 Keep a Changelog 风格；版本号沿用 Olympiad-KB 自己的序列。 -->

## [2.0.0] — 2026-12-24

**v2.0 是一次仓库级重构，不新增数学内容。** 目标：把逐次交付的独立压缩包，合并为一个当前有效的知识库。

### Added

- 单仓库分模块目录：`sources/ knowledge/ pedagogy/ research/ skills/ src/ schemas/ tests/ tools/ docs/ .github/`。
- `manifest.json`：版本、数据计数与全部文件的 SHA-256 指纹（`tools/update_manifest.py` 自动生成）。
- `sources/manifest.json`：两份数据库 + 7 份 PDF 的来源、角色与指纹。
- 统一 CLI：`python3 kb.py <group>`（`problems / ratings / teaching / inequality / research / search / validate / stats`）。
- `python3 kb.py search "<query>"`：跨题库、知识节点、方法目录、研究案例的统一入口。
- `src/olympiad_kb/` 包：把 v0.6 与 v1.5 的全部查询程序移植到一套路径上。
- `tools/build_database.py`：从两份原始 DB 重建 `build/problems.sqlite`（22,798 行）。
- `tools/build_ratings.py`：从数之谜原始 DB 重建 `build/ratings.jsonl`（3,321 条）。
- `tests/` 新测试套件、`schemas/` JSON Schema、`.github/workflows/ci.yml` 自动校验。
- `docs/architecture.md`、`docs/migration-v2.md`、`docs/security-note.md`。

### Changed

- **不等式方法目录合并为一份**：`research/algebra/inequalities/catalog/sections.json`，115 节。v0.6 的来源字段与 v1.5 的研究字段合并；出处候选取并集 `references`（879 行、741 个唯一标签），并保留 v0.6 的 42 条 flagged 标记与 4 节的旧摘要为 `summary_v06`。
- **一题一文件**：152 道不等式研究案例从单个 `cases.json` 拆为 `cases/<id>.json`；顺序由 `cases/index.json` 记录；统一索引由程序构建。
- **统一 Skill**：`skills/olympiad-kb/SKILL.md` 改为轻量入口，不再内嵌数据与历史版本。
- **v0.6 教学层保留**：35 个知识节点、39 道教学题目、48 条教学解法、82 条教学操作原样迁入。
- **v1.5 研究内容保留**：152 案、170 条推导、465 条操作、387 条详细标注、52 个专题、3 条增补、3 条证明依赖试点、55 页/927 条历史索引。
- **派生数据不再入库**：`problems.sqlite`（48 MB）与 `ratings.jsonl`（0.4 MB）移入 `build/`（gitignore），可随时重建，且重建结果与 v0.6 交付件一致。
- 旧 `legacy/v1.0…v1.4` 快照不再占据主目录，由 Git 历史与 `archive/pre-v2.0` 标签管理。

### Removed（仅从 `main` 移除，Git 历史仍保留）

- `olympiad-kb-v06.7z`、`olympiad-kb-v1.5-skill.zip`、`olympiad-kb-v1.2-skill.zip`、`olympiad-kb-v1.0-research-skill.zip`、`olympiad-kb-v1.0-research/`
- 旧目录 `legacy/`、`olympiad-kb/data/source-databases/` 等旧布局路径。

### Security

- **旧 v0.6 压缩包曾把与知识库无关的 `operator_lecture05_final.pdf` 放在 `olympiad-kb/` 之外**（压缩包根目录）。v2.0 提交后，主分支不再含任何旧压缩包；但该文件仍存在于 Git 历史中的旧 blob。详见 [docs/security-note.md](docs/security-note.md)。
- v2.0 的 `sources/` 只收纳 `olympiad-kb` 的原始数据库、7 份来源 PDF 与来源目录。

### Verification

- 重建合并库 22,798 行与 v0.6 `problems.sqlite` 逐字段一致（0 差异）。
- 重建评分索引 3,321 条与 v0.6 `ratings.jsonl` 一致（0 差异）。
- 两份原始 DB 与 6 份共有文献在 v0.6 / v1.5 中 SHA-256 完全相同（各保留一份；v1.5 另有《目录（数竞题史）》1 份）。
- 115 节方法目录的 id/title 两版完全一致，合并后研究案例引用无缺失。
- `python3 kb.py validate` → `ok: true`；`python3 -m unittest discover -s tests -v` 全通过。

## 历史（重构前）

- **v1.5** — 不等式专题研究：152 案、170 推导、52 专题；72/115 节有代表题。
- **v0.6** — 数竞史学方法目录 + AoPS 接入；35 知识节点；39 教学题目；48 解法；82 操作。
- **v0.5 / v0.4 / v0.3 / v0.2 / v0.1** — 见 `docs/archive/v06/` 中的 v03–v06 说明与 v1.0–v1.4 报告。
