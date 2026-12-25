# Olympiad-KB v2.12.0 自主研究推进报告

日期：2026-12-25（Asia/Shanghai）  
基线：v2.11.0（本地完整状态；v2.11 增量已在同日应用）  
本报告不是上游发布包；v2.12.0 是用户睡眠期间的自主研究推进，所有新内容均为 AI 生成，需人工复核。

## 一、本轮目标

以 v2.9 独立评审指出的方向为参照：在 v2.11 已有「正确证明 + 版本级 discovery」基础上，继续扩大代数/不等式研究。重点是**数学发现层**与**方法提炼**，同时修补评审中仍未解决的查询可靠性问题。没有把增加证明数量作为唯一指标；不伪造学生实证或独立专家审稿。

## 二、数学发现研究：23 → 76 份版本级档案

`research/lecture-imports/discovery/cases.json` 新增 **53 份**版本级研究档案（batch2 14 + batch3 15 + batch4 12 + batch5 12；全部 `statement_scope: as_stated`，每份以 `proof_ref` + `proof_sha256` 绑定现有默认可见主解）。下表为 batch2 的 14 份：

| 领域 | 新增档案（occurrence） | 机制摘要 |
|---|---|---|
| 不等式 | lecture24.inequality_training.140 | 区间端点弦 1−xa 线性化绝对值，零和消一次项 |
| 不等式 | lecture24.inequality_training.142 | 齐次化、s=a+b,p=ab 消三次条件，因式 (s−1)²(8−5s)>0 |
| 不等式 | lecture24.inequality_training.199 | 方差分解，首末偏差的平方和给最佳 c_n=1/(2n) |
| 不等式 | basic-ineq.190 | 等号点反推加权 AM–GM 三项系数 |
| 不等式 | basic-ineq.206 | 三次对称条件化成 ∑1/(1−a)=4，再柯西 |
| 不等式 | lingyu-ineq.094 | 1/(c_i+c_j) 的指数核积分表示与 L² 柯西 |
| 函数方程 | lecture24.functional.004 | 唯一零点 + 可指定和积的二次方程证单射 |
| 函数方程 | lecture24.functional.024 | h(x/2)≥h(x)² 的尺度归一平方迭代，局部有界排除 h>1 |
| 函数方程 | lecture24.functional.031 | 先升阶到 f⁴(n)=n+c，模 c 置换双计数定 c=4 |
| 函数方程 | lecture24.functional.036 | 两次平移定 f(0)=1007，有界周期扰动迭代排除 |
| 多项式 | lecture24.algebra100.045 | T₁≥T₂ 的平方差锚点 + Newton 对数凹性传播单调 |
| 多项式 | yipai-algebra.085 | 反自反多项式 → 三角交错 + 介值定理数满单位圆根 |
| 多项式 | yipai-algebra.091 | 积分构造 Hermite 主解 + (x²−1)^n 通解 |
| 复数多项式 | complex-poly-l6.012 | 相位归一/实化，单位圆特殊角配方给出 |bc|≤3√3/16 |



### 追加 batch3：15 份（同日继续）

| 领域 | occurrence | 机制摘要 |
|---|---|---|
| 复向量 | lecture24.algebra100.038 | 公共缩放 + C² 向量恒等式给复球面 d 的三角不等式 |
| 生成函数 | lecture24.algebra100.052 | D=t d/dt 把 k² 对称和化为 −S^nD²F(1/S)；对数导数+加权柯西 |
| 多项式/数论 | lecture24.algebra100.014 | Φ_q 不可约与结式范数≥1，反设 p(ζ)≠0 得指数矛盾 |
| 函数方程 | lecture24.functional.007 | 整数加法周期群 0 或 dZ；n≠0 时值域子群可加性 → n=a(a+1) |
| 函数方程 | lecture24.functional.016 | y=−x 给半直线值域，半线上仿射后大 x,y 把 cxy 变常数 |
| 函数不等式 | lecture24.functional.022 | f(t+1)²≤f(t) 得非负；f(t)>1 时区间 m 段反复平方指数爆炸 |
| 不等式/二次型 | lecture24.inequality_training.192 | 低维配平方（n=2,3,4），n>4 用 (1,1,ε,…) 退化反例 |
| 级数 | lecture24.inequality_training.139 | 二进块 (2^{j−1},2^j] 每块和在 (1/2,1)，得 n 界与最小 m>2^n |
| 复数 | lecture24.complex61_80.062 | z_i=XY−(x_i−X)(y_i−Y)，中心平方和=n(1−|X|²)，两次柯西 |
| 组合极值 | basic-ineq.162 | 逐坐标凸性→端点化→二值循环→最大割边 2⌊n/2⌋ |
| 最佳常数 | basic-ineq.185 | 3−T 与 Titu 给 <5/2；(1,t,t²) 极端序列证明上确界不可达 |
| 不等式 | lingyu-ineq.093 | x_i=S_{i−1}/S_i 的望远镜乘积，两次 AM–GM |
| 双计数 | lingyu-ineq.099 | 三元引理 9/4，子集双计数×n−2，柯西给 n²(n−1)²/16 |
| 多项式/根 | yipai-algebra.084 | 互反共轭 P*；逐根模平方恒等式比较圆内外 |
| 多项式/构造 | complex-poly-l6.013 | 四个连续根分成 A_j,B_j=A_j+2 的 504 块；乘积补余证明无实根 |

batch3 的 4 份新跨题方法为 centering-moments、root-rigidity、cyclic-quadratic-extreme、extremal-limit-constant（详见上列 8 个方法清单）。

新增 **151 条**四维操作（知识 / 操作 / 发现 / 理解；总计 201 条），新增 191 个不重复方法或结构标签（总计 279），`tag-index.json` 已重建。

### 新增 8 份跨题方法档案（5 → 13）

- `lecture-method.equality-config-weight` — 等号/极端构型反推权重与配方（135、149、190、199）
- `lecture-method.convex-endpoint-chord` — 凸性端点控制：弦、端点化与同号合并（140、142、199、098、041）
- `lecture-method.normalization-iteration` — 归一化递推：平方迭代、倍增与模余类（024、031、036、026）
- `lecture-method.zero-set-injectivity` — 零点集、单射与特殊赋值链（004、005、026、026.exp2）
- `lecture-method.centering-moments` — 中心化矩、内积与加权柯西（052、062、094、081、099）
- `lecture-method.root-rigidity` — 根位置刚性：单位根、互反共轭与符号证书（014、050、084、085、086）
- `lecture-method.cyclic-quadratic-extreme` — 循环/有界二次型的配方、端点化与最大割（192、162、199、098）
- `lecture-method.extremal-limit-constant` — 极端数列、等号构型与最佳常数的锐性（185、135、199、222、142）

每份档案包含 `mechanism / distinctions / procedure / boundary`，并引用至少 3 个具体 `proof_ref`。原有 5 份方法档案未改写。

### 追加 batch4：12 份（同日继续）

| 领域 | occurrence | 机制摘要 |
|---|---|---|
| 函数方程 | lecture24.functional.035 | V(t)=t/(1+t) 分式变换；p+q 归纳固定所有有理阈值，稠密性得 f=id |
| 函数方程 | lecture24.functional.039 | R² 可数 1/3 方格分割 → 同格曼哈顿距离<2/3 → R 到可数集单射矛盾 |
| 不等式 | lecture24.inequality_training.141 | 三角形边长通分得 A≥s；AM–GM+Titu 得 B≥9/s，乘出 9 |
| 不等式 | lecture24.inequality_training.145 | 立方条件分解出 x1+x3=1；uv≤1/4 得倒数和≥5，凸性给 125/2 |
| 不等式 | lecture24.inequality_training.197 | 奇素数 |p−q|≥2 + 严格 AM–GM p+q>2√pq 给 4/√pq |
| 不等式 | lecture24.inequality_training.198 | 以 z 参数化 x+y,x²+y²；xy=(z−6)²+9 与判别式给 z∈[2,6] |
| 均值比较 | basic-ineq.187 | S=Σx,Q=Σx² 降维，差因式分解为两正因子，等价于 √Q≤S≤√3Q |
| 换元/柯西 | basic-ineq.202 | x=(a+b)/2 等半和换元：球面约束 + ab=x²−(y−z)²，循环 AM–GM |
| 局部比较 | basic-ineq.213 | y=x^{2k}，交叉差 = k(y−1)²+(k−1)y≥0；条件化为 Σ1/(y+k)=1/k |
| 局部配方 | basic-ineq.218 | 4(t+2)²−3(t+1)(t+5)=(t−1)²；Cauchy 与 q≥3 给 3/2 |
| 离散间距 | basic-ineq.220 | 排序差≥1 给 Q≥3；S²=Q+3P≥9k²；a³+b³+c³−3abc=SQ |
| 复合平方 | yipai-algebra.088 | 奇重根计数；两个奇根→g−α=U²,V² 差常数→矛盾；次数奇偶 |

### 追加 batch5：12 份（同日继续）

| 领域 | occurrence | 机制摘要 |
|---|---|---|
| 复向量 | lecture24.algebra100.065 | 阈值边两两相交→星形；星形距离平方和≤k+1；超额和≤1 |
| 幂和 | lecture24.algebra100.072 | 凸函数中点≤区间平均；∑(2i)^n≤积分界；差≥1 |
| 集合/容斥 | lecture24.algebra100.078 | 1/|S|=∫t^{|S|−1}dt；独立选点概率+容斥交替和≥t^{|A1|}>0 |
| 内积 | lecture24.algebra100.082 | 归一化；u±v 正交分解+Bessel；|ρ|≤1 分平行/非平行 |
| 函数方程 | lecture24.functional.025 | A=x+y,B=y+z,C=z+x 可逆；两次赋值给上下界→常函数 |
| 函数方程 | lecture24.functional.032 | g=f−x² 后 g(t+2f(y))=g(t)；周期群差值→g常数，f=x²+c 或0 |
| 加权均值 | lecture24.inequality_training.143 | 权a,b的 AM–GM: ax+b≥x^a；乘积用∏x=1 |
| 加权均值 | lecture24.inequality_training.144 | a+b+c=1→ax²+bx+c≥x^{2a+b}；乘积=1 |
| 对称/Schur | lecture24.inequality_training.146 | 目标=p²−3r；p≤1 显，p>1 用 Schur 8+9r≥8p 与 p≤4/3 |
| 严格排除 | basic-ineq.203 | 逐项≤1，总和=3 需 x=y=z=1；题设 xy+yz+zx<1 排除 |
| 多项式次数 | yipai-algebra.092 | 10p=21q→p=21r,q=10r；临界点重数给 deg Q′≥p>q−1 |
| 循环多项式 | complex-poly-l6.008 | 度方程→全2；首项 a_k=a_{k+2}²→1；最大系数平均给b=0、c=0 |

### 边界

- 这 53 份档案的 `discovery_status` 均为 `AI reconstructed rationale; not historical attribution`。
- `teaching_status` 均为 `research hypothesis; no student evidence`；`independent_expert_review` 均为 `false`。
- 只对已有默认可见证明做机制重构，没有新增更广泛数学证明，也没有把任何反例/待审证明升级为可信证明。
- 所有新 `proof_sha256` 由现有证明原文自动计算；`python tools/research_lecture.py verify` 通过。

## 三、核心不等式方法研究：12 → 20 份方法档案

新增 8 个核心方法章节档案（`research/algebra/inequalities/method-research.json`），并把它们登记到 catalog 的 `method_research_ids`：

| 方法 | section | 核心内容 | case_relations |
|---|---:|---|---:|
| 切线法与等号点局部线性化 | 4.1 | 在对称等号点作切线；`f−L=(t−t₀)²g(t)` 且 g≥0；说明切线失效反例 `t²(t−3)` | 4 |
| 配权柯西与共享分组 | 2.4 | `(Σx)²≤(Σw)(Σx²/w)`、差平方恒等式与等号；Turkey 2023/CMO 2003 共享分组 | 2 |
| 阿贝尔变换与单调权/前缀和 | 5.2 | `Σb_ic_i=A_nc_n+ΣA_i(c_i−c_{i+1})`；russian2000、korea2016、ctst2017、cwmi2016 四种前缀控制 | 4 |
| Schur 不等式：差式分解与等号 | 3.5 | 三次恒等式 `(a−b)²(a+b−c)+c(a−c)(b−c)≥0`；等号与负数反例 | 2 |
| 主动选择平方分子与分式柯西 | 2.1 | `Σu²/v≥(Σu)²/Σv`；用 abc=1 等把分子选成完全平方（IMO1995P2、Korea2009/2012） | 5 |
| 截线法与端点/重根证书 | 4.2 | 过两接触点的截线，`f−L=(t−t₁)²(t−t₂)²g`；Korea2011、CWMI2004、USAMO2017 | 3 |
| 舒尔差分恒等式与差平方边界化 | 5.9 | `2E=Σ(Δa)²`、Schur 分解、端点化/最大割/离散间距 | 5 |
| 示性函数、阈值层与 min 核的平方和 | 9.7 | `|u−v|=Σ_t|1_{u>t}−1_{v>t}|`；min 核层增量交换和 | 2 |

- `method-relations.json` 25 → **52** 条（新增 27 条 `direct_application`，每条均带真实 `solution_id`）。
- `coverage.json` / `docs/coverage.md`：methods 12 → **20**，sections_with_methods 12 → **20**。
- 所有方法档案仍 `review: AI re-derived; not independently reviewed`、`teaching: case-based research hypothesis`。

## 四、工程可靠性修复（对应 v2.9 评审）

1. **统一搜索 total 真值**：`unified.search` 取 `lecture.search_cases(..., limit=None)` 后再截前 `limit`，`lecture_imports.total` 不再等于返回条数（示例：`search 柯西 --limit 2`，lecture total 33）。
2. **同题引用在默认搜索可见**：新增 `lecture.proof_available`（`visible` 或经 `primary_reference` 递归到已核主档）。默认 `lecture list` 149 → **165**（lecture24 79 + lecture25 86；新增 16 条）；返回字段区分 `default_proof_visible` 与 `proof_available`。`search_cases` 同步。
3. **版本级证明适用性**：新增 `lecture proof-versions <case_id>`，返回 discovery records、statement_versions（如函数方程26 exp2）与 attached proofs 的 variant/scope；不把 corrected/exp2 证明当成原题证明。
4. **原始讲义读取接口**：新增 `lecture source <source_id>`、`lecture page <source_id> <page>`（v2.4 `{page,text}` 与 v2.5 strings 两种格式均支持）、`lecture text <case_id>`（lecture25 回拼并验证 text hash；lecture24 返回 TeX source_records）。只读，不改变原资料。
5. **题集简称 lookup**：`lecture lookup 易湃83`、`易湃代数83`、`基础训练135` 等可反查（之前评审的 6.4）。
6. **SQLite 连接生命周期**：`lecture.verify`、`ratings.read`、`tests/test_v19_audit` 改用 `contextlib.closing` 明确关闭连接。
7. **文档版本**：`docs/coverage.md` 标题由生成器动态读取 `version.__version__`（不再硬编码 v2.1.0）；architecture 标题及 §12、SKILL description 更新到 v2.12；README 更新到 v2.12。
8. **JSON Schema**：新增 `schemas/lecture-import-case.schema.json`（lecture24/25 两套 case 字段并集的最小合同）与 `lecture-import-issue.schema.json`；`schemas/README.md` 注册（v2.11 已有 discovery schema）。
9. **计数入 manifest**：`validate.collect_counts` 新增 `lecture_discovery_records=76`、`lecture_discovery_operations=201`、`lecture_discovery_tags=279`、`lecture_discovery_methods=13`、`lecture_discovery_version_proofs=3`。

## 五、验证与计数

- `python kb.py validate --release` → **ok**；manifest 500 个文件指纹。
- `python tools/research_lecture.py verify` → **ok**；76 records / 75 distinct occurrences / 75 canonical / 201 ops / 279 tags / 13 methods / 3 version-specific proofs。
- 全量测试 **88 项通过**（含 `tests/test_v212_math.py` 的 6 项精确有理数恒等式回归）。
- SQLite 快照导出（`tools/build_release.build_snapshot`）包含 `lecture_discovery_cases`、`lecture_discovery_methods`、`lecture_statement_versions` 三张新表；`tests/test_lecture_imports.py` 的 snapshot 断言已随 v2.11 更新。
- 研究层默认可见主解 149（lecture24 72 + lecture25 77），默认视图可发现 165（含 16 条 primary_reference）。
- 核心 inequality 数值保持 246 案 / 289 推导 / 723 操作 / 87 专题 / 9 工具 / 15 增补；方法档案 12→20，关系 25→52。

## 六、未完成/边界

- 所有新增档案均为 AI 重构与 AI 复导研究，`independent_expert_review: false`，无学生实证。
- 未逐一重新核验 v2.9 公开来源网页；不改变既有 source evidence。
- v2.12 没有新增源题库、原始 PDF 或新的已核赛事出处。
- 仍有 149 条直接主解中尚未进入 discovery 的许多题；本轮选了 53 个机制各异、代表性较强的案例。
- 尚未做 Agent 盲测、教学实验；没有真实学生样本。
