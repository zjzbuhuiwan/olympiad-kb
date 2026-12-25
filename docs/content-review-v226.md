# v2.26.0 发行勘误（由 v2.27.0 累积包修复）

原先生成的独立 v2.26.0 delta 包不应直接应用：其根 manifest 基线指纹与实际 v2.25.0 完整离线包不一致；完整仓库发行验证还发现 lecture25 proof_ref、taxonomy raw-tag coverage、tag_themes 和 discovery counts 的一致性问题。v2.27.0 累积增量以用户提供的 v2.25.0 完整包为唯一基线，重新纳入 v2.26.0 六道题并修复上述问题。请使用 v2.27.0 累积包，不要应用旧的独立 v2.26.0 delta。

---

# Olympiad-KB v2.26.0：原342题数学研究增量（批次01）

## 一、范围与统计口径

本轮只处理原有342个讲义收录位置，不涉及王永喜400题的标签整理。

v2.25.0 根 manifest 的明确统计为：

| 指标 | v2.25.0 | 本轮新增 | v2.26.0 |
|---|---:|---:|---:|
| 原讲义收录位置 | 342 | 0 | 342 |
| lecture24 证明记录 | 94 | 3 | 97 |
| lecture25 复导证明记录 | 77 | 3 | 80 |
| 原讲义可检索证明记录 | 171 | 6 | **177** |
| lecture24 pending | 90 | -3 | 87 |
| lecture25 pending_review | 36 | -3 | 33 |
| 两层 pending 合计 | 126 | -6 | **120** |
| 数学发现档案 | 174 | 6 | 180 |
| 四维数学操作 | 443 | 12 | 455 |

说明：此前进度叙述曾出现“173/342”的口径；本轮重新核对 v2.25.0 根 manifest，`lecture_import_trusted_proofs` 的精确值是171。为避免混用不同统计口径，后续统一以 manifest 中实际存有的证明记录数为准。177/342约为51.8%。

“pending”并不等于所有未完成工作：另有 needs_review、linked_variant、false_statement、counterexample_verified、missing_statement 等状态，应分别处理，不能一律当成待证明题目。

## 二、本轮新增的六道研究记录

### 1. lecture24.functional.003：APMO 2019 P5

题目：
\[
f(x^2+f(y))=f(f(x))+f(y^2)+2f(xy),\qquad f:\mathbb R\to\mathbb R.
\]

结论：
\[
\boxed{f\equiv0\quad\text{或}\quad f(x)=x^2.}
\]

核心证明链：

1. \(f(0)=0\)，且 \(f(f(x))=f(x^2)\)。
2. 若 \(f(a)=f(b)\)，则
   \[
   f(ax)=f(bx)\quad(\forall x\in\mathbb R).
   \]
   这是“函数值纤维的缩放不变性”，不是单射。
3. 非零解只有零点0。
4. 假设 \(f(s)<0\)，令 \(t=\sqrt{-f(s)}\)，由方程对称性得 \(f(t)=-s^2\)。再取 \(r=\sqrt{s^2+t^2}\)，两次代入相减得到 \(f(rs)=f(rt)\)，再用纤维缩放推出 \(f(s)=f(t)\)，最终与唯一零点矛盾。
5. 得到 \(f(x)>0\)（\(x\ne0\)）后，证明正数中 \(f(k)=1\) 只能有 \(k=1\)，再确定 \(f(1)=1\)，最后由纤维缩放得到 \(f(f(x)/x^2)=1\)，故 \(f(x)=x^2\)。

**新提炼：** 相同函数值可以比单射性更早提供结构。证明不需要连续性、可测性或单调性。

来源说明：使用归档 case 中保存的完整提取文本与解答候选复导。恢复的 v2.19/v2.25 文件中未找到该题原PDF实体，因此本题的公式视觉核对仍待补；数学复导不冒充原PDF视觉审校。

### 2. lecture24.functional.011：IMO Shortlist 2007 N5

题目：
\[
p\mid f(m+n)\iff p\mid f(m)+f(n),
\]
其中 \(f:\mathbb Z_{>0}\to\mathbb Z_{>0}\) 满射，条件对所有素数 \(p\) 成立。

结论：
\[
\boxed{f(n)=n.}
\]

核心证明：

固定素数 \(p\)，令
\[
S_p=\{r\ge1:p\mid f(r)\},\qquad d=\min S_p.
\]
利用最小性证明
\[
p\mid f(r)\iff d\mid r.
\]
再取 \(T=2xd-x>0\)，得到
\[
f(x)\equiv f(y)\pmod p
\iff y\equiv x\pmod d.
\]
因此 \(d\le p\)；满射使 \(1,\ldots,p\) 都有原像，故 \(p\le d\)。于是 \(d=p\)，并得到
\[
f(x)\equiv f(y)\pmod p
\iff x\equiv y\pmod p.
\]
最后先证 \(f(1)=1\)，再对 \(n\) 归纳，利用 \(f(n)\) 与 \(n\) 的差值加1的素因子排除 \(f(n)\ne n\)。

**新提炼：** 对“整除等价”问题，先识别模素数的零纤维，再用辅助量恢复全部余类；不能把同素因子直接当成数值相等。

**条件边界：** 满射不可删。对任意正整数 \(c\)，\(f(n)=cn\) 都满足原整除等价，但 \(c>1\) 时不满射。

来源：归档 PDF `FE_Part3_Problems11-17.pdf`，第2–4页；已重新读取页面文本。

### 3. lecture24.functional.012：Taiwan TST 2017 Round 2 P5

题目：
\[
f(xyz+xf(y)+yf(z)+zf(x))=f(x)f(y)f(z),
\qquad f:\mathbb Z\to\mathbb Z
\]
且 \(f\) 满射。

结论：
\[
\boxed{f(n)=1+n\quad\text{或}\quad f(n)=1-n.}
\]

核心证明：

先由 \(a=f(0)=a^3\) 分支排除 \(a=0,-1\)，得到 \(f(0)=1\)。令一个变量为0，得到
\[
f(y+xf(y))=f(y)f(x).
\]
满射整数函数没有非零周期，因此1的原像唯一；同理，-1的原像也唯一。设 \(f(t)=-1\)，三元式取 \(x=y=z=t\)，得到 \(t=\pm2\)。

不妨设 \(f(2)=-1\)。零点集合
\[
S=\{s\in\mathbb Z:f(s)=0\}
\]
在两个反射 \(s\mapsto2-s\)、\(s\mapsto k-s\)（\(k=f(-1)\)）下不变，故
\[
S+(k-2)=S.
\]
另一方面，二元关系给出 \(y+f(y)\in S\)。若 \(h=k-2\ne0\)，由满射取 \(f(u)=h\)，则 \(u+h\in S\)，进而 \(u\in S\)，与 \(f(u)=h\ne0\) 矛盾。因此 \(k=2\)。

最后得到
\[
f(2x-1)=2f(x),\qquad f(1+2m)=-2m,
\]
从而 \(f(x)=1-x\)。反射变换 \(f(x)\mapsto f(-x)\) 给出另一解 \(1+x\)。

**新提炼：** 两个反射的复合产生零点集合的平移；但“零点集合有周期”不等于“函数有周期”。必须再用 \(y+f(y)\in S\) 与满射消去该平移。

来源：归档 PDF `FE_Part3_Problems11-17.pdf`，第5–8页；已重新读取页面文本。

### 4. basic-ineq.209：三角形型二次分母

题目设 \(x,y,z>0\)，且
\[
5\min\{x,y,z\}\ge x+y+z.
\]
证明
\[
\sum_{\rm cyc}\frac1{(x^2+xy+y^2)^2}
\ge\frac3{(xy+yz+zx)^2}.
\]

令
\[
U=x^2+xy+y^2,\quad V=y^2+yz+z^2,\quad W=z^2+zx+x^2.
\]
条件推出 \(x+z\le4y\)，故
\[
xz\le\frac{(x+z)^2}{4}\le y(x+z),
\]
于是 \(U+V-W>0\)，循环同理。可写
\[
U=A+B,\quad V=B+C,\quad W=C+A,\qquad A,B,C>0.
\]

所需辅助引理：
\[
\boxed{\frac1{(A+B)^2}+\frac1{(B+C)^2}+\frac1{(C+A)^2}
\ge\frac9{4(AB+BC+CA)}}
\]
等号当且仅当 \(A=B=C\)。

其共同分母差可精确分解为
\[
D=\sum_{\{u,v\}}uv(u-v)^2(4u^2+7uv+4v^2)+2ABC\,H,
\]
其中
\[
H=A(A-B)(A-C)+B(B-C)(B-A)+C(C-A)(C-B).
\]
不妨设 \(A\ge B\ge C\)，则
\[
H=(A-B)^2(A+B-C)+C(A-C)(B-C)\ge0.
\]
因此引理成立。

又有恒等式
\[
2(UV+VW+WU)-(U^2+V^2+W^2)=3(xy+yz+zx)^2,
\]
而左端在 \(U=A+B,V=B+C,W=C+A\) 下等于 \(4(AB+BC+CA)\)，故得到原结论。等号当且仅当 \(x=y=z\)。

**新提炼：** 对满足三角不等式的正数 \(U,V,W\)，有
\[
\sum\frac1{U^2}\ge
\frac9{2(UV+VW+WU)-(U^2+V^2+W^2)}.
\]
这是一条可独立复用的三元辅助定理。

来源：`不等式基础真题训练201-210_深度解析.pdf`，第10–12页；已读取原始页面文本。资料中提及“伊朗 TST 1996 类题”，本轮不据此确认具体赛事出处。

### 5. basic-ineq.210：零和三元组的有理式

题目：
\[
x+y+z=0,\qquad
\sum_{\rm cyc}\frac{x(x+2)}{2x^2+1}\ge0.
\]

利用
\[
\frac{(2t+1)^2}{2t^2+1}
=1+\frac{2t(t+2)}{2t^2+1},
\]
原式等价于
\[
\sum_{\rm cyc}\frac{(2x+1)^2}{2x^2+1}\ge3.
\]

若 \(xyz=0\)，不妨 \(z=0,y=-x\)，原式化为
\[
\frac{2x^2}{2x^2+1}\ge0,
\]
等号仅全零。

若 \(xyz\ne0\)，不妨 \(yz>0\)，于是 \(y+z=-x\) 且
\[
y^2+z^2<(y+z)^2=x^2.
\]
由柯西，
\[
\frac{(2y+1)^2}{2y^2+1}+\frac{(2z+1)^2}{2z^2+1}
\ge\frac{2(1-x)^2}{y^2+z^2+1}
\ge\frac{2(1-x)^2}{x^2+1}.
\]
加上 x 项后得到
\[
\sum\frac{(2x+1)^2}{2x^2+1}
\ge3+\frac{2x^2(x-1)^2}{(2x^2+1)(x^2+1)}\ge3.
\]
非零等号要求 \(x=1,y=z=-1/2\)。故全部等号为
\[
(0,0,0)
\quad\text{或}\quad
(1,-1/2,-1/2)\text{ 的任意排列}.
\]

**新发现的边界：** 该结论不能推广到 \(n\ge4\) 个零和变量。取 \(n-1\) 个变量为 \(-1/2\)，最后一个为 \((n-1)/2\)，则
\[
\sum_{i=1}^n\frac{x_i(x_i+2)}{2x_i^2+1}
=\frac{n(n-1)(3-n)}{2((n-1)^2+2)}<0.
\]
例如 \(n=4\) 的反例值为 \(-6/11\)。

来源：`不等式基础真题训练201-210_深度解析.pdf`，第12–14页；已读取原始页面文本。

### 6. yipai-algebra.100：乘法封闭的整数值集合

题目：确定所有 \(P\in\mathbb Z[x]\)，使得对所有实数 \(s,t\)，若 \(P(s),P(t)\in\mathbb Z\)，则 \(P(st)\in\mathbb Z\)。

结论：
\[
\boxed{P(x)\equiv B\ (B\in\mathbb Z),\quad
P(x)=\pm x^g+B\ (g\ge1,\ B\in\mathbb Z).}
\]

证明的核心链条：

1. 若 \(P(s)\in\mathbb Z\)，取任意整数 k，由 \(P(k)\in\mathbb Z\) 和题设得 \(P(sk)\in\mathbb Z\)。因此 \(R_s(X)=P(sX)\) 是整数值多项式。
2. Newton 展开说明整数值多项式的幂基底系数为有理数，所以每个非零项系数 \(c_j\) 都满足 \(c_js^j\in\mathbb Q\)。
3. 令 g 为所有非零正次数的指数 gcd。由 Bézout 等式，\(s^g\in\mathbb Q\)，并可写 \(P(x)=F(x^g)\)，其中 \(F\in\mathbb Z[x]\)。
4. 若 \(\deg F=r\ge2\)，有理根定理把所有相关有理根限制在固定格点 \((1/|A|)\mathbb Z\)。当整数值绝对值不超过 X 时，相关格点只有 \(O(X^{1/r})\) 个，却必须覆盖某个半直线上的 \(\Theta(X)\) 个整数，矛盾。
5. 故 \(F\) 一次，\(P(x)=Ax^g+B\)。再取 \(s=|A|^{-1/g}\) 与 \(s^2\)，排除 \(|A|>1\)，得到 \(A=\pm1\)。

**新提炼：** 这是“整数值条件 → 缩放整数值多项式 → 指数 gcd → 有理格点 → 增长计数”的离散刚性链条。

来源：`易湃代数第91-100题_深度解析.pdf`，第25–27页；已读取原始页面文本。原归档将其来源标为 APMO 2018 P5，本轮沿用该记录，不另行核验官方原卷。

## 三、跨题机制：不是把相似题目合并，而是提炼可迁移结构

| 机制 | 关联题目 | 可迁移认识 |
|---|---|---|
| 函数值纤维刚性 | functional.003、functional.012 | 同值原像、特殊值唯一性、周期与反射 |
| 满射诱导结构 | functional.011、functional.012 | 通过满射把值域条件转成定义域结构 |
| 离散多项式刚性 | yipai-algebra.100、原讲义 polynomial.056 | 有限差值/有理格点与多项式增长共同限制结构 |
| 约束到新坐标 | basic-ineq.209、basic-ineq.210 | 先利用约束选择正确的变量组织方式，但两题的证明机制不同 |

## 四、归档与审核边界

- 六道题均保留原 occurrence ID，不合并或删除原始收录位置。
- 新增证明标记为 AI 复导；`independent_expert_review=false`。
- functional.003 的原 PDF 实体未恢复，当前使用完整提取文本，公式视觉核对待补。
- 赛事来源标签沿用原归档记录；未做独立官方原卷核验。
- basic-ineq.209 的辅助引理已通过符号代数核对其恒等式；数学证明仍属于 AI 复导，不等于专家审稿。
- 本轮未改动王永喜400题标签、原始PDF或原始题库记录。

## 五、增量应用

本包是 v2.25.0 → v2.26.0 的精确基线增量包。先预检，再应用：

```bash
python apply_delta.py /path/to/olympiad-kb
python apply_delta.py /path/to/olympiad-kb --apply
```

应用后建议运行：

```bash
python kb.py validate --release
python -m unittest tests.test_v226_342_research
```

本轮已验证基线 manifest、目标文件指纹、JSON 结构、证明引用、发现索引及 ZIP 完整性。由于当前没有完整的 v2.25.0 离线仓库快照，未在完整仓库上实际运行 `kb.py validate --release`；增量包仍严格要求 v2.25.0 精确基线。
