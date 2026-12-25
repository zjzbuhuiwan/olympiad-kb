# Olympiad-KB v2.29.0：原342题数学研究批次04

## 一、版本范围

v2.29.0 以完整 v2.28.0 仓库为基线，继续研究原342题中的五个待处理 occurrence：
- `algebra100.041`：反向 Hölder 不等式；
- `algebra100.098`：二次量与三次量的共同切线；
- `algebra100.100`：多项式与二项式系数；
- `lingyu-ineq.084`：固定两数之和的有限步调整；
- `yipai-algebra.094`：插值约束下的加权二次型最小化。

五道题均核对归档 PDF 原始页面，再进行独立复导、推广、等号与适用边界研究。没有修改原题面、来源身份或王永喜400题暂存层。

其中 `algebra100.041` 与 `lecture24.algebra100.041` 的题面实质相同；保留两个来源 occurrence，并通过 canonical ID 关联，不重复合并来源。

## 二、五项数学研究

### 1. algebra100.041：反向 Hölder 的配对比值锐界

令
\[
t_i=\frac{a_i^{p-1}}{b_i},\qquad
m=\min_i t_i,\quad M=\max_i t_i,\quad r=M/m.
\]
以 \(a_ib_i\) 归一化为概率权重，可将原比值精确写为
\[
\left(\mathbb E u\right)^{1/p}
\left(\mathbb E u^{1-q}\right)^{1/q},
\qquad u_i=t_i/m\in[1,r].
\]

由于 \(u^{1-q}\) 严格凸，其图像位于端点弦下方。令
\[
c=\frac{1-r^{1-q}}{r-1},
\]
便得到
\[
\mathbb E u^{1-q}\le1+c-c\mathbb E u.
\]
对一元函数
\[
\phi(x)=x^{1/p}(1+c-cx)^{1/q}
\]
精确最大化，得到
\[
\boxed{
K_{p,q}(r)=
\frac{1+c}{p^{1/p}q^{1/q}c^{1/p}}.
}
\]
因此有更精细的反向 Hölder 定理：
\[
\boxed{
(\sum a_i^p)^{1/p}(\sum b_i^q)^{1/q}
\le
K_{p,q}\!\left(
\frac{\max_i(a_i^{p-1}/b_i)}
{\min_i(a_i^{p-1}/b_i)}
\right)\sum a_ib_i.
}
\]

端点混合可以实现等号；对任意项数 \(n\ge2\)，该常数均为最佳。若配对比值恒定，常数退化为1。

原题只知道两列各自的振幅 \(A,B\)，但
\[
r\le A^{p-1}B.
\]
又 \(K_{p,q}(r)\) 随 \(r\) 增大，代入 \(A^{p-1}B\) 恰好还原原题长常数。由此解释了原常数的来源，并指出：实际配对比值的范围可能远小于两列振幅给出的粗范围。

### 2. algebra100.098：共同切线与精确缺口

定义
\[
Q_i=\frac{a_i^2+a_ib_i+b_i^2}{3},\qquad
R_i=\frac{a_ib_i(a_i+b_i)}2.
\]
若所有区间 \([a_i,b_i]\) 有公共交点 \(t\)，则
\[
2\left(\frac{3tQ_i-t^3}{2}-R_i\right)
=(t-a_i)(b_i-t)(t+a_i+b_i)\ge0.
\]
同一条切线对每一对数都有效，因此对任意概率权重 \(\lambda_i\)，
\[
R=\sum_i\lambda_iR_i
\le\frac{3tQ-t^3}{2},
\quad Q=\sum_i\lambda_iQ_i.
\]
再利用
\[
2Q^{3/2}-(3tQ-t^3)
=(\sqrt Q-t)^2(2\sqrt Q+t)\ge0,
\]
得到
\[
\boxed{R\le Q^{3/2}.}
\]

进一步保留全部误差：
\[
\boxed{
2(Q^{3/2}-R)
=(\sqrt Q-t)^2(2\sqrt Q+t)
+\sum_i\lambda_i(t-a_i)(b_i-t)(t+a_i+b_i).
}
\]
这给出完整等号条件：\(Q=t^2\)，且每个正权重区间至少有一个端点等于 \(t\)。

若区间没有公共交点，结论可能失败。例如 \((1,4),(5,8)\) 等权时 \(Q=25,R=135>125=Q^{3/2}\)。因此共同切线参数是一个真实的结构条件，而非形式上的方便假设。

### 3. algebra100.100：导数保根与系数部分和

核心引理：若
\[
H(t)=\prod_{\ell=1}^{d}(A_\ell t-B_\ell),
\qquad A_\ell>B_\ell>0,
\]
并令 \(S_j(H)\) 为从常数项到 \(t^j\) 的系数和，则
\[
\boxed{(-1)^{d-j}S_j(H)>0.}
\]
证明只需对线性因子归纳：
\[
S_j((At-B)K)=A S_{j-1}(K)-B S_j(K),
\]
右侧两项具有相同符号；最高部分和则是 \(H(1)>0\)。

原题经过 Möbius 变换后得到一个全部根位于 \((0,1)\)、首项系数为正的多项式 \(P(t)\)。注意
\[
\frac{P^{(n)}(t)}{n!}
=\sum_{k=n}^{m}\binom{k}{n}c_kt^{k-n}.
\]
导数仍然全部实根位于 \((0,1)\)，故直接应用上述引理，就得到原题截断组合数和的严格符号。

**独立一般定理：**
对任意首项系数为正、全部根位于 \((0,1)\) 的实系数 \(m\) 次多项式 \(P(t)=\sum c_kt^k\)，有
\[
\boxed{
(-1)^{m-n-j}
\sum_{k=n}^{n+j}\binom{k}{n}c_k>0
}
\]
对所有 \(0\le n<m\)、\(0\le j\le m-n\) 成立。

这一版本不再依赖原题的特殊组合数展开；原题只是把根通过 Möbius 变换搬入 \((0,1)\) 后应用一般定理。

### 4. lingyu-ineq.084：有限步平滑的参数边界

将原题参数化为
\[
F_c=\left(\prod_i x_i\right)
\left(\sum_i\frac1{x_i}-n+c\right),
\qquad \sum_i x_i=n.
\]
固定 \(a+b\)，其余变量记为 \(u_j\)，令
\[
P=\prod_j u_j,\qquad T=\sum_j\frac1{u_j}.
\]
则
\[
F_c=P[a+b+ab(T-n+c)].
\]
若 \(a<1<b\)，由
\[
T\ge\frac{(n-2)^2}{n-a-b}>
\frac{(n-2)^2}{n-1}
\]
可知，对 \(n\ge3\)，只要
\[
\boxed{c\ge3-\frac1{n-1},}
\]
固定和时关于乘积 \(ab\) 的系数为正。

于是作有限步替换
\[
(a,b)\longmapsto(1,a+b-1),
\]
因为
\[
(a+b-1)-ab=(1-a)(b-1)>0,
\]
目标不减且单位变量个数增加。有限步后到达全1构型，得到
\[
\boxed{F_c\le c.}
\]

进一步区分必要与充分条件：
- \(n=2\)：精确阈值为 \(2\)；
- \(n=3\)：利用 Schur 不等式，精确阈值为 \(9/4\)；
- \(n\ge4\)：本轮证明 \(c\ge3-1/(n-1)\) 充分，而边界构造说明 \(c\ge(n/(n-1))^{n-1}\) 必要。

**重要边界：** 对 \(n\ge4\)，两者之间的最佳临界值尚未确定。本轮不把有限步方法给出的充分条件冒充最佳常数。

### 5. yipai-algebra.094：插值约束下的加权最小范数定理

设 \(x_0,\ldots,x_n\) 两两不同，\(w_i>0\)，令
\[
L_i(x)=\prod_{j\ne i}\frac{x-x_j}{x_i-x_j},
\qquad
\gamma_i=\frac1{\prod_{j\ne i}(x_i-x_j)}.
\]
若 \(P\) 为首一 \(n\) 次多项式，设 \(y_i=P(x_i)\)。Lagrange 插值比较最高次项系数给出
\[
\sum_i\gamma_i y_i=1.
\]
加权 Cauchy 得到
\[
1\le
\left(\sum_iw_iy_i^2\right)
\left(\sum_i\frac{\gamma_i^2}{w_i}\right).
\]
等号取
\[
y_i=\frac{\gamma_i/w_i}{\sum_j\gamma_j^2/w_j},
\]
其插值多项式仍然首一，因此
\[
\boxed{
\min_{\substack{\deg P=n\\P\text{首一}}}
\sum_iw_iP(x_i)^2
=
\left(\sum_i\frac{\gamma_i^2}{w_i}\right)^{-1}.
}
\]

**独立推广：** 对任意多项式线性泛函 \(\Lambda\)，令 \(\eta_i=\Lambda(L_i)\)，在约束 \(\Lambda(P)=A\) 下有
\[
\boxed{
\min\sum_iw_iP(x_i)^2
=\frac{A^2}{\sum_i\eta_i^2/w_i}.
}
\]
多个线性约束则对应 Gram 矩阵公式
\[
\min_{Cy=b}y^{\mathsf T}Wy
=b^{\mathsf T}(CW^{-1}C^{\mathsf T})^{-1}b.
\]

原题节点 \(x_i=i^2\) 和给定权重下，
\[
\sum_i\frac{\gamma_i^2}{w_i}
=\frac{4(2n)!}{(n!)^4},
\]
故原题最小值为
\[
\boxed{\frac{(n!)^4}{4(2n)!}.}
\]

这项研究与此前多项式节点值的 L1 有限差分极值不同：本题是加权 L2 最小化，核心是线性泛函的对偶范数。

## 三、跨题研究联系

| 题目 | 共同数学机制 | 可迁移方向 |
|---|---|---|
| 041 | 配对权重与凸弦 | 反向 Hölder、Kantorovich 型常数 |
| 098 | 公共支撑直线 | 加权平均、稳定性缺口 |
| 100 | 实根区间与导数 | 截断系数和、实根多项式 |
| 084 | 固定和下的有限步调整 | 对称极值、参数阈值 |
| 094 | 线性约束与对偶范数 | 插值、加权最小二乘、Gram 矩阵 |

## 四、归档与审核

- 新增5份 AI 独立复导证明；
- 新增5份数学发现档案；
- 新增10条四维数学操作；
- 新增5个受控数学概念节点；
- 更新 discovery、taxonomy、raw/canonical/theme 三套索引；
- `algebra100.041` 保留 lecture24 与 lecture25 两个来源 occurrence；
- 王永喜400题暂存层未修改；
- 所有新增证明均标记 `independent_expert_review=false`。

完整仓库发行验证结果以实际 v2.29.0 应用后的测试输出为准。
