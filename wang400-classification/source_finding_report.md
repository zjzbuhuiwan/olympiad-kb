# 王永喜400题 · 题源与相似候选核查（v0.3.0）

日期：2026-12-25；基线：本地 `olympiad-kb v2.26.0`。

## 结果总览

本轮把本地原题库候选从「top-1」扩到「**top-5，逐条比对并给出理由**」：8个审阅批次 × 50题 × 5候选 = **2000 条候选判定**。

| 层级 | 数量 | 说明 |
|---|---:|---|
| 同题面来源候选 | **55** 题 | 题面假设、结论实质相同（排版/符号差异忽略），来源见 `source_provenance.json` 的 `same_statement_candidates` |
| 同核心但题面有差异（待裁决） | **20** 题 | 常量、量词、指数、符号、缺条件等有差异；不能直接当同题源，需回原卷核对 |
| 相似/同主题候选（待裁决） | **120** 题 | 只是同方法/同结构线索，**不是同题源**；见 `source_candidate_groups.json` 的 `related_pending_groups` |
| top-5 内仍未认出 | **205** 题 | 不代表没有题源；只是本地题库 top-5 无足够近似，下一步需换数据库/检索式 |

候选层面计数：same_statement 80 次、same_core_different_statement 25 次、related 243 次、unrelated 1652 次。初审 top-3 时同题面 53，补 top-4/5 再新增 2 个同题面 occurrence（`v1.098`、`v3.002`）；相关待裁决由81增至120。

**重要边界**：这些都是 AI 题面对照的候选，不是官方文献/赛题原件的出处确认；没有修改 `cases.json` 的 `original_source`、`original_bank_id`，没有合并 identity，也没有删除 occurrence。

## 同题面来源候选 occurrence（55）

wang400.v1.021、wang400.v1.022、wang400.v1.025、wang400.v1.031、wang400.v1.040、wang400.v1.046、wang400.v1.062、wang400.v1.064、wang400.v1.072、wang400.v1.076、wang400.v1.081、wang400.v1.084、wang400.v1.091、wang400.v1.093、wang400.v1.097、wang400.v1.098、wang400.v2.033、wang400.v2.037、wang400.v2.040、wang400.v2.044、wang400.v2.052、wang400.v2.053、wang400.v2.061、wang400.v2.066、wang400.v2.068、wang400.v2.084、wang400.v2.089、wang400.v2.090、wang400.v3.002、wang400.v3.011、wang400.v3.016、wang400.v3.024、wang400.v3.037、wang400.v3.052、wang400.v3.067、wang400.v3.068、wang400.v3.080、wang400.v3.093、wang400.v3.096、wang400.v4.001、wang400.v4.005、wang400.v4.007、wang400.v4.009、wang400.v4.010、wang400.v4.019、wang400.v4.028、wang400.v4.029、wang400.v4.033、wang400.v4.046、wang400.v4.047、wang400.v4.055、wang400.v4.068、wang400.v4.072、wang400.v4.093、wang400.v4.099

每个 occurrence 的候选 `source_id`、source/contest/year/number、分数和判定理由在 `source_provenance.json` 的 `same_statement_candidates`；按来源聚类的分组在 `source_candidate_groups.json` 的 `same_statement_groups`。

## 同核心·题面差异候选（20，待裁决）

- `wang400.v1.008` → `加试:1025` IMO2012第2题：候选为n≥3且∏_{k=2}^n(1+a_k)^k>n^n，王题为n≥2且同左端大于n^n(n−1)^{n−1}/4^{n−1}；指数结构相同，但n的范围和右端常数不同。
- `wang400.v1.010` → `aops:20260823205341912620_19168` 1980 Vietnam National Olympiad | Vietnam National Olympiad | National and Regional Contests：两者都研究相邻乘积和∑x_ix_{i+1}的极值，但候选要求x_i≥0、总和为p且只求非循环前n−1项和的最大值；王题允许x_i≥−1、总和为0并同时求最大、最小值。
- `wang400.v1.015` → `加试:1303` IMOSL代数2010第3题：两者都以x_i≥0和x_i+x_{i+1}+x_{i+2}≤1（循环）为前提且n=100，但候选最大化跨一项的∑x_ix_{i+2}，王题最大化真正相邻的∑x_ix_{i+1}，目标指标偏移不同。
- `wang400.v1.027` → `加试:2737` 美国TST2006第3题：候选固定三个变量x,y,z，王题对任意n个不全为正的实数x_1,…,x_n求同一最小k；不等式的结构相同，但变量维数从3推广到了任意n。
- `wang400.v1.033` → `aops:20260823205341790371_6715` 1997 IMC | International Contests | IMC：候选对每个n求最小阈值ρ(n)，使乘积为1时∑1/x_i≤∑x_i^r对所有r≥ρ(n)成立；王题只问一个实数r且省略了最优势阈值及对所有更大指数均成立的要求，r与n的依赖和量词不同。
- `wang400.v1.068` → `加试:729` 高联二试2016A第1题：核心任务与条件式相同，但王题额外声明a1至a2016均大于0；候选只说实数，2015条递推只强制前2015项为正而a2016可负或零，可行域条件不完全相同。
- `wang400.v1.075` → `加试:3310` 中国TST2021第22题：核心是同一循环相邻差分最值，但候选为x_i²且差为x_{i+1}−x_{i−1}并只求最大值，王题为x_i³且差为x_{i−1}−x_{i+1}并问最值，指数与结论范围不同。
- `wang400.v2.018` → `加试:2686` 美国数学奥林匹克2024第6题：候选(USAMO2024)与王题同为l-大子集族、同一二次型下求最大c，仅候选要求n>2而王稿写n≥2，n=2边界条件不同。
- `wang400.v2.025` → `加试:1286` IMOSL代数2007第6题：同为Σa_i²=1下估计循环Σa_i²a_{i+1}，但候选给严格界12/25，王稿给≤√2/3，常数不同。
- `wang400.v2.027` → `aops:20260823205341858217_12983` China National Olympiad | 2002 China National Olympiad | National and Regional Contests：候选CMO2002与王题条件与结论相同，仅候选要求a_1>0而王稿允许a_1≥0，零边界条件不同。
- `wang400.v2.048` → `aops:20260823205341740219_951` 2009 China Team Selection Test | 2009 Contests | AoPS Yearly Contest Collections：候选China TST2009为2XYΣ|x_i−y_j|≥X²Σ|y_j−y_l|+Y²Σ|x_i−x_k|，王稿写成反向的≤，方向相反（m=1,n=2,x=1,y=(1/2,1/2)时王稿不成立）。
- `wang400.v2.049` → `aops:20260823205341762059_3501` 2017 Contests | 2017 China Team Selection Test | AoPS Yearly Contest Collections：候选China TST2017要求n≥4且x_i非负，王稿只写n≥3且未限定符号，缺少非负性与n≥4条件。
- `wang400.v2.074` → `aops:20260823205341857870_12944` 1995 China National Olympiad | China National Olympiad | National and Regional Contests：候选与王题同为10个两两不同正整数在循环下标下最小化∑a_ka_{k+1}，但候选总和为1995而王题为100，且候选仅写‘自然数’、王题明确为‘正整数’。
- `wang400.v2.091` → `加试:354` 女子2017第5题：候选与王题都属于端点0=x_0<...<x_n=1的右端点加权黎曼和的最优统一下界问题，但候选用x_k^2且只求常数c，王题用x_k^3且结论为1/4+λ/n。
- `wang400.v3.039` → `aops:20260823205341904308_18205` 2018 Thailand TST | Thailand Team Selection Test | National and Regional Contests：核心同为对1…100的排列取连续三项中位数集合的元素和最小化，但候选未声明下标循环，按字面只取1≤i≤98，不含跨越首尾的三项，与王题的下标循环条件不同。
- `wang400.v3.059` → `aops:20260823205341857870_12944` 1995 China National Olympiad | China National Olympiad | National and Regional Contests：同为固定总和下对环状相邻积和求极值，但该题为10个两两不同自然数和1995且只求最小值，本题为100个非增非负整数和2024并兼求最大值，参数与条件不同。
- `wang400.v4.015` → `加试:3343` 中国TST2023第11题：候选同求三元{±1}乘积和的绝对值下界且核心方法相同，但候选结论为>n²/3，王题写成>n²/2，常数不同。
- `wang400.v4.024` → `加试:817` 高联二试2022A第3题：候选与王题同属单调至k后归零的非负整数分布矩最优化，但候选固定Σa=100、Σja=2022并最小化Σj²a，王题固定Σa=27、Σja=2682、Σj²a=266428而最小化Σj³a，常数、矩次与目标均不同。
- `wang400.v4.058` → `加试:3275` 中国TST2019第23题：候选1的三个等式/大小条件与结论均同 Wang，但只求所有整数 n，Wang 求所有实数 n，结论的取值域不同。
- `wang400.v4.059` → `加试:1276` IMOSL代数2006第2题：候选2恰是 Wang 在 K=1 时的卷积递推 Σa_{n−k}/(k+1)=0 及 a_n>0 的结论，Wang 则对任意正整数 K 证明 K 重卷积版本，参数 K 更一般。

这些不是「拒绝」，而是 **待裁决**：可用于并题/校勘核对，不应直接写作出处。

## 相似题分组（120 题、243 条 related 候选）

`source_candidate_groups.json` 给出三组结构相同的数据：
- `same_statement_groups`：同题面候选，按 source_id 聚类（78 组）；
- `statement_difference_groups`：同核心有差异，按 source_id 聚类（23组）——待裁决；
- `related_pending_groups`：相似/同主题，按 source_id 聚类（165组）——只作检索线索。

`research_queue.json` 的14个队列都已刷新 `source_candidate_occurrences` / `source_candidate_count`（同题面或差异候选）与 `related_pending_occurrences` / `related_pending_count`（相似待裁决）。

## 方法与下一步

1. 本地题库 22,798 条：字符4-gram TF-IDF 取每道王卷题 top-5（`bank_similarity_candidates.json` 保存 top-5 原候选）。
2. 8个AI审阅批次对 2000 个（王卷题面, 候选题面）对逐条给 verdict+一句理由：same_statement / same_core_different_statement / related / unrelated；没有把「分词相似」直接当同题。
3. 题面自注线索另核：`v1.021`（25GMO）→ CGMO 2025 P6，`v1.081`（2019 联赛）→ 高联二试2019A第2题；web_search 复核。
4. 目前仍有205题在 top-5 内没有足够近似；下一步按队列先做高相似候选的原始赛题核对，并尝试题目库外检索（指数/常数/变量结构匹配、官方赛题/论坛/PDF 文字检索）；不能把同主题 related 强晋升为同题。

## 产物

- `source_provenance.json` — v0.3.0，400 items，逐条含 top-5 的 2000 个判定与理由；
- `source_candidate_groups.json` — 同题面 / 差异待裁决 / 相似待裁决的分组；
- `bank_similarity_candidates.json` — 400×top-5 原候选及分数；
- `research_queue.json` — 14队列与题源/待裁决计数；
- `source_finding_report.md` — 本报告。
