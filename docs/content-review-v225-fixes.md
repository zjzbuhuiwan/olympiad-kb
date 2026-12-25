# v2.25 review 修订落地（本地 v2.26.0）

日期：2026-12-25。基线：本地 `olympiad-kb v2.26.0`（未推送 GitHub）。

> 本报告记录的是合并前的 v2.26.0 上的 review 修订落点；合并 v2.27.0 增量后当前发行版为 **v2.27.1**（直接证明181/发现184/操作463/标签492，全量170 tests）。最新合并说明见 `docs/content-review-v2271-merge.md`。

本文件记录《Olympiad-KB v2.25.0-review》在本地 v2.26.0 上的修订落点。原始 `research.json` 的 proof/proof_ref/proof_sha256 与原始题面未被改写；新增字段和修订记录均在现有 AI 研究状态内。

## 数学修订（P0）

- `wang400.v1.017`：`transfer` 补 u=0 的退化等号分类（w∥1 时所有可行 a 取等，常数0），原题与 u≠0 非退化情形保留；`boundary` 同步。
- `wang400.v1.005`：推广假设明写 `I⊂(0,∞)`、`t_i,τ∈I`、`c>0`、q 正且凹、q 在 `I∩[τ,∞)` 非增；保留原题 n≥3。
- `wang400.v1.008`：一般权重明写 `w_k>0`；`review_additions` 增加「原书等号条件直接证明渐近锐性」与「固定维精确最优值的加权 AM–GM 初等证明」两条补证；不再把原书显式下界写成固定 n 最佳常数。
- `wang400.v1.011`：核矩阵推广加强为 `0≤c_ij≤1` 且至少一个对角元 `c_kk=1`；原 `c_ii=1` 保留为充分特例。
- `wang400.v1.021`：补 n=p^m 精确常数、递推与等号构型；明确它只对 p^m 长度精确，任意长度统一常数严格不可达。

18 条 `research.json` 记录均增加 `statement_sha256`，与 `proof_sha256`、`statement_scope` 一起由 `collection_stage.verify` 校验。测试模拟只改题面不改证明时会报 `statement fingerprint mismatch`。

## 查询/快照（P0）

- `lecture.proof_versions`：按 identity 簇聚合；`algebra100.042` 与 `lecture24.algebra100.042`、037 两入口看到相同版本与证明。新增 `occurrences`、`canonical_id`、`cluster_occurrence_ids`、`counts`。
- `attached_proofs`：统一带 `proof_id`、`variant`/`statement_scope`、`occurrence_id`、`proof_sha256`、`source_kind=direct|statement_version`；026 上传指数2的证明已进入 `attached_proofs`，与指数3直接证明并列、范围分开。
- `primary_reference`：16 个引用主解位置返回 `references`；core 不等式用 `referenced_proofs`（3 个解可追），同簇 lecture 目标由簇解析获得 direct proof；引用证明不标成直接证明。修正版证明仍不会成为原错题的可用主解。
- `tools/build_release.build_snapshot`：新增 `wang400_cases`(400)、`wang400_research`(18)、`wang400_links`(4)、`wang400_issues`(4)、`wang400_collection`(manifest/scope)；`meta.generated` 用构建当天日期；`meta.snapshot_table_counts` 给实表行数，`meta.project_counts` 与 `meta.counts` 区分全项目与快照范围；`wang400` 不进 `lecture_trusted_cases`。
- 测试逐表比行数、抽查 `wang400.v1.021` 与 `wang400.v1.036`、检查 `pragma integrity_check`。

## Agent 入口与跨层查询（P0/P1）

- 根 `SKILL.md` 与 `skills/olympiad-kb/SKILL.md` 同步为 v2.26；README 标题/当前版本/数据规模表改为 v2.26.0：直接证明 177(+引用16=默认193)、发现档案180、四维操作455、标签491、跨题方法19；不再把旧 149/165/132 当作当前数。
- `identity.lookup`：所有 9 条 cross-layer-links（7 same_problem + 2 related_mechanism）在两端 query 的 `cross_layer_links` 可见；每条带 evidence/review/双方 IDs/`read_only:true`/`identity_merged:false`，不自动合并 identity。
- `identity.lookup("wang400.v1.021")` 仍不冒充 identity，但返回 `hint` + `collection case` 跳转。
- 40 条 18王永喜+22 lecture24 等值 `knowledge==prerequisites` 记录加 `learning_layers`；008/017 给人工整理的最低先修/目标操作/可选理论/进阶；其余显式保留 `minimal_prerequisites:null` 与 `human_unknown`，不编造先修结论。
- 前一轮已补的 `wang400-classification/source_provenance.json`、`bank_similarity_candidates.json` 与 `research_queue.json` 的 source_candidate 字段保留。

## 验收记录

- `python -m unittest discover -s tests` → **163 tests OK**（新增13条 review/题源回归测试）
- `python kb.py validate --release` → ok, version 2.26.0
- `python tools/research_lecture.py verify` → ok（180 records / 455 operations / 19 method profiles）
- `python kb.py collection verify` → ok（400 occurrences / 18 proofs / 18 research）
- `python wang400-classification/validate_classification.py` → ok（source_candidates 75, related_pending 120, bank_similarity_queries 400）
- offline 包重新构建；未推送 GitHub。
