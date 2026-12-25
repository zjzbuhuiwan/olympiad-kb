# Olympiad-KB v2.16.0 续作报告

日期：2026-12-25（Asia/Shanghai）  
基线：v2.15.0；新增全为 AI 研究整理，`independent_expert_review=false`。

## 一、数学发现：118 → 132（batch9，14 份）

| 领域 | occurrence | 机制摘要 |
|---|---|---|
| 最小元平移 | basic-ineq.167 | z=min 平移 u=x−z,v=y−z；差=(u−2v)²(4u+v)+9z(u+v)²+27z²(u+v)+27z³；边界(2,1,0)给常数27 |
| 间隔归纳 | basic-ineq.171 | t=a_{n+1}≥n+1，S≤nt−n(n+1)/2；t²−t−2S≥(t−n)(t−n−1)≥0 ⇒t³≥2tS+t² |
| 有序直接界 | basic-ineq.174 | a≥b≥c ⇒a−b+c≥c, Σ1/a>1/c；a=b=t→∞ 给最佳1 |
| 裂项 | basic-ineq.176 | (k²+1)/(k²−1)=1+1/(k−1)−1/(k+1)；sum=2010+1/2−1/2010−1/2011 |
| 四次平方因子 | basic-ineq.181 | 6(差)=(a−b)²(2a²+ab+2b²)，第二因子=3/2(a²+b²)+1/2(a+b)² |
| 混合下界 | basic-ineq.188 | T≥3，ST≥9；ST=1/3ST+2/3ST≥S+6 ⇒T≥1+6/S |
| 奇次幂 | basic-ineq.208 | n=2011 奇；u^n−v^n≥(u−v)^n 对(b,c),(b²,c²)相乘；符号对齐 |
| 集合编码 | basic-ineq.219 | r=x_r/y_r；A×B→C×C，(a,r)↦(a x_r,a y_r) 单射 ⇒|A||B|≤|C|² |
| 整数原像 | complex-poly-l6.002 | |P(k+1)−P(k)|>1→IVT矛盾；ΔP无界→deg≤1；非整数常数或 (x−a)/b |
| 圆盘等比和 | complex-poly-l6.009 | |z+1/2|<1/2⇒Re z<−r²；|1−z|²>1+3r²>(1+r²)²；|Σ|≤(1+r^{n+1})/|1−z|<1 |
| 二维同时逼近 | lingyu-ineq.092 | 重心坐标 αOA+βOB+γOC=0；u=α/γ,v=β/γ；({jMu},{jMv})抽屉；r=kM |
| 实根系 | yipai-algebra.081 | 零系数⇒f=xg；AM–GM b_k≥C(m,k)；m≥4 b2>m+1矛盾；m=3 Newton；m≤2枚举 |
| 根集对称 | yipai-algebra.082 | R(y)=P(y+1)；反射 R=R~；Σu=0,Σu²=−2d；max|u|给u²=−2→P=(x²−2x+3)^k |
| 不可约原像 | yipai-algebra.089 | α根；Q(α)∈P的根(≤n)；deg<n差若Q1(α)=Q2(α)必恒0→单射 |

计数：records **132**、occurrences **131**、canonical **131**、operations **341** (+32)、tags **464** (+42)、method_profiles 13、version proofs 3。

## 二、核心不等式方法：32 → 36

| 方法 | section | 核心 | 关系 |
|---|---:|---|---:|
| 系数统一：前缀上界、归一化与权函数吸收 | 4.3 | 前缀B_j≤Mj、S_i≤S_j、t_i归一化；交换和/Abel/齐次 | 6 |
| 缺元求导法：固定其余变量看一元函数 | 7.1 | 固定a,b/c；单变量配方或求导；二阶导判凸；Iran2016临界b*=2ac/(a+c) | 4 |
| 整体平移与降维：中心化、最小元归零与消项 | 7.4 | 均值中心化、最小元归零、零和数对删项；差不变 | 5 |
| 离散型组合极值：连续界的整数/互质/奇偶收紧 | 11.1 | 连续最优→gcd/奇偶修正；German1983 mod2；Putnam删元插入 | 3 |

- method-relations 90→**108**（新增18条 direct_application，合计108，均带 solution_id）。
- coverage：methods 32→**36**，sections_with_methods 32→**36**。

## 三、验证

- `kb.py validate --release` → **ok**（2.16.0，manifest 503文件指纹）
- `tools/research_lecture.py verify` → **ok**（132 records / 131 occurrences / 131 canonical / 341 ops / 464 tags / 13 methods / 3 version proofs）
- **88 tests OK**
- 其他核心计数保持246案/289推导/723操作/87专题/9工具/15增补。
