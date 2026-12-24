# Olympiad-KB v2.5：本批讲义归档报告

## 范围
20份PDF，289页，20个不同SHA-256指纹；133个题号位置，131处有题面（包含错误题面），2个缺失题号。这里不是131道净新增真题；尚未取得历史仓库完成跨库去重。

| 系列 | 题号位置 | 有题面 |
|---|---:|---:|
| 不等式基础真题训练 161–190、201–222 | 52 | 50 |
| 复数与多项式第六讲 | 13 | 13 |
| 易湃代数81–100 | 20 | 20 |
| 凌禹不等式76–100 | 25 | 25 |
| Algebra 100 Problems 36–45、96–100 | 15 | 15 |
| 代数竞赛四题 | 4 | 4 |
| 20261107联赛模拟加试 | 4 | 4 |
| 合计 | 133 | 131 |

## 状态
- reviewed_ai: 9；本轮完整复导、默认可检索，但并非独立专家认证。
- replacement_candidate: 1；Algebra 100 Problems 第38题，与上一轮题面一致。复向量证明可缩短原主解，未直接覆盖历史主档。
- pending_review: 113；正式证明留空。并非认定原解错误。
- false_original: 8；原题错误，正式证明留空，诊断见下表。
- missing_statement: 2；原题216、217未给出。
另有8个修订线索记录，仅是候选，不计入133个题号位置。

## 校勘记录
| ID | PDF页码范围 | 类型 | 说明 |
|---|---|---|---|
| basic-ineq.216 | 8–8 | missing_statement | 讲义明确记载原题集跳过此题号；不生成题面、答案或证明。 |
| basic-ineq.217 | 8–9 | missing_statement | 讲义明确记载原题集跳过此题号；不生成题面、答案或证明。 |
| basic-ineq.170 | 16–17 | false_original_statement | 原式第二项非齐次；取 (a,b,c)=(1/10,1/5,3/10)，原式左端为 63/20<5。讲义另有齐次修正版，不能当作原题。 |
| basic-ineq.178 | 10–12 | false_original_statement | 原式含 a^4−4b²c²；取 a=b=c=1，循环和为 −9/2<0。修正版改为 a^4−b²c²，另待复证。 |
| basic-ineq.214 | 5–7 | false_original_statement | 讲义记录原式右方括号外漏平方；n=1、a1=2013 时原式不成立。修订版独立待核。 |
| lingyu-ineq.086 | 1–3 | false_original_statement | 严格不等式在所有 a_i=0 时失败（0<0）。补充不全为零的版本另待复证。 |
| lingyu-ineq.095 | 6–7 | false_original_statement | n=2、a=(1,2)、b=(2,1)，原式左端1、右端4。对称化修订属于研究建议。 |
| lingyu-ineq.097 | 4–6 | false_original_statement | N=3、n=m=1、a_i=1 时原式左端1/2、右端3/2；n>N 还会出现未定义下标。修订求和上限为 N，另待复证。 |
| lingyu-ineq.100 | 12–15 | false_original_statement | n=2、a=(2,1)、b=(1,1) 时原式左端2/3、右端1。将固定 a1 改为 ai 是待核修订。 |
| algebra100.042 | 7–12 | false_original_statement | 单位圆上的根不必是单位根。取 α=√2，P(z)=z²−2cos(2πα)z+1，f(x)=cos(2παx)+cos(2π(α+1)x)。有界且满足 P 所对应平移方程；若 T>0 为周期，f(T)=2 迫使 αT 与 (α+1)T 都为整数，进而 T 与 √2T 同为整数，矛盾。 |
| basic-ineq.172 | 3–4 | review_required | 讲义说明题号后含上一题孤立推导式；本档仅索引后续 a,b,c 命题。 |
| basic-ineq.189 | 11–13 | review_required | 实数根式要求 0<d≤1；须核对原题定义域。 |
| basic-ineq.215 | 7–8 | review_required | 讲义指出参考证明串题；拒绝旧参考证明，现有重写解答待复证。 |
| lingyu-ineq.089 | 7–10 | review_required | 原平方和上限 n 与100个变量不一致；讲义采用100，题面版本待确认。 |
| lingyu-ineq.090 | 10–11 | review_required | 循环下标 x_{n+1}=x_1 是讲义解释，待核原件。 |
| yipai-algebra.084 | 10–13 | review_required | 原式有负幂，为 Laurent 多项式；零点讨论须限定 z≠0。 |
| mock-20261107.001 | 1–3 | review_required | 讲义补充 G≠D；另使用外公切线交点有限等非退化条件。未完成几何复证。 |
| mock-20261107.003 | 6–7 | review_required | 讲义依赖 Tao 对数平均 Elliott 定理，并将奇素因子解释为不同奇素因子；定理适用性及题意待核，不作联赛标准解。 |
| algebra-four-202611.001 | 2–5 | review_required | 讲义标为修订旧题；旧题版本未提供，暂不替换旧档。 |
| basic-ineq.209 | 10–12 | review_required | 讲义称补全原参考解的关键分式步骤；目前未独立复证。 |
| basic-ineq.201 | 2–3 | source_answer_correction | 讲义将参考答案4修正为−4；本轮通过展开及取等复核。 |

## 完整复导与替换候选

### algebra100.038 · replacement_candidate

出处：Algebra_100_Problems_36-40_Rewritten.pdf，PDF 第 7–9 页（精确页内起止位置见 cases.json）。

题目：对复数 x,y，定义 d(x,y)=|x−y|/√[(1+|x|²)(1+|y|²)]。证明对任意复数 x,y,z 有 d(x,y)≤d(x,z)+d(z,y)。

证明：乘以公共正因子 √[(1+|x|²)(1+|y|²)(1+|z|²)] 后，利用 C² 中的向量恒等式 (x−y,z(x−y))=(x−z,y(x−z))+(z−y,x(z−y))。取欧氏范数并用三角不等式，得到 |x−y|√(1+|z|²)≤|x−z|√(1+|y|²)+|z−y|√(1+|x|²)。除以公共因子即证。

机制：复向量、三角不等式、共同分母；先修：复数模、欧氏范数。

### basic-ineq.181 · reviewed_ai

出处：Inequalities_181-190_Analysis.pdf，PDF 第 2–3 页（精确页内起止位置见 cases.json）。

题目：对任意实数 a,b，证明 (a⁴+a²b²+b⁴)/3 ≥ (a³b+ab³)/2。

证明：将两端之差乘6，展开为 (a−b)²(2a²+ab+2b²)。第二因子等于 (3/2)(a²+b²)+(1/2)(a+b)²≥0，且仅在 a=b=0 时为0。因此原式成立，等号当且仅当 a=b。

机制：等号因子、平方和、正定二次型；先修：因式分解。

### basic-ineq.201 · reviewed_ai

出处：不等式基础真题训练201-210_深度解析.pdf，PDF 第 2–3 页（精确页内起止位置见 cases.json）。

题目：求最小实数 k，使任意四个实数 a_i 满足 L=∑_{i<j<l}(1+a_i²)(1+a_j²)(1+a_l²)≥2∑_{i<j}a_i a_j−k。

证明：取全部 a_i=0 得 k≥−4。展开 L=4+3∑a_i²+2∑_{i<j}a_i²a_j²+∑_{i<j<l}a_i²a_j²a_l²。利用 3∑a_i²−2∑_{i<j}a_i a_j=∑_{i<j}(a_i−a_j)²，得 L−2∑_{i<j}a_i a_j≥4。故最小 k=−4。取等必须所有 a_i 相等且四次项为零，故全零。

机制：参数最优性、平方差、非负余项；先修：展开、平方和。

### basic-ineq.202 · reviewed_ai

出处：不等式基础真题训练201-210_深度解析.pdf，PDF 第 3–4 页（精确页内起止位置见 cases.json）。

题目：正实数 a,b,c 满足 a²+b²+c²+(a+b+c)²≤4。证明循环和 ∑(ab+1)/(a+b)²≥3。

证明：令 x=(a+b)/2，y=(b+c)/2，z=(c+a)/2，则 x²+y²+z²≤1，且 ab=x²−(y−z)²。故 (ab+1)/(a+b)²≥(2x²+2yz)/(4x²)=1/2+yz/(2x²)。循环求和并对 yz/x²、zx/y²、xy/z²（乘积为1）用 AM–GM，得下界3。等号恰在 x=y=z 且 x²+y²+z²=1，即 a=b=c=1/√3。

机制：两两和换元、平方差、AM–GM；先修：均值不等式。

### complex-poly-l6.001 · reviewed_ai

出处：complex_polynomials_L6_P1-4_retypeset.pdf，PDF 第 2–4 页（精确页内起止位置见 cases.json）。

题目：是否存在2023次整系数多项式 f，使每个整数 n 的正次迭代值 f(n), f(f(n)), … 两两互素？

证明：取 f(x)=x^2023−x+1。因为 f(0)=f(1)=1，归纳有 f^{∘t}(x)−1 被 x 在 Z[x] 中整除（代入 x=0 即可）。设 a_i=f^{∘i}(n)，i<j，则 a_j=1+a_i H(a_i)，H∈Z[x]，故 gcd(a_i,a_j)=1。该等式也覆盖 a_i=0 的情形。

机制：同余不变量、迭代、贝祖等式；先修：整系数多项式、整除、最大公因数。

### complex-poly-l6.002 · reviewed_ai

出处：complex_polynomials_L6_P1-4_retypeset.pdf，PDF 第 4–6 页（精确页内起止位置见 cases.json）。

题目：求所有实系数多项式 P，使 P(x)∈Z 蕴含 x∈Z（x∈R）。

证明：若整数 k 满足 |P(k+1)−P(k)|>1，介值定理给出非整数原像对应整数值，矛盾。因此差分在整数点绝对值≤1。次数≥2 时差分为非常数多项式，在正整数序列上无界，故 P 至多一次。常数解恰为非整数常数。若 P(x)=cx+d，c≠0，则每个整数 m 的原像 (m−d)/c 都是整数。取 m=0,1 得 a=−d/c∈Z、b=1/c∈Z\{0}，所以 P(x)=(x−a)/b。反代时 P(x)=m 蕴含 x=a+bm∈Z。

机制：介值定理、差分降次、整数原像；先修：连续性、介值定理、多项式次数。

### complex-poly-l6.005 · reviewed_ai

出处：complex_polynomials_L6_P5-8.pdf，PDF 第 2–4 页（精确页内起止位置见 cases.json）。

题目：求所有实系数多项式 P，使 P(x²)=P(x)P(x+2) 对所有实数 x 成立。

证明：常数解为0、1。非常数解的首项系数 c 满足 c=c²，故首一。原等式是多项式恒等式，因而在复数域成立。任何根 r 的平方迭代 r^{2^k} 仍为根；若 |r|>1 将产生无穷多根，矛盾，故 |r|≤1。又代入 x=r−2 得 (r−2)² 为根，所以 |r−2|≤1。由 2≤|r|+|r−2|≤2，两个单位闭圆盘唯一交点为1，故 r=1。代数基本定理给出 P=(x−1)^d。代回原式可知 d 为任意非负整数均成立，加上零多项式即全部解。

机制：根集闭包、平方轨道、相切圆盘；先修：复数、代数基本定理、多项式恒等式。

### complex-poly-l6.006 · reviewed_ai

出处：complex_polynomials_L6_P5-8.pdf，PDF 第 4–6 页（精确页内起止位置见 cases.json）。

题目：求所有实系数多项式 P，使 P(x+P(x))=P(x)+P(P(x)) 对所有实数 x 成立。

证明：代 x=0 得 P(0)=0。若 d=deg P≥2，设首项为 ax^d，a≠0。差 D=P(P(x)+x)−P(P(x)) 的最高次项来自 ad x P(x)^{d−1}，次数 d(d−1)+1，系数 d a^d≠0。其余同一幂的二项式项次数为 d²−j(d−1)（j≥2），严格更低；低次单项式产生的差次数至多 d(d−2)+1，常数项差为零。故 deg D=d²−d+1>d，与 D=P 矛盾。因此 P(x)=ax（a∈R），包括零多项式；直接代入均成立。

机制：复合多项式、首个不抵消项、次数比较；先修：二项式定理、多项式次数。

### lingyu-ineq.076 · reviewed_ai

出处：lingyu_76_80.pdf，PDF 第 1–3 页（精确页内起止位置见 cases.json）。

题目：证明对每个正整数 n，P_n=∏_{k=1}^n (k²−k+1)/k² < 3/n。

证明：n=1 显然。n≥2 时 nP_n=∏_{k=2}^n(1+1/[k(k−1)])=(3/2)∏_{k=3}^n(1+1/[k(k−1)])。对 k≥3，该因子≤1+1/[k(k−2)]=(k−1)²/[k(k−2)]。两个望远镜乘积给出 nP_n≤(3/2)(n−1)(2/n)=3(n−1)/n<3，n=2 时空乘积亦满足。

机制：乘积拆分、望远镜消去；先修：分式、连乘。

### lingyu-ineq.096 · reviewed_ai

出处：凌禹不等式_96-100题解析_修订版.pdf，PDF 第 2–4 页（精确页内起止位置见 cases.json）。

题目：设 n≥2，正实数 a_i 满足 (∑a_i)(∑1/a_i)≤(n+1/2)²。证明 max a_i≤4 min a_i。

证明：记 m=min a_i、M=max a_i，在倒数和中交换一个最小元与一个最大元，柯西给出 √[(∑a_i)(∑1/a_i)]≥n−2+√(M/m)+√(m/M)。设 t=√(M/m)≥1，则 t+1/t≤5/2，即 (2t−1)(t−2)≤0，故 t≤2。取 M=4m，其余 n−2 个数均为2m，恰达到题设上界，所以4最优。若 M=4m，柯西取等也要求所有中间项等于2m。

机制：极值反序配对、柯西、最优常数；先修：柯西不等式。

## 验证和局限
- PASS verify
- PASS stats
- PASS list
- PASS search 柯西
- PASS case algebra100.038 --research
- PASS review
- PASS variants
- PASS list --series yipai-algebra --research
- PASS 默认拒绝 algebra100.042
- PASS 默认拒绝 basic-ineq.216
- PASS 默认拒绝 algebra100.038
- PASS 默认拒绝 basic-ineq.162

12项检查包含数据一致性、原件指纹、定位文本指纹、默认状态隔离与查询功能；不代表全部数学证明经审查。页级抽取公式可能错位，以PDF原页为准。未完成历史库合并、全库语义去重、其他113题的完整复证，也未复核所有评分标准。初次子进程批测超时中断，已改为进程内执行并完成上述检查。
