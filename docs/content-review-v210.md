# v2.10.0 讲义来源与数学复核增量

基线：v2.9.0；日期：2026-12-24。仅交付增量。

## 统计与证据边界

本轮对253条未匹配且非别名收录记录，使用全量22,798条本地题库进行字符/公式相似度及TF-IDF候选召回。召回不是出处确认；低置信候选保留为研究记录。

新增5条原库匹配、2组主档复用（计入这5条）、13条跨库复收录证据、8条相关变式、11条新官方文献证据，重新打开核对前版12条公开出处。另对2008 A5、2007 A6的两个变式核验官方题页。新增16条主解（14条第一批、2条第二批）、1个明确反例。

跨库同题只证明各库有此题的收录；赛事标签不同不意味着最早出处已确认。两库记录可指向同一主档。公开文献记录是出处证据，不替代题库ID或专家审稿。

## 新原库匹配

| 讲义记录 | 原库ID | 来源 | 比对 |
|---|---|---|---|
| lecture24.complex61_80.064 | 加试:174 | 西部2015第7题 | 逐项核对条件与结论；原库题面匹配，非官方扫描件核验 |
| lecture24.complex61_80.074 | 加试:886 | CMO2010第3题 | 与L6 P12及原题库AoPS记录完整条件、目标一致；保留已有主档ID，追加数之谜来源CMO2010 P3。 |
| lecture24.complex61_80.068 | 加试:908 | CMO2014第1题 | 逐项核对条件与结论；原库题面匹配，非官方扫描件核验 |
| lecture24.complex61_80.073 | 加试:3181 | 中国TST2014第17题 | 逐项核对条件与结论；原库题面匹配，非官方扫描件核验 |
| basic-ineq.188 | aops:20260823205341835384_10324 | Silk Road ／ 2009 Silk Road ／ International Contests | 逐项核对条件与结论；原库题面匹配，非官方扫描件核验 |

## 官方证据

- lecture24.functional.001 — [IMO Shortlist 2019 A1](https://www.imo-official.org/assets/documents/problems/2019/IMO2019SL.pdf#page=6)；PDF第6页，A1。 同题别名：IMO 2019 P1
- lecture24.functional.029 — [IMO Shortlist 2019 A7](https://www.imo-official.org/assets/documents/problems/2019/IMO2019SL.pdf#page=7)；PDF第7页，A7。
- lecture24.functional.036 — [IMO Shortlist 2014 A4](https://www.imo-official.org/assets/documents/problems/2014/IMO2014SL.pdf#page=5)；PDF第5页，A4。
- lecture24.polynomial.046 — [IMO Shortlist 2014 A5](https://www.imo-official.org/assets/documents/problems/2014/IMO2014SL.pdf#page=6)；PDF第6页，A5。
- lecture24.functional.030 — [IMO Shortlist 2012 A6](https://www.imo-official.org/assets/documents/problems/2012/IMO2012SL.pdf#page=4)；PDF第4页，A6。
- lecture24.inequality_training.136 — [IMO Shortlist 2008 A2](https://www.imo-official.org/assets/documents/problems/2008/IMO2008SL.pdf#page=10)；PDF第10页，A2。 同题别名：IMO 2008 P2
- lecture24.inequality_training.138 — [IMO Shortlist 2008 A7](https://www.imo-official.org/assets/documents/problems/2008/IMO2008SL.pdf#page=18)；PDF第18页，A7。
- basic-ineq.161 — [IMO Shortlist 2009 A4](https://www.imo-official.org/assets/documents/problems/2009/IMO2009SL.pdf#page=6)；PDF第6页，A4。
- lecture24.inequality_training.193 — [IMO Shortlist 2010 A2](https://www.imo-official.org/assets/documents/problems/2010/IMO2010SL.pdf#page=9)；PDF第9页，A2。
- lecture24.inequality_training.194 — [IMO Shortlist 2010 A3](https://www.imo-official.org/assets/documents/problems/2010/IMO2010SL.pdf#page=11)；PDF第11页，A3。
- lecture24.inequality_training.195 — [IMO Shortlist 2010 A8](https://www.imo-official.org/assets/documents/problems/2010/IMO2010SL.pdf#page=20)；PDF第20页，A8。

前版12条公开证据均重新打开对应题页检查，详见 identity.json 中 reverified_v210。

- 基础137：官方2008 A5（https://www.imo-official.org/assets/documents/problems/2008/IMO2008SL.pdf#page=15）严格小于，原误录保留隔离。
- 凌禹89：官方2007 A6（https://www.imo-official.org/assets/documents/problems/2007/IMO2007SL.pdf#page=21）题面为严格小于12/25，强化界√2/3见官方解答。两者明确区分。

## 跨库复收录证据

| 讲义记录 | 新增互证ID | 来源 |
|---|---|---|
| lecture24.polynomial.052 | aops:20260823205341834562_10229 | Romanian Masters of Mathematics Collection ／ International Contests ／ 2018 Romanian Master of Mathematics Shortlist |
| complex-poly-l6.012 | 加试:886 | CMO2010第3题 |
| lecture24.functional.014 | aops:20260823205341746179_1664 | 2011 Contests ／ 2011 China Team Selection Test ／ AoPS Yearly Contest Collections |
| lecture24.functional.007 | aops:20260823205341748625_1969 | 2012 Contests ／ AoPS Yearly Contest Collections ／ 2012 China Team Selection Test |
| lecture24.polynomial.056 | aops:20260823205341794811_7217 | IMO ／ International Contests ／ 2023 IMO |
| basic-ineq.161 | aops:20260823205341743557_1344 | 2010 India IMO Training Camp ／ 2010 Contests ／ AoPS Yearly Contest Collections |
| lecture24.functional.036 | aops:20260823205341758374_3077 | 2015 Taiwan TST Round 2 ／ AoPS Yearly Contest Collections ／ 2015 Contests |
| lecture24.inequality_training.138 | aops:20260823205341740549_989 | 2009 Germany Team Selection Test ／ 2009 Contests ／ AoPS Yearly Contest Collections |
| lecture24.functional.040 | aops:20260823205341835016_10282 | Romanian Masters of Mathematics Collection ／ International Contests ／ 2023 Romanian Master of Mathematics Shortlist |
| lecture24.functional.029 | aops:20260823205341770102_4413 | 2020 Contests ／ 2020 Taiwan TST Round 3 ／ AoPS Yearly Contest Collections |
| lingyu-ineq.081 | 加试:3059 | 中国TST2008第15题 |
| lecture24.complex61_80.074 | aops:20260823205341743125_1291 | 2010 China National Olympiad ／ 2010 Contests ／ AoPS Yearly Contest Collections |
| lecture24.complex61_80.073 | aops:20260823205341754013_2567 | 2014 Contests ／ 2014 China Team Selection Test ／ AoPS Yearly Contest Collections |

## 变式证据

- basic-ineq.162 → aops:20260823205341746078_1652：原库2011 CMO题面没有 n≥3 的限制；讲义限定 n≥3。n=1,2可独立验证，但不擅自更改原讲义。
- basic-ineq.167 → aops:20260823205341856090_12731：1999 Canada National Olympiad原题为非负实数和为1及非严格上界、求等号；讲义为正实数齐次严格版。
- basic-ineq.219 → aops:20260823205341758189_3056：原库2015 Romania TST为实数集合和集、差集；指数映射把加减变成乘除，有限集基数不变。仅登记数学等价变换，不认定历史来源。
- lingyu-ineq.092 → 加试:108：原库西部2007 P4误差阈值1/2007；讲义1/2019。可统一推广到任意正误差。
- lecture24.polynomial.049 → aops:20260823205341901784_17936：2014 Taiwan TST Round1原题对每个正整数n要求 f(n)|(n!)^k，固定k；讲义仅要求充分大n且k=1，量词不同。
- lecture24.algebra100.056 → aops:20260823205341901338_17885：2002 Taiwan National Olympiad为四个正变量且≤1/2；讲义n≥4并允许0导致分母可能为0。正数n=4时交叉相乘等价。
- lecture24.complex61_80.066 → 加试:3214：原库中国TST2016 P2第一项为两两乘积和的模平方；讲义第一项为平方和的模平方，零和条件下相差因子4。
- basic-ineq.174 → aops:20260823205341897188_17412：原库倒数和中为1/a−1/b+1/c，讲义为1/a+1/b+1/c；不认定同一题面。

## 新增数学证明

### lecture24.inequality_training.132

正实数 a,b,c,d，cd=1。证明存在整数 n 使 ab≤n²≤(a+c)(b+d)。

由 ad+bc≥2√(abcd)=2√ab，得 (a+c)(b+d)≥(√ab+1)²。取正整数 n=⌈√ab⌉，则 √ab≤n≤√ab+1，平方即证。

### lecture24.inequality_training.139

对正整数 n，(1) ∑_{k=2}^{2^(2n)}1/k>n；(2) 使 ∑_{k=2}^m1/k>n 的最小整数 m>2^n。

对每个 j≥1，区间 (2^(j−1),2^j] 有 2^(j−1) 项，倒数和≥1/2 且<1；当 j≥2 时前者严格。取 j=1,…,2n 相加得第一问；取 j=1,…,n 相加得 ∑_{k=2}^{2^n}1/k<n，且此前部分和更小，结合第一问保证最小 m 存在并>2^n。

### lecture24.inequality_training.143

a,b>0，a+b=1，x₁,…,x₅>0，∏xᵢ=1。证明 ∏(axᵢ+b)≥1。

加权AM–GM给 axᵢ+b≥xᵢ^a，乘积≥(∏xᵢ)^a=1。由于两权严格正，等号恰所有xᵢ=1。

### lecture24.inequality_training.144

a,b,c>0，a+b+c=1，x₁,…,x₅>0，∏xᵢ=1。证明 ∏(axᵢ²+bxᵢ+c)≥1。

逐项加权AM–GM：axᵢ²+bxᵢ+c≥(xᵢ²)^a xᵢ^b=xᵢ^(2a+b)。相乘为≥1；等号恰所有xᵢ=1。

### lecture24.inequality_training.145

正实数 x₁,…,x₄ 满足 x₁³+x₃³+3x₁x₃=x₂+x₄=1，求 ∑(xᵢ+1/xᵢ)³ 的最小值。

令 s=x₁+x₃,p=x₁x₃，原条件给 (s−1)(s²+s+1−3p)=0，第二因子≥s²/4+s+1>0，故 s=1。两对正数 u,v 的和均为1，因此 (u+1/u)+(v+1/v)=1+1/(uv)≥5。由立方函数凸性，两项立方和≥2(5/2)³=125/4；两对相加得125/2。全取1/2满足原题并取等，故最佳常数125/2。

### lecture24.inequality_training.149

a,b,c>0，ab+bc+ca=1/3。证明 ∑cyc a/(a²−bc+1)≥1/(a+b+c)。

设 s=a+b+c。各分母正（bc≤1/3）。柯西给左端≥s²/∑a(a²−bc+1)。分母为∑a³−3abc+s=s(s²−3(ab+bc+ca))+s=s³，结论成立。取等时三个分母相同，由 a²−bc−(b²−ca)=(a−b)s，得 a=b=c=1/3；反代成立。

### lecture24.inequality_training.197

不同素数 p,q>2，证明 |p/q−q/p|>4/√(pq)。

p,q均为奇数且不同，|p−q|≥2，严格AM–GM给 p+q>2√pq。故 |p/q−q/p|=|p−q|(p+q)/(pq)>4/√pq。

### lecture24.inequality_training.198

实数 x+y+z=12，x²+y²+z²=54。证明 (1) xy,yz,zx∈[9,25]；(2) 至少一数≤3，至少一数≥5。

由 x+y=12−z 及 x²+y²=54−z² 得 xy=(z−6)²+9；又 (x−y)²=3[4−(z−4)²]≥0，故 2≤z≤6，从而9≤xy≤25。对称性给其余两积。若三数均>3，令 u=x−3,v=y−3,w=z−3，三者正且和3、平方和9，违反正数平方和严格小于和的平方。若三数均<5，令 u=5−x,v=5−y,w=5−z，同样矛盾。

### lecture24.inequality_training.199

n≥2，求最大的 cₙ，使任意正实数 aᵢ 满足 (∑aᵢ²)/n≥(∑aᵢ/n)²+cₙ(a₁−aₙ)²。

记 μ=(∑aᵢ)/n。左端减均值平方为 (1/n)∑(aᵢ−μ)²，≥[(a₁−μ)²+(aₙ−μ)²]/n≥(a₁−aₙ)²/(2n)。取 a₁≠aₙ 为正数，其余各数为(a₁+aₙ)/2，则 μ为该中点且两步取等，故 cₙ=1/(2n)。

### lecture24.functional.006

f:(0,∞)→(0,∞)，满足 (x+1/x)f(y)=f(xy)+f(y/x)，求所有 f。

令 g(t)=f(e^t)，则 g(u+v)+g(u−v)=2cosh(v)g(u)。取 u=0 知偶部为 g(0)cosh(t)，奇部 h 满足同一式。互换 u,v 并用奇性得 h(u+v)=h(u)cosh(v)+h(v)cosh(u)。分别按 (u+v)+w 与 u+(v+w) 展开，消去共同项得 h(w)sinh(u)sinh(v)=h(u)sinh(v)sinh(w)。固定 v,w≠0，得 h(u)=B sinh(u)。因此 f(x)=A x+D/x；正值要求 A,D≥0 且不全为0（分别令x→∞、x→0排除负系数），反代均成立。

### lecture24.functional.016

求所有实数 c，使存在 f:R→R 满足 f(f(x)+f(y))+cxy=f(x+y)。

记 a=f(0)。取 y=0 得 f(a+t)=t 对所有 t∈f(R) 成立。取 y=−x 得 f(f(x)+f(−x))=a+cx²。若 c>0，值域包含[a,∞)，故 f(u)=u−a 在 u≥2a 上成立。取 x,y 充分大，使 x,y,x+y,x+y−2a 均≥2a，代入得 cxy=2a；固定 x≠0 改变 y 矛盾。c<0 同理在 u≤2a 的半直线上取充分小的负 x,y。故 c=0；此时 f≡0 可行。

### lecture24.functional.031

求所有 f:Z≥0→Z≥0 满足 f³(n)=f(n+1)+1（上标表示迭代）。

对原式再施 f，并与原式在 f(n+1) 处的等价计算比较，得 f⁴(n+1)=f⁴(n)+1（具体：原式在 f(n) 处给 f⁴(n)=f(f(n)+1)+1；原式在 n 处再施 f 给 f⁴(n)=f(f(n+1)+1)，结合前式在 n+1 处即得）。故 f⁴(n)=n+c，c≥1。f(n+c)=f(n)+c，令 g=f+1，则 g²(n)=n+c 且 g(n+c)=g(n)+c。f,g 在模c上诱导置换（其四次或二次迭代为恒等余类映射）。令 S=∑_{n=0}^{c−1}(f(n)−n)，以周期性逐次求和 f⁴(n)−n 得 c²=4S；同理 g² 给 c²=2(S+c)，故 c=4。设 d=g(0)>0，则 g(d)=4；d≥4 与正性及平移律矛盾，d=1使 f(0)=0，d=3使 f(3)=3，均与 f⁴(n)=n+4 矛盾。故 d=2,g(2)=4，余类0与2互换。余类1、3若各自固定，则 g² 的增量为8的倍数而非4，故也互换。写 g(1)=3+4k，g(3)=5−4k，正性给 k=0或1。因此 f(n)=n+1，或 f(n)=n+1 (n偶)，n+5 (n≡1 mod4)，n−3 (n≡3 mod4)。后者在四个余类上的 f³(4m+r) 依次为4m+7,4m+4,4m+1,4m+6，与 f(4m+r+1)+1 一致，前者显然成立。

### lecture24.complex61_80.068

0<r<1，复数 zₖ 满足 |zₖ−1|≤r，证明 |∑zₖ|·|∑1/zₖ|≥n²(1−r²)。

令 t=1−r²>0，A=∑|zₖ|²，B=∑1/|zₖ|²。所有 zₖ 非零。由圆盘条件，2Re zₖ≥|zₖ|²+t，2Re(1/zₖ)≥1+t/|zₖ|²。故目标左端≥(A+nt)(n+tB)/4。柯西给 AB≥n²，AM–GM给 A+t²B≥2t√AB≥2nt。展开分子得 n(A+t²B)+tAB+n²t≥4n²t，结论成立。

### lecture24.complex61_80.073

n≥2，非零复数 z₁,…,zₙ，zₙ₊₁=z₁。求最大 λ 使 ∑|zₖ|²≥λ minₖ |zₖ₊₁−zₖ|²。

令 ω=e^(2πi/n)，以离散傅里叶展开 zₖ=∑_{j=0}^{n−1}cⱼω^(jk)，cⱼ=(1/n)∑ₖzₖω^(−jk)。单位根正交性给 ∑|zₖ|²=n∑|cⱼ|²，且 ∑|zₖ₊₁−zₖ|²=n∑|cⱼ|²|ω^j−1|²≤4 sin²(π⌊n/2⌋/n)∑|zₖ|²。记最小相邻距离为 d，则 nd²≤左侧差平方和。因此 λ=n/[4 sin²(π⌊n/2⌋/n)] 可行。取 zₖ=ω^(k⌊n/2⌋)，全部非零，各相邻距离相等且谱界取等，故最优。偶n为n/4，奇n为n/[4cos²(π/(2n))]。

### lingyu-ineq.092

O为三角形ABC内部一点。证明存在正整数p,q,r，使 |p·OA向量+q·OB向量+r·OC向量|<1/2019。

取正重心系数 α,β,γ 使 α·OA+β·OB+γ·OC=0。令 u=α/γ,v=β/γ。取正整数 M 使 Mu,Mv>1。将 [0,1)² 分成 N² 个等边长1/N小方格，对 j=0,…,N² 考察 ( {jMu},{jMv} )，由抽屉原理有两点同格，差给 1≤k≤N² 及整数p,q满足 |p−kMu|<1/N、|q−kMv|<1/N。p,q>0（kMu,kMv>1）；取 r=kM。利用 u·OA+v·OB+OC=0，目标向量范数≤(|OA|+|OB|)/N。选择 N>2019(|OA|+|OB|) 即证；事实上任意正误差皆可。

### lingyu-ineq.089

非负实数 a₁,…,a₁₀₀ 满足 ∑aᵢ²=1，下标循环。证明 ∑aᵢ²aᵢ₊₁≤√2/3。

记 S=∑aᵢ²aᵢ₊₁。循环移位得 3S=∑aᵢ₊₁(aᵢ²+2aᵢ₊₁aᵢ₊₂)。由柯西及 2aᵢ₊₁aᵢ₊₂≤aᵢ₊₁²+aᵢ₊₂²，9S²≤∑(aᵢ⁴+6aᵢ²aᵢ₊₁²+2aᵢ²aᵢ₊₂²)。在100元循环中，距离1、2的无序对互不重复，因此 ∑(aᵢ⁴+2aᵢ²aᵢ₊₁²+2aᵢ²aᵢ₊₂²)≤(∑aᵢ²)²=1。记 U,V为奇、偶下标平方和，相邻项乘积和≤UV≤1/4。合得9S²≤1+4UV≤2，故 S≤√2/3。该界也见官方2007 A6解答，原正式题面只要求 S<12/25。

## 反例

按原题取 α=0, β=1, m=11, q=x^9, p=x^11+x^9；x²+1无非负实根，(x²+1)q=p，p,q系数非负且属于P_11，但结论要求11≤10。若原意是最小可行m的上界，须重新确认题面，不直接补写。

## 可追踪检索

lecture provenance 返回 bank_matches、external_source_evidence、related_bank_origins、corroborating_bank_records 四类。lecture lookup 支持精确互证ID反查主档。TF-IDF候选文件不是已核出处。
