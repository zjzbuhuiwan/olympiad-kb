# v2.4 讲义导入与数学质量审校

## 数据统计
- version: 2.4.0-lecture-import-candidate
- kind: standalone_additive_import_not_full_upstream_release
- uploaded_files: 20
- unique_sources: 18
- unique_pdf_pages: 322
- case_records: 209
- source_records: 229
- reviewed_proofs: 12
- issues: 25
- cross_repository_deduplication: not_run_upstream_v2.3_absent
- policy: 数学正确性为准入门槛；优先不同题型；多解按价值收录；未经复证只用于研究检索。

## 系列统计
- algebra100: 89
- functional: 41
- polynomial: 18
- inequality_training: 30
- complex61_80: 20
- algebra_test_20261031: 5
- inequality_test_20261031: 6
## 主要发现
- 《代数100题》实际 TeX 有连续1—89题，缺90—100题，不虚构缺题。
- 两份141—150不等式讲义以及两份42—47多项式讲义分别字节完全相同，原上传别名保留。
- 第61—80题对话版与修订版按20个编号关联；两版本仍分开保存，尤其61和71。此系列与《代数100题》的61—80编号不是同一系列。
- 两份测试只含参考答案，缺独立完整题面；不得从答案擅自确定题设。
- 讲义中对官方真题的校勘声明尚未独立核验。
- 209条为编号级记录，不是跨所有资料及既有仓库去重后的新题数量。

## 数学复导成果
### lecture24.algebra100.038 — 代数100题 第38题

**版本：** as_stated

对复数 $x,y$ 定义 $d(x,y)=|x-y|/\sqrt{(1+|x|^2)(1+|y|^2)}$，证三角不等式。

定义 $U(z)=(2\operatorname{Re}z,2\operatorname{Im}z,|z|^2-1)/(1+|z|^2)$。直接平方知 $\|U(z)\|=1$；由内积
$U(x)\cdot U(y)=[4\operatorname{Re}(x\bar y)+(|x|^2-1)(|y|^2-1)]/[(1+|x|^2)(1+|y|^2)]$，
得 $\|U(x)-U(y)\|^2=4|x-y|^2/[(1+|x|^2)(1+|y|^2)]$。于是 $2d(x,y)=\|U(x)-U(y)\|$，由欧氏三角不等式得证。

**发现：** 分母 1+|z|² 提示球面归一化。

**边界：** 弦长不是球面弧长。

### lecture24.algebra100.054 — 代数100题 第54题

**版本：** as_stated

设 $f(x)=\sum_{k=0}^n {n\choose k}a_k x^k(1-x)^{n-k}$，$0\le a_k\le1,0<x<1$，证 $f'(x)^2\le nf(x)(1-f(x))/[x(1-x)]$。

令 $w_k={n\choose k}x^k(1-x)^{n-k}$，则 $\sum w_k=1$。对生成函数 $(1-x+xt)^n$ 在 $t=1$ 求一、二阶导，得 $\sum kw_k=nx,\sum(k-nx)^2w_k=nx(1-x)$。逐项求导得 $x(1-x)f'=\sum w_k(k-nx)(a_k-f)$。加权柯西给出 $x^2(1-x)^2 f'^2\le nx(1-x)\sum w_k(a_k-f)^2$。又 $\sum w_k(a_k-f)^2=\sum w_ka_k^2-f^2\le f-f^2$，因 $a_k^2\le a_k$。除以正量即得结论。

**发现：** Bernstein 权重和为1，微分产生 k-nx。

**边界：** 区间 a_k∈[0,1] 保证方差上界。

### lecture24.algebra100.064 — 代数100题 第64题

**版本：** as_stated

设整数 $0\le r\le n\le m-2$，证 $\sum_{k=0}^r(-1)^k{m+n-2(k+1)\choose n}{r\choose k}>0$。

把二项式系数写成 $[t^n](1+t)^{m+n-2-2k}$。原和等于
$[t^n](1+t)^{m+n-2-2r}((1+t)^2-1)^r=[t^{n-r}](1+t)^{m+n-2-2r}(2+t)^r$。
记 $E=m+n-2-2r\ge2(n-r)\ge n-r\ge0$。展开的系数均非负，且取第二因子的常数项和第一因子的 $t^{n-r}$ 项产生正贡献 $2^r{E\choose n-r}>0$，故原和严格为正。

**发现：** 相邻上标差2提示 (1+t)^2-1。

**边界：** 必须核对指数非负和正贡献。

### lecture24.functional.001 — 第 1 题（IMO 2019 P1）：复合式怎样逼出可加性

**版本：** as_stated

求所有 $f:\mathbb Z\to\mathbb Z$，使 $f(2a)+2f(b)=f(f(a+b))$。

记 $c=f(0)$。比较 $(a,b)$ 和 $(0,a+b)$，得 $f(2a)+2f(b)=c+2f(a+b)$。令 $b=0$ 得 $f(2a)=2f(a)-c$。代入得 $f(a+b)=f(a)+f(b)-c$。故 $f-c$ 在整数域可加，由正负整数加法归纳，$f(n)=kn+c$，$k,c\in\mathbb Z$。代入原式得 $2k=k^2,(2-k)c=0$，即 $f\equiv0$ 或 $f(n)=2n+c$。两类直接代入均满足。

**发现：** 右端只依赖 a+b。

**边界：** 实数域可加性不自动蕴含线性。

### lecture24.functional.022 — 第22题（俄罗斯数学奥林匹克 2014，十年级）：平方比较如何推出全局上界

**版本：** as_stated

设 $f:\mathbb R\to\mathbb R$，对 $x>y$ 有 $f(x)^2\le f(y)$。证明 $0\le f(t)\le1$。

由 $f(t+1)^2\le f(t)$ 得非负性。若 $f(t)>1$，固定 $s<t$，对任意正整数 $m$ 将 $[s,t]$ 等分为 $m$ 段，逐段从右往左应用题设得 $f(s)\ge f(t)^{2^m}$。右端随 $m$ 无界，矛盾。因此 $f(t)\le1$。常函数 $f\equiv c$，$0\le c\le1$，均满足，界可达到。

**发现：** 固定左端，避免迭代时控制对象随次数改变。

**边界：** 实数域可任意细分，整数域不可直接使用。

### lecture24.polynomial.042 — 第 42 题：七个实根与稀疏多项式

**版本：** as_stated

七次首一实多项式 $x^7+a_6x^6+\cdots+a_0$ 有七个互异实根，求七个系数中零的最大个数。

引理：含 $t$ 个非零单项式的实多项式至多有 $t-1$ 个互异正根。$t=1$ 显然；除去最低次幂不改变正根，求导后恰有 $t-1$ 个非零项，归纳与罗尔定理给出引理。对 $P(-x)$ 同理，故 $7\le2(t-1)+1$，即 $t\ge4$。七个待考察系数至少三个非零，至多四个零。$x(x^2-1)(x^2-4)(x^2-9)=x^7-14x^5+49x^3-36x$ 有七个互异实根且达到四个零系数。

**发现：** 用非零项数限制根数，而不是直接求根。

**边界：** 正、负、零根需分开计数。

### lecture24.polynomial.048 — 第 48 题：偶数个质因子与抽屉原理

**版本：** as_stated

称 $N\ge2$ 为好数，若质因子数（计重数）为偶数。问是否存在2018个互异正整数 $a_j$，使 $\prod_j(k+a_j)$ 对 $1\le k\le2018$ 均为好数。

令 $\lambda(m)=(-1)^{\Omega(m)}$，其中 $\Omega$ 为质因子数（计重数），由唯一分解知 $\lambda(uv)=\lambda(u)\lambda(v)$。每个正整数 $a$ 给出符号向量 $(\lambda(a+1),\dots,\lambda(a+2018))$，至多 $2^{2018}$ 种。取 $2017\cdot2^{2018}+1$ 个不同正整数，抽屉原理保证2018个互异 $a_j$ 的向量完全相同。对每个 $k$，$\lambda(\prod_j(k+a_j))=\varepsilon_k^{2018}=1$，且乘积至少2，故答案为存在。

**发现：** 只需相同符号重复偶数次，不必指定每个符号。

**边界：** 偶数个因子是抵消的关键。

### lecture24.polynomial.054 — 第 54 题：单位圆外的最小模

**版本：** as_stated

设 $0<a<1$，$f(z)=z^2-z+a$。证明每个 $|z|\ge1$ 的复数都有某个 $|z_0|=1$ 使 $|f(z_0)|\le|f(z)|$。

若 $a\le1/4$，根 $(1\pm\sqrt{1-4a})/2$ 都在 $(0,1)$；若 $a>1/4$，两根共轭且模为 $\sqrt a<1$。写 $z=ru$，$|u|=1,r\ge1$，取 $z_0=u$。对任一根 $w$，$|ru-w|^2-|u-w|^2=(r-1)(r+1-2\operatorname{Re}(u\bar w))\ge0$，因 $\operatorname{Re}(u\bar w)\le|w|<1$。两根的距离比较相乘即得结论，$r>1$ 时严格。

**发现：** 先研究根位置，而不展开四次式。

**边界：** 根在圆外时径向距离未必增大。

### lecture24.inequality_training.141 — 第141题：三角形边长与对偶差量

**版本：** as_stated

设 $a,b,c$ 为三角形三边，$A=\sum_{\rm cyc}(a^2+bc)/(b+c)$，$B=1/\sqrt{xy}+1/\sqrt{yz}+1/\sqrt{zx}$，$x=a+b-c,y=b+c-a,z=c+a-b$。证 $AB\ge9$。

设 $s=a+b+c=x+y+z$。通分得 $A-s=[(a^2-b^2)^2+(b^2-c^2)^2+(c^2-a^2)^2]/[2(a+b)(b+c)(c+a)]\ge0$。又 $x,y,z>0$，由 AM–GM 与分式柯西，$B\ge\sum_{\rm cyc}2/(x+y)\ge9/s$。故 $AB\ge9$，等号当且仅当 $a=b=c$。

**发现：** 齐次次数相反，等边构型给出相容等号。

**边界：** 三角形条件只用于 B；A 的界对任意正数成立。

### lecture24.inequality_training.191 — 第191题：利用约束制造分子与分母的配对

**版本：** positive_real_variant

修正版：正实数 $a,b,c$ 满足 $a^2+b^2+c^2=1/2$，证 $\sum_{\rm cyc}(1-a^2+c^2)/[c(a+2b)]\ge6$。

由 $1=2(a^2+b^2+c^2)$，得 $1-a^2+c^2-2c(a+2b)=(a-c)^2+2(b-c)^2\ge0$。每项分母为正，故至少为2。循环相加即得6，等号当且仅当 $a=b=c=1/\sqrt6$。原正整数版本平方和至少3，题设无解，只是空真。

**发现：** 从分母系数反推平方分组。

**边界：** 修正版不能冒充原始或官方题面。

### lecture24.inequality_training.192 — 第192题：从相邻乘积判断临界维数

**版本：** as_stated

求所有整数 $n\ge2$，使任意正实数 $x_i$ 都满足 $(\sum x_i)^2\ge n\sum x_ix_{i+1}$（循环）。

$n=2$ 时差为 $(x_1-x_2)^2$；$n=3$ 时差为 $\frac12\sum_{\rm cyc}(x_i-x_{i+1})^2$；$n=4$ 时差为 $(x_1+x_3-x_2-x_4)^2$。当 $n>4$，取 $x_1=x_2=1$，其余为 $\varepsilon>0$，令 $\varepsilon\to0^+$，左右端分别趋于4与 $n>4$，故充分小的正 $\varepsilon$ 给出反例。答案恰为2、3、4。

**发现：** 两点集中时左端不随维数增长。

**边界：** 严格正变量不能直接取零，须用正参数。

### lecture24.complex61_80.061 — 第61题

**版本：** corrected_n_ge_1

给定实数 $x_0,\ldots,x_n$，何时存在实数 $y_0,\ldots,y_n$ 使 $z_0^2=\sum_{k=1}^n z_k^2$，其中 $z_k=x_k+iy_k,n\ge1$？

设 $X=x_0^2,S=\sum x_k^2,Y=\sum y_k^2$（和从1到n）。比较实虚部得 $Y-y_0^2=S-X,\sum x_ky_k=x_0y_0$。柯西得 $Xy_0^2\le SY$，代入得 $(S-X)(Y+X)\ge0$，故 $X\le S$（若第二因子为0则 $X=0$）。当 $n\ge2$ 且 $X\le S$，取 $y_0=0$，向量 $y$ 与 $x$ 正交、长度为 $\sqrt{S-X}$。若长度为0取零向量；否则 $S>0$ 且正交补至少一维，故存在。两实数等式均成立。$n=1$ 时 $z_0=\pm z_1$，要求 $X=S$，亦可令虚部均为零实现。故 $n\ge2$ 的充要条件为 $X\le S$，$n=1$ 为 $X=S$。

**发现：** 必要性控制长度，充分性还要核对方向存在。

**边界：** 原对话版 n=1 结论及构造不可引用。

## 问题隔离清单
- lecture24.inequality_training.137 | counterexample_verified | 原命题为假。 证据：a=2,b=c=1/10,d=50，乘积1，变量和52.2，正向循环比值和46.002，反向501.09。
- lecture24.inequality_training.147 | counterexample_verified | 右端误用了 a-a 二次型；混合项修订不是原题。 证据：n=1,a_1=1,b_1=0,c_1=1，左端0，右端1/4。
- lecture24.inequality_training.191 | empty_domain_verified | 正整数原题无可行解；正实数变式已证明。 证据：平方和至少3>1/2。
- lecture24.complex61_80.061 | counterexample_verified | 原对话稿的 n=1 结论及充分性构造错误。 证据：n=1,x_0=0,x_1=1，平方相等要求 z_0=±z_1，实部无法匹配。
- lecture24.complex61_80.071 | needs_review | 修订稿按集合不计重复元素；须核对原题语义。
- lecture24.functional.006 | needs_review | 值域更强；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.013 | needs_review | 迭代次数记号差异；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.015 | needs_review | 竞赛年份题号更正；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.019 | needs_review | 欧拉函数记号；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.020 | needs_review | 有界条件缺失；无界版本未完整分类；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.021 | needs_review | 幂记号与正变量；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.023 | needs_review | 公式差异改变结论；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.024 | needs_review | 加强结论待复证；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.026 | needs_review | 指数2与3版本答案不同；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.031 | needs_review | 自然数是否含0；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.037 | needs_review | 迭代次数 n 与 f(n) 不同；属讲义校勘声明，未独立核对官方题面。
- lecture24.functional.040 | needs_review | 赛事编号更正；属讲义校勘声明，未独立核对官方题面。
- lecture24.polynomial.046 | needs_review | 讲义报告原 TeX 多余公式结束符。
- lecture24.polynomial.052 | needs_review | 讲义明确使用狄利克雷定理，需标注先修门槛。
- lecture24.polynomial.053 | needs_review | 讲义提醒括号位置影响题义。
- lecture24.inequality_training.200 | needs_review | 首项有未定义 x；讲义提出替换为1，未独立核对原题。
- lecture24.algebra_test_20261031.001 | proof_error_verified | 由 Q+S≥38·2022 与 Q≥9S²/2022 推出 9S²/2022+S≥38·2022 的推理无效。原试题题面未上传，不判定原题真假。 证据：Q≥L 且 Q+S≥C 不蕴含 L+S≥C。
- lecture24.algebra100.056 | needs_review | 允许 x_i=0 但分母含乘积，需校勘定义域。
- lecture24.algebra100.083 | needs_review | 定义 z_1 至 z_{2m}，求和却从0开始。
- lecture24.algebra100.087 | needs_review | 原文缺少明确的非零整数解存在性陈述，待校勘。
## 后续合并原则
先按既有正式题目ID、规范化题面和数学语义逐条比对，不自动合并题号相同的不同系列。
原文件指纹、题面版本、解法复证状态分别记录。新增证明通过数学审校后才挂接正式方法关系；
未核的章节归属不等于实际方法应用。保留 v2.3 的全部原始数据。
