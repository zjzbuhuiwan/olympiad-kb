# 讲义导入候选（research/lecture-imports）

本目录收录两批**讲义导入候选**：

- `lecture24/` — v2.4 讲义导入候选（原 `Olympiad-KB-v2.4-lecture-import`）
- `lecture25/` — v2.5 讲义导入候选（原 `Olympiad-KB-v2.5-lecture-import`）

> 这是**导入身份**，不是全库 canonical 题号；两批之间、与 `research/algebra/inequalities/` 之间都**尚未**做跨库去重。
> 不能仅按编号或关键词合并。`IMPORT_POLICY.md` 是持续导入规则（来自 v2.5）。

## 当前增量

v2.46.0 按题面版本追加 11 份发现记录。讲义直接主解 270 份，加上 17 个题号引用，共 287 个位置默认可用。第十批新增 6 个直接主解和 5 份独立版本。后者不增加默认可用数。下表记录最初导入规模，当前值以 manifest.json 为准。

## 数据规模

| 批次 | 案例/题号位置 | 来源文件 | 纠错/问题记录 | 默认可见证明 |
|---|---:|---:|---:|---:|
| lecture24 | 209 | 18（含 2 个 .tex） | 25 | 12（`approved_proofs` 非空） |
| lecture25 | 133（131 有题面，2 缺失） | 20 PDF | 21 | 9（`status == reviewed_ai`） |
| **合计** | **342** | **38** | **46** | **21** |

另：lecture25 有 **8 条修订线索**（`data/variants.json`，仅候选）；lecture24 的 `review_status` 分布：
`pending` 174、`needs_review` 20、`AI_rederived_complete` 10、`counterexample_verified` 2、`revised_variant_only` 2、`proof_error_verified` 1。
lecture25 的 `status` 分布：`pending_review` 113、`reviewed_ai` 9、`false_original` 8、`missing_statement` 2、`replacement_candidate` 1。

## 系列

- lecture24：algebra100（89）、functional（41）、inequality_training（30）、complex61_80（20）、polynomial（18）、inequality_test_20261031（6）、algebra_test_20261031（5）
- lecture25：basic-ineq（52）、lingyu-ineq（25）、yipai-algebra（20）、algebra100（15）、complex-poly-l6（13）、algebra-four-202611（4）、mock-20261107（4）

**同系列不同批次的编号不是同一题**（例如 lecture24 的 algebra100 与 lecture25 的 algebra100；同名系列也可能版本不同）。

## 状态门控（务必遵守）

- lecture24 默认视图：仅 `approved_proofs` 非空的记录（本轮 12 条）。`pending` / `needs_review` / 已确认错误原文等只供研究检索（`--research`）。
- lecture25 默认视图：仅 `status == reviewed_ai`（9 条）。`replacement_candidate` 只是替换候选，不与历史主档合并；`pending_review`（113）证明为空；`false_original`（8）是原题错误，正式证明为空；`missing_statement`（2）无题面。
- `reviewed_ai` / `approved_proofs` **只是本轮 AI 复导**，不是独立专家认证；没有学生实证。

## 目录

```
research/lecture-imports/
  README.md                 本文件
  IMPORT_POLICY.md          持续导入规则（v2.5）
  manifest.json             两批合并统计（cases/sources/issues/variants/trusted_proofs）
  lecture24/
    data/cases.json          209 条（JSON 列表；导入身份）
    data/sources.json        18 个来源（sha256）
    data/issues.json         25 条
    sources/                 18 份原始文件（PDF/TeX）
    text/                    按来源 id 的页级文本/原 TeX
    manifest.json, audit.md, origin-README.md
  lecture25/
    data/cases.json          133 条
    data/sources.json        20 个来源
    data/issues.json         21 条
    data/variants.json       8 条修订线索（候选）
    sources/                 20 份 PDF
    text/                    20 个页级文本 JSON
    manifest.json, audit.md, origin-README.md, origin-SKILL.md
```

原包的 `lecture_kb.sqlite` 是派生快照，未入库（JSON 与 text 才是源数据）；原 `kb.py` 已由统一入口 `kb.py lecture` 取代。

## 查询

```bash
python3 kb.py lecture stats
python3 kb.py lecture verify
python3 kb.py lecture list                          # 默认仅默认可见（reviewed_ai/approved）
python3 kb.py lecture list --research --series functional
python3 kb.py lecture list --batch lecture25 --research --series basic-ineq --limit 5
python3 kb.py lecture search "抽屉原理"
python3 kb.py lecture search "柯西" --research
python3 kb.py lecture case lecture24.algebra100.038
python3 kb.py lecture case lecture24.algebra100.001 --research   # 默认视图会拒绝 pending
python3 kb.py lecture review --batch lecture25
python3 kb.py lecture variants
```

`kb.py lecture verify` 会校验来源 SHA-256、唯一 id、页/行文本指纹（lecture25）等。

## 边界与待办

- 未做跨库去重；342 是题号位置，不是净新增题数。
- 原讲义中的错误仅用于追溯，不进入可信证明表；`false_original` / `counterexample_verified` / `proof_error_verified` 等必须保留原状态。
- 未取到历史主档的修订题（如 `algebra100.038` 的 replacement_candidate）只作候选，不覆盖旧主档。
- 继续推进需按 `IMPORT_POLICY.md` 逐条数学复核；AI 复导/自动检查不等于独立审校。

## v2.6 讲义题集与原始题库联查
`python kb.py lecture origins` 查询已核原库关联；
`python kb.py lecture memberships --collection 凌禹` 查看收录关系；
`python kb.py lecture relations` 查看同题及变式；
`python kb.py lecture list --collection 凌禹 --research` 查看含待审题目的题集记录；
`python kb.py lecture case lingyu-ineq.096` 解析至已有研究主档。
`lecture verify` 校验原件与原库题面指纹。

## v2.7 题库反查与分批复核
`python kb.py lecture lookup 加试:596 --full` 从原题库 ID 反查题集收录及唯一主解；
`python kb.py lecture lookup "凌禹96" --full` 按题集题号反查统一身份；
`python kb.py lookup 加试:596 --full` 同时联查原有研究与讲义身份。
`match_scope=corrected_version` 仅说明校勘后的题面与题库一致；`approved_proofs[].variant` 或 `proof_variants` 明确证明针对哪个版本。原始误录不能共享修订版证明。SQLite 的 `lecture_bank_collections` 提供按原题库 source_id 反查所有题集标签的关系视图。


## v2.9 来源证据查询

`python kb.py lecture provenance [收录ID或赛事关键词]` 分栏返回本地题库匹配、公开出处证据及相关变式。`lecture lookup` 支持经核对的赛事题号与正式赛/Shortlist别名。相关版本不得自动合并；公开出处没有本地ID时保持 `original_bank_id` 为空。证据记录中 `corrected_version` 仅指校勘后题面。


## v2.10 跨库复收录

`lecture provenance` 增加 `corroborating_bank_records`；它证明两库有相同题面，不表示最早赛事归属。互证ID可精确反查同一主档，原始出处、相关变式仍分栏。


### v2.11 数学发现研究层

本轮新增证明版本级研究档案、四维数学操作、迁移边界及跨题机制档案；具体数据见 `research/lecture-imports/discovery/`，研究说明见 `docs/content-review-v211.md`。

```bash
python tools/research_lecture.py verify
python tools/research_lecture.py case lecture24.functional.026
python tools/research_lecture.py tag 有限差分
python tools/research_lecture.py methods
python tools/research_lecture.py versions
```

原默认可见主解计数仍为149。第37、42题的修订版以及函数方程26上传指数2的独立证明均不自动继承错误题面或官方题面身份。研究发现及教学提示为AI重构，未获学生实证。
