> 以下为 v0.2 历史测试；v0.3 最终测试见 [v03.md](v03.md)。

# v0.2 功能测试与实际查询报告

执行环境：本次 Linux 容器，Python 3.13，标准库；设计目标 Python 3.10+（未逐版本测试）。2026-12-23。原上传 ZIP 可读，完整原 SQLite 未随包上传。

## 1. 实际教学层查询结果

在 Skill 根目录执行以下命令；输出为本轮真实执行结果的节选，不是预期结果占位。完整 JSON 由命令直接复现。

| 命令（`python3 scripts/teaching.py` 后接） | 实际输出摘要 |
|---|---|
| `validate` | knowledge=14, anchors=7, solutions=9, operations=18, ratings=3321；structural_checks_passed |
| `search --method 均值不等式 --role breakthrough --limit 1` | total_solutions=1；IMO2012P2.amgm；加试:1025；raw_score=1.9；op.amgm.split，constructive/breakthrough，审核 pending_human |
| `search --structure 状态转移 --operation 势函数构造` | total_solutions=1；IMO2019P5.potential；加试:1063；raw_score=3.8；op.coin.construct，constructive/breakthrough |
| `search --prerequisite 同余 --domain number_theory` | total_solutions=1；IMO2017P1.descent |
| `profile AM-GM` | total=1；A.amgm；linked_operation_count=2（basic 常规套用、constructive 拆项） |
| `compare IMO2012P2.amgm IMO2012P2.calculus` | 两解先修分别为 A.algebra+A.amgm、A.algebra+A.derivative；两解均为 AI 自检，教学待审 |
| `search --method 射影几何` | total_solutions=0，附覆盖局限告警；不宣称原库无题 |

实际评分查询：`python3 scripts/ratings.py IMO2012P2 IMO2011P4 IMO2006P1 IMO2017P1 IMO2019P1 IMO2014P1 IMO2019P5`。原快照评分分别为 1.9、2.8、1.4、2.3、2.5、2.0、3.8；均直接命中。评分不等于操作认知门槛。IMOSL2022G1 原有同题回退、重复请求与缺号顺序的测试通过。

## 2. 自动测试

运行 `python3 tests/test_skill.py`，15 个 unittest 测试通过（13.435 秒（最终复测），OK）。具体测试：

- validate、method_and_role、same_operation_filters、structure_operation、prerequisites_and_domain、and_or_pagination、profile_and_get、compare、missing_bounds、cli：结构完整性、跨表引用、标签合取与分页、错误输入、真实锚点检索、旧 source_id 查找、先修差异。
- rating_actual：真实 3,321 条评分索引、原始分数值、缺号及同题回退。
- balance_small：n=1..5，穷举排列与左右盘选择并验证 (2n−1)!!。
- coin_small：n=1..8，穷举所有初始状态，验证每个状态的步数和平均值 n(n+1)/4。
- number_theory_small：初值 2..300，每个最多迭代 3000 步，观察重复出现与是否为3的倍数一致；有限仿真不能证明不存在更长周期。
- build_prepare_and_queries：用临时**合成测试数据**（不是实际竞赛题）依次执行原 build、prepare、catalog、search_problems、get_problem、scope_evidence、similar_problems 与 ratings --db。结果通过。未在真实原库上测试命中率、性能或数据兼容。

初次运行出现 Python 3.13 sqlite3 连接未关闭的 ResourceWarning，已修复测试 fixture 的连接关闭方式，最终复测无此告警。未改动原脚本。数值测试只为回归检查，不能替代数学证明。未用第三方独立数学审核或教师审核。

## 3. 锚点摘要与证据

| 题目 | 原 source_id | 原始分 | 研究价值 |
|---|---|---:|---|
| IMO 2012 P2 | 加试:1025 | 1.9 | 给定 AM–GM 与自主拆项；微积分替代路径 |
| IMO 2019 P1 | 加试:1059 | 2.5 | 零元代入、固定和消元、整数加法性 |
| IMO 2014 P1 | 加试:1036 | 2.0 | 已给差分与构造跨零量 |
| IMO 2006 P1 | 加试:989 | 1.4 | 角追、圆轨迹与弧中点圆心 |
| IMO 2017 P1 | 加试:1047 | 2.3 | 平方剩余、周期最小元、跨多步下降 |
| IMO 2011 P4 | 加试:1021 | 2.8 | 支配性、可逆插入、纪录最大值 |
| IMO 2019 P5 | 加试:1063 | 3.8 | 验证势函数、反求势函数、双计数平均 |

题面核对来源逐条见 `data/problems.json`：UKMT/BMO 公开题卷及 2006 年赛事页面、新加坡数学会 Mathematical Medley 的 2012 题卷。PDF 以页图核对。所有题目来源定位与原评分索引直接关联，但本地原始题面未取得，不能称为原库全文审核。解法文本见 `data/solutions.json`，操作与四维任务分析见 `data/operations.json`。

## 4. 兼容性检查

对比上传 ZIP 和升级目录：七个文件逐字节一致（assets/icon.svg、scripts/build.py、scripts/prepare.py、scripts/kb.py、scripts/evidence.json、scripts/ratings.py、scripts/ratings.jsonl），仅原 SKILL.md、agents/openai.yaml 更新。原始文件路径、接口和行为保留，新增内容全在独立文件。用户主力解析 Agent Prompt 与精选对话集不在上传包，未读取或修改。

## 5. 未完成与下一步

原完整题库缺失，无法跑真实库搜索与相似题回归；公开题面与评分关联尚未用原库文本交叉核查；样例全部 IMO，不能校准真实训练阶段分布；未做教师/学生实测或真实解析 Agent A/B 测试；未在目标宿主实际安装。后续优先取得授权原库、增加高联/CMO 锚点，独立数学审查、教师审查、匿名学生诊断和检索评价。
