# 第一章逐题备课表

[教学路线与校勘](titu-262.md) · E 代表例，Q 代表实战。本表 E25 对应命令中的 E1.25。点击题名查看解答卡。纸页为题面起页。来源后带 ★ 的是书中回指，数字为回指所在纸页。其余来源为教学建议。初估为同模型三次均值，† 表示极差超过 0.6。表中含提示，不用于盲测。

## 书内工具

|代号|纸页|内容|
|---|---:|---|
|M|3|同余的加法与乘法|
|T9|4|定理1.9 幂差整除与奇次幂和|
|T16|6|命题1.16 整系数多项式保持同余|
|T18|6|命题1.18 非零倍数的大小|
|T19|7|注1.19 非零整数的约数有限|
|T21|7|推论1.21 互整除则绝对值相等|
|T29|10|定理1.29 分离2的幂和奇部|
|T31|10|定理1.31 奇数 a 满足 2^(n+2) ∣ a^(2^n)−1，此处限 n≥1|
|D|12|无穷递降，先看 x²+y²=3z² 的缩小|
|P|20|普通组合数的递推与整性|
|T57|22|定理1.57 连续 k 个整数之积被 k! 整除|
|T58|23|定理1.58 整值多项式的组合基底展开|
|T59|23|注1.59(b) 连续 d+1 个整数点即可|
|T66|27|定理1.66 高阶差分的交错和表达|
|T68|28|定理1.68 二项式定理|
|T69|28|定理1.69 按模幂截断多项式|
|R|32|定理1.77 带余除法|
|T87|35|定理1.87 抽屉原理与连续整数余数|
|T94|37|命题1.94 完全剩余系的幂和|

## 例题 · 1.1.1 整除和同余

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[E6 三项巨幂末位](../research/number-theory/titu/cases/titu.e1.006.json)|3|M|自己选分组长度，处理第二项负号|7² 与 3⁴ 的个位各是多少？|1.03|
|[E7 133整除指数和](../research/number-theory/titu/cases/titu.e1.007.json)|3|[E6](../research/number-theory/titu/cases/titu.e1.006.json)|不再各算余数，令两个增长因子在同一模下重合|两项里每当 n 加一，各自多乘了什么？|1.20|
|[E8 Kvant274幂差最小值](../research/number-theory/titu/cases/titu.e1.008.json)|3|[E6](../research/number-theory/titu/cases/titu.e1.006.json)|先试出候选，再针对未排除的符号和数值补选模数|保留有符号的差，第二问小于11时只有哪两种可能？|3.57†|
|[E12 641与费马数](../research/number-theory/titu/cases/titu.e1.012.json)|5|[E7](../research/number-theory/titu/cases/titu.e1.007.json)|需从641的第二种分解倒推出应取四次方|641 减去哪个小的二幂正好是5的幂？|2.20|
|[E13 数码和与交错和](../research/number-theory/titu/cases/titu.e1.013.json)|5|T9★5|把逐项化简变为对所有十进制数成立的规则|能让权全部变成1或交替正负的两个模数是什么？|1.13|
|[E14 1981幂的数码和](../research/number-theory/titu/cases/titu.e1.014.json)|5|[E13](../research/number-theory/titu/cases/titu.e1.013.json)★5|减1不借位，把候选10变成无法平分的9|为什么要先从原数减掉1，再看模11？|3.33|
|[E15 费马数整除](../research/number-theory/titu/cases/titu.e1.015.json)|5|T9★6、[E12](../research/number-theory/titu/cases/titu.e1.012.json)|除数本身进了指数，先构造周期再证其整除指数差|先平方 2^(2ⁿ)≡−1，得到哪一个可用周期？|2.23|
|[E17 整系数多项式值的倍数](../research/number-theory/titu/cases/titu.e1.017.json)|6|T16|让已知输出自己充当输入步长|选什么步长能让 f(b) 与 f(a) 在所需模数下相等？|1.37|

## 例题 · 1.1.2 整除和大小

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[E20 k−b整除幂差](../research/number-theory/titu/cases/titu.e1.020.json)|7|T9★7、T19|主动补 bⁿ，制造不随 k 变化的余项|把 a 换成哪个量就有现成的幂差？|1.57|
|[E22 差整除二次型](../research/number-theory/titu/cases/titu.e1.022.json)|7|[E20](../research/number-theory/titu/cases/titu.e1.020.json)|固定一个自由变量，把另一个参数变成任意除数，再验充分性|取 b=1 时，模 a−1 后还剩什么？|1.63|
|[E23 正系数多项式复合](../research/number-theory/titu/cases/titu.e1.023.json)|7|[E17](../research/number-theory/titu/cases/titu.e1.017.json)、T18★7|把构造倍数的工具反过来排除正的小余数|模 f(n) 后，右侧能否变成一个更小的正数？|1.83†|
|[E24 平移后逐项整除](../research/number-theory/titu/cases/titu.e1.024.json)|7|[E20](../research/number-theory/titu/cases/titu.e1.020.json)、T19★8|有限时预装全部因子，无穷时让因子超过常差|有限多个除数能否预先全部装进这个差？|1.67|
|[E25 多项式值域连续段](../research/number-theory/titu/cases/titu.e1.025.json)|8|[E17](../research/number-theory/titu/cases/titu.e1.017.json)、T18|倒排连续输出找原像，再将局部步长升级为整段线性|把连续值按大小排好，相邻两个原像能相距多远？|3.53†|
|[E26 二次迭代不动点](../research/number-theory/titu/cases/titu.e1.026.json)|8|[E25](../research/number-theory/titu/cases/titu.e1.025.json)、T21|删去连续性，改由复合闭合制造全部距离相等|任选两个解，把输入差整除输出差写两遍，第二遍的输出是什么？|3.57†|
|[E28 递增列与前缀和](../research/number-theory/titu/cases/titu.e1.028.json)|9|T18、T19|先证明商稳定，再对整条尾列反复同除|下一项商比本项商加1小，这对整数意味着什么？|3.47†|
|[E32 幂和整除判奇偶](../research/number-theory/titu/cases/titu.e1.032.json)|10|T29、T31|分方向证明，偶数情形需要数出奇项总数|写 n=2^a m，m 奇。模 2^a 下每个奇数项贡献多少？|3.13†|
|[E33 调和和非整数](../research/number-theory/titu/cases/titu.e1.033.json)|11|T29|寻找唯一最深的偶分母，让其他项全部失去抵消能力|找不超过 n 的最大的二的幂，它的奇数倍还有几个在区间内？|2.10|
|[E34 二元多项式整数零点](../research/number-theory/titu/cases/titu.e1.034.json)|11|T29、[E17](../research/number-theory/titu/cases/titu.e1.017.json)|让两个永不为零的因子分别吃掉奇部和偶部|能否让一个因子包办奇数部分，另一个包办2的幂？|3.93|
|[E35 积性函数与和的整除](../research/number-theory/titu/cases/titu.e1.035.json)|11|[E20](../research/number-theory/titu/cases/titu.e1.020.json)、T29|先确定函数在2的幂上的值，证明指数奇才可与任意点配对|f(2) 若含奇因子 d>1，试把 1 与 d−1 配对。|4.27†|
|[E36 IMO1988平方商](../research/number-theory/titu/cases/titu.e1.036.json)|12|D|无法公因子缩小时，固定商找另一个整数根并证明它为正|选和最小的反例。关于较大元的另一个根若为零，商是什么？|4.00|
|[E37 IMO2007四倍积减一](../research/number-theory/titu/cases/titu.e1.037.json)|13|[E36](../research/number-theory/titu/cases/titu.e1.036.json)★13|先把不对称条件变为对称必要条件，再验证新根保持不等|被除式乘 b² 后，平方内变成什么？|4.57|
|[E39 立方减一互整除](../research/number-theory/titu/cases/titu.e1.039.json)|14|[E20](../research/number-theory/titu/cases/titu.e1.020.json)、T18|除数不再无限变化，要取两种乘幂分别限制同一个商|写 p=qn+1，先后乘 n 和 n² 各能消掉几次 q？|3.97|
|[E40 和积锁定无序对](../research/number-theory/titu/cases/titu.e1.040.json)|14|[E39](../research/number-theory/titu/cases/titu.e1.039.json)|同时引入两个商，并把它们压进一个小于4的整数乘积|设 a≥b，令乘积商为 m、和商为 n，如何夹住 b？|4.40†|
|[E42 罗马尼亚TST2012乘积不整除](../research/number-theory/titu/cases/titu.e1.042.json)|15|[E40](../research/number-theory/titu/cases/titu.e1.040.json)|由模 a−1 的同余推出两商相等，再由乘积严格估计收尾|模 a−1 后，怎样把新商和 a/P 对照？|4.37|
|[E43 Schinzel幂的数码和](../research/number-theory/titu/cases/titu.e1.043.json)|16|[E14](../research/number-theory/titu/cases/titu.e1.014.json)、T18|从排除一个固定候选升级为设计多段互不重叠的非空数码块|若低 b 位非零却被 2^b 整除，非零位能一直挤在很短的尾段吗？|4.80|

## 例题 · 1.2.1 归纳证明整除

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[E44 三的幂整除二的幂加一](../research/number-theory/titu/cases/titu.e1.044.json)|16|T9、T31|从平方换成立方，追踪3而非2|令 X=2ⁿ。X³+1 除去 X+1 后还差哪一个因子？|1.77|
|[E46 后半段连乘中二的指数](../research/number-theory/titu/cases/titu.e1.046.json)|17|[E44](../research/number-theory/titu/cases/titu.e1.044.json)、T29|从至少一层改成恰一层，须约尽重合的连乘段|删去一项，添入两项，能够约掉什么？|2.13|
|[E48 交错幂和递推](../research/number-theory/titu/cases/titu.e1.048.json)|18|[E40](../research/number-theory/titu/cases/titu.e1.040.json)、T16|只知同余且需从平方和恢复积，再写二阶递推|从 (a+c)² 中减掉平方和能否恢复 ac？|3.23†|
|[E49 指数递推相邻整除](../research/number-theory/titu/cases/titu.e1.049.json)|18|[E44](../research/number-theory/titu/cases/titu.e1.044.json)、T9|单一命题无法归纳，需同时追踪减1的链和商的奇偶性|若同时追踪 aₙ−1 的整除链，原归纳能否闭合？|3.00|
|[E50 中国2004递增整除链](../research/number-theory/titu/cases/titu.e1.050.json)|19|[E49](../research/number-theory/titu/cases/titu.e1.049.json)、T29|把固定长度改为任意长度，并为奇部小的数另造入口|如何使一个大数扣去首项后，剩下的数正好能调用短链？|4.63†|

## 例题 · 1.2.2 组合数算术

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[E51 高斯二项式系数](../research/number-theory/titu/cases/titu.e1.051.json)|20|P|把普通递推中的系数改成 q 的幂，证明新商保持整数|两项提去共同的积后，需要 qⁿ−1 的什么分拆？|2.07|
|[E52 重复数字1的乘积](../research/number-theory/titu/cases/titu.e1.052.json)|21|[E51](../research/number-theory/titu/cases/titu.e1.051.json)★21|从全1数的乘积商识别 q=10 并解释分母消去|改写 Rⱼ 后，分子分母一共各有多少个9？|3.13|
|[E54 中心组合数与n加一](../research/number-theory/titu/cases/titu.e1.054.json)|21|P|从整性进一步抽出指定因子，注意另一边的系数模它为负一|哪一个邻项乘 n+1 后能得到原项的整倍数？|1.73|
|[E56 幂积与阶乘幂](../research/number-theory/titu/cases/titu.e1.056.json)|22|[E54](../research/number-theory/titu/cases/titu.e1.054.json)|需要把指数改写成出现次数，再将两排阶乘反向配对|先对 ∏k^k 按出现次数重排，分母中两排阶乘如何对齐？|3.23|
|[E60 组合基底多项式](../research/number-theory/titu/cases/titu.e1.060.json)|24|T58|从整值提高到整系数，要控制每一层的阶乘分母|最高次项的系数是多少？减去哪一个完整多项式能安全降次？|2.00|
|[E61 首一多项式值的公因子](../research/number-theory/titu/cases/titu.e1.061.json)|24|T58★24、T59★24、[E60](../research/number-theory/titu/cases/titu.e1.060.json)|先除以公因子，允许非整系数，只提取最高层信息|要把 d 送进首项系数，先对哪个多项式换基？|2.53|
|[E62 平移乘积整除](../research/number-theory/titu/cases/titu.e1.062.json)|25|[E61](../research/number-theory/titu/cases/titu.e1.061.json)★25|题面没给多项式，需造首一平移积，再用互异给反向大小界|如何让 k 从1开始的条件正好覆盖前题的0到 n？|3.00|

## 例题 · 1.2.4 二项式定理

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[E70 343整除幂差](../research/number-theory/titu/cases/titu.e1.070.json)|29|T68|先把底数改成1加7，识别二次项中隐藏的第三个7|先让底数变成1+7，指数里还剩几个7？|1.77|
|[E71 偶底指数塔](../research/number-theory/titu/cases/titu.e1.071.json)|29|[E49](../research/number-theory/titu/cases/titu.e1.049.json)、T68|保留一次项，解释平方整除为何要补前一项|设 a=xₙ₋₁，xₙ=ab。展开 (ab−1)^b+1，常数和一次项分别怎样？|3.53|
|[E73 模27多项式补偿](../research/number-theory/titu/cases/titu.e1.073.json)|30|[E70](../research/number-theory/titu/cases/titu.e1.070.json)、[E60](../research/number-theory/titu/cases/titu.e1.060.json)|不允许分数系数，须把二次项换成模27等价的整系数式|把4写作1+3。二次项有分母2，如何模27换成整数系数？|2.50|
|[E74 奇数自幂和的二进赋值](../research/number-theory/titu/cases/titu.e1.074.json)|30|[E46](../research/number-theory/titu/cases/titu.e1.046.json)、[E32](../research/number-theory/titu/cases/titu.e1.032.json)、T31★30|先配上下半段，再把底数变化和指数变化分别控制到更高精度|要分清下一层是否还多一个2，归纳步要算到模多少？|3.87|
|[E75 n平方整除指数和](../research/number-theory/titu/cases/titu.e1.075.json)|31|[E71](../research/number-theory/titu/cases/titu.e1.071.json)|指数商不再给定，反过来用一次项缺的因子选择增大倍数|写 3ⁿ=bn²−2ⁿ。若 a 奇，展开后一次项还缺哪个因子？|3.83†|

## 例题 · 1.3.1 带余除法

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[E80 除以各整数的余数和](../research/number-theory/titu/cases/titu.e1.080.json)|33|R|比较相邻总和要补缺项，识别商跳变的位置|固定 k，除数不变时 n−1 到 n 何时不增加1？|3.57†|
|[E82 73的21次幂模11](../research/number-theory/titu/cases/titu.e1.082.json)|34|[E6](../research/number-theory/titu/cases/titu.e1.006.json)、R|把负代表换回标准余数|73 与哪个小负数同余？它的三次幂呢？|1.13|
|[E83 立方模9](../research/number-theory/titu/cases/titu.e1.083.json)|34|R、T68|发现模3分类已经足够决定立方模9|把底数增加3，立方模9会变吗？|1.07|
|[E84 指数塔求和模255](../research/number-theory/titu/cases/titu.e1.084.json)|34|[E15](../research/number-theory/titu/cases/titu.e1.015.json)、[E82](../research/number-theory/titu/cases/titu.e1.082.json)|追踪递推从哪一项起满足周期条件，分开算头尾|要让下一项余1，上一项只需是几的倍数？|2.33|
|[E85 两个五次式同时为立方](../research/number-theory/titu/cases/titu.e1.085.json)|34|[E83](../research/number-theory/titu/cases/titu.e1.083.json)★35|分别筛选仍不够，主动相乘造一个六次幂并排除零类|先排除3整除某个变量，再把两个立方各减3。|3.23†|

## 例题 · 1.3.2 组合论证和完全剩余系

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[E88 倍数包含指定数码串](../research/number-theory/titu/cases/titu.e1.088.json)|35|T87|先定高位，给低位留够不进位的空间|留多少位可以容纳 n 个连续候选而不向前进位？|1.57|
|[E89 Erdős零和子集](../research/number-theory/titu/cases/titu.e1.089.json)|36|T87|把子集选择改写成两个嵌套前缀之差|把空前缀也算进去，有几个前缀和？|1.83†|
|[E90 卡片分组](../research/number-theory/titu/cases/titu.e1.090.json)|36|[E89](../research/number-theory/titu/cases/titu.e1.089.json)★36|将和除以 n 后仍要落回1至 n−1，且要处理最后的余卡|从 n 张小于 n 的卡中拿到 n 的倍数和后，商仍是小卡吗？|4.27|
|[E91 二次式模二的幂](../research/number-theory/titu/cases/titu.e1.091.json)|36|T16、T29|从找一个根改为排除所有碰撞，靠有限等势推出覆盖|若两个函数值同余，差里除 (x−y) 外的因子是奇是偶？|2.63|
|[E92 三阶递推模周期](../research/number-theory/titu/cases/titu.e1.092.json)|37|T87、[E84](../research/number-theory/titu/cases/titu.e1.084.json)|以三项为状态并证明可逆，零对要向起点之前找|若三项状态重复，能否倒推到开头以前？|3.33|
|[E93 至多四种数字的倍数](../research/number-theory/titu/cases/titu.e1.093.json)|37|[E88](../research/number-theory/titu/cases/titu.e1.088.json)、T87|候选不连续，改取同余差，检查借位和位数两个代价|两个仅含0、1的十进制数相减，借位能产生哪些新数字？|3.50†|
|[E96 两组完全系逐项和](../research/number-theory/titu/cases/titu.e1.096.json)|38|T94|用总和排偶数，再给奇数构造|若三组和都同余于 S，则 S 必须满足什么？|2.33|
|[E97 排列逐项加减下标](../research/number-theory/titu/cases/titu.e1.097.json)|38|[E96](../research/number-theory/titu/cases/titu.e1.096.json)、T94|加减两组要求同时成立，需要平方和消交叉项再排3|总和先排掉偶数。还可利用哪一种不依赖排列的和？|3.63|
|[E98 排列前缀和](../research/number-theory/titu/cases/titu.e1.098.json)|39|[E89](../research/number-theory/titu/cases/titu.e1.089.json)、[E96](../research/number-theory/titu/cases/titu.e1.096.json)|设计交替步长使每个余数恰出现一次，先安排零步长|若 n 放在第二个或更后，会出现什么重复？|3.50|
|[E99 整除链构造](../research/number-theory/titu/cases/titu.e1.099.json)|39|R、[E50](../research/number-theory/titu/cases/titu.e1.050.json)|从分母链倒推括号写法，确保分子下降和接缝严格|写 n=mq+r，若 r>0，提取 1/(q+1) 后括号里的分子是多少？|3.60|
|[E100 平方余数仍为平方](../research/number-theory/titu/cases/titu.e1.100.json)|40|[E83](../research/number-theory/titu/cases/titu.e1.083.json)、R|对可变大模数构造只减一次的窗口，用平方根间距反证|在 n 与 2n 间连取平方，相邻余数的平方根至少差多少？|3.93†|
|[E102 去掉自身的乘积余一](../research/number-theory/titu/cases/titu.e1.102.json)|40|[E49](../research/number-theory/titu/cases/titu.e1.049.json)、[E50](../research/number-theory/titu/cases/titu.e1.050.json)|补积减一会翻转旧符号，故先维持负一，最后才翻号|若每次补 P+1，哪一种统一的负余数能一直保持？|3.90|
|[E103 54位零一数余数下界](../research/number-theory/titu/cases/titu.e1.103.json)|41|[E13](../research/number-theory/titu/cases/titu.e1.013.json)、[E84](../research/number-theory/titu/cases/titu.e1.084.json)|主动从连乘中找六位周期，控制两个等号并另选因子排除|D 含 10⁶−1 这个因子。折叠后的最高位有几次机会贡献？|4.70|

## 实战 · 1.1 基本性质

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[Q1 五的幂末位补零](../research/number-theory/titu/cases/titu.q1.001.json)|42|[E6](../research/number-theory/titu/cases/titu.e1.006.json)、T31★335|位数随 n 变化，须分别交代2、5两部分和补零|两个幂相减后，因子 5^(n+2) 已经有了，还缺多少个因子 2？|2.20†|
|[Q2 模6根集恰为2和3](../research/number-theory/titu/cases/titu.q1.002.json)|42|[E17](../research/number-theory/titu/cases/titu.e1.017.json)|拆开模6，让两个已知根分别贡献模2和模3的信息|若零要被排除，模 2 与模 3 哪一关能排除它？|2.10|
|[Q3 无限集两两二次型整除](../research/number-theory/titu/cases/titu.q1.003.json)|42|[E20](../research/number-theory/titu/cases/titu.e1.020.json)、[E39](../research/number-theory/titu/cases/titu.e1.039.json)|余项不恒定，改用一次增长追不上二次增长|从 a²b² 中减去除数的哪个倍数，既能消去 b² 又能留下正数？|3.60†|
|[Q4 无限棋盘矩形和](../research/number-theory/titu/cases/titu.q1.004.json)|42|[E24](../research/number-theory/titu/cases/titu.e1.024.json)|固定量藏在棋盘中心，必须拼出四块同模的矩形|若正方形边长为 2t+1，怎样让四个小矩形的长与宽之和都等于这个数？|4.87|
|[Q5 n整除k的n次幂加一](../research/number-theory/titu/cases/titu.q1.005.json)|42|[E71](../research/number-theory/titu/cases/titu.e1.071.json)|底数可奇，需改变起点并证明奇商一直保留|已知 N 是 n 的倍数，商具有怎样的奇偶性时可以从 k^N+1 中提出 k^n+1？|3.67|
|[Q6 数码改权迭代](../research/number-theory/titu/cases/titu.q1.006.json)|42|[E13](../research/number-theory/titu/cases/titu.e1.013.json)、[E28](../research/number-theory/titu/cases/titu.e1.028.json)|位次反向且每轮变化，需找到只保持整除性的模数|先把一位数、两位数单独看，三位及以上的数即使各位都取 9，F(A) 能达到原位数的最小值吗？|3.30†|
|[Q7 五元循环平方减一](../research/number-theory/titu/cases/titu.q1.007.json)|43|[E24](../research/number-theory/titu/cases/titu.e1.024.json)、[E102](../research/number-theory/titu/cases/titu.e1.102.json)|用连续后四项自动满足中间三式，再为首尾选参数|若令 c=b+1、d=b+2、e=b+3，怎样选 b 才能使 b≡−1（模 a）且 e 是 a+1 的小倍数？|4.40|
|[Q8 有限集两数和与补集和](../research/number-theory/titu/cases/titu.q1.008.json)|43|[E28](../research/number-theory/titu/cases/titu.e1.028.json)|固定最大元，数有限范围内严格不同的商够不够|若固定最大元素与其他每个元素配对，总和除以这些两数之和能得到多少个不同的整数商？|3.73|
|[Q9 指数差倍数](../research/number-theory/titu/cases/titu.q1.009.json)|43|[E15](../research/number-theory/titu/cases/titu.e1.015.json)、[E44](../research/number-theory/titu/cases/titu.e1.044.json)|倒过来把 n 设计为幂差，并让 n+1 配合其指数|若先把 n 选成两个同次幂之差，指数 a 与 n+1 满足什么关系就足够了？|4.47|
|[Q10 五元循环双线性和](../research/number-theory/titu/cases/titu.q1.010.json)|43|[E48](../research/number-theory/titu/cases/titu.e1.048.json)|五元条件只消一项，还需用平方和消去另一个系数|把五个一次因式 (X−a) 至 (X−e) 相乘，题设恰好消去了哪一项？|3.17†|
|[Q11 平方和整除和平方减一](../research/number-theory/titu/cases/titu.q1.011.json)|43|[E40](../research/number-theory/titu/cases/titu.e1.040.json)、[E8](../research/number-theory/titu/cases/titu.e1.008.json)|商的上界要从柯西不等式得到，下界要看到模8|若各数之和是偶数，平方和与和的平方减一的奇偶性能相容吗？|4.03†|
|[Q12 奇数四元组与二幂和](../research/number-theory/titu/cases/titu.q1.012.json)|43|[E40](../research/number-theory/titu/cases/titu.e1.040.json)、[E33](../research/number-theory/titu/cases/titu.e1.033.json)|两和不同，平方差两因子只有一个能承接高次2|两个因子 b−a 和 b+a 相差 2a，为什么恰有一个能被 4 整除？|3.83†|
|[Q13 多项式迭代覆盖倍数](../research/number-theory/titu/cases/titu.q1.013.json)|43|[E26](../research/number-theory/titu/cases/titu.e1.026.json)|没有回到起点，改用每个差都整除某一项来控制增长|任取 d_i=x_{i+1}−x_i，若它能整除某个更晚的项，能沿相邻差把整除关系往前推到哪一项？|4.13|
|[Q14 奇数二元整除证相等](../research/number-theory/titu/cases/titu.q1.014.json)|43|[E36](../research/number-theory/titu/cases/titu.e1.036.json)、[E37](../research/number-theory/titu/cases/titu.e1.037.json)|用奇性排除零根，再排负根，不能照抄非平方商条件|若另一个根是整数，怎样用原来的奇偶性排除它等于 0 的可能？|4.17|
|[Q15 n平方加一整除阶乘](../research/number-theory/titu/cases/titu.q1.015.json)|43|[E12](../research/number-theory/titu/cases/titu.e1.012.json)、[E56](../research/number-theory/titu/cases/titu.e1.056.json)|让大因子裂成两个小因子，并保证三个因子能占不同位置|怎样把 4k⁴+1 补成一个平方，再减去另一个平方？|3.80|
|[Q16 有界间隔列的整除对](../research/number-theory/titu/cases/titu.q1.016.json)|43|[E24](../research/number-theory/titu/cases/titu.e1.024.json)、T87|把有限平移反复排成行，再用有界间距和无限抽屉选列|给定连续整数 x+1,…,x+2001，整行一起向右平移多远，能让每个新数都被同列旧数整除？|4.67|

## 实战 · 1.2 归纳法和组合数

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[Q17 递推项加一末尾零](../research/number-theory/titu/cases/titu.q1.017.json)|43|[E44](../research/number-theory/titu/cases/titu.e1.044.json)|指数要翻倍，旧因子必须成平方保留|指数从 2^n 变成 2^(n+1)，能否让整个因子 a_n+1 在下一步出现两次？|2.13|
|[Q18 8的幂减线性项的公因子](../research/number-theory/titu/cases/titu.q1.018.json)|43|[E70](../research/number-theory/titu/cases/titu.e1.070.json)|先由一个特值限制最大公因数，再对所有指标证下界|取 n=1 能把 k 的最大可能值压到多少？|1.87|
|[Q19 差平方整除幂差](../research/number-theory/titu/cases/titu.q1.019.json)|44|[E71](../research/number-theory/titu/cases/titu.e1.071.json)、T69|把单向充分条件写成等价，必须双向消去同一个非零因子|把 a 写成 b+d 后，展开式中哪些项不能直接被 d² 整除？|1.77|
|[Q20 数字反序与81](../research/number-theory/titu/cases/titu.q1.020.json)|44|[E13](../research/number-theory/titu/cases/titu.e1.013.json)、[E73](../research/number-theory/titu/cases/titu.e1.073.json)|一次项仍含位置，要把反序条件配上去消掉位置|某个数码正序时乘 10^i，反序时乘 10^(k−i)，这两个权数的和模 81 是否与 i 有关？|3.03†|
|[Q21 阶乘商与相邻数平方](../research/number-theory/titu/cases/titu.q1.021.json)|44|[E54](../research/number-theory/titu/cases/titu.e1.054.json)★342、[E56](../research/number-theory/titu/cases/titu.e1.056.json)|从目标平方反推要完整提取两份中心组合数|把原式先除以 C(3n,n)，剩余阶乘能否配成一个平方？|3.07|
|[Q22 模n平方的平移幂](../research/number-theory/titu/cases/titu.q1.022.json)|44|[E70](../research/number-theory/titu/cases/titu.e1.070.json)、[E22](../research/number-theory/titu/cases/titu.e1.022.json)|指数与增量同为 n，截断后需按参数正负选 n|展开 (a+n)^n 时，一次项中的二项式系数能再提供一个因子 n 吗？|3.33†|
|[Q23 二三光滑数反链求和](../research/number-theory/titu/cases/titu.q1.023.json)|44|[E50](../research/number-theory/titu/cases/titu.e1.050.json)|将要求整除改为双向都不整除，需同时用奇偶和大小|奇数 n 减去最大的 3^m≤n 后，剩余数的一半与 3^m 有怎样的大小关系？|3.57|
|[Q24 连续幂和模二幂](../research/number-theory/titu/cases/titu.q1.024.json)|44|[E32](../research/number-theory/titu/cases/titu.e1.032.json)、[E74](../research/number-theory/titu/cases/titu.e1.074.json)|指数与模数独立，必须单列中点及一次幂|将 j 与 2^k−j 配对后，哪一项会单独留下来？|3.10|
|[Q25 指数加权零和](../research/number-theory/titu/cases/titu.q1.025.json)|44|[E60](../research/number-theory/titu/cases/titu.e1.060.json)、T57|选择常数项为零的积，已知条件才消得尽所有低次|哪个首一 k 次多项式在正整数处总是 k! 的倍数，并且常数项为 0？|2.83†|
|[Q26 各项整除总和](../research/number-theory/titu/cases/titu.q1.026.json)|44|[E50](../research/number-theory/titu/cases/titu.e1.050.json)、[E99](../research/number-theory/titu/cases/titu.e1.099.json)|改拆最大分母，保证新分母不同且不与旧项碰撞|若总和为 M，每个加数都整除 M，那么用 M 除各加数所得的整数的倒数和是多少？|2.90|
|[Q27 差整除和的集合](../research/number-theory/titu/cases/titu.q1.027.json)|44|[E24](../research/number-theory/titu/cases/titu.e1.024.json)|增添平移量本身，新旧数对与旧旧数对要分开保证|若把旧数 a_i 全部加上 M，再加入 M，旧数之间的差以及它们与新数的差分别是什么？|3.27|
|[Q28 三元幂和整除](../research/number-theory/titu/cases/titu.q1.028.json)|44|[E48](../research/number-theory/titu/cases/titu.e1.048.json)|偶模不能约2，借后项奇偶补偿，再按三步推进|设 S=a+b+c、T=ab+bc+ca，已知 S∣2T，当 S 为偶数时能从幂和中找到一个因子 2 吗？|3.57|
|[Q29 前缀和整除平方和](../research/number-theory/titu/cases/titu.q1.029.json)|44|[E20](../research/number-theory/titu/cases/titu.e1.020.json)、[E28](../research/number-theory/titu/cases/titu.e1.028.json)|固定余项用来主动选新除数，还要通过严格增长检查|若旧数的和为 x、平方和为 y，新数为 t，则 t²+y 模 x+t 与哪个不含 t 的式子同余？|3.20|
|[Q30 全9倍数的数码和](../research/number-theory/titu/cases/titu.q1.030.json)|44|[E13](../research/number-theory/titu/cases/titu.e1.013.json)、[E103](../research/number-theory/titu/cases/titu.e1.103.json)|处理任意长且有进位的数，追踪数码和在进位时的方向|把 k(10^n−1) 写成 (k−1)10^n+(10^n−k)，两个 n 位块相加有什么特点？|3.00|
|[Q31 USAMO1998差平方整除积](../research/number-theory/titu/cases/titu.q1.031.json)|44|[Q27](../research/number-theory/titu/cases/titu.q1.027.json)、[E24](../research/number-theory/titu/cases/titu.e1.024.json)|差升为平方、和变成积，需要为交叉项预留足够因子|若给每个 a_i 加上 M，再加入新元素 M，需分别检验哪两类乘积？|3.70|
|[Q32 因子与乘积加一封闭](../research/number-theory/titu/cases/titu.q1.032.json)|45|[E102](../research/number-theory/titu/cases/titu.e1.102.json)|运算只许两个不同且大于1的数，偶数要先借大于目标的奇数|若已知 2∈A，怎样用任意 t∈A、t>2 造出两个不同的奇数，再造出一个偶数？|4.10|
|[Q33 USAMO2002和整除积的链](../research/number-theory/titu/cases/titu.q1.033.json)|45|[E50](../research/number-theory/titu/cases/titu.e1.050.json)、[Q29](../research/number-theory/titu/cases/titu.q1.029.json)|先接相邻奇偶点，再倍增线路接通所有偶数|若想让 x 与下一项的和恰好等于 x²，下一项应该取多少？|4.70|
|[Q34 二项式行公因子](../research/number-theory/titu/cases/titu.q1.034.json)|45|T68、[E8](../research/number-theory/titu/cases/titu.e1.008.json)|否定全称只选一个 k，但要同时排掉所有 n|把二项式展开式首尾两项去掉以后，中间各项的和模 4 余几？|3.33|
|[Q35 双阶乘比整除](../research/number-theory/titu/cases/titu.q1.035.json)|45|[E46](../research/number-theory/titu/cases/titu.e1.046.json)、[E51](../research/number-theory/titu/cases/titu.e1.051.json)、[E54](../research/number-theory/titu/cases/titu.e1.054.json)★349|沿两个方向各走一步才能消分母，归纳单位要换成一整行|若把 m 或 n 单独增加 1，两个新阶乘商与原商的比值之和是多少？|2.90|
|[Q36 连续整数整除加权组合数](../research/number-theory/titu/cases/titu.q1.036.json)|45|[E25](../research/number-theory/titu/cases/titu.e1.025.json)、T66|把已知整数商拼成小分数，需补上再扣除未给整性的末项|将 n!/[(x+1)⋯(x+n)] 拆成分母分别为 x+k 的分式时，怎样用 x=−k 确定分子？|4.00|

## 实战 · 1.3 带余除法

|题目|纸页|来源|新增要求|课堂第一问|初估|
|---|---:|---|---|---|---:|
|[Q37 无整均值子集](../research/number-theory/titu/cases/titu.q1.037.json)|45|[E89](../research/number-theory/titu/cases/titu.e1.089.json)|选取项数被固定为 n，反过来利用两类容量阻止零和|如果一共只有 n−1 个数模 n 余 1，其余 n−1 个都被 n 整除，任取 n 个时会取到几个余 1 的数？|2.13†|
|[Q38 三的二幂次方余数](../research/number-theory/titu/cases/titu.q1.038.json)|45|[E46](../research/number-theory/titu/cases/titu.e1.046.json)、T31|单独处理第一个平方差，余下各因子都要排除多一个2|在反复分解出现的因子中，为什么 3+1 要和后面的 3^(2ʲ)+1 分开看？|2.27†|
|[Q39 避开多项式值的等差列](../research/number-theory/titu/cases/titu.q1.039.json)|45|[E91](../research/number-theory/titu/cases/titu.e1.091.json)、T16|主动选相邻值差为模数制造碰撞，再把遗漏类延伸成数列|怎样选模数 d>1，使 P(x) 与 P(x+1) 自动模 d 同余？|2.97|
|[Q40 重排数码保持整除](../research/number-theory/titu/cases/titu.q1.040.json)|45|[E88](../research/number-theory/titu/cases/titu.e1.088.json)、[E13](../research/number-theory/titu/cases/titu.e1.013.json)|预留不动首位，只交换末两位来限制全部可能模数|怎样保证存在一个 d 的倍数，开头指定为 112，而余下的数位可以自由选择？|2.73|
|[Q41 凸多边形格点共线](../research/number-theory/titu/cases/titu.q1.041.json)|45|[E89](../research/number-theory/titu/cases/titu.e1.089.json)、T87|把余数升级为坐标对，以凸性把两点变为一整列点|如果想把两整点之间的线段等分成 m 份，并让每个分点都是整点，两端点的坐标差要满足什么条件？|2.27†|
|[Q42 IMO2001奇数阶排列](../research/number-theory/titu/cases/titu.q1.042.json)|45|[E96](../research/number-theory/titu/cases/titu.e1.096.json)|总数恰等于余数数目，须用位置对称性给出另一种总和|若 n! 个排列恰好给出模 n! 的全部余数，所有 S(a) 相加后应当余多少？|4.27†|
|[Q43 非空子集和的余数](../research/number-theory/titu/cases/titu.q1.043.json)|46|[E89](../research/number-theory/titu/cases/titu.e1.089.json)、[E98](../research/number-theory/titu/cases/titu.e1.098.json)|取等时交换前两项，锁住其余位置来逼出同余|若两个不同长度的前缀和模 n 相等，它们的差是哪一个非空子集的和？|2.97|
|[Q44 IMO2005逐段完全系](../research/number-theory/titu/cases/titu.q1.044.json)|46|[E91](../research/number-theory/titu/cases/titu.e1.091.json)、[E98](../research/number-theory/titu/cases/titu.e1.098.json)|模数可变，拿前缀跨度作未来的模数反证，再利用两端无界|如果前 n 项中有两个数相差 D≥n，把数列看到第 D 项时会发生什么？|5.10|
|[Q45 三角数集合](../research/number-theory/titu/cases/titu.q1.045.json)|46|[E91](../research/number-theory/titu/cases/titu.e1.091.json)、[E98](../research/number-theory/titu/cases/titu.e1.098.json)|有奇因子时要反造碰撞并修正越界下标|由 2(Tᵢ−Tⱼ)=(i−j)(i+j+1)，如果模数是 2 的幂，整除所需的全部因子 2 会落在哪一边？|3.20|
|[Q46 101个数插入运算符](../research/number-theory/titu/cases/titu.q1.046.json)|46|[E89](../research/number-theory/titu/cases/titu.e1.089.json)★354、[E90](../research/number-theory/titu/cases/titu.e1.090.json)|必须连续且不可弃项，将因子重数分配到恰好101个位置|把一段 p 个数的空前缀也算上，一共 p+1 个前缀和模 p 会发生什么？|3.60|
|[Q47 二的幂余数和下界](../research/number-theory/titu/cases/titu.q1.047.json)|46|[E80](../research/number-theory/titu/cases/titu.e1.080.json)、[E43](../research/number-theory/titu/cases/titu.e1.043.json)、T29|不逐项算余数，按除数中2的次数分组并给统一正下界|若 k=2ⁱu 且 u 是大于 1 的奇数，为什么 2ⁿ 除以 k 的余数至少是 2ⁱ？|4.90†|
