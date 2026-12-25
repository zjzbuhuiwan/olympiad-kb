# Olympiad-KB v2.15.0 续作报告

日期：2026-12-25（Asia/Shanghai）  
基线：v2.14.0；新增内容全为 AI 研究整理，`independent_expert_review=false`。

## 一、数学发现：104 → 118（batch8，14 份）

| 领域 | occurrence | 机制摘要 |
|---|---|---|
| Bernstein导数 | lecture24.algebra100.054 | x(1−x)f′=Σw_k(k−nx)(a_k−f)；加权Cauchy与二项方差；a_k²≤a_k |
| 形式幂级数 | lecture24.algebra100.059 | L A^K=(−1)^K；A=−L^{−1/K}；∫(1−t)^s 给 U 正系数，广义二项式复合 |
| 二项式系数和 | lecture24.algebra100.064 | 二项式系数→[t^n](1+t)^E((1+t)²−1)^r=[t^{n−r}](1+t)^E(2+t)^r，系数全正 |
| 迭代方程 | lecture24.functional.013 | 轨道最小元、单射⇒f²(n)=n 对合；奇偶排除非平凡二循环；scope=bank_statement_corrected |
| 迭代方程 | lecture24.functional.037 | 对称性⇒f(f(m))=f(m)+1；代回 (f(m)−1)(f(n)−1)=mn；scope=corrected |
| Liouville/抽屉 | lecture24.polynomial.048 | λ(m)=(−1)^Ω(m)完全乘性；2017·2^2018+1 个a→2018个同符号向量→积好 |
| 取整 | lecture24.inequality_training.132 | (a+c)(b+d)≥(√ab+1)²；n=⌈√ab⌉ 落区间 |
| 约束配方 | lecture24.inequality_training.191 | 1=2Σa²；分子−2c(a+2b)=(a−c)²+2(b−c)²；scope=positive_real_variant |
| 复数平方 | lecture24.complex61_80.061 | X=x0²,S=Σx_k²；实虚分离+Cauchy⇒X≤S；正交补构造充分；n=1要X=S；scope=corrected_n_ge_1 |
| 根式 | basic-ineq.161 | 补u=√[2ab/(a+b)]；√A+√u≤√[2(a+b)]；Σ1/u²=Σ1/a≤3；Σu≥3 |
| ±1计数 | basic-ineq.163 | 相邻配对y_j∈{−1,0,1}；区间和=2前缀差；两两差≤1⇒值域{0,1}或{−1,0}；2·3^n−2^n |
| 逐项放缩 | basic-ineq.165 | (1+xt)(x+t)−x(1+t)²=t(x−1)²≥0；t=y+z→x/(x+y+z)；循环和1 |
| 复数投影 | complex-poly-l6.003 | Σ|x|+Σ|y|≥1→一坐标绝对值和≥1/2→按正负分→一组≥1/4→子集 |和|≥1/4 |
| 最小间距 | lingyu-ineq.080 | 排序 b_j−b_i≥(j−i)d；nS=(Σb)²+Σpair diff²；Σ(j−i)²=n²(n²−1)/12 |

计数：records **118**、distinct occurrences **117**、canonical **117**、operations **309** (+34)、tags **422** (+45)、method_profiles 13、version proofs 3。

## 二、核心不等式方法：28 → 32

| 方法 | section | 核心 | 关系 |
|---|---:|---|---:|
| 排序不等式与逆序交换 | 3.2 | 相邻逆序交换差 2(x_i−x_j)(z_j−z_i)≥0；重排/权降序；3案例 | 3 |
| 配方法：平移等号点、约束吸收与新变量 | 5.7 | 差≥0，等号点平移；约束消常数；分式换新变量成平方和；3案例 | 3 |
| 只去证明最简命题：局部基例与归约 | 6.1 | 先证三元/四元/二元局部引理，再按块/删除/归纳到一般；4案例 | 4 |
| 平方消去绝对值与平方差递推 | 9.1 | 非负平方；|a|≥|b+c|平方相加得和0；平方差 telescope + 奇偶；2案例 | 2 |

- method-relations 78 → **90**（新增 12 条 `direct_application`，每条带 solution_id）。
- coverage：methods 28 → **32**，sections_with_methods 28 → **32**。
- 所有新增方法 `AI re-derived; not independently reviewed`。

## 三、验证

- `kb.py validate --release` → **ok**（2.15.0，manifest 502 文件指纹）
- `tools/research_lecture.py verify` → **ok**（118 records / 117 occurrences / 117 canonical / 309 ops / 422 tags / 13 methods / 3 version proofs）
- **88 tests OK**
- 其他核心数保持 246案 / 289推导 / 723操作 / 87专题 / 9工具 / 15增补。

## 四、边界

- 全部新增为 AI 重构，无外部来源核验、无学生实证。
- 该版推 GitHub：main/tag/release/assets 见 v2.15.0 Release。
