# 王永喜代数不等式400题 · 分类层报告（v0.1.0 草案）

- 分类数据快照：`olympiad-kb v2.25.0`；分类层生成后未改王永喜400题原始题面数据，当前本地集成版本为 **v2.31.0**
- 范围：`research/collections/wang-inequalities-400/` 的 400 个收录位置（`wang400.v1.001` … `wang400.v4.100`）
- 性质：AI 提议的结构化分类层，**不是独立专家审稿**；所有标签、置信度和证据均需后续复核
- 本层生成时没有修改 `cases.json` / 原始 PDF / 既有 taxonomy；也没有删除或合并任何 occurrence（后续 review 修订见本目录 validation report 与 docs/）

## 1. 输入盘点

| 资产 | 基线状态 |
|---|---:|
| 王永喜题集收录位置 | 400（4 卷 × 100） |
| 已有逐题 source_record（题面/动机/证明） | 400/400 有题面、思路、证明文本 |
| 已有 AI 复导主解（research.json） | 18 条（18 题） |
| 已有 issue | 4 条（`issues.json`） |
| 已有数学等价/机制关联 | 4 条（`links.json`） |
| 原 342 题 lecture-imports | 342 个 occurrence；其中 192 个有 discovery 记录（193 条，v2.31.0） |

分类层在 v2.25.0 生成；合并 v2.31.0 后，本目录已随本地 manifest 重新计算指纹（当前 manifest 579 个文件条目，包含本分类层 20 个文件）。分类层未修改王永喜400题的原始题面。

## 2. 五维标签体系

`taxonomy_proposal.json` 给出 117 个节点：38 个复用现有 `research/lecture-imports/discovery/taxonomy.json` 的节点，79 个是本层提出的新候选（标为 `new_proposal`，未写回既有 taxonomy）。

| 维度 | 含义 | 节点数 | 实际使用 |
|---|---|---:|---:|
| `domains` 数学领域 | 题目所属领域，可多选 | 12 | 12 |
| `structures` 数学结构 | 题面/约束的结构特征，不是解法 | 27 | 27 |
| `methods` 数学方法 | 支撑证明主线的通用方法/定理 | 30 | 29 |
| `operations` 数学操作 | 可复用的具体步骤/局部机制 | 34 | 30 |
| `problem_types` 问题类型 | 题目要求完成的任务 | 14 | 12 |

（`实际使用` 含至少出现一次的节点；共 110/117 个节点被使用，7 个暂未使用：Schur不等式、合同变换、对角消去、最小反例、补集乘积、求值、唯一性。）

### 方法 vs 操作（示例）

- `柯西不等式` / `AM–GM` / `Hölder`：**方法**（证明主线用了什么工具）。
- `约束配平`：**操作**（先写目标的总量预算，再反推局部权重使总和闭合）。
- `平方结构与配方`：**操作**（把差式改写为平方余量证书）。
- 一道题可以同时标记方法与多个操作，但不因为出现“柯西”就把核心发现写成柯西。标签是检索/研究入口，不是“发现结论”。

### 每维前 10（按题目数）

- **domains**：不等式 375、数论 75、组合 67、分析 28、数列 26、复数 25、三角 20、线性代数 18、多项式 16、几何 4
- **structures**：条件约束 150、对称 132、参数化 122、求和约束 117、整数离散 106、循环 77、分式 61、乘积约束 57、排序有序 57、局部邻接 51
- **methods**：局部放缩 201、构造法 175、调整法 96、AM–GM 78、待定系数 71、柯西不等式 63、反证法 23、数学归纳法 23、三角变换 20、排序不等式 18
- **operations**：约束配平 184、分组与分拆 140、端点化 120、平方结构与配方 119、换元与归一化 94、构造辅助不等式 92、目标反推 53、局部调整与平滑 52、交换求和与裂项 48、配对与双射 48
- **problem_types**：证明不等式 174、求最值 117、最佳常数 96、存在性 21、取等条件 16、求取值范围 9、计数 5、渐近估计 3、分类讨论 2、证明整除 2

逐题标签在 `tag_assignments.json`；`tag_index.json` 给出标签→occurrence 的倒排索引。

### 标签分配质量

- 400/400 题在五个维度均有至少一个标签。
- 平均标签数：domains 1.65、structures 3.29、methods 2.36、operations 3.38、problem_types 1.12。
- `confidence` 均值 0.81（0.72–0.90）；每题 `evidence` 2–3 条。
- `original_tags` 逐题保留（当前 18 个有 research 记录的题有原始标签，其余 382 题原始标签为空，而非编造）。
- `review_status` 全部为 `AI_proposed_unreviewed`。

## 3. 标签规范化与粗合并

`tag_merge_log.json`：63 条决策，保留 `raw_tag`、规范节点、理由与对应题 occurrence。

- 原始 65 个 research tags 中，54 个映射到本层规范节点（或按维度拆分），11 个未强行归并，登记为 `new_tag_candidates`：例如 乘积—和极值、分母间隙、拉格朗日乘子、单纯形、非负矩阵 等。
- 例子：`柯西` / `柯西不等式` → `柯西不等式`（method）；`加权柯西`、`权重柯西不等式`、`Engel形式` 判为同一方法族的加权/分式形式，登记为别名但**不另立 canonical 方法**。
- `最佳常数` / `最优常数` / `最佳统一常数` / `最佳上界` / `渐近锐性` → problem_type `最佳常数`。
- `平方余量` / `平方和` → operation `平方结构与配方`；`望远镜` / `裂项` → `交换求和与裂项`；`端点控制` → `端点化`。
- `图论`、`排序` 等词按维度拆分（方法/结构/操作不混用）。
- 保留区分：`切线法` 与 `凸性` 不合并；`排序不等式`（方法）与 `排序与有序`（操作）不合并；宽泛标签 `局部放缩` 不吞并更具体机制。
- 所有合并只是**提案**，没有写回或修改既有 `taxonomy.json`。

## 4. 400 → 原342 跨库候选关联

`cross_collection_links.json` 共 **114 条**链接（源为 400 题、目标为 342 题；已按 v2.26.0 discovery 数据重算标签重叠）：

| relationship | 条数 | 证据层级 |
|---|---:|---|
| mathematical_equivalence | 1 | 已有 links.json 核验（v1.036 ↔ basic-ineq.222） |
| same_problem | 15 | 题面语句相似/人工初核（candidate） |
| method_similarity | 91 | 3 条已有 `related_mechanism` + 88 条标签重叠候选 |
| structural_similarity | 7 | 阅读题面后登记的候选（candidate） |

- 仅旧 `links.json` 的 4 条关系标为 verified（1 等价 + 3 相关机制）；其余 110 条均为 `candidate_unreviewed`。
- 同题候选包括：
  - `wang400.v1.018` / `wang400.v2.096` ↔ `lecture24.algebra100.038`、`algebra100.038`
  - `wang400.v1.029` ↔ `lecture24.algebra100.040`、`algebra100.040`
  - `wang400.v1.040` ↔ `lecture24.complex61_80.068`
  - `wang400.v4.039` ↔ `lecture24.algebra100.039`、`algebra100.039`
  - `wang400.v1.097` ↔ `lecture24.inequality_training.147`（旧档注有原题笔误）
  - `wang400.v3.074` ↔ `lecture24.complex61_80.072`
  - `wang400.v4.090` ↔ `lecture24.algebra100.041`、`algebra100.041`
  - `wang400.v2.025` ↔ `lingyu-ineq.089`
  - `wang400.v3.002` ↔ `basic-ineq.166`
- 方法/结构相似候选是**召回建议**，仅因共享分类标签或同型约束；文件已逐条强调“不得据此合并题目身份”。

## 5. 重复题 / 版本身份候选

`duplicate_clusters.json`：16 个候选簇 = **7 个400题内部簇 + 9 个跨库簇**，另有 9 对“相关但不合并”的变体记录。

400题内部候选同题/复收录：v1.018↔v2.096、v2.003↔v3.048、v2.047↔v2.087、v2.011↔v3.049、v2.053↔v3.096、v2.060↔v3.018、v1.006↔v2.051。
跨库候选簇包含上面同题候选及原342内部复收录（如 `lecture24.algebra100.038` 与 `algebra100.038` 在 identity 中共用 canonical）。
明确“不合并”的变体例子：v1.075 vs v1.076（x³ 最值 vs x² 最大值）；v1.015 vs v2.038（不同 n 与目标）；v1.015 vs inequality_training.194（x_ix_{i+1} vs x_ix_{i+2}）；v1.046 vs complex61_80.066（e2 与 Σz_i² 的权重不同）。

**原则**：保留所有 occurrence，不删除记录；同题候选只建议后续 identity 归并。

## 6. 题面与数据质量审查

`issue_register.json`：43 条问题 entry。

- 4 条是原 `issues.json` 的已有登记（id 沿用 `wang400.issue.001/006/009/010`），并补充了证据与建议澄清；
- 39 条是本轮 AI 分类复核新登记候选（`candidate_ai_review`）；
- 其中 severity：high 5、medium 27、low 11；kind：条件遗漏 15、公式抽取 10、下标歧义 4、定义域 4、排版疑似 4、分母为零 2 等。
- 每条含：`original_statement`、`original_excerpt`、`issue`、`suggested_clarification`、`basis`、`needs_math_review`；原文没有被修改。

5 条 high（值得优先复核）：v1.032（σ 未限为排列，命题为假）、v2.048（不等号方向疑似印错）、v2.049（漏 x_i≥0，无最大值）、v4.026（“非完全平方数”应为“非完全立方数”）、v4.044（应补 n≥3）。

另有 `v3.091`、`v4.032` 等题目按字面“最值不存在，只有确界”的登记；`v4.060`/`v4.084`/`v4.086`/`v4.100` 等为上标丢失的公式抽取候选。均需回原卷或由深度研究复核，不据 AI 标签直接改题。

## 7. 研究优先级队列

`research_queue.json`：14 个可复现的标签过滤队列，合计 622 条 occurrence 提及，覆盖 344/400 个不同题。队列只是建议，不是数学价值评价。

| 队列 | 优先级 | 题数 | 已有研究记录 |
|---|---:|---:|---:|
| 001 约束配平与平方余量证书 | P1 | 87 | 8 |
| 002 循环局部约束的极值化 | P1 | 31 | 3 |
| 003 最佳常数与取等刚性 | P2 | 96 | 3 |
| 004 整数离散极值与取整结构 | P1 | 41 | 2 |
| 005 图结构、图论方法与容量证书 | P1 | 11 | 1 |
| 006 递推、前缀和与差分增量 | P2 | 70 | 2 |
| 007 单位根、离散 Fourier 与复数谱 | P1 | 49 | 2 |
| 008 调整法、平滑化与极端构型 | P2 | 96 | 2 |
| 009 概率、期望与随机化方法 | P1 | 10 | 0 |
| 010 多项式、同余与有限域迭代 | P1 | 32 | 0 |
| 011 排序不等式、重排与对称化 | P2 | 29 | 0 |
| 012 取整、小数部分与离散化操作 | P2 | 39 | 0 |
| 013 Hölder 与混合幂预算 | P3 | 9 | 0 |
| 014 凸性、切线局部界与弦线估计 | P2 | 22 | 1 |

### 相对已有 342 题研究的观察

- 342 发现层覆盖 179/342（v2.26.0）；16 个主题中积累较多：代数恒等式与平方结构(66)、等号与最优性(55)、不等式与比较(49)、函数、迭代与值域(46)、组合、计数与极值(46)、多项式、根与单位根(46)、局部放缩与比较(39)、数论与整除(38)、生成函数/级数与积分(34)、对称/排序/凸性(31)、换元/归一化/平移(32)。
- 相对空缺：没有独立“概率/期望”主题；“复数与几何”仅 18 条、“线性代数与内积”仅 17 条；图论也没有独立主题。400题中相应有概率方法 10 题、单位根/复数结构 49 题、图结构/图论方法 11 题，可能是新的增长点。
- 400题高频宽标签（局部放缩 201、构造法 175、调整法 96）只能作为检索入口，不能当作已确认的数学机制；深度研究应从队列里挑具体同型题组，再做证明与等号分析。
- 建议优先看的候选群：002 循环局部极值、005 图结构与容量、007 单位根谱、009 概率法、010 多项式/同余、013 Hölder；另 004 离散极值含较多题面澄清需求。

## 8. 局限与下一步

> v0.3.0 补记：题源查找与本地题库相似题已扩到 top-5 逐条核对（2000候选判定），见 `source_finding_report.md`、`source_provenance.json`、`source_candidate_groups.json` 与 `bank_similarity_candidates.json`。题源候选 **54 条同题面 + 21 条题面差异待核（v3.037 已纠错）**，另有 **120 条相似/同主题待裁决**，205 条在 top-5 内仍未认出。`research_queue.json` 的14个队列已刷新 `source_candidate_occurrences` / `source_candidate_count` 与 `related_pending_occurrences` / `related_pending_count`。

1. 本层全部是 AI 阅读后的分类与候选关系，没有独立专家审定；`confidence` 与 `evidence` 是启发式，不是概率保证。
2. 语句相似度/标签重叠只做召回，不证明同题或等价；同题候选仍需数学复核，identity 尚未改。
3. 个别题面的数学条件有误或被抽取缺失；分类基于题面与其动机/证明的合理读法，已在 `quality_flags`/`issue_register.json` 标注。
4. 未更改 `research.json` 的 18 条已研记录；本层未声称这些题已完成研究。
5. 下一步：人工抽检五维标签（尤其 `局部放缩`、`构造法`、`调整法` 等宽标签），复核 high issues 与同题候选；确认后由另一个 Agent 决定是否写回 taxonomy/cases，或先做候选簇的数学研究。

## 9. 文件清单

| 文件 | 内容 |
|---|---|
| `taxonomy_proposal.json` | 五维受控词表 117 节点、定义、别名/来源标记 |
| `tag_assignments.json` | 400 题逐题标签 + 原始标签 + 置信度 + evidence + quality_flags（主交付） |
| `tag_index.json` | 标签→occurrence 倒排索引 |
| `classification_stats.json` | 机器可读的分布统计 |
| `tag_merge_log.json` | 标签别名/合并/拆分决策（63条）及新标签候选 |
| `cross_collection_links.json` | 400→342 候选关联网络（114条） |
| `duplicate_clusters.json` | 400题内部/跨库同题候选簇（16）与变体辨析（9） |
| `issue_register.json` | 题面/定义域/公式问题登记（43条） |
| `research_queue.json` | 14 个研究优先级队列 |
| `source_provenance.json` | 400题题源候选：2000条top-5判定+理由（55同题面+20题面差异+120相似待裁决+205未认出） |
| `source_candidate_groups.json` | 同题面 / 同核心差异 / 相似待裁决的候选分组 |
| `bank_similarity_candidates.json` | 400题×本地题库 top-5 相似题（含字符ngram分数，仅召回） |
| `source_finding_report.md` | 题源与相似题查找报告 |
| `query_classification.py` | 组合查询 CLI（AND 过滤） |
| `query_tests.json` | 10 个实际组合查询测试 |
| `validate_classification.py` | 可重复验证脚本 |
| `classification_report.md` | 本报告 |
| `validation_report.md` | 验证结果 |
