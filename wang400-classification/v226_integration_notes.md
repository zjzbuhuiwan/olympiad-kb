# v2.26.0 本地整合记录（未推送 GitHub）

日期：2026-12-25

## 来源

`C:\Users\111\Downloads\Olympiad-KB-v2.26.0-delta.zip`（16 个文件条目，其中 15 个 payload + manifest）。

## 应用前状态

- 本地已经是 v2.25.0，且含已修复的 v2.25 identity / coverage / 测试期望，以及独立目录 `wang400-classification/`。
- delta 记录的 `base_manifest_sha256 = 1f7589f0…` 是上游 v2.25.0 目标 manifest 的 hash；本地修复后实际 manifest hash 为 `598d7ac4…`（v2.25.0）。
- 15 个非 manifest payload 的 `base_sha256` 与本地全部匹配（0 mismatch）；只有 manifest 自身 hash 不同，因此按逐文件校验后手动应用实现同一目标，再用 `tools/update_manifest.py` 生成与本机实际状态一致的 manifest。

## 应用后发现的 v2.26 delta 内部不一致（已本地修复）

1. `research/lecture-imports/discovery/cases.json` 中 3 个 lecture25 新 discovery 的 `proof_ref` 写成 `…proof.01`，但 `tools/research_lecture.py proof_index` 对 lecture25 使用 bare id → `missing proof basic-ineq.209.proof.01` 等 3 条。修复：`basic-ineq.209`、`basic-ineq.210`、`yipai-algebra.100` 的 `proof_ref` 改为 bare occurrence id（与既有 lecture25 惯例一致；`proof_sha256` 已核对匹配）。
2. 6 条新 discovery 的 `tag_themes` 并非由 canonical tag 的 taxonomy theme 集合导出，导致 `tag_themes mismatch` 6 条。修复：按 `nodes[c]["theme"]` 自动重算 `tag_themes`；并重建 `tag-theme-index.json`（total 605）。
3. 新记录把 `反证与反例`、`平方结构与配方`、`平移与中心化`、`柯西不等式` 作为 raw tag 使用，但 `taxonomy.raw_tag_to_canonical` 缺少这 4 个键 → `taxonomy raw tag coverage mismatch`。修复：补 4 个自映射；重算 `taxonomy.stats`（记录 180、raw tags 491、theme_record_annotations 605 等）；`discovery/manifest.json` 的 counts.tags 487→491。
4. delta 没有更新既有测试的旧计数/版本期望，导致 11 个测试失败。修复 7 个测试文件到 v2.26.0 的新数值（版本号 2.26.0；trusted_proofs 177、default 193、visible 177；discovery 180 records / 455 operations / 491 tags；theme index 605；canonical_annotations 794 等）。这是与 v2.25 同样的“delta 同步遗漏”模式。
5. 用 `tools/build_identity.py` 与 `tools/build_coverage.py` 重建 identity/coverage（版本 2.26.0），`tools/update_manifest.py` 重算指纹并把分类层文件也纳入本地 manifest（最终 557 个文件条目，分类层 16 个文件）。

## 最终本地验证

- `python kb.py validate --release` → `ok=true, version=2.26.0, errors=[], warnings=[]`
- `python kb.py collection verify` → ok（400 occurrences / 18 staged proofs / 43 operations）
- `python tools/research_lecture.py verify` → ok（180 records, 455 ops, 491 tags）
- `python -m unittest discover -s tests` → 150 tests OK
- `python wang400-classification/validate_classification.py` → ok=true

## 未推送

本次没有执行 GitHub commit / tag / release；`main` 仍是 v2.25.0。全部更新保存在本地 `olympiad-kb/` 与本地 offline 包（见 `D:\课\重庆一中\Downloads整理\06_Olympiad-KB\` 的 v2.26.0 文件）。
