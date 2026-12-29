# Olympiad-KB v2.73.0

> 中学奥林匹克数学知识库 · 单一当前版本 · 由 Git 管理历史

Olympiad-KB 是面向数学研究者与 AI Agent 的共同基础：它把**原始资料**、**数学知识**、**专题研究**、**教学研究**与**调用程序**分开维护，所有检索只读。

当前主线版本：**2.73.0**（2026-12-29）。

> **v2.73.0** [从证明里提炼小引理](docs/titu-273.md) · 725 份证明索引、36 条引理、77 条应用分析。用 `python kb.py titu lemma L17` 查子集和。

> **v2.72.0** [Titu 怎样安排前后题](docs/titu-272.md) · 98 条带页题间联系，含疑点及课堂首问。用 `python kb.py titu scaffold Q1.46` 对照题面、前解与课堂提示。

> **v2.71.0** [第六章与全书教学路径](docs/titu-271.md) · 第六章 122/122，全书 725/725 个题位均有题卡。用 `python kb.py titu chain Q6.42 --practice` 生成练习顺序，用 `python kb.py titu bridge Q6.20` 查看幂和降次。

> **v2.70.0** [第五章与重根的赋值推导](docs/titu-270.md) · 第五章 85/85，全书 606/725。用 `python kb.py titu valuation Q5.26` 查看从两个根到精确赋值的推导。

> **v2.69.0** [第四章与代数方法迁移](docs/titu-269.md) · 第四章 172/172，全书 530/725。用 `python kb.py titu bridge Q4.35` 比较有限差分能保留的步骤与失效的步骤。

> **v2.68.0** [费马小定理与威尔逊定理](docs/titu-268.md) · 4.1、4.2 共 70 题，累计 431/725。用 `python kb.py titu contrast Q4.25` 查看如何从整除推出余数互异。

> **v2.67.0** [第二章全题与对照提问](docs/titu-267.md) · 前三章全部 346 题完成复导。用 `python kb.py titu contrast Q2.39` 查看截取长度为何影响下界。

> **v2.66.0** [从目标题找前置练习](docs/titu-266.md) · 第三章全部 142 题已复导，累计 304 题。用 `python kb.py titu chain Q3.55 --practice` 只读练习题面。

> **v2.65.0** [从合数构造到素因子集合](docs/titu-265.md) · 新增64份数论复导，覆盖3.1、3.2全部52题；归档15题教师复盘。

> **v2.64.1** [学生会往哪边想？](docs/titu-2641.md) · 两则教师回访，含 Z063 的统一二进制解法。

> **v2.64.0** [Titu 第二章和跨章抽样](docs/titu-264.md) · 新增 172 道三人初评，累计 58 道可比，选题时排除 158 条库记录。

> **v2.63.0** [Titu 第一章对库、禁用题与评分差](docs/titu-263.md) · 正式选题使用 `problems search-problems --for-exam`。

> **v2.62.0** [Titu 第一章的 107 道题怎样相连](docs/titu-262.md) · 60 例、47 道实战的逐题复导、教学路径与题面初估。

> **v2.61.0** [数论第一批 · Titu](docs/titu-261.md) · 426 处编号例题、299 道实战题、原书坐标与跨章重讲。

> **v2.60.0** [Z036 四版盲测](docs/direction-260.md) · 对照出处与存在性提示，分列评估者的起手、对学生的预测和两轮难度判断。竞赛题委派限手算。

> **v2.59.0** [从题面生成关键对象](docs/genesis-259.md) · 40 题旧解回看、另外 40 题先提候选再比对、六条另解及 Z015 与 Z036 的生成过程。

> **v2.58.0** [组织难度与解题决策](docs/decisions-258.md) · 56 条解题路线、298 个节点、两组历史复查与四版课堂对照。

> **v2.57.0** [从一道题的停笔处找下一道练习](docs/steps-257.md) · 328 个题号、39 项操作、7 项基础检查与跨来源检索实验。

> **v2.56.0** [从错答选择前置练习](docs/bridge-256.md) · 16 组题分步复核，附短练习、迁移题和答卷回放。

> **v2.55.0** [知道方法到独立列式](docs/organize-255.md) · 16 组六版题，附关键构造、续问与盲评记录。

> **v2.54.0** [发现与计算的四种变式](docs/split-254.md) · 16 组题、64 个版本，附分卷和复核工具。

> **v2.53.0** [计算负担与难度估计](docs/execution-253.md) · 120 题三阶段记录，116 题配对，附复算检查点与题面疑点。

> **v2.52.0** [200 道四科难度参照与两轮内部复测](docs/ladder-252.md) · 保留首批练习编号。新增 ladder 查询、匿名练习及对照报告。

> **v2.51.0** [四科相邻难度锚题](docs/adjacent-251.md) · 32 道旧题配成 16 组，支持匿名排序练习、核分和逐题复盘。

> **v2.50.1** [按高联选题目标评估难度](docs/band-2501.md) · 运行 `python kb.py pricing band` 检查区间筛选和同卷小分差排序，估分参数未改。

> **v2.50.0** [七分制难度校准](docs/pricing-250.md) · 120 条四科估分记录，分开发、初验、复验三批。用 `python kb.py pricing report` 复查结果。

> **v2.49.0** [从学生停笔处写解析](docs/coach-249.md) · 4 道旧题回测、8 组代数教学诊断和 1 组递进命题。先独立求解，再用 `python kb.py coach lesson 05` 备课，`python kb.py coach report` 查实验。

> **v2.48.0** [代数跨题迁移对照](docs/transfer-248.md) · 12 组 36 问，题库开放与关闭各两次。用 `python kb.py transfer paper` 只看试卷。

> **v2.47.0** [难度审查与代数盲测](docs/difficulty-247.md) · 3,321 条原分、300 道候选锚题、20 题双组同卷。运行 `python kb.py difficulty summary`。原始分与 AI 估计分开保存。

> **v2.46.0** 代数 100 题补入 6 份主解、5 份限定或修订版本，增加 33 条操作记录。原始 TeX 不变。第 012、031 题有反例，第 035、041、044 题需明确约定。使用 `python kb.py lecture proof-versions lecture24.algebra100.031` 核对版本。

> **v2.45.0** [Aster 五板斧](docs/algebra-five.md) 从 IMO 1999 第 2 题试讲调整、归纳、不妨设、消元与倒推，附十道混合题及教师选读。运行 `python kb.py algebra five --paper` 出学生卷。

> **v2.44.0** [竞赛代数方法是怎样生成的](docs/algebra-derivations.md)。五种方法的十组关系、固定矩的倒数和与有限节点最佳逼近。用 python kb.py algebra derive 检索，moments 与 fit 复算。

> **v2.43.0** [代数选路训练 · 只改一个条件](docs/algebra-contrasts.md)。九组对照题和独立练习模式。补齐 185 个不等式案例中 255 个操作的发现过程，保留 AI 教学假设标记。

> **v2.42.0** [代数总览 · 看见题目，怎样写出第一行](docs/algebra-transfer.md)。九个跨题方法、九道混合练习、逐步提示与解答。运行 `python kb.py algebra list`。

> **v2.41.0** 王永喜新增 57 份复导档案、114 条四维操作。397 份档案与 3 处等价引用共覆盖 400/400 个题号位置，待补位置清零。统计包括澄清版和反例，暂存内容仍待独立专家复核。[逐题索引和复核范围](docs/content-review-v241.md)

> **v2.40.0** 王永喜新增 60 份复导档案、120 条四维操作。340 份档案与 3 处等价引用共覆盖 343/400 个题号位置，尚余 57 个待审。[逐题索引和复核范围](docs/content-review-v240.md)

> **v2.39.0** 王永喜新增 82 份复导档案、164 条四维操作。280 份档案与 3 处等价引用共覆盖 283/400 个题号位置，尚余 117 个待审。[逐题索引和复核范围](docs/content-review-v239.md)

> **v2.38.0** 王永喜四册新增 76 份暂存复导和 152 条四维操作。198 个位置已有研究档案，另有 3 个位置可追溯主解，199 个位置待审。[逐题索引和复核范围](docs/content-review-v238.md)

> **v2.37.0** 王永喜四册新增 62 份暂存复导和 2 处同题引用。代数 029、060 补入主解。补齐 76 份旧档案的先修建议。[研究记录与复核边界](docs/content-review-v237.md)
>
> **v2.36.0** 讲义增加 36 份直接证明与 1 处跨册引用，王永喜四册增加 20 份暂存研究。补齐 76 份旧档案的先修建议。用 `python kb.py study --gaps pending` 和 `python kb.py study --gaps prerequisites` 查看缺口。[本轮记录与计数](docs/content-review-v236.md)
>
> **v2.35.0** 增补 30 份讲义直接复导、4 份限定题面证明与 14 份王永喜暂存复导，补齐 38 份存量教学标注。使用 `python kb.py study --coverage` 逐册核查。[研究与计数说明](docs/content-review-v235.md)
>
> **v2.34.0** 新增 6 份讲义复导、8 份王永喜暂存复导、8 份跨题方法与 3 份深度研究续篇条目。使用 `python kb.py study --followups` 查看数学续篇，使用 `python kb.py collection filter --tag 对称 --tag 分式` 组合筛题。[内容与复核说明](docs/content-review-v234.md)
>
> **v2.33.0**：归档第四篇深度研究备忘录 `docs/deep-research-followup-04.md`，向三个目标记录追加 `followup-04`：对数周期轮廓的 Lipschitz 正则性与精确相邻差分递推、循环群全部兼容右端算子及解空间维数分类、Legendre 基变换精确行列式与模 p² 充要判据。同时勘误续篇03：有限层轮廓应乘 `p^{βJ}`，旧式归一化作废；题面、旧证明、原计数与索引均不改动。详情 `docs/content-review-v233.md`。
>
> **v2.32.0**：归档第三篇深度研究备忘录 `docs/deep-research-followup-03.md`，并向三个目标记录的 `deep_research_followups` 追加 `followup-03` 条目：p-adic 对数周期连续轮廓、任意有限循环指标群上的轨道计数、Legendre 奇偶子族及其模 p² 使用边界。题面、旧证明、计数与索引均不改动。
>
> **v2.31.0**：归档其他 agent 发来的第二篇深度研究备忘录 `docs/deep-research-followup-02.md`，并向三个目标记录的 `deep_research_followups` 追加 `followup-02` 条目：p-adic 尺度轮廓与无单一归一化极限、差分兼容的整圈算子族、Legendre 奇偶子族的必要充分初值判据。题面、旧证明、计数与索引均不改动。
>
> **v2.30.1**：v2.30.0 深度研究归档后的发行修复——重建 `identity/problems.json`、`research/algebra/inequalities/coverage.json`、`docs/coverage.md` 并同步 manifest，使“先重建索引再 validate --release”的 CI 也能通过。研究内容、题面与原计数不变。
>
> **v2.30.0**：归档其他 agent 发来的后续深度研究备忘录 `docs/deep-research-followup.md`，并把三组后续成果作为 AI 待复核字段 `deep_research_followups` 附加到 `algebra-four-202611.003`、`wang400.v1.021`、`algebra100.043`：有限域仿射不变量的完整解空间、任意长度 p-adic 质量树与精确缺口递推、任意偶次反射不变递推的余式判据。题面、旧证明、原计数与索引保持不变。
>
> **v2.29.1**：合并 v2.29.0 增量（原342题新增5道研究、5份AI复导、5份发现档案、10条四维操作）并落地 v2.28.1 review 修订：v3.037 题源由同题面降为差异候选，函数方程011等价链修复，王永喜008教学公式纠正，补入三份数学研究补充。当前直接证明 **190**（lecture24 97 + lecture25 93）、引用主解16、默认可见 **206**（lecture24 104 + lecture25 102）；发现档案 **193**、四维操作 **481**、标签 **502**、跨题方法 **19**。详见 `docs/content-review-v229.md`、`docs/content-review-v2281-review-fixes.md`。
>
> **v2.28.1**：合并 v2.28.0 增量（原342题4道研究：algebra100.043/044、complex-poly-l6.010/011；+4份AI复导、4份发现档案、8条操作）与本地 v2.27.1 review/分类/题源层。当前讲义直接证明 **185**（lecture24 97 + lecture25 88）、引用主解16、默认可见 **201**（lecture24 104 + lecture25 97）；发现档案 **188**、四维操作 **471**、标签 **496**、跨题方法 **19**。详见 `docs/content-review-v228.md`、`docs/content-review-v2281-merge.md`。
>
> **v2.27.1**：合并 v2.27.0 累积增量与本地的 v2.25 review 修订/王永喜分类题源层；v2.27.0 新增4份AI复导、4份数学发现档案、8条四维操作与有限域线性编码规范节点。当前讲义直接证明 **181**（lecture24 97 + lecture25 84）、引用主解16、默认可见 **201**（lecture24 104 + lecture25 97）；发现档案 **184**、四维操作 **463**、标签 **492**、跨题方法 **19**。同时保留 `proof_versions` 同簇/引用主解、wang400 SQLite 快照、跨层 lookup 只读关联、learning_layers 与题源 top-5 候选分组。详见 `docs/content-review-v227.md`、`docs/content-review-v225-fixes.md`、`docs/content-review-v2271-merge.md`。
>
> **v2.26**：纳入王永喜代数不等式400题的独立分类层（400题五维标签、400个题源候选筛查、400×本地题库 top-5 相似题）；新增 lecture discovery 的6条记录（180份发现档案 / 455条四维操作 / 491标签 / 19份跨题方法），默认可用讲义主解 193（177直接证明 +16引用主解）。题源候选仅作候选，不写回 `original_source`。
>
> **v2.25**：在742个讲义/题集收录位置上继续数学研究；新增7份王永喜暂存复导及发现档案、17条四维操作；研究整数极值、凹性均值、精确乘积优化、正交投影、球面度量与 p-adic 赋值核。详见 `docs/content-review-v225.md`。

> v2.1 并入不等式研究 v1.6–v1.8（第 9–12 章）：研究案例 152 → **246**，方法小节覆盖 72 → **115 / 115**；并新增题目身份联查（`kb.py lookup`）、统一检索增强、覆盖率统计（`kb.py coverage`）与自动 Release 产物。
>
> **v2.2** 并入 v1.9 内容审校（第一批）：修订 12 宗案例、11 条目录、89 条出处映射；推导 271 → **275**、操作 702 → **709**、详细标注 624 → **637**；新增 **8 份方法档案**、824 行题头索引与审计清单（`method-research.json`、`audit/`）。
>
> **v2.3** 完成 v2.2 审核的 P0/P1：25 处跨节研究（24 案）、14 条新推导、72 条旧操作补全、12 份方法档案、25 条类型化方法关系；推导 275 → **289**、操作 709 → **723**。
>
> **v2.4 / v2.5** 并入两批讲义导入候选（`research/lecture-imports/`）：**342 个题号位置**（209 + 133）、38 个来源文件、46 条问题/纠错记录、8 条修订线索；默认可见的 AI 复导证明 **21 条**（12 + 9）。**导入身份未跨库去重，不是 canonical 题号，也不是 342 道净新增真题。**
>
> **v2.6** 两批讲义统一标签登记：50 条已核原题库关联、17 条跨档关联；合并前轮复核并新复导 17 条，默认可见主解 66 条。
>
> **v2.7** 新复导 32 题，默认可见主解 98 条；新增 13 条原题库关联（其中 4 条仅匹配校勘后版本）；打通题库 ID / 题集题号反查与统一 lookup，新增题面版本差异诊断与身份一致性校验。
>
> **v2.8** 新增 26 条 AI 复导主解，默认可见主解 **124** 条（lecture24 50 + lecture25 74）；新增 3 条原题库题面匹配，易湃83与 Algebra 100 Problems 50 合并为同题主档；校验 PDF 绝对值、复共轭及负幂，两条相关题库变式不作强制身份匹配。
>
> **v2.9** 来源核对与证明复核：新增 14 条本地题库匹配、9 条公开出处匹配（无本地 ID）、12 条公开证据与 9 条相关版本证据；新增 9 条复核主解，复用 1 条既有主解；默认可见主解 **133**（lecture24 58 + lecture25 75）；新增 `kb.py lecture provenance` 来源查询与来源证据导出。
>
> **v2.10** 讲义来源与数学复核：新增 5 条原库匹配、13 条跨库复收录证据、8 条相关变式、11 条新官方文献证据；重新打开核对前版 12 条公开出处；新增 16 条主解（14 + 2）与 1 个明确反例；默认可见主解 **149**（lecture24 72 + lecture25 77）。
>
> **v2.11** 数学发现专项：新增 23 份版本级研究档案、50 条四维操作、88 个标签、5 份跨题方法档案、3 份新版本证明（Algebra 100 第37/42修订版、函数方程26上传指数2版）；成立 `research/lecture-imports/discovery/` 与 `tools/research_lecture.py`。
>
> **v2.12** 自主研究推进：数学发现档案 23→**76**（四维操作 50→**201**，标签 88→**279**，跨题方法 5→**13**）；核心不等式方法档案 12→**20**（新增 4.1 切线法、2.4 配权柯西、5.2 阿贝尔变换、3.5 Schur、2.1 平方分子、4.2 截线法、5.9 舒尔差分、9.7 示性函数），方法关系 25→**52**；修复 `unified` lecture total、`primary_reference` 默认可见性（149→165）、新增 `lecture source/page/text/proof-versions` 与题集简称 lookup。
>
> **v2.13** 续作：数学发现档案 76→**90**（四维操作 201→**239**，标签 279→**329**，跨题方法 13）；核心不等式方法档案 20→**24**（新增 1.1 补项拆项与配权、5.1 拉格朗日恒等式、11.8 奇圈交替破缺与删元配对、12.5 部分和离散裂项），方法关系 52→**65**。
>
> **v2.14** 续作：数学发现档案 90→**104**（四维操作 239→**275**，标签 329→**377**）；核心不等式方法档案 24→**28**（新增 4.5 依符号调整权重、6.2 切断归纳法、11.4 离散介值法、7.5 合并变量），方法关系 65→**78**。
>
> **v2.15** 续作：数学发现档案 104→**118**（四维操作 275→**309**，标签 377→**422**）；核心不等式方法档案 28→**32**（新增 3.2 排序不等式、5.7 配方法、6.1 最简命题归约、9.1 平方去绝对值），方法关系 78→**90**。
>
> **v2.16** 续作：数学发现档案 118→**132**（四维操作 309→**341**，标签 422→**464**）；核心不等式方法档案 32→**36**（新增 4.3 系数统一、7.1 缺元求导法、7.4 整体平移与降维、11.1 离散型组合极值），方法关系 90→**108**。
>
> **v2.17** 标签治理与研究层接入口：保留 464 原始标签，新增 canonical 371（23 个合并节点吸收119标签）与16个主题；新增 taxonomy/canonical-tag-index/tag-theme-index 与 `tag-info`/`theme`/`taxonomy` CLI；`unified.search` 加入 discovery_records/methods/tags；修复根SKILL、proof-versions 37/42 与 038/073/054 文本。97 tests。
>
> **v2.18 → v2.19** 标签工程 Stage1→Stage2（本地两轮合并一个发布）：723 条核心 operation 全部归入 22 个受控操作类型（1585 类型标注，avg2.19；prerequisite 540→513）；新增 7 对跨层同题链接 + 2 对相关机制链接（cross-layer-links.json）。v2.18 只作本地阶段；最终发布 v2.19.0。

> 注：`v2.7.0` 完整离线包是**累计快照**（含 v2.6 的内容）；独立的 v2.6 最终快照未随包提供，2.6 的增量以报告与汇总计数形式记录在 `docs/content-review-v26.md` 与 lecture manifest 的 `review_v26` 中。

> **v2.23.0：归档王永喜代数不等式400题详解（4卷400收录位置、242页），新建独立暂存候选层；5份复导及研究档案、12条四维操作、1条数学等价复用关联、1条相关机制关联、2条定义域澄清。原有342个讲义位置及172份主发现档案不变。**
>
> **v2.22.0：新增8条讲义复导主解（函数方程3题、多项式5题），同步新增8份发现档案、22条四维操作、7个原始及规范标签、2份跨题机制。默认主解161→169，发现档案164→172，操作415→437。原始资料、出处登记及Agent架构不变。**
>
> **v2.21.0：新增12条讲义复导主解（函数方程7题、多项式5题），同步新增12份发现档案、27条四维操作、7个原始及规范标签、2份跨题机制。默认主解149→161，发现档案152→164，操作388→415。原始资料、出处登记及Agent架构不变。**

## 这个仓库回答什么问题

- 这道竞赛题的题面、出处、原评分（数之谜七分制 / AoPS）是什么？
- 某个数学知识（如 AM–GM、柯西不等式）有哪些已标注的教学操作、先修与证据？
- 《数竞史学》代数不等式方法目录的 115 节分别讲了什么、对应哪些原始题目？
- 不等式专题的 246 道研究案例里，有没有可复用的机制、适用边界、换元证书或增补证明？
- 两批讲义导入的 342 个题号位置里，哪些有默认可见的 AI 复导证明（270 条直接证明 +17 条引用主解 =287），哪些只是待核候选或已确认原题错误？

## 目录结构

| 路径 | 职责 |
|---|---|
| `README.md` | 本文件：项目介绍与快速开始 |
| `AGENTS.md` | 所有开发 Agent 必须遵循的规范 |
| `CHANGELOG.md` | 重要版本变化 |
| `manifest.json` | 当前版本、数据计数、文件指纹（`files`） |
| `sources/` | 原始数据库、文献与出处清单（**只读、仅保留一份**） |
| `knowledge/` | 通用数学知识节点（35 个） |
| `pedagogy/` | 教学层：教学题目、解法、操作、证据（v0.6 继承） |
| `research/` | 各数学板块的专题研究（`algebra/inequalities/`）与讲义导入候选（`lecture-imports/`） |
| `skills/` | 轻量 Agent Skill 入口 |
| `src/` | 统一查询与数据处理程序（`olympiad_kb` 包） |
| `schemas/` | 各类数据的格式规范（JSON Schema） |
| `tests/` | 自动化测试 |
| `tools/` | 数据构建（合并库 / 评分索引 / manifest） |
| `docs/` | 架构、迁移记录、研究范式与历史文档 |
| `.github/` | CI 工作流 |

## 快速开始

只依赖 **Python 3.10+** 与标准库；无需安装任何第三方包。

```bash
git clone https://github.com/zjzbuhuiwan/olympiad-kb.git
cd olympiad-kb

python3 tools/build_database.py    # 从两份原始 DB 生成 build/problems.sqlite（22,798 行，gitignore）
python3 kb.py validate             # 开发校验（结构/引用）
python3 kb.py validate --release   # 发布校验（再加 counts + 全文件指纹）
python3 kb.py stats                # 数据规模
python3 kb.py search "柯西"         # 跨板块统一检索
python3 kb.py lookup "加试:1025"     # 跨模块题目身份联查（教学/研究/题库）
python3 kb.py coverage             # 方法覆盖率统计
python3 kb.py research methods --section 8.7   # v1.9 方法档案
python3 kb.py research audit          # 当前审计清单
python3 kb.py lecture stats           # 讲义导入候选统计（v2.4 + v2.5）
python3 kb.py lecture list            # 默认仅 reviewed_ai / approved_proofs
python3 kb.py lecture verify          # 校验导入来源指纹与文本指纹
```

常用查询：

```bash
python3 kb.py problems search-problems --question "xyz=1" --limit 5
python3 kb.py problems get-problem --source-id "加试:1025"
python3 kb.py ratings 高联2024AP1 CMO2023P1
python3 kb.py teaching search --method 均值不等式 --role breakthrough
python3 kb.py teaching profile AM-GM
python3 kb.py inequality section 1.1
python3 kb.py inequality crosswalk "IMO 2012 P2"
python3 kb.py research discover "柯西" --limit 5
python3 kb.py research case ineq.v15.korea2014p7
python3 kb.py research stats
```

每个命令组都支持 `--help`，例如 `python3 kb.py research --help`。

`build/problems.sqlite` 是派生数据（**不入库**）：任何时候都可以用 `tools/build_database.py` 从 `sources/databases/` 重建；`build/ratings.jsonl` 同理。评测（`validate`）不依赖构建产物。


## 最新完整离线包

每个 `v*` tag 的 Release 都会自动生成并上传**完整离线包**（全部仓库数据 + 根 `SKILL.md`，解压即可独立使用，不依赖联网）：

- 最新固定入口：<https://github.com/zjzbuhuiwan/olympiad-kb/releases/latest/download/Olympiad-KB-latest-offline.zip>
- 最新 SQLite 快照：<https://github.com/zjzbuhuiwan/olympiad-kb/releases/latest/download/Olympiad-KB-latest.sqlite>
- 校验值：<https://github.com/zjzbuhuiwan/olympiad-kb/releases/latest/download/SHA256SUMS-latest.txt>

同时保留带版本号的资产（如 `Olympiad-KB-v2.5.0-offline.zip`）；最新版页面见 <https://github.com/zjzbuhuiwan/olympiad-kb/releases/latest>。

## v2.73.0 数据规模

| 内容 | 数量 | 位置 |
|---|---:|---|
| 合并查询数据库（派生） | 22,798 条 = AoPS 19,477 + 数之谜 3,321 | `build/problems.sqlite` |
| 数之谜评分索引（派生） | 3,321 条 | `build/ratings.jsonl` |
| 通用数学知识节点 | 35 | `knowledge/nodes.json` |
| 教学题目 / 解法 / 操作 | 39 / 48 / 82 | `pedagogy/*.json` |
| 代数不等式方法目录 | 12 章 115 节 | `research/algebra/inequalities/catalog/sections.json` |
| 不等式研究案例 | **246**（v1.6 +28 / v1.7 +22 / v1.8 +44） | `research/algebra/inequalities/cases/<id>.json` |
| 研究推导 / 操作 / 详细标注 | 289 / 723 / 723 | 同上（每题的 `solutions`、`operations`） |
| 跨题研究专题 | 87 | `.../profiles.json` |
| 增补记录 / 数学工具 / 方法档案 / 证明依赖试点 | 15 / 9 / 36 / 3 | `.../supplements.json`、`.../tools.json`、`.../method-research.json`、`.../reviews/proof-research-pilot.json` |
| 已覆盖方法小节 | 115 / 115 | `.../catalog/sections.json` 的 `research_case_ids` |
| 讲义导入候选（lecture24 + lecture25） | **342** 题号位置（209 + 133） / 38 来源 / 85 问题 / 9 修订线索 | `research/lecture-imports/` |
| 直接存证的主解（`approved_proofs` / `reviewed_ai`） | 270（lecture24 161 + lecture25 109） | `.../lecture-imports/lecture*/data/cases.json` |
| 默认视图可用讲义主解（含17条 `primary_reference`） | **287**（lecture24 169 + lecture25 118） | 同上（默认 `lecture list`） |
| 数学发现研究档案 | **282** 份 / **748** 条四维操作 / **502** 标签 / **31** 份跨题方法 / 12 份单列版本证明 | `research/lecture-imports/discovery/` |
| 王永喜代数不等式400题（独立暂存层） | **400** 收录位置 / **397** 条复导及研究记录 / **801** 操作 / 242 页 / 3 等价引用 / 0 pending | `research/collections/wang-inequalities-400/`、`wang400-classification/` |
| 王永喜分类层（AI候选） | 400 题五维标签 / 16 个同题候选簇 / 14 个研究优先级队列 / 54 同题面+21 题面差异+120 相似待裁决题源候选 / 400×top-5 本地题库相似题 | `wang400-classification/` |
| 题目身份簇（identity） | 283（2 个教学↔研究已关联） | `identity/problems.json` |
| 文献 | 7 份 PDF | `sources/literature/` |
| 原始数据库 | 2 份（只读） | `sources/databases/` |

完整计数以 `manifest.json` 的 `counts` 为准。

## 设计原则

1. **单一当前知识库。** `main` 上永远只有一套有效文件；不再创建 `olympiad-kb-v1.6/` 之类的版本目录，也不再上传整包 ZIP。
2. **原始资料只保留一份。** AoPS 与数之谜数据库、7 份来源文献各存一份，指纹记录在 `sources/manifest.json`。原始资料只读。
3. **派生数据自动重建。** 合并 SQLite 与评分索引不再入库；用 `tools/` 生成。
4. **一题一文件。** 246 道研究题各占 `cases/<稳定 ID>.json`，多人/多 Agent 可以并行修改而不冲突；统一索引由程序自动构建（`cases/index.json` 只记录顺序与 ID）。
5. **目录合并维护。** 115 节方法目录把 v0.6 的来源字段与 v1.5 的研究字段合并成一份 `sections.json`，不再各自维护两套。
6. **证据分层。** 数学证明、教学假设、学生实证与审核状态分开存放，不互相替代。
7. **版本由 Git 管理。** 重要节点用 tag / GitHub Release 标记；历史需要时用 `git checkout <tag>` 查看。v2.20.0 的变更见 [CHANGELOG.md](CHANGELOG.md) 与 [docs/migration-v2.md](docs/migration-v2.md)。
8. **跨模块身份索引。** `identity/problems.json` 把教学题 ID、研究案例 ID 与题库 source_id 聚成同题簇，用户可用任意一种 ID 或规范化标题 `kb.py lookup` 一次联查。
9. **自动发行。** 打 tag 后 GitHub Actions 生成并上传 `Olympiad-KB-v<version>-offline.zip`、`.sqlite` 快照与 `SHA256SUMS.txt` 到 Release。
10. **Skill 按需读取。** `skills/olympiad-kb/SKILL.md` 只是轻量入口，不内嵌数据。

## 数据流

```
sources/  (原始 DB + PDF，只读)
   │  tools/build_database.py
   ▼
build/problems.sqlite  (派生，gitignore)
   │
   ├── kb.py problems / ratings / teaching / inequality  → 题库与教学层查询
   └── kb.py research / inequality                       → 不等式研究档案查询
          ▲
          │
research/algebra/inequalities/  (一题一文件的研究数据)
knowledge/ + pedagogy/          (通用知识与教学层)
   ▲
   │ python3 tools/update_manifest.py      (重新生成计数与指纹)
manifest.json  →  kb.py validate  (CI 中执行)
```

## 证据与使用边界

- 数之谜的 `raw_score` 是七分制选手平均分的**存档原值**；`calibrated_score` / `difficulty` 是另存字段，不自动换算。AoPS 没有评分，不得跨库借分。
- 教学层的 `application_level`、`role`、`annotation_origin` 等是 **AI 教学假设**（`student_evidence: none`），不是学生等级、实测难度或赛事要求。
- 不等式研究中的 `math_review` / `teaching_review` / `status` 等字段保留原审核状态；`source_label_only` 的出处候选不等于逐字核对过的题目，AI 推导不等于官方解答。
- 字面检索（关键词、二元组相似度）只用于召回候选，不是语义证明、排他性结论或数学分类。
- 原始资料的版权与授权状况沿用来源方约定；引用与再分发前请自行核对。

## 版本历史

- **v2.18.0（本地 Stage1）→ v2.19.0** (2026-12-25) — 标签工程：723 operations→22 受控类型（avg2.19）、prereq 540→513；7 同题/2 相关机制跨层链接；v2.18 本地阶段并入 v2.19.0 发布。
- **v2.17.0** (2026-12-25) — 标签治理与调用链：464 raw tags→371 canonical（23 个合并组），16 主题覆盖全部132记录；`unified.search` 接入 discovery；修复根 SKILL、proof-versions variants、038 周期点边界、073 草稿、054 控制字符；97 tests。
- **v2.16.0** (2026-12-25) — 续作：discovery 118→132 档案 / 309→341 四维操作 / 422→464 标签；核心不等式方法档案 32→36、关系 90→108（新增 4.3/7.1/7.4/11.1）。
- **v2.15.0** (2026-12-25) — 续作：discovery 104→118 档案 / 275→309 四维操作 / 377→422 标签；核心不等式方法档案 28→32、关系 78→90（新增 3.2/5.7/6.1/9.1）。
- **v2.14.0** (2026-12-25) — 续作：discovery 90→104 档案 / 239→275 四维操作 / 329→377 标签；核心不等式方法档案 24→28、关系 65→78（新增 4.5/6.2/11.4/7.5）。
- **v2.13.0** (2026-12-25) — 续作：discovery 76→90 档案 / 201→239 四维操作 / 279→329 标签；核心不等式方法档案 20→24、关系 52→65（新增 1.1/5.1/11.8/12.5）。
- **v2.12.0** (2026-12-25) — 自主研究推进：discovery 23→76 档案 / 50→201 四维操作 / 88→279 标签 / 5→13 跨题方法；核心不等式方法档案 12→20、关系 25→52；修复 unified total、primary_reference 默认可见性（149→165）、新增 source/page/text/proof-versions 与简称 lookup。
- **v2.11.0** (2026-12-24) — 数学发现专项：新增 23 份版本级研究档案、50 条四维操作、88 个标签、5 份跨题方法档案、3 份新版本证明（Algebra 100 第37/42修订版、函数方程26上传指数2版）；新增 discovery/ 与 `tools/research_lecture.py`。
- **v2.10.0** (2026-12-24) — 讲义来源与数学复核：新增 5 条原库匹配、13 条跨库复收录证据、8 条相关变式、11 条新官方文献证据；重新打开核对前版 12 条公开出处；新增 16 条主解（14 + 2）与 1 个明确反例；默认可见主解 149（72 + 77）。
- **v2.9.0** (2026-12-24) — 来源核对与证明复核：新增 14 条本地题库匹配、9 条公开出处匹配、12 条公开证据与 9 条相关版本证据；新增 9 条复核主解（默认可见 133 = 58 + 75）；新增 `lecture provenance` 来源查询与来源证据导出。
- **v2.8.0** (2026-12-24) — 新增 26 条 AI 复导主解（默认可见 124 = 50 + 74），新增 3 条原题库题面匹配；易湃83与 Algebra 100 Problems 50 合并为同题主档；issues 62、variants 8。
- **v2.7.0** (2026-12-24) — 讲义反查与分批数学复核：默认可见主解 98（36 + 62），原题库关联 63，统一 `kb.py lecture lookup` 与 identity。
- **v2.6.0** (2026-12-24) — 两批讲义统一身份标签：50 条已核原库关联、17 条跨档关联，66 条默认可见主解（此阶段为 v2.7 完整包内的累计阶段，未单独发离线包）。
- **v2.5.0** (2026-12-24) — 并入 v2.3.0 内容审校（289 推导 / 723 操作 / 12 方法档案 / 25 方法关系）与 v2.4+v2.5 讲义导入候选（342 题号位置 / 38 来源 / 46 问题 / 8 变式；默认可见 21 条 AI 复导证明）。
- **v2.3.0** (2026-12-24) — v2.2 审核 P0：25 处跨节研究、14 条新推导、72 条旧操作补全、12 份方法档案与类型化方法关系。

- **v2.2.0** (2026-12-24) — 并入 v1.9 内容审校（第一批）：12 案/11 目录/89 出处映射修订；275 推导、709 操作、637 详细标注；8 份方法档案 + 824 题头索引 + audit 清单。
- **v2.1.0** (2026-12-24) — 并入 v1.6–v1.8 研究增量；新增身份索引+lookup、统一检索增强、覆盖统计、dev/release 校验、自动发行产物。详见 [CHANGELOG.md](CHANGELOG.md)。
- **v2.0.0** (2026-12-24) — 仓库重构：单仓库分模块、数据去重、一题一文件、统一 CLI/Skill、Git 版本管理。四阶段记录见 [docs/migration-v2.md](docs/migration-v2.md)。
- v1.5 / v0.6 / v1.2 / v1.0 — 重构前以独立压缩包交付的版本，保留在 Git 历史与 `archive/pre-v2.0` 标签中（见 docs/security-note.md 关于旧包的说明）。

## 相关文档

- [AGENTS.md](AGENTS.md) — 协作/开发规范
- [docs/architecture.md](docs/architecture.md) — 架构与数据结构
- [docs/migration-v2.md](docs/migration-v2.md) — 四阶段重构记录与验收
- [docs/research-principles.md](docs/research-principles.md)、[docs/research-paradigm.md](docs/research-paradigm.md) — 研究原则与范式
- [docs/security-note.md](docs/security-note.md) — 关于旧 v0.6 归档的说明
- [research/lecture-imports/README.md](research/lecture-imports/README.md) — v2.4/v2.5 讲义导入候选、状态门控与证据边界


## v2.3 不等式研究
`python3 kb.py research methods --section 8.7` 查询方法；`python3 kb.py research method-cases --section 8.9 --relation direct_application` 仅返回已核直接应用，`--relation all` 查看全部已分类关系。普通 search 仍是候选检索。`python3 kb.py research audit` 返回当前审校；旧 v19 索引保留历史。离线首次使用题库前运行 `python3 tools/build_database.py`。所有教学标注为研究假设。

## v2.6 讲义题集与原始题库联查
`python kb.py lecture origins` 查询已核原库关联；
`python kb.py lecture memberships --collection 凌禹` 查看收录关系；
`python kb.py lecture relations` 查看同题及变式；
`python kb.py lecture list --collection 凌禹 --research` 查看含待审题目的题集记录；
`python kb.py lecture case lingyu-ineq.096` 解析至已有研究主档。
`lecture verify` 校验原件与原库题面指纹。

## v2.7 题库反查与分批复核
`python kb.py lecture lookup 加试:596 --full` 从原题库 ID 反查题集收录及唯一主解；
`python kb.py lecture lookup "凌禹96" --full` 按题集题号反查统一身份；
`python kb.py lookup 加试:596 --full` 同时联查原有研究与讲义身份。
`match_scope=corrected_version` 仅说明校勘后的题面与题库一致；`approved_proofs[].variant` 或 `proof_variants` 明确证明针对哪个版本。原始误录不能共享修订版证明。SQLite 的 `lecture_bank_collections` 提供按原题库 source_id 反查所有题集标签的关系视图。

## v2.9 来源证据查询

`python kb.py lecture provenance [收录ID或赛事关键词]` 分栏返回本地题库匹配、公开出处证据及相关变式。`lecture lookup` 支持经核对的赛事题号与正式赛/Shortlist别名。相关版本不得自动合并；公开出处没有本地ID时保持 `original_bank_id` 为空。证据记录中 `corrected_version` 仅指校勘后题面。

## v2.10 跨库复收录

`lecture provenance` 增加 `corroborating_bank_records`；它证明两库有相同题面，不表示最早赛事归属。互证ID可精确反查同一主档，原始出处、相关变式仍分栏。


## v2.11 数学发现档案

`python tools/research_lecture.py verify|list|case <id>|tag <标签>|methods|versions`。这些档案以 `proof_ref` + `proof_sha256` + `statement_scope` 绑定实际证明；标签与四维操作服务数学发现研究，教学理解为研究假设（非学生实证）。

## v2.23 题集暂存层
`python kb.py collection stats|verify|list`；`python kb.py collection case wang400.v1.001`；`python kb.py collection search 柯西`；`python kb.py collection page 4`。统一检索中仅以独立候选字段展示，不进入默认可信证明。
