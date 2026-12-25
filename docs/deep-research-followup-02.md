# Olympiad-KB 深度研究续篇：p-adic 尺度轮廓、有限域算子族与反射递推的充要判据

**研究定位：** 延续上一份深度研究备忘录，继续推进王永喜021、有限域函数方程和 Algebra 100 第043题。

**状态：** 独立数学研究草稿，待另一个 Agent 按知识库 schema 入库。未修改任何正式版本或分类层。全部结论均为 AI 推导，尚未经过独立数学专家审稿。

---

## 一、王永喜021：精确 p-adic 尺度轮廓

### 1. 递推回顾

设 \(p\) 为素数，\(\alpha>0\)，\(\rho=p^{-\alpha}\)，并定义
\[
C_n=\max_{\substack{x_i\ge0\\\sum_{i=0}^{n-1}x_i=1}}
\sum_{0\le i<j<n}\rho^{v_p(j-i)}x_ix_j.
\]
令
\[
D_n=1-2\rho C_n,\qquad
L=\frac{p-1}{2(p-\rho)},\qquad
\Delta_n=L-C_n.
\]

对 \(n=ap+b\)、\(0\le b<p\)，将指标按模 \(p\) 分成 \(p\) 类，类大小为 \(a\) 或 \(a+1\)。令
\[
H_n=\frac{b}{D_{a+1}}+\frac{p-b}{D_a},
\]
则
\[
C_n=\frac12\left(1-\frac1{H_n}\right).
\]
每一个长度 \(a+1\) 的类获得单类质量
\[
A_{\rm hi}(n)=\frac{D_{a+1}^{-1}}{H_n},
\]
每一个长度 \(a\) 的类获得单类质量
\[
A_{\rm lo}(n)=\frac{D_a^{-1}}{H_n}.
\]
二者按类数相加为1。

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

### 2. 递归质量树与叶子概率

令
\[
K=\lfloor\log_p n\rfloor,\qquad
q=\left\lfloor\frac n{p^K}\right\rfloor,\qquad
\theta_n=\frac n{p^K}\in[1,p).
\]
反复按模 \(p\) 分裂 \(K\) 层后，每个终端剩余类的大小只能是 \(q\) 或 \(q+1\)。这来自模 \(p^K\) 的 \(p^K\) 个剩余类对 \(n\) 个连续整数的均衡分配。

在每个内部节点 \(N=ap+b\)，将每一个大孩子（大小 \(a+1\)）赋予转移概率 \(A_{\rm hi}(N)\)，每一个小孩子（大小 \(a\)）赋予转移概率 \(A_{\rm lo}(N)\)。所有 \(p\) 个孩子的概率之和为1。因此得到一棵概率质量树。

记 \(\pi_n\) 为从根节点 \(n\) 出发，按这些转移概率走 \(K\) 层后，落在大小 \(q+1\) 的叶子的总概率。则由(1)反复迭代：
\[
\boxed{
\Delta_n=
\left(\frac{\rho}{p}\right)^K
\bigl[(1-\pi_n)\Delta_q+\pi_n\Delta_{q+1}\bigr].
}\tag{2}
\]
由于 \(\rho/p=p^{-(\alpha+1)}\)，得到精确归一化公式
\[
\boxed{
n^{\alpha+1}\Delta_n
=\theta_n^{\alpha+1}
\bigl[(1-\pi_n)\Delta_q+\pi_n\Delta_{q+1}\bigr].
}\tag{3}
\]

这是一个真正的有限尺度轮廓公式：除了实数尺度 \(\theta_n\)，还保留了由 \(n\) 的 base-\(p\) 除法树决定的叶子概率 \(\pi_n\)。

### 3. 叶子概率的有限递推

固定终端目标 \(q+1\)。令 \(\Pi_{N,k}\) 表示从大小 \(N\) 的节点出发，继续分裂 \(k\) 层后到达大小 \(q+1\) 叶子的概率。边界条件为
\[
\Pi_{N,0}=\mathbf1_{\{N=q+1\}}.
\]
若 \(N=ap+b\)，则
\[
\boxed{
\Pi_{N,k}
=bA_{\rm hi}(N)\Pi_{a+1,k-1}
+(p-b)A_{\rm lo}(N)\Pi_{a,k-1}.
}\tag{4}
\]
于是 \(\pi_n=\Pi_{n,K}\)。公式(4)使 profile 可以通过整数递推精确计算，不需要直接求解高维优化问题。

注意 \(\pi_n\) 一般不等于叶子数量比例 \(r/p^K\)，其中 \(r=n-q p^K\)。最优分配会偏向较大的子问题，因为 \(D_{a+1}\le D_a\)，从而每个大孩子得到更高的单类质量。

### 4. 精确阶：缺口其实是 \(\Theta(n^{-(\alpha+1)})\)

终端叶子大小为 \(q\) 或 \(q+1\)，均属于 \(1,\ldots,p\)。对 \(1\le r\le p\)，
\[
C_r=\frac{r-1}{2r},\qquad
\Delta_r=L-\frac{r-1}{2r}.
\]
因此
\[
\Delta_p\le (1-\pi_n)\Delta_q+\pi_n\Delta_{q+1}\le\Delta_1=L.
\]
而 \(1\le\theta_n<p\)，故
\[
\boxed{
\frac{(p-1)\rho}{2p(p-\rho)}
\le n^{\alpha+1}(L-C_n)
<p^{\alpha+1}L.
}\tag{5}
\]
其中
\[
\Delta_p=L-\frac{p-1}{2p}
=\frac{(p-1)\rho}{2p(p-\rho)}.
\]
所以
\[
\boxed{L-C_n=\Theta(n^{-(\alpha+1)}).}
\]
这比仅有 \(O(n^{-(\alpha+1)})\) 的上界更强：幂次 \(\alpha+1\) 是精确阶，不可能进一步改善。

### 5. 归一化缺口没有单一极限

沿素数幂长度 \(n=p^K\)，每层所有孩子等长，故
\[
\Delta_{p^K}=\left(\frac{\rho}{p}\right)^K\Delta_1
\]
且
\[
\boxed{
p^{K(\alpha+1)}\Delta_{p^K}=L.
}\tag{6}
\]

现在考虑另一条长度序列
\[
n=(p+1)p^{K-1}.
\]
前 \(K-1\) 层的所有节点都等长为 \(p+1\)。最后一次分裂时，每个节点有一个长度2的孩子和 \(p-1\) 个长度1的孩子。因为
\[
D_1=1,\qquad D_2=1-\frac\rho2,
\]
长度2孩子的概率为
\[
A_2=\frac1{1+(p-1)(1-\rho/2)}
=\frac1{p-(p-1)\rho/2}.
\]
故
\[
\Delta_n=\left(\frac{\rho}{p}\right)^K
\left(L-\frac{A_2}{4}\right).
\]
归一化后得到另一条精确常数子列：
\[
\boxed{
n^{\alpha+1}\Delta_n
=\left(\frac{p+1}{p}\right)^{\alpha+1}
\left[
L-\frac1{4\left(p-\frac{p-1}{2}\rho\right)}
\right].
}\tag{7}
\]

该值严格大于 \(L\)。证明如下。令
\[
B(\rho)=
\frac{L-\frac1{4(p-(p-1)\rho/2)}}{L}
=
\frac{p[2p-3-(p-2)\rho]}
{(p-1)[2p-(p-1)\rho]}.
\]
直接求导得到
\[
\boxed{
B'(\rho)=
\frac{p(3-p)}
{(p-1)[2p-(p-1)\rho]^2}.
}
\]
等价地，
\[
\frac{B'(\rho)}{B(\rho)}
=
\frac{3-p}
{[2p-3-(p-2)\rho][2p-(p-1)\rho]}.
\]
当 \(p\ge3\)、\(0<\rho<1\) 时，\(B(\rho)\ge B(1)=p/(p+1)\)。所以(7)除以 \(L\) 后至少为
\[
\left(\frac{p+1}{p}\right)^{\alpha+1}\frac p{p+1}
=\left(\frac{p+1}{p}\right)^\alpha>1.
\]
当 \(p=2\) 时，\(B(\rho)=2/(4-\rho)\)，代入 \(\rho=2^{-\alpha}\)，所需不等式等价于
\[
3(3/2)^\alpha+2^{-\alpha}>4.
\]
左侧在 \(\alpha=0\) 等于4，且导数
\[
3(3/2)^\alpha\ln(3/2)-2^{-\alpha}\ln2
\]
在 \(\alpha=0\) 为正并随 \(\alpha\) 严格增加，故 \(\alpha>0\) 时严格成立。

因此，对任意素数 \(p\) 和 \(\alpha>0\)，归一化缺口 \(n^{\alpha+1}(L-C_n)\) 都没有单一极限。正确的渐近对象应是由尺度 \(\theta_n\) 与 base-\(p\) 质量树共同决定的振荡 profile。

### 6. 具体例子：\(p=2,\alpha=1\)

此时 \(L=1/3\)。对所有 \(K\ge2\)：
\[
\begin{array}{c|c|c}
n & \pi_n & n^2(L-C_n)\\ \hline
2^K & 0 & 1/3\\
5\cdot2^{K-2} & 12/41 & 50/123\\
3\cdot2^{K-1} & 4/7 & 3/7\\
7\cdot2^{K-2} & 124/157 & 196/471
\end{array}
\]
因此至少有两个不同的精确聚点 \(1/3\) 与 \(3/7\)。这不是数值误差，而是 p-adic 尺度结构本身造成的真实振荡。

---

## 二、有限域函数方程：差分兼容右端的完整算子族

### 1. 原定理

设 \(p\) 为奇素数，\(2\le m\le p-1\)，\(h\ne0\)、\(b\in\mathbb F_p\)，并令 \(d=\operatorname{ord}_p(m)\)。原方程
\[
f(mx+b)=\sum_{j=0}^{m-1}f(x+jh)
\]
的解数为 \(p^{(p-1)/d}\)。

令平移算子
\[
(Tf)(x)=f(x+h),
\]
仿射算子
\[
(Mf)(x)=f(mx+b).
\]
有算子交织恒等式
\[
TM=MT^m.
\]
原方程写成
\[
Mf=(I+T+\cdots+T^{m-1})f.
\]
两边作用 \(T-I\)，得到
\[
M(T^m-I)f=(T^m-I)f.
\]
令
\[
g=(T^m-I)f,
\]
便有
\[
Mg=g,\qquad \sum_xg(x)=0.
\]
逆向恢复 \(f\) 的方法与前一份备忘录相同：先解 \((T^m-I)f_0=g\)，再利用误差函数在 \(T\) 下不变而加唯一常数修正。

### 2. 新推广：可加入整圈平移和

在循环群代数
\[
\mathbb F_p[T]/(T^p-1)
\]
中，设 \(Q(T)\) 满足
\[
(T-I)Q(T)=T^m-I.
\]
因为
\[
T^m-I=(T-I)(I+T+\cdots+T^{m-1}),
\]
且乘以 \(T-I\) 的核恰由
\[
N(T)=1+T+\cdots+T^{p-1}
\]
张成，所以全部解为
\[
\boxed{
Q(T)=I+T+\cdots+T^{m-1}+cN(T),
\quad c\in\mathbb F_p.
}
\]
因此更一般的方程
\[
\boxed{
f(mx+b)=
\sum_{j=0}^{m-1}f(x+jh)
+c\sum_{j=0}^{p-1}f(x+jh)
}
\tag{8}
\]
对任意 \(c\in\mathbb F_p\) 仍然具有恰好
\[
\boxed{p^{(p-1)/d}}
\]
个解。

附加的整圈和项与 \(x\) 无关；差分会将其消去。逆向恢复时，常数平移对附加项的影响为 \(cpC=0\)，所以唯一常数修正仍然成立。

### 3. 适合教学的算子结构

本题可以归纳成三条可迁移的算子事实：
\[
TM=MT^m,
\]
\[
(T-I)(I+T+\cdots+T^{m-1})=T^m-I,
\]
\[
\ker(T-I)=\langle 1+T+\cdots+T^{p-1}\rangle.
\]
因此一次差分完成两件事：把原函数变成仿射不变量，并且把右端的几何级数和转化为一个单独的长步差分。

### 4. 计算核验

对
\[
p\in\{3,5,7,11\},
\]
穷举所有 \(2\le m\le p-1\)、\(h\ne0\)、\(b,c\in\mathbb F_p\)，共构造并消元 **12,678** 个有限域线性方程组。全部零空间维数均等于
\[
(p-1)/\operatorname{ord}_p(m).
\]
这项计算验证覆盖了整圈和系数 \(c\) 的全部可能值，但数学证明仍由算子因式分解给出。

---

## 三、Algebra 100 第043题：反射递推的必要充分初值条件

### 1. 组合多项式就是 Legendre 多项式

定义
\[
J_m(t)=\sum_{k=0}^m(-1)^k
\binom mk\binom{m+k}{k}t^k.
\]
有标准恒等式
\[
\boxed{J_m(t)=P_m^{\rm Leg}(1-2t).}
\]
所以
\[
J_m(1-t)=(-1)^mJ_m(t).
\]

原模 \(p^2\) 组合和在 \(m=(p-1)/2\) 时等于线性泛函对 \(J_m\) 的取值模 \(p^2\)。

### 2. 反射不变递推商空间

设 \(R(t)\in\mathbb Z[t]\) 是首一 \(2r\) 次多项式，满足
\[
R(1-t)=R(t).
\]
设整数序列 \(U_k\) 满足由 \(R\) 给出的递推，并令
\[
\mathcal L(t^k)=U_k.
\]
于是 \(\mathcal L(RQ)=0\) 对任意多项式 \(Q\) 成立。

令 \(s=t(1-t)\)。次数小于 \(2r\) 的反射偶多项式空间有基
\[
1,s,\ldots,s^{r-1};
\]
反射奇多项式空间有基
\[
(2t-1),(2t-1)s,\ldots,(2t-1)s^{r-1}.
\]

另一方面，\(J_0,J_2,\ldots,J_{2r-2}\) 的次数分别为 \(0,2,\ldots,2r-2\)，首项系数均非零，所以它们构成偶空间的一组基；\(J_1,J_3,\ldots,J_{2r-1}\) 同理构成奇空间的一组基。

因此得到**充要判据**：
\[
\boxed{
\mathcal L(J_{2k})=0\ \forall k\ge0
\iff
\mathcal L(s^j)=0,\quad0\le j<r,
}
\tag{9}
\]
以及
\[
\boxed{
\mathcal L(J_{2k+1})=0\ \forall k\ge0
\iff
\mathcal L((2t-1)s^j)=0,\quad0\le j<r.
}
\tag{10}
\]

这比“给出一组充分初值条件”更强：它完整刻画了一个反射不变 \(2r\) 阶递推，何时对整个偶指标 Legendre 族或整个奇指标 Legendre 族给出零泛函值。

### 3. 把充要条件写成初始数列的显式线性方程

因为
\[
s^j=t^j(1-t)^j
=\sum_{k=0}^j(-1)^k\binom jk t^{j+k},
\]
偶条件等价于
\[
\boxed{
\sum_{k=0}^j(-1)^k\binom jk U_{j+k}=0,
\quad j=0,\ldots,r-1.
}
\tag{11}
\]

奇条件等价于
\[
\boxed{
\sum_{k=0}^j(-1)^k\binom jk
(2U_{j+k+1}-U_{j+k})=0,
\quad j=0,\ldots,r-1.
}
\tag{12}
\]

这是可直接用于自动生成递推初值约束的形式。

### 4. 二阶、四阶实例

- \(r=1\)，\(R(t)=t^2-t-b\)：偶条件 \(U_0=0\)，奇条件 \(2U_1-U_0=0\)。Fibonacci/Lucas 是其中特例。
- \(r=2\)，\(R(t)=s^2+cs+d\)，对应递推
  \[
  U_{k+4}-2U_{k+3}+(1-c)U_{k+2}+cU_{k+1}+dU_k=0.
  \]
  偶条件：
  \[
  U_0=0,\quad U_1-U_2=0.
  \]
  奇条件：
  \[
  2U_1-U_0=0,\quad -2U_3+3U_2-U_1=0.
  \]

由于原组合同余把 \(J_m\) 的取值转成模 \(p^2\) 的和，偶条件给出所有 \(p\equiv1\pmod4\) 的零同余，奇条件给出所有 \(p\equiv3\pmod4\) 的零同余。

**重要逻辑边界：** (9)、(10) 的必要充分性是关于整个 Legendre 多项式奇/偶子族的泛函消失，不应误写成“某一个固定素数的单条同余成立当且仅当全部初值条件成立”。

---

## 四、验证记录

1. **p-adic 极值向量：** 对 \(p=2,3\)，\(\alpha=1,2\) 的三个精确有理数系统，逐一构造 \(n=1,\ldots,120\) 的最优向量；核对总质量、正性、回文对称性，并直接代回原始 p-adic 二次型，均与递推最优值完全一致。
2. **归一化缺口：** 精确有理数核验 \(p=2,\alpha=1\) 的 \(n=2^K,5\cdot2^{K-2},3\cdot2^{K-1},7\cdot2^{K-2}\) 四条尺度子列。
3. **有限域算子族：** 12,678 个系统全部通过高斯消元。
4. **Legendre 奇偶基：** 对 \(r=1,\ldots,6\)，偶/奇 Legendre 子族及 \(s^j,(2t-1)s^j\) 两组向量均核对为满列秩。

---

## 五、建议归档的数学成果

| 研究方向 | 新成果 | 推荐主题 |
|---|---|---|
| 王永喜021 | 精确叶子概率、\(\Theta\) 误差阶、无单一归一化极限、p-adic 尺度轮廓 | p-adic 分层、离散极值、递归质量 |
| 有限域函数方程 | 差分兼容算子族 \(Q(T)=G_m(T)+cN(T)\) | 差分算子、循环群代数、仿射不变量 |
| Algebra 100 第043题 | Legendre 奇偶子族的必要充分初值条件 | 反射对称、递推商空间、模 \(p^2\) 同余 |

所有成果均保留原题来源身份，不自动提升为独立专家审定。