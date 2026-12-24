# Olympiad-KB v2.7.0｜第二阶段数学复核与题库反查
## 基线与统计
以完整 v2.6.0 离线包为基线；原始题库、历史研究及讲义原件保留。
新增完整 AI 复导 32 条，其中首批讲义15条、第二批17条。3条新增主解仅对应已核对的校勘后题面；另有1条校勘题面仅确认出处未批准证明。累计主解98条（包含历史2条明确修订版）。
{"cases": 342, "sources": 38, "issues": 60, "variants": 8, "trusted_proofs": 98}
{"memberships": 340, "canonical_candidates": 328, "bank_matched_occurrences": 63, "distinct_bank_records": 62, "relations": 17, "rejected_or_variant_candidates": 6, "original_bank_records_screened": 22798, "bank_corrected_version_matches": 4}
## 新核对原始题库记录
| 讲义位置 | 原库ID | 原库来源 | 比对范围 |
|---|---|---|---|
| lecture24.functional.013 | 加试:2655 | 美国数学奥林匹克2019第1题 | corrected_version |
| lecture24.functional.015 | aops:20260823205341794146_7141 | 1999 IMO  /  International Contests  /  IMO | same_statement |
| lecture24.functional.018 | aops:20260823205341792778_6987 | 1977 IMO  /  International Contests  /  IMO | same_statement |
| lecture24.functional.019 | 加试:3297 | 中国TST2021第10题 | corrected_version |
| lecture24.functional.023 | aops:20260823205341857657_12918 | 1989 China National Olympiad  /  China National Olympiad  /  National and Regional Contests | corrected_version |
| lecture24.functional.024 | aops:20260823205341857689_12922 | China National Olympiad  /  1990 China National Olympiad  /  National and Regional Contests | same_statement |
| lecture24.functional.029 | 加试:1367 | IMOSL代数2019第7题 | same_statement |
| lecture24.functional.030 | 加试:1321 | IMOSL代数2012第6题 | same_statement |
| lecture24.functional.033 | 加试:2376 | 欧洲女子数学奥林匹克2017第2题 | same_statement |
| lecture24.functional.034 | 加试:1271 | IMOSL代数2005第2题 | same_statement |
| lecture24.functional.035 | aops:20260823205341840912_10975 | Tuymaada Olympiad  /  International Contests  /  2006 Tuymaada Olympiad | same_statement |
| lecture24.functional.037 | 加试:2519 | 日本数学奥林匹克2022第2题 | corrected_version |
| lecture24.functional.038 | aops:20260823205341836862_10498 | International Contests  /  Tournament Of Towns  /  1996 Tournament Of Towns | same_statement |
## 题面版本与复用
基础186与2011 Morocco 候选题的区别：讲义分别求两个最优常数，原库要求同一个常数同时满足两个不等式，不登记为同一题面。
易湃87与多项式51同为数之谜加试:596，原链接指向待复核主解；本轮复证完成后，通过两个题集入口均可访问唯一主解。
## 本轮新复导的完整证明
### lecture24.functional.004
版本：as_stated
求 f:R→R，满足 f(f(x)f(y))+f(x+y)=f(xy) 对任意实数 x,y 成立。
令 c=f(0)。若 c=0，取 y=0 得 f≡0。否则 f(c²)=0；若 f(z)=0 且 z≠1，令 x=z,y=z/(z−1)，则 x+y=xy 导致 f(0)=0，矛盾。因此唯一零点1，c²=1。原式在 f 整体取负下不变，可设 c=1。取 y=1,0 分别得 f(x+1)=f(x)−1、f(f(x))=1−f(x)，从而 f(z)=1 当且仅当 z=0。若 f(a)=f(b)，取充分大的正整数 N 使 (a+N+1)²≥4(b+N)，选实数 x,y 使 x+y=a+N+1,xy=b+N。平移式给 f(f(x)f(y))=f(b+N)−f(a+N+1)=1，故 f(x)f(y)=0，x=1 或 y=1，进而 x+y=xy+1，a=b。故 f 单射。由 f(1−f(x))=f(f(f(x)))=1−f(f(x))=f(x) 得 f(x)=1−x。恢复取负，全部解 f≡0、f=1−x、f=x−1，反代均成立。
数学标签：零点、平移、指定和积、单射
### lecture24.functional.007
版本：as_stated
给定整数 n，求 f:Z→Z 满足 f(x+y+f(y))=f(x)+ny。
记 g(y)=y+f(y)。n=0 时，周期群 T 为整数加法子群，且包含所有 g(y)。若 T={0} 则 f(y)=−y；否则 T=dZ，d>0，故 f 是 d 周期且 f(r)≡−r(mod d)。任取整数 c_r 令 f(r+md)=dc_r−r (0≤r<d) 即为解。n≠0 时，c=f(0) 是周期，g(y+c)=g(y)+c；由 f(g(y))=c+ny 得 nc=0，故 c=0。再得 g(x+g(y))=g(x)+g(g(y))。令 H 为 g 的值生成的子群，非零，H=dZ；有限次正反平移给 g(x+h)=g(x)+g(h) (h∈H)，所以 g(h)=qh (h∈H)，q=g(d)/d∈Z。于是 ny=f(g(y))=(q−1)g(y)，q≠1，故 g(y)=g(1)y，f(y)=ay (a∈Z)。代回要求 n=a(a+1)，所有这样的整数 a 都给解；n<0 无解，n>0 仅在 n=k(k+1) 时有 f(y)=ky 或−(k+1)y。
数学标签：整数加法子群、周期、参数分类
### lecture24.functional.018
版本：as_stated
求 f:Z>0→Z>0 满足 f(n+1)>f(f(n))。
对 k 归纳证明 n≥k⇒f(n)≥k。k=1 显然；n≥k+1 时 f(n−1)≥k，再应用归纳假设得 f(f(n−1))≥k，故 f(n)≥k+1。于是 f(n)≥n，进而 f(n+1)>f(f(n))≥f(n)，f 严格递增。因此 f(f(n))<f(n+1) 蕴含 f(n)<n+1，整数性给 f(n)≤n，故 f(n)=n。反代成立。
数学标签：阈值归纳、复合、单调性
### lecture24.functional.024
版本：as_stated
f:[0,∞)→R，对 x,y≥0 有 f(x)f(y)≤y²f(x/2)+x²f(y/2)，且在[0,1]上有界，证明 f(x)≤x²。
取 x=y=0 得 f(0)=0；取 x=y=2t (t>0) 得 0≤f(2t)²≤8t²f(t)，故 f(t)≥0。取 x=y>0，令 h(x)=2f(x)/x²，则 h(x/2)≥h(x)²。若 h(x)>1，迭代得 f(x/2^k)≥(x²/2)h(x)^(2^k)/4^k→∞，与局部有界矛盾。因此实际有 0≤f(x)≤x²/2，特别得原结论。f(x)=x²/2 满足所有条件且取到加强界。
数学标签：尺度归一、平方迭代、有界性
### lecture24.functional.025
版本：as_stated
求 f:R→R 满足 f(x+y)+f(y+z)+f(z+x)≥3f(x+2y+3z)。
令 A=x+y,B=y+z,C=z+x，三者独立取遍实数，右侧自变量为 2B+C。取 B=C=0,A=t 得 f(t)≥f(0)；取 A=C=t,B=0 得 f(t)≤f(0)。故任意常函数且仅常函数满足。
数学标签：可逆线性换元、上下界
### lecture24.functional.032
版本：as_stated
求 f:R→R，满足 f(x+f(y))=f(x−f(y))+4xf(y)。
令 g(x)=f(x)−x²，等式化为 g(t+2f(y))=g(t)。若 f≡0 成立；否则取 a=f(y0)≠0。因 2a 为 g 的周期，f(t+2a)−f(t)=4at+4a²。所有 2f(u) 都是 g 的周期，周期群对差封闭，故 8at+8a² 是周期；当 t 遍历 R 时此值遍历 R。g 为常数，f(x)=x²+c。反代知所有这些函数及零函数均成立。
数学标签：平方差、周期群、值域差
### lecture24.functional.035
版本：as_stated
求 f:(0,∞)→(0,∞)，满足 f(x+1)=f(x)+1、f(1/f(x))=1/x。
由 f(1+1/f(x))=1+1/x 再应用第二式，得 f(V(x))=V(f(x))，其中 V(t)=t/(1+t)。正性与平移式给 x>1⇒f(x)>1，V 的值域给 0<x<1⇒f(x)<1；由 f(1/f(1))=1 得 f(1)=1。对既约正有理数 p/q 按 p+q 归纳：f 固定 p/q，且保持 x 相对 p/q 的严格大小关系。基准1已证；p>q 时阈值为1+(p−q)/q，利用平移及 x≤1 的情形；p<q 时阈值为 V(p/(q−p))，利用 V 单调递增、在(0,1)上的逆映射及 x≥1 的情形。两个较小阈值的分子分母和分别为 p、q，归纳合法。故 f 保持全部正有理阈值，由有理数稠密性得 f(x)=x。反代成立。
数学标签：分式线性变换、有理阈值、归纳
### lecture24.functional.036
版本：as_stated
求 f:Z→Z 满足 f(f(m)+n)+f(m)=f(n)+f(3m)+2014。
设 a=f(0)，取 m=0 得 f(n+a)=f(n)+2014，所以 a≠0、f(ka)=a+2014k。取 m=ka 得 f(n+2014k)=f(n)+4028k。两式分别计算 f(n+2014a)，得 2014²=4028a，a=1007。令 g(n)=f(n)−2n−1007，则 g 以1007为周期，因而在整数域有界。原式化为 g(n+f(m))−g(n)=g(3m)−3g(m)。固定 m 迭代平移，由有界性知右侧为0；再迭代 g(3^j m)=3^j g(m) 迫使 g(m)=0。唯一解 f(n)=2n+1007，直接代入成立。
数学标签：平移相容、周期扰动、有界性
### lecture24.functional.038
版本：as_stated
证明不存在 f:R→R 使 f(f(x))=x²−1996。
记 P(x)=x²−1996。若 f²=P（复合），则 fP=Pf。因 P²(x)−x=(x²−x−1996)(x²+x−1995)，P 恰有两不动点及一对互异非不动的二周期点 α,β（后因式的两根；两因式无共同实根）。P 交换 α,β。由交换性，f(α) 是 P² 的不动点。若为 P 的不动点，则 f(β)=P(f(α))=f(α)，应用 f 得 P(β)=P(α)，矛盾。故 f 将这对二周期点映入自身。二元集上任何映射的平方不可能是交换：非双射的平方非双射，而两种双射的平方均为恒等。矛盾。
数学标签：复合平方根、周期点、有限置换
### lecture24.functional.039
版本：as_stated
是否存在 f,g:R→R 使不同 x,y 均有 |f(x)−f(y)|+|g(x)−g(y)|>1？
不存在。将 R² 分割成可数多个边长1/3的半开正方形；同一方格内两点的曼哈顿距离小于2/3，因此每格至多对应一个输入 x 的像 (f(x),g(x))。这给出从不可数集 R 到可数方格集的单射，矛盾。
数学标签：可数分割、离散像、不可数性
### lecture24.polynomial.051
版本：as_stated
首一 2020 次多项式 f，其余系数属于{−1,0,1}，且无负整数根，求正整数根总重数 N 的最大值。
对整数 |t|≥2，低次项绝对值和≤∑_{i=0}^{2019}|t|^i<|t|^2020，故唯一可能正根为1。若重数 m，则 f=(x−1)^m H，H∈Z[x]，故 2^m 整除非零 f(−1)，且 |f(−1)|≤2021<2^11，得 m≤10。取奇数超递增指数 d=(1,3,5,11,21,43,85,171,341,683)，和1364；F=x^656∏(x^d−1)。不同子集指数和互异，展开系数为±1或0，首一且次数2020；1恰10重，−1非根，|t|≥2也非根，达到10。
数学标签：整数根定位、二进制整除、超递增构造
### basic-ineq.161
版本：as_stated
正数 a,b,c 满足 ab+bc+ca≤3abc，证明 ∑cyc√[(a²+b²)/(a+b)]+3≤√2∑cyc√(a+b)。
由柯西，√[(a²+b²)/(a+b)]+√[2ab/(a+b)]≤√[2(a+b)]。记 u,v,w 为三个循环的第二根式，则 ∑1/u²=∑1/a≤3，柯西得 ∑1/u≤3，再用 (∑u)(∑1/u)≥9 得 ∑u≥3。相加即证；取等要求 a=b=c 且 u=v=w=1，即全1。
数学标签：根式补项、调和均值、柯西
### basic-ineq.167
版本：as_stated
正数 x,y,z，证明 4(x+y+z)³>27(x²y+y²z+z²x)。
循环轮换令 z=min，u=x−z≥0,v=y−z≥0。直接展开差式为 (u−2v)²(4u+v)+9z(u+v)²+27z²(u+v)+27z³>0。令 z→0⁺ 且 x=2,y=1，系数27达到极限，故最优。
数学标签：最小元平移、平方因子、边界锐性
### basic-ineq.173
版本：as_stated
n>2，a_i>0且∑a_i=1，证明 ∑_i (∏_{k≠i}a_k)/(a_i+n−2)≤1/(n−1)²。
记 P=∏a_i。a_i+n−2=∑_{j≠i}(1−a_j)，由柯西有 1/(a_i+n−2)≤(n−1)^−2∑_{j≠i}1/(1−a_j)。代入后换序，左侧≤(n−1)^−2∑_j[a_j/(1−a_j)]∑_{i≠j}∏_{k≠i,j}a_k。固定 j，将其余数循环排列为 b_r。每个删去 b_r 的乘积≤b_{r+1}，因为所有因子∈(0,1)，故内和≤∑_{i≠j}a_i=1−a_j。代回得结论。n>3 时严格；n=3 全等时取等，且柯西等号要求全等。
数学标签：分母倒数、柯西、循环配对
### basic-ineq.179
版本：as_stated
正整数 a_1<…<a_n，任意 i≠j 有 (a_j−a_i)|a_i。证明 i a_j≤j a_i (i<j)。
固定 j，令 N=a_j。对 k≤i，N−a_k 是 N 的正真约数，故 q_k=N/(N−a_k) 是整数且 2≤q_1<…<q_i，q_i≥i+1。整理得 iN≤(i+1)a_i≤j a_i。
数学标签：整除、有序商、离散下界
### basic-ineq.190
版本：as_stated
正数 x,y,z 满足 x+y+z≥6，求 M=x²+y²+z²+∑cyc x/(y²+z+1) 的最小值。
记 P=x+y+z,Q=x²+y²+z²,D=y²+z+1。三项 AM–GM 给 x²/14+x/D+2D/49≥3x/7（乘积=x³/343）。循环相加得 Q/14+H+2(Q+P+3)/49≥3P/7，其中 H 为分式和。故 M≥87Q/98+19P/49−6/49。因 P≥6,Q≥P²/3≥12，得 M≥90/7。x=y=z=2 时所有等号成立；Q=12,P=6 也迫使此点。
数学标签：等号配权、AM–GM、平方和
### basic-ineq.206
版本：as_stated
实数 a,b,c<1，2(a+b+c)+4abc=3(ab+bc+ca)+1，证明 a+b+c≤3/4。
重排得 4(1−a)(1−b)(1−c)=∑cyc(1−a)(1−b)。除以正乘积得 ∑1/(1−a)=4。柯西给 4(3−a−b−c)≥9，故结论；等号仅 a=b=c=1/4，反代成立。
数学标签：正变量换元、对称恒等式、柯西
### basic-ineq.218
版本：as_stated
正数 a,b,c 满足 a²+b²+c²≥3，证明 ∑cyc (a+1)(b+2)/[(b+1)(b+5)]≥3/2。
由 4(t+2)²−3(t+1)(t+5)=(t−1)²≥0，原式≥(3/4)∑cyc(a+1)/(b+2)。设 s=a+b+c,q=∑a²,D=∑cyc(a+1)(b+2)=(s²−q)/2+3s+6=((s+3)²−(q−3))/2≤(s+3)²/2。柯西给该循环和≥(s+3)²/D≥2，得证。等号唯一 a=b=c=1。
数学标签：局部平方余量、分式柯西、条件匹配
### basic-ineq.220
版本：as_stated
两两不同的正整数 a,b,c，正整数 k 满足 ab+bc+ca≥3k²−1，证明 (a³+b³+c³)/3≥abc+3k。
记 Q=∑a²−ab−bc−ca=1/2∑cyc(a−b)²，排序后间距至少1,1,2，故 Q≥3。记 S=a+b+c，P=ab+bc+ca，S²=Q+3P≥9k²，故 S≥3k。恒等式 ∑a³−3abc=SQ≥9k。取等要求 Q=3,S=3k，故为(k−1,k,k+1)排列，k≥2，反之成立。
数学标签：整数间距、对称恒等式、等号
### lecture24.functional.015
版本：as_stated
求 f:R→R 满足 f(x−f(y))=f(f(y))+xf(y)+f(x)−1。
设 A=f(R), c=f(0)。对 s∈A 取 x=s,f(y)=s，得 f(s)=(c+1−s²)/2。取 y=0 得 f(x−c)−f(x)=cx+f(c)−1；若 c=0 则 0=−1，矛盾，所以 A−A=R。任取 t=a−b,a,b∈A，代 x=a,f(y)=b 得 f(t)=f(a)+f(b)+ab−1=c−t²/2。比较 t∈A 上的两个公式得 c=1。故唯一解 f(t)=1−t²/2，直接展开原式成立。
数学标签：值域差集、局部公式、二次函数
### complex-poly-l6.008
版本：as_stated
n≥3，非常数实系数多项式 f_1,…,f_n 循环编号，满足 f_k(x)f_{k+1}(x)=f_{k+1}(f_{k+2}(x))，求全部解。
令 d_k=deg f_k≥1，则 d_k=d_{k+1}(d_{k+2}−1)，故每个 d_k≥2，且 d_k≥d_{k+1}，循环得相等并为2。写 f_k=a_k x²+b_k x+c_k；首项比较得 a_k=a_{k+2}²>0，沿加2的循环反复平方得 a_k=1。三次项给 b_k+b_{k+1}=2b_{k+2}；取最大 b 值并向前两位逆推，得全部 b_k=b。二次项给 c_k+c_{k+1}−2c_{k+2}=b，求和得 b=0；同一循环平均论证得 c_k=c。代回 (x²+c)²=(x²+c)²+c 得 c=0。所有 f_k=x² 确实成立。
数学标签：次数、循环平均、系数比较
### complex-poly-l6.012
版本：as_stated
复数 a,b,c 满足对 |z|≤1 有 |az²+bz+c|≤1，求 |bc| 最大值。
若 bc=0 无碍。通过单位复数整体乘法和变量旋转令 b,c≥0 实数；再以 [P(z)+overline(P(overline(z)))]/2 替代 P，保持约束和 b,c，故可设 a 实数。取 |ζ|=1, Re ζ=1/√3，展开 |P(ζ)|²=(a−c/3+b/√3)²+2b²/3+8c²/9+8bc/(3√3)≥16bc/(3√3)，故 bc≤3√3/16。取 P(z)=(−z²+2√3 z+3)/(4√2)，bc=3√3/16，单位圆上 |P|²=1−(3/8)(Re z−1/√3)²≤1。由最大模原理，闭圆盘内也≤1。可用初等证明：若非常数多项式在内点取全局最大，取小圆及次数+1个等距单位根，对模平方求平均，正交性给平均=中心模平方+正的高次项，矛盾。
数学标签：相位归一、系数实化、平方余量、最大模
### yipai-algebra.081
版本：as_stated
求正整数 n 及 n 次多项式 f=∑a_i x^i，系数集合{0,1,…,n}且所有根均实。
非负系数排除正根；若 a_0>0，则全根负，因式展开全部系数正，与零系数矛盾。故 f=xg，g 次数 m=n−1，正系数 b_k 排列1,…,m+1，根均负。写 g=b_m∏(x+r_j)，r_j>0；对子集乘积用 AM–GM 得 b_k≥C(m,k)b_0^((m−k)/m)b_m^(k/m)≥C(m,k)。m≥4 时 b_2>m+1 矛盾。m=3 时 b_1,b_2 为3,4；若 b_1=3，Newton 给 b_1²≥3b_0b_2≥12 矛盾；若 b_2=3 对称同理。m=2 时 b_1≥2√(b_0b_2)迫使 b_1=3，端点为1,2，因式分别(1+x)(1+2x)、(x+1)(x+2)。m=1 任意两种排列，m=0 得 g=1。因此 n=1,2,3；f=x；x(1+2x),x(2+x)；x(1+3x+2x²),x(2+3x+x²)。逐项验证。
数学标签：实根、系数、AM–GM、Newton
### yipai-algebra.089
版本：as_stated
n 次不可约有理系数多项式 P，证明次数<n且非常数、满足 P(x)|P(Q(x)) 的有理系数 Q 不超过 n 个。
取 P 的任一复根 α，则其最小多项式次数为 n。由整除 P(Q(α))=0，所以 Q(α) 只能在 P 的至多 n 个根中取值。若 Q_1(α)=Q_2(α)，则次数<n 的 Q_1−Q_2 在 α 为零，必须恒零。映射 Q↦Q(α) 为单射。
数学标签：不可约、最小多项式、单射
### yipai-algebra.090
版本：as_stated
正整数 n，deg P,deg Q≤n，且 x^(n+1)P(x)+(x+1)^(n+1)Q(x)=1，求 Q 和 Q(−1/2)。
模 x^(n+1)，Q 必为 (1+x)^(−n−1) 的前 n+1 项，即 Q=∑_{k=0}^n(−1)^k C(n+k,k)x^k（负二项式展开）。此式使 1−(1+x)^(n+1)Q 被 x^(n+1) 整除，商次数≤n，故存在 P。因 x 与 x+1 互素，两个解之差迫使 Q 差被 x^(n+1) 整除，故唯一。代换 x↦−1−x 得另一组解 ((−1)^(n+1)Q(−1−x),(−1)^(n+1)P(−1−x))；唯一性给 P(−1/2)=(−1)^(n+1)Q(−1/2)。代回原式得 1=2Q(−1/2)/2^(n+1)，故 Q(−1/2)=2^n。
数学标签：截断级数、Bezout恒等式、反射对称
### yipai-algebra.091
版本：as_stated
正整数 n，求 deg f=2n+1 的实多项式，满足 (x−1)^n|(f+1),(x+1)^n|(f−1)。
令 H(x)=1−2 ∫_0^{(x+1)/2} t^(n−1)(1−t)^(n−1)dt / ∫_0^1 t^(n−1)(1−t)^(n−1)dt。H 为次数2n−1的多项式；在 x=−1 时 H−1 至少 n 重零点，在 x=1 时 H+1 至少 n 重零点（积分端点的被积函数零阶为 n−1）。任何解与 H 的差被互素的两因式同时整除，故 f=H+(x²−1)^n(Ax+B)。次数恰2n+1 要求 A≠0，B 任意实数。反代成立。
数学标签：高重接触、插值、互素整除
### yipai-algebra.096
版本：as_stated
实数 a≥3，deg P=n，证明 max_{0≤i≤n+1}|a^i−P(i)|≥1（整数 i）。
令 e_i=a^i−P(i), M=max|e_i|。n+1 阶差分消去 P，而 Δ^(n+1)a^0=(a−1)^(n+1)。展开差分并取绝对值得 (a−1)^(n+1)≤∑ C(n+1,i)|e_i|≤2^(n+1)M。因此 M≥((a−1)/2)^(n+1)≥1。
数学标签：有限差分、指数、一致逼近
### yipai-algebra.098
版本：as_stated
n>1，互异正整数 a_1,…,a_{n+1}，是否存在次数≤n的整系数 P 使任意两值 gcd>1，任意三值 gcd=1？
令 D=∏_{i<j}(a_i−a_j)≠0。为每对 i,j 选不同素数 p_ij，不整除 D∏a_i。构造 P=Ax²+Bx+1：模 D 的每个素因子 q 令 A=B=0；模 p_ij 令 A=(a_i a_j)^−1,B=−(a_i+a_j)(a_i a_j)^−1。中国剩余定理给整数 A,B。每对值被专属 p_ij 整除，且每个值非零（选不含此指标的另一对，模其素数非零）。若素数 q 同时整除三个值，q|D 时 P≡1 矛盾；q∤D 时三个节点在 F_q 中不同，但常数项1的非零二次多项式至多有两根，矛盾。故存在且次数≤2≤n。
数学标签：中国剩余定理、有限域根数、局部构造
### algebra100.099
版本：as_stated
n≥2，复数 z_i 和为0，令 d=min_{1≤i<n}|z_{i+1}−z_i|，求最佳 β(n) 使 √(∑|z_i|²)≥β(n)d。
设 p=⌈n/2⌉,q=⌊n/2⌋，奇偶位模长均值分别 U,W。相邻两模长和≥d。偶数 n 时直接相邻配对得 U+W≥d；奇数 n 时依次留出每一个奇数位，左右分别相邻配成 q 对，汇总 p 次配对得 q∑奇|z_i|+p∑偶|z_i|≥pqd，仍得 U+W≥d。柯西给 ∑|z_i|²≥pU²+qW²≥pq(U+W)²/n≥pqd²/n。奇数位取 q/n，偶数位取−p/n，总和0，相邻距1，平方和 pq/n，故 β=√(pq/n)。d>0 取等要求两组模长分别恒定、pU=qW、U+W=d，且所有相邻两数反向，故等号构型为上述交替构造乘任意非零复数；d=0 仅全零取等。
数学标签：交替匹配、分组柯西、锐性
### lecture24.functional.013
版本：bank_statement_corrected
f:Z>0→Z>0，f^{∘f(n)}(n)·f^{∘2}(n)=n²，求 f(1000) 的全部可能值。
若 f(a)=f(b)，所有从第一步起的迭代相同，两个乘积相同，故 a²=b²，a=b。于是 f 单射。任取 n 的前向轨道，取其最小元素 m；两个因子 f^{∘f(m)}(m), f^{∘2}(m) 均在该轨道且≥m，乘积 m² 迫使二者为 m。若 m=f^{∘k}(n)，由 f^{∘k} 单射得 f^{∘2}(n)=n。因此 f 是对合，方程进一步要求 f^{∘f(n)}(n)=n。若 f(n) 奇，则 f(n)=n；任何非平凡二循环的两点必须都是偶数（对两个点分别应用）。反之固定所有奇数并在偶数上任意作对合均满足。故 f(1000) 可以且只能是任意正偶数。
数学标签：迭代、良序、单射、奇偶
### lecture24.functional.023
版本：bank_statement_corrected
求 f:(1,∞)→(1,∞)，满足 f(x^u y^v)≤f(x)^(1/(4u)) f(y)^(1/(4v))，其中 x,y>1、u,v>0。
令 g(t)=ln f(e^t)>0 (t>0)，得 g(ut+vs)≤g(t)/(4u)+g(s)/(4v)。取 s=t,u=v=r/2 得 g(rt)≤g(t)/r。再以 rt 为输入、1/r 为倍率，得相反方向，故 g(rt)=g(t)/r，即 g(t)=C/t,C>0。反代需 1/(ut+vs)≤1/(4ut)+1/(4vs)，由 (ut−vs)²≥0 成立。因此 f(x)=exp(C/ln x)，C>0。
数学标签：对数换元、尺度互逆、齐次性
### lecture24.functional.037
版本：bank_statement_corrected
求 f:Z>0→Z>0，使 f^{∘f(n)}(m)+mn=f(m)f(n) 对任意正整数 m,n 成立。
取 n=m，因迭代值为正得 f(m)²>m²，故 f(m)≥m+1；每个轨道严格递增。对称性给 f^{∘f(n)}(m)=f^{∘f(m)}(n)。取 n=f(m)，比较同一起点的迭代次数得 f(f(m))=f(m)+1。因而对 r≥1 有 f^{∘r}(m)=f(m)+r−1。代回得 (f(m)−1)(f(n)−1)=mn，取 m=n 且 f(m)−1>0 得 f(m)=m+1。反代满足。上传字面版若为 f^{∘n}(m)，则 m=n=1 得 f(1)²−f(1)=1，无正整数解；不与此版共享证明。
数学标签：迭代、对称性、严格增长、值域
## 调用与边界
新增 lecture lookup 与统一 lookup 反查；SQLite 新增 lecture_bank_collections 视图。原库解答不因题面匹配自动获得复核状态。
本轮仅分批 AI 复导，不是专家认证；尚有大量待审案例和未匹配出处，保留空白。原题库来源标签不等同于官方试卷独立查验。
