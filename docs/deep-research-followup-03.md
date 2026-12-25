> **后继勘误（v2.33.0，follow-up-04 §1）**：本文的有限层轮廓近似式 `F_J` 漏写了因子 `p^{βJ}`（β=α+1）。正确式为 `F_J(θ)=θ^β p^{βJ} Δ̂_J(θ)`，其中 `Δ̂_J` 是 Δ_n 在节点 n=θp^J 上的线性插值；网格点处 `F_J(a/p^J)=a^βΔ_a`。连续对数周期轮廓的极限结论仍成立，但须使用 follow-up-04 的修正归一化。

# Olympiad-KB 深度研究续篇03：p-adic 对数周期轮廓、循环群函数方程与 Legendre 递推商空间

**研究定位：** 延续前两份深度研究备忘录，进一步研究王永喜021、有限域函数方程及 Algebra 100 第043题。

**交付性质：** 独立数学研究备忘录，供后续知识库归档。没有修改任何正式知识库版本或另一个 Agent 的工作。所有证明均为 AI 独立推导，尚未经过独立数学专家审定。

---

# 一、王永喜021：归一化误差收敛到连续的对数周期轮廓

上一轮已经证明
\[
C_n\longrightarrow L=\frac{p-1}{2(p-\rho)},
\qquad \rho=p^{-\alpha},
\]
并且
\[
L-C_n=\Theta(n^{-(\alpha+1)}).
\]
同时，归一化误差 \(n^{\alpha+1}(L-C_n)\) 没有单一极限。

本轮进一步证明：它不是无规则振荡，而是渐近跟随一个连续的对数周期函数。

## 1. 递归概率树

记
\[
\beta=\alpha+1,\qquad
\Delta_n=L-C_n,\qquad
D_n=1-2\rho C_n.
\]
当 \(n=ap+b\)、\(0\le b<p\) 时，定义
\[
H_n=\frac b{D_{a+1}}+\frac{p-b}{D_a}.
\]
每一个长度为 \(a+1\) 的子类获得的最优质量为
\[
A_{\rm hi}(n)=\frac{D_{a+1}^{-1}}{H_n},
\]
每一个长度为 \(a\) 的子类获得的最优质量为
\[
A_{\rm lo}(n)=\frac{D_a^{-1}}{H_n}.
\]
它们满足
\[
bA_{\rm hi}(n)+(p-b)A_{\rm lo}(n)=1.
\]

精确缺口递推为
\[
\boxed{
\Delta_n=\frac{\rho}{p}
\left[
bA_{\rm hi}(n)\Delta_{a+1}
+(p-b)A_{\rm lo}(n)\Delta_a
\right].
}\tag{1}
\]

把每个子类的质量 \(A_{\rm hi}\) 或 \(A_{\rm lo}\) 解释为一条树边的转移概率，就得到一棵概率质量树。

令
\[
K=\lfloor\log_p n\rfloor,\qquad
\theta_n=\frac n{p^K}\in[1,p).
\]
经过 \(K\) 层后，所有叶子的长度只能是
\[
q=\lfloor\theta_n\rfloor
\quad\text{或}\quad q+1.
\]
记 \(\pi_n\) 为叶子长度为 \(q+1\) 的总概率。反复使用(1)得到
\[
\boxed{
n^\beta\Delta_n
=\theta_n^\beta
\left[(1-\pi_n)\Delta_q+\pi_n\Delta_{q+1}\right].
}\tag{2}
\]

## 2. 大节点的转移概率渐近均匀

已知
\[
0<\Delta_n\le Lp^\beta n^{-\beta}.
\]
又有
\[
D_n=D_\infty+2\rho\Delta_n,\qquad
D_\infty=\frac{p(1-\rho)}{p-\rho}>0.
\]
所以
\[
D_n=D_\infty+O(n^{-\beta}),\qquad
D_n^{-1}=D_\infty^{-1}+O(n^{-\beta}).
\]

对节点 \(N=ap+b\)，由于子节点大小为 \(a\) 或 \(a+1\)，且 \(a\asymp N\)，可得
\[
\boxed{
A_{\rm hi}(N)=\frac1p+O(N^{-\beta}),\qquad
A_{\rm lo}(N)=\frac1p+O(N^{-\beta}).
}\tag{3}
\]
常数只依赖于 \(p,\alpha\)。

因此，在父节点大小至少为 \(p^j\) 的一层，实际的 \(p\) 个子节点转移分布与均匀分布之间的总变差距离至多为
\[
O(p^{-\beta j}).
\]
把树的前 \(K-J\) 层与均匀分支树耦合，并对各层误差求和，得到：
\[
\boxed{
d_{\rm TV}(\text{实际深度 }K-J\text{ 节点分布},
\text{均匀分布})
\le C p^{-\beta J}.
}\tag{4}
\]

## 3. 连续轮廓的构造

固定 \(J\ge1\) 和整数 \(q\in\{1,\ldots,p-1\}\)。

对任意整数
\[
N\in[q p^J,(q+1)p^J],
\]
令 \(\pi_{N,J}^{(q)}\) 表示从大小 \(N\) 的节点出发，按最优质量树继续分裂 \(J\) 层后，落在大小 \(q+1\) 叶子上的概率。

将这些离散值在整数节点之间作线性插值，记所得连续函数为
\[
\Pi_{J,q}(x),\qquad x\in[q p^J,(q+1)p^J].
\]
对 \(\theta\in[q,q+1]\)，定义
\[
\boxed{
F_J(\theta)=
\theta^\beta
\left[
(1-\Pi_{J,q}(\theta p^J))\Delta_q
+\Pi_{J,q}(\theta p^J)\Delta_{q+1}
\right].
}\tag{5}
\]

在整数 \(\theta=q\) 处，左侧区间的插值概率等于1，右侧区间的插值概率等于0，所以两侧都给出
\[
F_J(q)=q^\beta\Delta_q.
\]
因此 \(F_J\) 在 \([1,p]\) 上连续。又因为
\[
p^\beta\Delta_p=L=\Delta_1,
\]
故
\[
F_J(1)=F_J(p)=L.
\]

结合(4)，对任意 \(n\) 且 \(K\ge J\)，有统一估计
\[
\boxed{
\left|n^\beta\Delta_n-F_J(\theta_n)\right|
\le C_1p^{-\beta J}.
}\tag{6}
\]
其中 \(C_1\) 与 \(n,J\) 无关。

取一列满足 \(n_K/p^K\to\theta\) 的整数，并比较不同 \(J\) 的近似式(6)，可得
\[
\sup_{\theta\in[1,p]}|F_J(\theta)-F_{J'}(\theta)|
\le C_1(p^{-\beta J}+p^{-\beta J'}).
\]
所以 \(F_J\) 一致收敛到一个连续函数 \(F:[1,p]\to\mathbb R\)，且
\[
F(1)=F(p)=L.
\]

最终得到本轮核心定理：

\[
\boxed{
n^{\alpha+1}(L-C_n)
=F\!\left(\frac n{p^{\lfloor\log_p n\rfloor}}\right)+o(1).
}\tag{7}
\]

令
\[
\Psi(t)=F(p^t),\qquad 0\le t\le1,
\]
并以周期1延拓，则
\[
\boxed{
n^{\alpha+1}(L-C_n)
=\Psi(\{\log_p n\})+o(1).
}\tag{8}
\]
这里 \(\Psi\) 是连续的1周期函数。这是一个严格的**对数周期渐近轮廓**，而不是单一渐近常数。

## 4. 稠密的精确取值公式

若
\[
\theta=\frac a{p^r}\in[1,p],
\qquad a\in\mathbb Z,
\]
取 \(n=a p^{K-r}\)。前 \(K-r\) 层均为完全等分，因此
\[
\Delta_{a p^{K-r}}
=\left(\frac{\rho}{p}\right)^{K-r}\Delta_a.
\]
代入(7)可得
\[
\boxed{
F\!\left(\frac a{p^r}\right)=a^\beta\Delta_a.
}\tag{9}
\]
所有这样的 \(\theta\) 在 \([1,p]\) 中稠密，因此(9)在理论上唯一确定整个连续轮廓 \(F\)。

## 5. 两个精确不同的轮廓值

对 \(\theta=1\)，
\[
F(1)=L.
\]

对
\[
\theta=\frac{p+1}{p},
\]
由 \(p+1\) 分裂成一个长度2的子类和 \(p-1\) 个长度1的子类，得
\[
\boxed{
F\!\left(\frac{p+1}{p}\right)
=
\left(\frac{p+1}{p}\right)^\beta
\left[
L-\frac1{4\left(p-\frac{p-1}{2}\rho\right)}
\right].
}\tag{10}
\]
该值严格大于 \(L\)。为核实这一点，令
\[
B(\rho)=
\frac{L-\frac1{4(p-\frac{p-1}{2}\rho)}}{L}
=
\frac{p[2p-3-(p-2)\rho]}
{(p-1)[2p-(p-1)\rho]}.
\]
则
\[
B'(\rho)=
\frac{p(3-p)}
{(p-1)[2p-(p-1)\rho]^2}.
\]
若 \(p\ge3\)，因 \(0<\rho<1\)，有
\[
B(\rho)\ge B(1)=\frac p{p+1},
\]
故
\[
\frac{F((p+1)/p)}L
=\left(\frac{p+1}{p}\right)^{\alpha+1}B(\rho)
\ge\left(\frac{p+1}{p}\right)^\alpha>1.
\]
若 \(p=2\)，则 \(B(\rho)=2/(4-\rho)\)，所需不等式等价于
\[
3(3/2)^\alpha+2^{-\alpha}>4.
\]
左侧在 \(\alpha=0\) 等于4，且其一阶导数为正并递增，故对 \(\alpha>0\) 严格成立。

因此 \(F\) 非常数，(8)中的对数周期振荡是真实存在的。

例如 \(p=2,\alpha=1\)：
\[
\begin{array}{c|c}
\theta & F(\theta)\\ \hline
1&1/3\\
5/4&50/123\\
3/2&3/7\\
7/4&196/471\\
2&1/3
\end{array}
\]
这些值全部由(9)精确得到。

**数学意义：** 任意长度的最优值并非只以某个幂次收敛到极限；其首阶误差由整数长度在 p-adic 尺度上的位置控制，形成连续的对数周期轮廓。

---

# 二、有限域函数方程：推广到任意循环指标群

前两轮研究了
\[
f(mx+b)=\sum_{j=0}^{m-1}f(x+jh)
\]
在 \(\mathbb F_p\) 上的解数。本轮将定义域推广到任意有限循环群，并允许函数值落在不同特征的有限域中。

## 1. 一般定理

设
- \(N\ge2\)；
- \(K=\mathbb F_q\) 是特征为 \(\ell\) 的有限域；
- \(h\in(\mathbb Z/N\mathbb Z)^\times\)；
- \(m\) 满足 \(\gcd(m,N)=1\)，且 \(m\ne1\) 在 \(K\) 中成立；
- \(b\in\mathbb Z/N\mathbb Z\)。

考虑
\[
\boxed{
f(mx+b)=\sum_{j=0}^{m-1}f(x+jh),
\qquad f:\mathbb Z/N\mathbb Z\to K.
}\tag{11}
\]
令
\[
\phi(x)=mx+b\pmod N,
\]
并记 \(r(\phi)\) 为该置换的循环轨道数。

则
\[
\boxed{
\dim_K\{\text{解 }f\}=r(\phi)-1,
\qquad
\#\{f\}=q^{r(\phi)-1}.
}\tag{12}
\]

## 2. 证明

令
\[
(Tf)(x)=f(x+h),\qquad (Mf)(x)=f(mx+b).
\]
因为
\[
TM=MT^m,
\]
原方程可写为
\[
Mf=(I+T+\cdots+T^{m-1})f.
\]
作用 \(T-I\) 得
\[
M(T^m-I)f=(T^m-I)f.
\]
令
\[
g=(T^m-I)f.
\]
于是
\[
g(\phi(x))=g(x),\qquad \sum_xg(x)=0.
\]

由于 \(mh\) 仍是循环群的生成元，算子 \(T^m-I\) 的像恰好是所有总和为零的函数，核为常数函数。故每个零和函数 \(g\) 都可以恢复为某个 \(f_0\)。

令
\[
E(x)=f_0(mx+b)-\sum_{j=0}^{m-1}f_0(x+jh).
\]
由 \(g\) 的 \(\phi\)-不变性，
\[
E(x+h)-E(x)=0.
\]
由于 \(h\) 生成整个循环群，\(E\) 为常数。给 \(f_0\) 加唯一常数 \(C\)，使误差变为
\[
E+(1-m)C=0.
\]
条件 \(m\ne1\) 保证该修正唯一。

所以原方程的解与 \(\phi\)-不变且总和为零的函数一一对应。

## 3. 为什么零和条件恰好减少一个自由度？

\(\phi\)-不变函数在每个轨道 \(O\) 上取一个常数 \(c_O\)。总和条件是
\[
\sum_{O}|O|c_O=0\quad\text{在 }K\text{ 中}.
\]
需要证明这是一条非零线性约束。

若 \(\ell\nmid N\)，各轨道长度之和为 \(N\)，所以不可能所有轨道长度都被 \(\ell\) 整除。

若 \(\ell\mid N\)，写
\[
N=\ell^aM,\qquad \ell\nmid M.
\]
由中国剩余定理，
\[
\mathbb Z/N\mathbb Z
\cong\mathbb Z/\ell^a\mathbb Z\times\mathbb Z/M\mathbb Z.
\]
因为 \(m\ne1\pmod\ell\)，所以 \(m-1\) 在 \(\mathbb Z/\ell^a\mathbb Z\) 上可逆，仿射映射在该分量有唯一不动点。另一方面，\(\mathbb Z/M\mathbb Z\) 上的轨道长度之和为 \(M\)，而 \(\ell\nmid M\)，故至少有一个轨道长度不被 \(\ell\) 整除。将它与前一分量的不动点配对，得到原置换中一个长度不被 \(\ell\) 整除的轨道。

因此总和约束非零，恰好减少一个自由度，得到(12)。

## 4. 原有限域定理是特例

取 \(N=p\)、\(K=\mathbb F_p\)、\(h=1\)。由于 \(m\ne1\pmod p\)，仿射映射有唯一不动点；其余 \(p-1\) 个元素分成
\[
\frac{p-1}{\operatorname{ord}_p(m)}
\]
个轨道。因此
\[
r(\phi)-1=\frac{p-1}{\operatorname{ord}_p(m)},
\]
恰好恢复原题解数。

### 计算核验

对 \(2\le N\le12\)、值域特征 \(\ell\in\{2,3,5,7\}\)，穷举所有满足条件的 \(m,b,h\)，共构造 **4,280** 个有限域线性系统。高斯消元得到的零空间维数全部等于 \(r(\phi)-1\)。

---

# 三、Algebra 100 第043题：Legendre 奇偶子空间与递推初值

本轮进一步规范此前的“充要条件”表述，并明确模 \(p^2\) 使用时的条件。

## 1. 递推多项式商空间

定义
\[
J_n(t)=P_n^{\rm Leg}(1-2t)
=\sum_{k=0}^n(-1)^k\binom nk\binom{n+k}{k}t^k.
\]
它满足
\[
J_n(1-t)=(-1)^nJ_n(t).
\]

设 \(R(t)\in\mathbb Z[t]\) 为首一 \(2r\) 次多项式，满足
\[
R(1-t)=R(t).
\]
设线性泛函 \(\mathcal L\) 满足
\[
\mathcal L(RQ)=0
\]
对任意 \(Q\in\mathbb Q[t]\) 成立。这正是相应 \(2r\) 阶递推关系的线性泛函形式。

令
\[
s=t(1-t).
\]
次数小于 \(2r\) 的反射偶多项式空间的基为
\[
1,s,\ldots,s^{r-1};
\]
反射奇多项式空间的基为
\[
(2t-1),(2t-1)s,\ldots,(2t-1)s^{r-1}.
\]

另一方面，\(J_0,J_2,\ldots,J_{2r-2}\) 的次数分别为 \(0,2,\ldots,2r-2\)，且首项系数非零，因此构成偶空间的一组基；\(J_1,J_3,\ldots,J_{2r-1}\) 构成奇空间的一组基。

故得到精确的线性代数充要判据：
\[
\boxed{
\mathcal L(J_{2k})=0\quad(k\ge0)
\iff
\mathcal L(s^j)=0\quad(0\le j<r).
}\tag{13}
\]
以及
\[
\boxed{
\mathcal L(J_{2k+1})=0\quad(k\ge0)
\iff
\mathcal L((2t-1)s^j)=0\quad(0\le j<r).
}\tag{14}
\]
这里的充要性是在特征零的多项式空间上陈述的。

## 2. 显式初值条件

若 \(\mathcal L(t^k)=U_k\)，则偶条件(13)等价于
\[
\boxed{
\sum_{k=0}^{j}(-1)^k\binom jk U_{j+k}=0,
\qquad 0\le j<r.
}\tag{15}
\]
奇条件(14)等价于
\[
\boxed{
\sum_{k=0}^{j}(-1)^k\binom jk
(2U_{j+k+1}-U_{j+k})=0,
\qquad 0\le j<r.
}\tag{16}
\]

## 3. 模 \(p^2\) 使用时的严谨边界

若只要求模 \(p^2\) 的同余，则(15)、(16)是充分条件：因为递推可消去 \(R Q\)，余式由相应的 \(s^j\) 或 \((2t-1)s^j\) 线性组合给出。

若要把模 \(p^2\) 的条件也写成有限组 Legendre 初值的充要条件，还需检查基变换矩阵在 \(\mathbb Z/p^2\mathbb Z\) 上可逆。

- 偶基的对角系数为 \(\binom{4k}{2k}\)（差一个符号）；
- 奇基与 \((2t-1)s^k\) 的对角系数为 \(\binom{4k+2}{2k+1}/2\)（差一个符号）。

因此，当
\[
\boxed{p>4r-2}
\]
时，这些对角系数均与 \(p\) 互素，基变换矩阵在模 \(p^2\) 下可逆。此时(15)、(16)也分别等价于前 \(r\) 个相应 Legendre 基值模 \(p^2\) 为零。

这一区分避免把特征零下的充要性未经检查地移植到模 \(p^2\) 的环上。

## 4. 四阶递推

取
\[
R(t)=s^2+cs+d
=t^4-2t^3+(1-c)t^2+ct+d.
\]
对应递推
\[
U_{k+4}-2U_{k+3}+(1-c)U_{k+2}+cU_{k+1}+dU_k=0.
\]

偶 Legendre 子空间消去的充要初值条件为
\[
U_0=0,\qquad U_1=U_2.
\]
奇 Legendre 子空间消去的充要初值条件为
\[
2U_1-U_0=0,\qquad
-2U_3+3U_2-U_1=0.
\]

当这些条件作为整数恒等式成立时，相应的模 \(p^2\) 组合数同余对全部相应奇偶素数成立。

---

# 四、本轮验证

| 方向 | 核验 | 结果 |
|---|---|---|
| p-adic 轮廓 | 精确递归与线性插值近似，\(p=2,3\)、多组 \(\alpha\)、多层 \(J\) | 误差随 \(J\) 按几何速度下降 |
| p-adic 精确取值 | \(p\)-进有理尺度 \(a/p^r\) | 与 \(a^{\alpha+1}\Delta_a\) 完全一致 |
| 循环群函数方程 | 4,280个有限域线性系统 | 全部维数吻合 |
| Legendre 子空间 | 偶/奇多项式基变换 | 对角系数与模数条件核对通过 |

计算只用于辅助检查，连续轮廓的一致收敛、循环群函数方程的轨道计数以及递推商空间的充要性均由上述证明给出。

---

# 五、建议沉淀为三项独立数学资产

| 研究对象 | 新的一般成果 | 研究方向 |
|---|---|---|
| 王永喜021 | 连续对数周期轮廓、稠密精确取值、误差首阶渐近 | p-adic 极值、离散尺度不变性 |
| 有限域函数方程 | 任意循环指标群上的轨道计数定理 | 差分算子、群作用、仿射动力 |
| Algebra 100 第043题 | Legendre 奇偶子空间与反射不变递推的充要判据 | 正交多项式、递推算子、模同余 |

**本轮没有发布新的知识库版本。** 这些成果应先作为独立研究档案交由知识库维护流程复核，再决定是否进入可信证明层。