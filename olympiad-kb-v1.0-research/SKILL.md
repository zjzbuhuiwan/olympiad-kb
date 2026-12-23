---
name: olympiad-inequality-research
description: Research-oriented olympiad inequality cases, mathematical operations, proof comparisons, equality and boundary checks, and unverified historical discovery index. A standalone v1.0 companion to olympiad-kb.
---

# olympiad-kb v1.0 · 代数不等式研究增量

## 使用边界
本包是独立可查询的研究增量，不是 v0.6 全量替换版。保留 `ineq.v1.*` 命名空间，不覆盖原题库、原评分、旧知识档案、解析 Agent Prompt 或精选对话集。未取得 v0.6 原 ZIP，无法进行旧功能回归；合并时先比对来源 ID 和题面，再去重。不得直接累加旧版与本包的题目数量。

## 调用
只需要 Python 3 标准库，无外部依赖。相对本目录执行：
- `python3 scripts/inequality_research.py catalog --chapter 1`
- `python3 scripts/inequality_research.py section 2.3`
- `python3 scripts/inequality_research.py profile 补项`
- `python3 scripts/inequality_research.py search 主动选择平方分子`
- `python3 scripts/inequality_research.py compare korea2012`
- `python3 scripts/inequality_research.py history Vieta`
- `python3 scripts/inequality_research.py verify-db --bank aops --db /path/to/aops.db`
- `python3 scripts/test_research.py`

## 解析研究工作流
1. 从待解析问题的数学结构和研究目标出发，而不是先选择一个知识标签。
2. 用 search/profile 发现有实际题面支撑的相近操作；读取必要的 case/compare，检查假设、变形方向、取等、边界与构造。
3. 对每条候选解法区分工具、关键操作、发现线索及先修成本；相同局部机制的等价推导不计为独立策略。
4. 教学层次 basic/fluent/strategic/constructive 是本档案对关键操作的分析，不是学生实测能力、题目难度或赛事等级。标注仅属待验证假设。
5. 只有数据库链接中的原评分可作为数之谜评分；AoPS 评分为 null。未链接的题目以原专题 PDF 为出处，不猜测数据库 ID。
6. history 只用于发现原资料的候选题目。55 页的原始页文本保留；候选分组可能因换行、跨栏及合并题号产生误差，不视作已审校知识。
7. 原目录 115 节保留；仅前两章 16 节具有本轮细标代表题，其余 99 节仅为来源目录。一个代表题不等同于完成该小节全部题目研究。
8. 如果答案涉及实际数学证明，应独立核查，不把数据库收录或自动化测试当作数学专家审核。
