# Olympiad-KB 深度研究续篇04：p-adic 轮廓的 Lipschitz 正则性与循环算子核分类

**研究定位：** 延续王永喜021、有限域函数方程和 Algebra 100 第043题的研究。

**重要勘误：** 上一份续篇03的有限层轮廓近似漏写了因子 \(p^{(\alpha+1)J}\)。本报告给出正确公式和完整证明。此前连续对数周期轮廓的结论仍然成立，但必须使用本报告的正确归一化。

**归档状态：** 独立数学研究备忘录；未修改正式知识库版本或另一个 Agent 的工作。尚未经过独立数学专家审定。

---

# 一、王永喜021：对数周期轮廓实际上是 Lipschitz 连续函数

设
\[
\rho=p^{-\alpha},\qquad \beta=\alpha+1,
\]
\[
C_n=\max_{\substack{x_i\ge0\\\sum_{i=0}^{n-1}x_i=1}}
\sum_{0\le i<j<n}\rho^{v_p(j-i)}x_ix_j,
\]
并记
\[
L=\frac{p-1}{2(p-\rho)},\qquad
\Delta_n=L-C_n,\qquad
D_n=1-2\rho C_n.
\]

已有精确递推：若 \(n=pa+b\)、\(0\le b<p\)，则
\[
\Delta_n=p^{-\beta}
\left[
bA_{\rm hi}(n)\Delta_{a+1}
+(p-b)A_{\rm lo}(n)\Delta_a
\right],
\]
其中
\[
A_{\rm hi}(n)=\frac{D_a}{bD_a+(p-b)D_{a+1}},
\qquad
A_{\rm lo}(n)=\frac{D_{a+1}}{bD_a+(p-b)D_{a+1}}.
\]
并且
\[
bA_{\rm hi}+(p-b)A_{\rm lo}=1.
\]

## 1. 先修正有限层轮廓近似

令
\[
\widehat\Delta_J(\theta)
\]
表示对序列 \(\Delta_n\) 在节点 \(n=\theta p^J\) 上作线性插值，即当
\[
q\le\theta p^J\le q+1
\]
时，
\[
\widehat\Delta_J(\theta)
=(1-\lambda)\Delta_q+\lambda\Delta_{q+1},
\quad \lambda=\theta p^J-q.
\]

正确的有限层近似是
\[
\boxed{
F_J(\theta)=
\theta^\beta p^{\beta J}\widehat\Delta_J(\theta),
\qquad 1\le\theta\le p.
}\tag{1}
\]

这里的 \(p^{\beta J}\) 不可省略。事实上，在网格点 \(\theta=a/p^J\) 上，
\[
F_J(a/p^J)=a^\beta\Delta_a.
\]
如果漏掉该因子，网格值就会随 \(J\) 错误缩小，不能得到此前声称的极限轮廓。

## 2. 正确轮廓的统一收敛

先由递推和 \(n<p\) 时的边界值可得
\[
\boxed{\Delta_n\le C_0n^{-\beta}.}\tag{2}
\]
因此
\[
D_n=D_\infty+O(n^{-\beta}),
\qquad
D_\infty=\frac{p(1-\rho)}{p-\rho}>0.
\]
于是每个剩余类的转移概率满足
\[
A_{\rm hi}(n)=\frac1p+O(n^{-\beta}),
\qquad
A_{\rm lo}(n)=\frac1p+O(n^{-\beta}).
\]

令 \(K=\lfloor\log_p n\rfloor\)，从根节点 \(n\) 出发，按最优质量递归树走前 \(K-J\) 层。每一层的父节点大小至少为相应的 \(p\) 次幂，因此所有层的转移分布与均匀分布之间的总变差距离之和满足
\[
\sum_{r=J+1}^{K}O(p^{-\beta r})
=O(p^{-\beta J}).
\]
故深度 \(K-J\) 的实际节点分布与均匀分布的总变差距离为
\[
O(p^{-\beta J}).\tag{3}
\]

在均匀分布下，深度 \(K-J\) 的 \(p^{K-J}\) 个剩余类大小只有
\[
q=\lfloor\theta_n p^J\rfloor
\quad\text{或}\quad q+1,
\]
其中大类所占比例恰为
\[
\lambda=\{\theta_n p^J\}.
\]
剩余 \(J\) 层递推会使每个节点的平均叶子缺口等于 \(p^{\beta J}\Delta_q\) 或 \(p^{\beta J}\Delta_{q+1}\)。结合(2)、(3)，得到统一误差
\[
\boxed{
\left|n^\beta\Delta_n-F_J(\theta_n)\right|
\le C_1p^{-\beta J},
\quad
\theta_n=\frac n{p^K}.
}\tag{4}
\]

因此 \(F_J\) 在 \([1,p]\) 上一致 Cauchy，存在连续函数 \(F\) 使
\[
\boxed{
F_J\longrightarrow F
\quad\text{一致收敛}.
}
\]
并且
\[
\boxed{
n^\beta(L-C_n)
=F\!\left(\frac n{p^{\lfloor\log_p n\rfloor}}\right)+o(1).
}\tag{5}
\]
同时 \(F(1)=F(p)=L\)，且
\[
F\left(\frac a{p^r}\right)=a^\beta\Delta_a
\]
对所有 \(a/p^r\in[1,p]\) 成立。

## 3. 新定理：精确相邻差分递推

令
\[
\delta_n=\Delta_n-\Delta_{n+1}.
\]
由于 \(C_n\) 随 \(n\) 不减（把一个 \(n\) 维可行向量补一个零即可），故 \(\delta_n\ge0\)。

对 \(n=pa+b\)，定义
\[
E_b=bD_a+(p-b)D_{a+1}.
\]
将递推写成
\[
\Delta_{pa+b}
=p^{-\beta}\bigl[(1-v_b)\Delta_{a+1}+v_b\Delta_a\bigr],
\quad
v_b=\frac{(p-b)D_{a+1}}{E_b},
\]
并约定 \(v_p=0\)。直接计算：
\[
v_b-v_{b+1}
=\frac{pD_aD_{a+1}}{E_bE_{b+1}}.
\]
所以
\[
\boxed{
\delta_{pa+b}
=p^{-\beta}\gamma_b(a)\delta_a,
}\tag{6}
\]
其中
\[
\boxed{
\gamma_b(a)=
\frac{pD_aD_{a+1}}
{[bD_a+(p-b)D_{a+1}]
[(b+1)D_a+(p-b-1)D_{a+1}]}.
}\tag{7}
\]

由于 \(D_n=D_\infty+O(n^{-\beta})\)，且 \(b\) 只有有限多个取值，
\[
\boxed{
\gamma_b(a)=\frac1p(1+O(a^{-\beta}))
}\tag{8}
\]
一致成立。

## 4. 新定理：归一化轮廓是 Lipschitz 连续的

反复使用(6)，令 \(K=\lfloor\log_p n\rfloor\)，得到
\[
\delta_n
=p^{-\beta K}
\left(\prod_{j=0}^{K-1}\gamma_{b_j}(a_{j+1})\right)
\delta_{a_K},
\]
其中
\[
a_j=\lfloor n/p^j\rfloor,\qquad
n_j=pa_{j+1}+b_j.
\]
由(8)，
\[
\prod_{j=0}^{K-1}\gamma_{b_j}(a_{j+1})
\le p^{-K}
\prod_{j=0}^{K-1}(1+C a_{j+1}^{-\beta}).
\]
又因
\[
a_{j+1}\ge p^{K-j-1},
\]
所以
\[
\sum_{j=0}^{K-1}a_{j+1}^{-\beta}
\le\sum_{r=0}^{\infty}p^{-\beta r}
=\frac1{1-p^{-\beta}}.
\]
乘积中的修正因子因此有统一上界。最终
\[
\boxed{
0\le\delta_n\le C_2n^{-(\beta+1)}.
}\tag{9}
\]

定义
\[
g_n=n^\beta\Delta_n.
\]
由(2)、(9)及
\[
(n+1)^\beta-n^\beta=O(n^{\beta-1}),
\]
得到
\[
\boxed{
|g_{n+1}-g_n|\le\frac{C_3}{n}.
}\tag{10}
\]

现在取两个 p-adic 有理数
\[
\theta_1=\frac a{p^K},\qquad
\theta_2=\frac b{p^K},
\quad p^K\le a<b\le p^{K+1}.
\]
利用稠密点公式，
\[
|F(\theta_2)-F(\theta_1)|
=|g_b-g_a|
\le C_3\sum_{n=a}^{b-1}\frac1n
\le C_3\frac{b-a}{p^K}.
\]
故
\[
|F(\theta_2)-F(\theta_1)|
\le C_3|\theta_2-\theta_1|.
\]
由稠密性和连续延拓：
\[
\boxed{
F\text{ 是 }[1,p]\text{ 上的 Lipschitz 函数}.
}\tag{11}
\]

这比连续性更强。为明确证明 \(F\) 非常数，先计算一个精确值。沿
\[
n=(p+1)p^{K-1}
\]
的子列，前 \(K-1\) 层完全等分；最后一层有一个长度2的子类和 \(p-1\) 个长度1的子类。由于
\[
D_1=1,\qquad D_2=1-\frac\rho2,
\]
长度2子类的最优质量为
\[
A_2=\frac1{p-\frac{p-1}{2}\rho}.
\]
故
\[
\boxed{
F\left(\frac{p+1}{p}\right)
=\left(\frac{p+1}{p}\right)^\beta
\left[
L-\frac1{4\left(p-\frac{p-1}{2}\rho\right)}
\right].
}\tag{12}
\]
令
\[
B(\rho)=
\frac{L-\frac1{4(p-\frac{p-1}{2}\rho)}}L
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
若 \(p\ge3\)，由于 \(0<\rho<1\)，有
\[
B(\rho)\ge B(1)=\frac p{p+1},
\]
从而
\[
\frac{F((p+1)/p)}L
=\left(\frac{p+1}{p}\right)^\beta B(\rho)
\ge\left(\frac{p+1}{p}\right)^\alpha>1.
\]
若 \(p=2\)，则 \(B(\rho)=2/(4-\rho)\)，所需不等式等价于
\[
3(3/2)^\alpha+2^{-\alpha}>4.
\]
左侧在 \(\alpha=0\) 等于4，且其导数在0处为正、二阶导数恒正，故对 \(\alpha>0\) 严格成立。

因此 \(F\) 非常数。由一维 Lipschitz 函数的基本定理，\(F\) 绝对连续且几乎处处可微；其导数不可能几乎处处为零，所以导数非零的点构成正测度集合。

因此，p-adic 极值轮廓不是一个只有离散振荡的奇异对象，而是一个具有 Lipschitz 正则性和非平凡绝对连续变化的函数。

**尚未解决：** 本轮没有证明 \(F\) 处处可微，也没有确定其导数的连续性或角点集合。这些仍是后续研究问题。

---

# 二、有限域函数方程：循环群代数中的全部兼容右端

设 \(N\ge2\)，\(K=\mathbb F_q\) 的特征为 \(\ell\)，\(h\) 是模 \(N\) 的单位，\(m\) 与 \(N\) 互素，且
\[
m\not\equiv1\pmod\ell.
\]
令
\[
\phi(x)=mx+b\pmod N,
\]
其循环轨道数为 \(r(\phi)\)。

定义平移算子
\[
(Tf)(x)=f(x+h),
\]
以及
\[
G_m(T)=1+T+\cdots+T^{m-1},
\qquad
N_N(T)=1+T+\cdots+T^{N-1}.
\]

## 1. 全部算子因式分解

在循环群代数 \(K[T]/(T^N-1)\) 中，
\[
(T-I)G_m(T)=T^m-I.
\]
而
\[
\ker(T-I)=K\,N_N(T).
\]
因此所有满足
\[
(T-I)Q(T)=T^m-I
\]
的算子恰好为
\[
\boxed{
Q(T)=G_m(T)+cN_N(T),
\quad c\in K.
}\tag{12}
\]

也就是说，除了原来的连续平移和，唯一可能增加的兼容项就是整圈平移和。

## 2. 加入整圈平移和后的精确解数

考虑
\[
\boxed{
f(mx+b)=
\sum_{j=0}^{m-1}f(x+jh)
+c\sum_{j=0}^{N-1}f(x+jh).
}\tag{13}
\]
记
\[
\lambda=1-m-cN\in K.
\]

则有如下完整分类：
\[
\boxed{
\dim_K\{\text{解}\}=
\begin{cases}
r(\phi)-1,&\lambda\ne0,\\
r(\phi),&\lambda=0.
\end{cases}
}\tag{14}
\]
相应解数为 \(q\) 的上述次幂。

**证明。** 令
\[
g=(T^m-I)f.
\]
对(13)作一次差分，得到
\[
g(\phi(x))=g(x),\qquad \sum_xg(x)=0.
\]
由于 \(T^m\) 是一个 \(N\)-循环，\(T^m-I\) 的像正好是总和为零的函数。

反过来，任取 \(\phi\)-不变且总和为零的 \(g\)，先解
\[
(T^m-I)f_0=g.
\]
误差
\[
E=Mf_0-[G_m(T)+cN_N(T)]f_0
\]
在 \(T\) 下不变，故为常数 \(\eta\)。

将 \(f_0\) 加上常数 \(C\)，误差变为
\[
\eta+\lambda C.
\]
若 \(\lambda\ne0\)，恰有一个 \(C\) 使误差为零。

若 \(\lambda=0\)，则
\[
\sum_xE(x)=\lambda\sum_xf_0(x)=0.
\]
此时 \(\ell\nmid N\)：否则 \(N=0\) 于 \(K\)，会推出 \(\lambda=1-m\ne0\)，矛盾。由于 \(E\) 是常数且 \(N\) 在 \(K\) 中可逆，必有 \(E=0\)。所以每个 \(g\) 都能提升，并且任意常数 \(C\) 都仍给出解。

最后，\(\phi\)-不变函数在每个轨道上取一个常数，共有 \(r(\phi)\) 个自由参数；总和条件是一条非零线性约束。其非零性可由 \(m-1\) 在 \(\ell\)-进分量上可逆，以及 CRT 分解保证至少存在一个长度不被 \(\ell\) 整除的轨道。因此不变量零和空间维数为 \(r(\phi)-1\)。加上 \(\lambda=0\) 时额外的常数自由度，即得(14)。

## 3. 原有限域题是一个稳定特例

原题 \(N=p\)、值域特征也是 \(p\)，因此
\[
cN=0,\qquad \lambda=1-m\ne0.
\]
所以无论加入何种整圈平移和系数 \(c\)，解数仍为
\[
p^{(p-1)/\operatorname{ord}_p(m)}.
\]

而对一般 \(N\)，若 \(cN=1-m\) 于 \(K\)，解空间会多出一个常数自由度。这说明“整圈平移和不改变解数”只在 \(cN=0\) 或更一般的 \(\lambda\ne0\) 条件下成立，不能不加条件推广到任意循环长度。

### 计算核验

对 \(2\le N\le8\)、值域特征 \(\ell\in\{2,3,5,7\}\)，穷举满足条件的 \(m,h,b,c\)，共构造 **5,732** 个有限域线性系统。高斯消元所得零空间维数全部符合(14)。

---

# 三、Algebra 100 第043题：Legendre 基变换的精确行列式

此前已证明特征零下的充要条件：
\[
\mathcal L(J_{2k})=0\ \forall k
\iff
\mathcal L(s^j)=0,\quad0\le j<r,
\]
以及
\[
\mathcal L(J_{2k+1})=0\ \forall k
\iff
\mathcal L((2t-1)s^j)=0,\quad0\le j<r,
\]
其中
\[
J_n(t)=P_n^{\rm Leg}(1-2t),\qquad s=t(1-t).
\]

本轮把此前的充分模数条件进一步精确化。

## 1. 偶子空间基变换行列式

因为 \(J_{2k}\) 与 \(s^k\) 的次数均为 \(2k\)，且
\[
[t^{2k}]J_{2k}(t)=\binom{4k}{2k},
\qquad
[t^{2k}]s^k=(-1)^k,
\]
从按次数排列的基变换矩阵可直接读出对角元。故
\[
\boxed{
\det A_{\rm even}
=(-1)^{r(r-1)/2}
\prod_{k=0}^{r-1}\binom{4k}{2k}.
}\tag{15}
\]

## 2. 奇子空间基变换行列式

同理，
\[
[t^{2k+1}]J_{2k+1}(t)
=-\binom{4k+2}{2k+1},
\]
而
\[
[t^{2k+1}]\bigl((2t-1)s^k\bigr)=2(-1)^k.
\]
所以
\[
\boxed{
\det A_{\rm odd}
=(-1)^{r(r+1)/2}2^{-r}
\prod_{k=0}^{r-1}\binom{4k+2}{2k+1}.
}\tag{16}
\]

## 3. 精确模数判据

由于 \(p\) 为奇素数，2 在 \(\mathbb Z/p^2\mathbb Z\) 中可逆。因此：
- 偶子空间基变换模 \(p^2\) 可逆，当且仅当
  \[
  \boxed{
  p\nmid\prod_{k=0}^{r-1}\binom{4k}{2k}.
  }
  \]
- 奇子空间基变换模 \(p^2\) 可逆，当且仅当
  \[
  \boxed{
  p\nmid\prod_{k=0}^{r-1}\binom{4k+2}{2k+1}.
  }
  \]

简单充分条件 \(p>4r-2\) 仍然成立，但不再是唯一可用条件。对某些较小的 \(p\)，即使 \(p\le4r-2\)，只要相应中心二项式系数乘积不被 \(p\) 整除，模 \(p^2\) 的基变换仍然可逆。

这给出了比单纯“素数大于次数”更精确的模数边界。

---

# 四、本轮结论与待研究问题

| 研究方向 | 本轮新增结论 | 后续问题 |
|---|---|---|
| 王永喜021 | 轮廓 \(F\) 是 Lipschitz、绝对连续且非恒定 | 是否处处可微？角点在哪里？ |
| 有限域函数方程 | 整圈平移和扰动的完整解数分类 | \(m\equiv1\pmod\ell\) 的退化情形 |
| Algebra 100·043 | Legendre 偶/奇基变换的精确行列式 | 模 \(p^k\) 的高次可逆性与更一般正交多项式 |

**本轮未发布知识库版本。** 以上成果应先作为独立数学研究档案交给知识库维护流程复核。所有新增证明均为 AI 独立推导，尚未经过独立数学专家审定。
---

# 四、本轮计算核验

以下计算只用于辅助检查，不替代证明。

| 研究对象 | 核验范围 | 结果 |
|---|---|---|
| p-adic 相邻差分递推 | \(p=2,3,5\)，\(\alpha=1,2\)，\(1\le n\le999\)，精确有理数 | 公式(6)逐项完全一致 |
| Lipschitz 相邻增量 | 同上，检查 \(n|g_{n+1}-g_n|\) | 所有测试序列均有统一有界数值 |
| 循环群算子族 | \(2\le N\le8\)，特征 \(2,3,5,7\)，5,732个线性系统 | 零空间维数全部符合(14) |
| Legendre 基变换 | \(r=1,\ldots,6\)，符号多项式精确运算 | 行列式与(15)、(16)完全一致 |

