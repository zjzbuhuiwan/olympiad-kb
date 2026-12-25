# Olympiad-KB v2.14.0 续作报告

日期：2026-12-25（Asia/Shanghai）  
基线：已推送的 v2.13.0；所有新增内容为 AI 研究整理，`independent_expert_review=false`。

## 一、数学发现层：90 → 104 份版本级档案

`research/lecture-imports/discovery/cases.json` 新增 batch7 的 **14** 份记录（13 条 `as_stated`，1 条 `bank_statement_corrected`）。

| 领域 | occurrence | 机制摘要 |
|---|---|---|
| 向量内积 | lecture24.algebra100.005 | 各平衡式与 a_i v_i 内积求和；i<j 配对贡献 −a_i a_j/‖v_i−v_j‖，总和0 |
| 正定核 | lecture24.algebra100.006 | 1/(1+‖i−j‖)=∫t^{|i−j|}；递推单位向量 Gram 表示 + 积分 |
| Gram | lecture24.algebra100.009 | 两个3阶Gram的Schur逐项乘积仍为Gram（张量积）；行列式即目标 |
| 递推 | lecture24.algebra100.040 | 特征根λ、μ；d_n=a_n−λa_{n−1}，d_n=b_n/c+μd_{n−1}>0 → a_n>0 |
| Bernstein基 | lecture24.algebra100.073 | x^i(1−x)^{n−i}≤(1−i/n)(1−x)^n+(i/n)x^n；负系数反号+端点 |
| 函数方程 | lecture24.functional.002 | (s,t)可行域 t≥s²/4 满像；共同辅助t₀消因子→f(s)/s=c→f=±x |
| 函数方程 | lecture24.functional.023 | 对数换元 g(ut+vs)≤…；取u=v=r/2并 r↔1/r → g(t)=C/t；scope corrected |
| 函数方程 | lecture24.functional.038 | f²=P 时 f与P交换；P²给二周期点；二元集上平方不能是换位 |
| 稀疏多项式 | lecture24.polynomial.042 | t非零项至多t−1正根（Rolle）；P(x),P(−x)→t≥4；构造4个零系数 |
| 2-adic重数 | lecture24.polynomial.051 | |t|≥2非根→只1；2^m | f(−1) 且 |f(−1)|≤2021<2^11→m≤10；超递增奇指数构造 |
| 圆盘零点 | lecture24.polynomial.054 | 两根在单位圆内；|ru−w|≥|u−w|（r≥1）→|f(z)|≥|f(u)| |
| Nesbitt余量 | basic-ineq.164 | 通分D(...)=Σab(a−b)²(4a²+7ab+4b²)+2abc·Schur≥0 |
| 最优参数 | basic-ineq.201 | 全零给k≥−4；L−2Σpair=4+Σ(a_i−a_j)²+非负高次项→k=−4 |
| 正交和 | lingyu-ineq.085 | ∑(1−Aa_i−Bb_i)²=n−A²−B²→A²+B²≤n |

计数：records **104**、distinct occurrences **103**、canonical **103**、operations **275**（+36）、tags **377**（+48）、method_profiles 13、version proofs 3。

## 二、核心不等式方法：24 → 28

| 方法 | section | 核心 | case relations |
|---|---:|---|---:|
| 依符号调整权重与共同标杆 | 4.5 | f(t)(w(t)−w(t₀))≥0 同号配权；基准分母；Σf=0 → Σf·w≥0 | 4 |
| 切断归纳法：选极值/中位边并做回代 | 6.2 | 极值/加权中位/最早断点切两半 + 强归纳；CGMO奇偶分组；CTST断点r | 5 |
| 离散介值法：沿小步长路径寻找近零缺口 | 11.4 | 相邻交换/前缀后缀使D跨0，每步≤2 → |D|≤1；跨段积封口 | 2 |
| 合并变量：平滑两端与归纳降维 | 7.5 | 合并最小两正项增/保持目标→两正项；凸性/次可加性归纳合并 | 2 |

- method-relations：65 → **78**（新增 13 条 `direct_application`，每条有真实 solution_id）。
- coverage：methods 24 → **28**，sections_with_methods 24 → **28**。
- 所有新增方法 review 仍为 `AI re-derived; not independently reviewed`。

## 三、验证

- `kb.py validate --release` → **ok**（2.14.0，manifest 501 文件指纹）。
- `tools/research_lecture.py verify` → **ok**（104 records / 103 occurrences / 103 canonical / 275 ops / 377 tags / 13 methods / 3 version proofs）。
- **88 tests OK**。
- 其他核心数保持 246案/289推导/723操作/87专题/9工具/15增补。
- 默认 lecture 可见 149 直接存证、165 可用（含16 primary_reference）不变。

## 四、边界

- 全部 batch7 与4个方法档案为 AI 重构/研究假设；无外部来源核验、无学生实证。
- 该版已推 GitHub：main / tag / release / assets 见仓库 Release v2.14.0。
