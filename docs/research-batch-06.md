# Olympiad-KB 深度研究批次06：原342题十题初等复导与方法提炼

**基线：** 用户提供的 Olympiad-KB v2.33.0 完整包。  
**范围：** 原342题中的10个待复核 occurrence。  
**研究策略：** 每题独立复导、解释关键操作、核对等号与边界；对其中有价值者补充参数推广或锐性。  
**状态：** 研究交付件，不修改正式知识库、不替另一个 Agent 执行版本合并。10份证明均为 AI 独立复导，尚未经过独立数学专家审稿。

## 一、批次概况

v2.33.0 的 ZIP 完整性及583个受管理文件的 SHA256 指纹均已核验通过。本批从 lecture25 的 `pending_review` 项中选择10题，覆盖：

- 均值与方差；
- 三角形三角函数极值；
- 循环分式与根式估计；
- 乘积换元；
- 参数配权；
- 小数部分与递减权；
- 部分和乘积。

本批不追求把所有题都提升为高等数学问题。大部分证明仅使用 AM–GM、柯西、切比雪夫、平方差、排序、前缀和和简单的函数凹性。

| ID | 题目主题 | 本批研究重点 | 层级建议 |
|---|---|---|---|
| algebra100.096 | AM-GM差与方差 | 双中心对数余项、最佳常数 | 拓展 |
| algebra100.097 | 三角形加权正弦乘积 | 等斜率构造、切线配权 | 进阶拓展 |
| basic-ineq.168 | 根式与循环有理式 | 逐项桥接、循环一项降界 | 核心 |
| basic-ineq.169 | 根式循环和 | 对称中间界、反向排序 | 进阶 |
| basic-ineq.172 | 循环分式 | 两两乘积换元、立方和 | 核心 |
| basic-ineq.182 | 四次根式 | 局部平方差、反向切比雪夫 | 核心 |
| basic-ineq.189 | 带条件根式不等式 | 条件配权、二次函数配方 | 核心 |
| lingyu-ineq.077 | 取整与小数部分 | 分组、首尾配对、递减权 | 进阶 |
| lingyu-ineq.079 | 参数不等式 | 端点归约、前缀平方 | 核心 |
| lingyu-ineq.083 | 部分和乘积 | 逐项配对、阶乘常数 | 核心 |

---

# 二、逐题研究

## 1. algebra100.096：算术—几何平均差的双中心方差控制

设
\[
0<a_1\le\cdots\le a_n,\quad
A=\frac1n\sum a_i,\quad G=(\prod a_i)^{1/n},
\]
\[
V=\frac1n\sum(a_i-A)^2,\quad m=a_1,\ M=a_n.
\]
题目结论为
\[
\boxed{\frac{V}{2M}\le A-G\le\frac{V}{2m}.}
\]

### 独立证明

令
\[
D_c(x)=x-c-c\ln(x/c).
\]
由
\[
D_c(x)=\int_c^x\frac{t-c}{t}\,dt
\]
及 \(m\le x,c,t\le M\)，得到
\[
\frac{(x-c)^2}{2M}\le D_c(x)\le\frac{(x-c)^2}{2m}.
\]

由于几何平均的定义，
\[
\frac1n\sum\ln(a_i/G)=0.
\]
取 \(c=G\)，有
\[
\frac1n\sum D_G(a_i)=A-G.
\]
又
\[
\frac1n\sum(a_i-G)^2=V+(A-G)^2,
\]
故
\[
A-G\ge\frac{V+(A-G)^2}{2M}\ge\frac V{2M}.
\]

再取 \(c=A\)，
\[
\frac1n\sum D_A(a_i)=A\ln(A/G)
=A-G+D_A(G)\ge A-G.
\]
而
\[
\frac1n\sum D_A(a_i)\le\frac V{2m}.
\]
于是得到上界。

### 锐性与研究发现

取 \(n=2\)、\(a_1=m,a_2=M\)，则
\[
\frac{A-G}{V}=\frac2{(\sqrt m+\sqrt M)^2}.
\]
令 \(M/m\to1^+\)，两侧常数 \(1/2\) 均无法改大。

**关键发现：** 下界以几何平均 \(G\) 为中心，上界以算术平均 \(A\) 为中心。两个中心分别消掉不同的误差项：
- 以 \(G\) 为中心，平均对数项恰好为零；
- 以 \(A\) 为中心，方差恰好就是 \(V\)，额外的 \(D_A(G)\) 又非负。

**层级说明：** 证明使用对数余项及其积分表示，适合高年级拓展或教师研究；若要纳入严格无微积分的竞赛核心，还应继续寻找纯代数证明。

---

## 2. algebra100.097：三角形中加权正弦乘积的等斜率构造

对任意正数 \(x,y,z\)，令 \(S=x+y+z\)。证明
\[
\boxed{
(\sin A)^x(\sin B)^y(\sin C)^z
\le
\sqrt{\frac{x^xy^yz^zS^S}
{(x+y)^{x+y}(y+z)^{y+z}(z+x)^{z+x}}}.
}
\]

### 独立证明

令
\[
u=\sqrt{\frac{xyz}{S}},
\]
取锐角 \(\alpha,\beta,\gamma\) 满足
\[
\cot\alpha=u/x,\quad
\cot\beta=u/y,\quad
\cot\gamma=u/z.
\]
则
\[
\cot\alpha\cot\beta+
\cot\beta\cot\gamma+
\cot\gamma\cot\alpha=1.
\]
由余切加法公式，得到
\[
\alpha+\beta+\gamma=\pi.
\]

利用正弦函数在 \((0,\pi)\) 上的凹性，
\[
\sin A\le\sin\alpha+\cos\alpha(A-\alpha)
=\sin\alpha[1+\cot\alpha(A-\alpha)].
\]
定义
\[
r_A=1+\cot\alpha(A-\alpha),
\]
并类似定义 \(r_B,r_C\)。三个 \(r\) 均为正数。于是
\[
\frac{\sin A}{\sin\alpha}\le r_A,
\quad
\frac{\sin B}{\sin\beta}\le r_B,
\quad
\frac{\sin C}{\sin\gamma}\le r_C.
\]
加权 AM-GM 给出
\[
r_A^xr_B^yr_C^z
\le\left(\frac{xr_A+yr_B+zr_C}{S}\right)^S=1,
\]
因为
\[
xr_A+yr_B+zr_C
=S+u[(A-\alpha)+(B-\beta)+(C-\gamma)]=S.
\]
所以候选角 \((\alpha,\beta,\gamma)\) 给出全局最大值。

又
\[
\sin^2\alpha
=\frac1{1+u^2/x^2}
=\frac{xS}{(x+y)(x+z)},
\]
循环相乘即得目标右端。

等号当且仅当
\[
x\cot A=y\cot B=z\cot C=u.
\]

### 推广

对任意 \(r\ge3\) 个角 \(\theta_i\in(0,\pi)\)、\(\sum\theta_i=\pi\) 及正权 \(w_i\)，同一切线—加权AM-GM方法表明最大点唯一，并满足
\[
w_i\cot\theta_i=\lambda.
\]
三角形三权情形还可以显式求出 \(\lambda\)，得到题目中的闭式。

**层级说明：** 这里使用正弦凹性。方法比直接拉格朗日乘数更适合讲解“如何构造共同斜率”，但若严格限定无微积分，仍可继续寻找纯几何证明。

---

## 3. basic-ineq.168：根式—有理式桥接与循环一项降界

证明
\[
\boxed{
\sum_{\rm cyc}\frac{x}{\sqrt{2(x^2+y^2)}}
<
\sum_{\rm cyc}\frac{4x^2+y^2}{x^2+4y^2}
<9.
}
\]

### 独立证明

由
\[
2(x^2+y^2)\ge(x+y)^2
\]
得
\[
\frac{x}{\sqrt{2(x^2+y^2)}}\le\frac{x}{x+y}.
\]
又
\[
\begin{aligned}
&(4x^2+y^2)(x+y)-x(x^2+4y^2)\\
&=3x^3+xy^2+y(2x-y)^2>0,
\end{aligned}
\]
所以
\[
\frac{x}{x+y}<\frac{4x^2+y^2}{x^2+4y^2}.
\]
循环求和得到左侧严格不等式。

对右侧，单项恒有
\[
\frac{4x^2+y^2}{x^2+4y^2}<4.
\]
若 \(x\le y\)，则该项还满足
\[
\frac{4x^2+y^2}{x^2+4y^2}\le1.
\]
三个循环比较 \(x\le y,y\le z,z\le x\) 至少一个成立，故至少一项不超过1，其余两项严格小于4，总和严格小于9。

**迁移：** 循环求和的上界若看起来是 \(3B\)，可检查变量循环次序是否强迫至少一项降到更小的 \(b\)，从而得到 \(2B+b\)。

---

## 4. basic-ineq.169：根式循环和的对称中间界

在 \(a,b,c>0\)、\(a+b+c=3\) 下证明
\[
\boxed{
\sum_{\rm cyc}\frac1{a\sqrt{2(a^2+bc)}}
\ge
\sum_{\rm cyc}\frac1{a+bc}.
}
\]

### 独立证明

令
\[
q=ab+bc+ca,\quad P=(a+b)(b+c)(c+a).
\]
则 \(P=3q-abc\)。

先证明有理式一侧：
\[
\frac9{2q}-\sum_{\rm cyc}\frac1{a+bc}
=\frac1{2q}\sum_{\rm cyc}\frac{(a-b)(a-c)}{a+bc}.
\]
不妨设 \(a\ge b\ge c\)。其中 \(c\) 对应项非负，另外两项合并为
\[
\frac{c(a-b)^2(a+b-c+1)}
{(a+bc)(b+ac)}\ge0.
\]
所以
\[
\sum_{\rm cyc}\frac1{a+bc}\le\frac9{2q}.
\]

再处理根式一侧。平方差恒等式
\[
[(a+b)(a+c)]^2-4a(b+c)(a^2+bc)
=(a-b)^2(a-c)^2\ge0
\]
给出
\[
\frac1{a\sqrt{2(a^2+bc)}}
\ge
\frac{\sqrt{(b+c)/(2a)}}{(a+b)(a+c)}.
\]
记
\[
u_a=\sqrt{\frac{b+c}{2a}},\quad
w_a=\frac1{(a+b)(a+c)}.
\]
在 \(a\ge b\ge c\) 的排序下，\(u_a,u_b,u_c\) 与 \(w_a,w_b,w_c\) 同序。由切比雪夫不等式，
\[
\sum u_aw_a\ge\frac13(\sum u_a)(\sum w_a).
\]
又
\[
\sum w_a=\frac6P,\qquad
u_au_bu_c=\sqrt{\frac P{8abc}}.
\]
令 \(t=(P/(8abc))^{1/6}\ge1\)，则 \(\sum u_a\ge3t\)，从而根式和至少为 \(12t/P\)。

由 \(P=8abc\,t^6\)、\(q=abc(8t^6+1)/3\)，所需只剩
\[
8t^6+1\ge9t^5,
\]
这由 AM-GM
\[
8t^6+1\ge9t^{16/3}\ge9t^5
\]
成立。

等号当且仅当 \(a=b=c=1\)。

**迁移：** 两个循环和不能逐项比较时，寻找一个在对称点取等的共同中间界，分别从两侧估计。

---

## 5. basic-ineq.172：两两乘积换元与循环立方和

证明
\[
\sum_{\rm cyc}\frac{a^2b(b-c)}{a+b}\ge0.
\]

令
\[
x=ab,\quad y=bc,\quad z=ca.
\]
除以 \(abc>0\)，原式化为
\[
\frac{x-z}{y+z}+\frac{y-x}{z+x}+\frac{z-y}{x+y}.
\]
通分后分母为正，分子为
\[
x^3+y^3+z^3-x^2z-y^2x-z^2y.
\]
由
\[
x^2z\le\frac{2x^3+z^3}{3}
\]
及其两次循环式，相加即得
\[
x^2z+y^2x+z^2y\le x^3+y^3+z^3.
\]
故原式成立，等号当且仅当 \(a=b=c\)。

**发现动机：** 分母 \(c(a+b)\) 恰好是 \(ab,bc,ca\) 中两个变量之和；这说明换元不是形式游戏，而是为统一分母结构服务。

---

## 6. basic-ineq.182：四次根式的局部平方差与反向切比雪夫

证明
\[
\sum_{\rm cyc}
\sqrt[4]{\frac{(a^2+b^2)(a^2-ab+b^2)}2}
\le
\frac23(a^2+b^2+c^2)\sum_{\rm cyc}\frac1{a+b}.
\]

局部恒等式
\[
2(a^2+b^2)^3-(a+b)^4(a^2-ab+b^2)
=(a-b)^4(a^2+ab+b^2)\ge0
\]
给出
\[
\sqrt[4]{\frac{(a^2+b^2)(a^2-ab+b^2)}2}
\le\frac{a^2+b^2}{a+b}.
\]
于是只需估计
\[
\sum_{\rm cyc}\frac{a^2+b^2}{a+b}.
\]
不妨设 \(a\ge b\ge c\)，令
\[
A=(a^2+b^2,b^2+c^2,c^2+a^2),
\]
\[
B=(1/(a+b),1/(b+c),1/(c+a)).
\]
两列反序，故反向切比雪夫给出
\[
\sum A_iB_i\le\frac13(\sum A_i)(\sum B_i).
\]
由于 \(\sum A_i=2(a^2+b^2+c^2)\)，目标成立。等号当且仅当 \(a=b=c\)。

**迁移：** “局部根式≤分式”与“整体反向排序”是两个独立步骤；先找出能与倒数权重配对的局部估计，再利用排序，而不是直接合并根号。

---

## 7. basic-ineq.189：条件配权的柯西与二次函数配方

题设
\[
a(c^2-1)=b(b^2+c^2),\quad a\le1,\quad0<d\le1,
\]
证明
\[
d(a\sqrt{1-d^2}+b^2\sqrt{1+d^2})
\le\frac{(a+b)c}{2}.
\]

由条件整理：
\[
(a-b)c^2=a+b^3>0,
\]
所以 \(a>b>0\)。令 \(\lambda=a/b>1,t=d^2\)。加权柯西：
\[
(a\sqrt{1-t}+b^2\sqrt{1+t})^2
\le
\left(\frac{a^2}{\lambda}+b^4\right)
(\lambda(1-t)+1+t).
\]
乘以 \(t\)，并配方：
\[
(\lambda+1)t-(\lambda-1)t^2
\le\frac{(\lambda+1)^2}{4(\lambda-1)}.
\]
同时
\[
\frac{a^2/\lambda+b^4}{\lambda-1}
=b^2\frac{a+b^3}{a-b}=b^2c^2.
\]
合并即得目标。

**新发现：** 条件 \(a\le1\) 在证明中完全未使用，可以删除。

**锐性：** 取 \(a=\varepsilon,b=\varepsilon^2\)、\(c^2=(1+\varepsilon^5)/(1-\varepsilon)\)、\(d=1/\sqrt2\)，令 \(\varepsilon\to0^+\)，左侧除以 \((a+b)c\) 的比值趋于 \(1/2\)。所以常数 \(1/2\) 仍然最佳。

---

## 8. lingyu-ineq.077：小数部分分组与递减权补偿

记 \(r_k=\{kx\},b_k=\lfloor kx\rfloor\)。当 \(x\ge2\) 时逐项成立；当 \(x=1\) 左侧为0。设 \(1<x<2\)，令 \(t=x-1\)。通分：
\[
\frac{r_k}{b_k}-\frac1{2k-1}
=w_k(r_k-x/2),
\quad
w_k=\frac{2k}{(2k-1)b_k}.
\]
因为 \(b_k\) 递增且 \(2k/(2k-1)\) 递减，\(w_k\) 递减。

按 \(\lfloor kt\rfloor\) 将下标分成极大连续组 \(p,\ldots,q\)。组内 \(r_k\) 是递增等差数列；组首 \(r_p\le t\)，组尾 \(r_q<1\)，故
\[
r_p+r_q<t+1=x.
\]
将组内下标首尾配对 \(i+j=p+q\)，有
\[
r_i+r_j<x,\quad r_i\le r_j.
\]
令 \(d_i=r_i-x/2\)，则 \(d_i+d_j<0,d_i<0\)。结合 \(w_i\ge w_j\)，
\[
w_id_i+w_jd_j
=w_j(d_i+d_j)+(w_i-w_j)d_i<0.
\]
奇数组的中间项也为负。逐组求和得到
\[
\sum_{k=1}^n\frac{\{kx\}}{\lfloor kx\rfloor}
<
\sum_{k=1}^n\frac1{2k-1}.
\]

取 \(x=2-\varepsilon\)、\(0<\varepsilon<1/n\)，左边趋于右边，故右侧是最佳上确界，但不取到。

**迁移：** 不要把小数部分全局排序；保留原权重顺序，利用每个等整数部分区间内部的等差结构作首尾配对。

---

## 9. lingyu-ineq.079：参数端点归约与前缀平方

令 \(S_i=x_1+\cdots+x_i\)、\(S=S_n\)。由 \(x_i\le a\)，
\[
S\le an,\qquad S\ge\frac{S^2}{an}.
\]
又
\[
S_i^2-S_{i-1}^2
=x_i(2S_{i-1}+x_i)\le a(2i-1)x_i.
\]
求和得
\[
\sum_{i=1}^n(2i-1)x_i\ge\frac{S^2}{a}.
\]
原式两边关于 \(\lambda\) 都是一次函数，且
\[
F(\lambda)=\left(1-\frac\lambda2\right)F(0)+\frac\lambda2F(2).
\]
所以 \(0\le\lambda\le2\) 时只需证明两个端点。上面的两条估计恰好分别对应 \(\lambda=0,2\)，按非负权重组合即得原式。

等号当且仅当所有 \(x_i=a\)。若 \(n\ge2,\lambda>2\)，取 \(x_1=a,x_2=\cdots=x_n=\varepsilon a\)，令 \(\varepsilon\to0^+\)，即可得到反例。因此参数上端点2是锐的。

**推广：** 对 \(0\le x_i\le a_i\)，令 \(A_i=\sum_{j\le i}a_j\)，则
\[
(\sum x_i)^2\le\sum_i(2A_{i-1}+a_i)x_i.
\]
这是前缀平方差的直接推广。

---

## 10. lingyu-ineq.083：部分和乘积与阶乘常数

设 \(x_i\) 为正整数，令
\[
S_0=1,\qquad S_k=1+x_1+\cdots+x_k.
\]
原式平方并除以 \(\prod x_k\)，化为
\[
\prod_{k=1}^n\frac{S_k^2}{x_k}\ge(n+1)^{n+1}.
\]
由于 \(x_i\ge1\)，有 \(S_{k-1}\ge k\)。又
\[
\frac{S_k^2}{x_k}
=\frac{(S_{k-1}+x_k)^2}{x_k}
\ge4S_{k-1}\ge4k.
\]
所以左边至少为 \(4^nn!\)。

最后令 \(c_m=(m/(m+1))^{m+1}\)。对 \(m\ge2\)，对 \(m\) 个 \((m-1)/m\) 与一个1使用AM-GM，得 \(c_m>c_{m-1}\)。而 \(c_1=1/4\)，故
\[
\frac{n!}{(n+1)^{n+1}}
=\prod_{k=1}^n\left(\frac{k}{k+1}\right)^{k+1}
\ge4^{-n}.
\]
从而 \(4^nn!\ge(n+1)^{n+1}\)，结论成立。

整数条件实际上只通过 \(x_i\ge1\) 起作用，所以结论对任意实数 \(x_i\ge1\) 也成立。

更一般地，若 \(S_0=s>0,x_i\ge c_i>0\)，则
\[
\boxed{
\prod_{k=1}^n
\frac{(s+x_1+\cdots+x_k)^2}{x_k}
\ge4^n\prod_{k=1}^n\left(s+\sum_{i<k}c_i\right).
}
\]
这是可迁移的部分和乘积下界；右端未必是整体最优值，需另查等号能否同时实现。

---

# 三、批次结论与后续安排

## 研究数量

- 选题：10道；
- 独立复导：10份；
- 新提炼的主要操作：至少20项；
- 明确推广或锐性分析：10项；
- 随机数值抽查：每题均通过；数值检查不替代证明。

## 教学层级建议

- **核心竞赛方法：** 168、172、182、189、079、083；
- **进阶结构研究：** 169、077；
- **教师拓展：** 096、097。

096 使用对数余项积分估计；097 使用正弦凹性。两题的结论和证明可靠，但若严格面向无微积分竞赛教学，仍应继续寻找纯初等版本。

## 归档政策

本批10道题在 v2.33.0 中均为 `pending_review`。本报告与结构化 JSON 是待合并研究交付件，不代表正式知识库已更新。原题面、来源ID及原始PDF页码全部保留；任何题面疑点须另立校勘记录，不以复导证明覆盖原题。
