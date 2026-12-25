# Olympiad-KB v2.13.0 续作报告

日期：2026-12-25（Asia/Shanghai）  
基线：本地 v2.12.0；本轮在用户指出上一轮提前停止后继续推进。  
所有新增内容均为 AI 生成的研究整理，不是独立专家审稿，也不是学生实证。

## 一、数学发现层：76 → 90 份版本级档案

`research/lecture-imports/discovery/cases.json` 新增 **14** 份 `as_stated` 版本级研究档案（`batch6`），每份沿用 `proof_ref` + `proof_sha256` + 四维操作 + 迁移/边界/探索的结构。

| 领域 | occurrence | 机制摘要 |
|---|---|---|
| 函数方程 | lecture24.functional.001 | 比较 (a,b) 与 (0,a+b) 两赋值消外层 f，b=0 得可加性，解 f≡0 或 kn+c |
| 函数方程 | lecture24.functional.006 | x=e^t, cosh 型 d’Alembert 方程；偶奇分解→A x+D/x，正性定系数 |
| 函数方程 | lecture24.functional.015 | 值域差集 A−A=R；在 A 与 A−A 上分别得二次公式，比较出 c=1 |
| 函数方程 | lecture24.functional.018 | 阈值归纳 n≥k⇒f(n)≥k → f(n)≥n → 严格递增 → f(n)<n+1 |
| 多项式/矩阵 | lecture24.algebra100.007 | companion matrix 特征值；||C||_F²=n−1+Σ|a|²，酉三角化得 Σ|z|²≤n |
| 三次矩/证书 | lecture24.algebra100.021 | 归一化 M=max|y|；1/3−t+4/3·t³=(4/3)(t−1/2)²(t+1)≥0 给 |Σt|≤n/3 |
| 四次和 | lecture24.algebra100.022 | A²=U+2Σpair；2D Cauchy + (Σa_i b_i)² 的交叉项符号抵消 |
| 单位根 | lecture24.algebra100.025 | cos²=(1+cos2θ)/2、单位根和给 Σcos²=n/2−1；逐点 Cauchy 后除2 |
| 双重 AM–GM | lecture24.algebra100.036 | 固定 I 先 AM–GM 负幂；I 内所有 m 子集再用 AM–GM；双计数 |
| 复圆盘 | lecture24.algebra100.039 | w=1/z=r e^{iθ}，r≤cosθ<1；cos 分支/Bernoulli/arccos 严估 |
| 二次型 | basic-ineq.204 | 8(x²+3xy+4y²)−7(x+y)²=(x+5y)²；等号 x=5/2,y=−1/2 |
| 乘积约束 | basic-ineq.205 | 展开=4xy−(x+y−z)²；使 z 最小，AM–GM 与 √z 平方分解 |
| 根式极值 | basic-ineq.211 | Σ(a²+2bc)=36；立方根凹性；差式 (a−b)(a+b−2c) 分类等号 |
| 匹配 AM–GM | basic-ineq.215 | 2a²+b²=a²+a²+b²≥3(a²b)^{2/3}；2/a+1/b≥3/(a²b)^{1/3}；相乘 |

计数（`discovery/manifest.json`）：records **90**、distinct occurrences **89**、canonical candidates **89**、operations **239**、tags **329**、method_profiles **13**、version-specific proofs **3**。

新增 38 条四维操作、50 个新结构/方法标签；`tag-index.json` 已按记录顺序重建。

## 二、核心不等式方法研究：20 → 24 份方法档案

新增 4 个核心方法（`research/algebra/inequalities/method-research.json`）：

| 方法 | section | 核心内容 | case_relations |
|---|---:|---|---:|
| 补项拆项与配权 AM–GM | 1.1 | 补常数/倒数/分母因子使乘积成常数：x_i^i+(i−1)≥i x_i；x³/[(1+y)(1+z)]+(1+y)/8+(1+z)/8≥3x/4；IMO2012P2 拆 1 连乘望远镜 | 5 |
| 拉格朗日恒等式与成对差平方 | 5.1 | Σ_{i<j}(a_i−a_j)²=nΣa²−(Σa)²；排序最小间隔、中心化、Cauchy；三条案例 | 3 |
| 奇圈交替破缺与删元配对 | 11.8 | 奇圈相邻差符号不能全严格交替 → 连续单调三项；EGMO2016P1、Russian2009P8、Putnam1996B3 删元归纳 | 3 |
| 部分和的离散裂项：单调核与立方差分 | 12.5 | x_i²/(1+s_i)²≤1/(1+s_{i−1})−1/(1+s_i)；a u²/(1−a)≤(v³−u³)/3 的严格余量 | 2 |

- catalog `method_research_ids` 覆盖 24 节。
- `method-relations.json` 52 → **65** 条（新增 13 条 `direct_application`，每条带真实 `solution_id`）。
- `coverage.json` / `docs/coverage.md`：methods 20 → **24**；sections_with_methods 20 → **24**。
- 所有方法的 review 仍为 `AI re-derived; not independently reviewed`，teaching 为 `case-based research hypothesis`。

## 三、验证

- `python kb.py validate --release` → **ok**（version 2.13.0，manifest 501 文件指纹）。
- `python tools/research_lecture.py verify` → **ok**（90 records / 89 occurrences / 89 canonical / 239 ops / 329 tags / 13 methods / 3 version proofs）。
- 全量测试 **88 项通过**（计数断言已更新到 v2.13）。
- 核心不等式其余计数保持：246 案 / 289 推导 / 723 操作 / 87 专题 / 9 工具 / 15 增补。
- 默认 lecture 可见主解仍为 149 条直接存证、165 条可用（含 16 条 primary_reference）。

## 四、边界与未完成

- 新增 14 份 discovery 和 4 个方法档案均为 AI 重构；`independent_expert_review: false`、无学生证据。
- 没有新增外部来源核验、原始 PDF 或新官方题目。
- GitHub push 仍未完成：远端 main 仍为 v2.10.0（`8b5950fb`）；v2.11、v2.12、v2.13 都在本地，等待一次 GitHub 设备授权后分三个版本补推。
- 任务量仍有空间：剩余直接可见主解尚未全部 discovery；更多核心方法节（如 4.5、5.10、6.x、11.x）可继续做。
