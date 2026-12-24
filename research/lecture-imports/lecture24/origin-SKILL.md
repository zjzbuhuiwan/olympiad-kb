---
name: olympiad-kb-lecture-import
description: 检索竞赛数学旧讲义，优先复导过的证明和四维数学操作；研究候选须复核原页与题面。
---
# Olympiad-KB v2.4 讲义导入候选包

本包独立离线运行，属于增量资料，不是 v2.3 完整仓库的替换版本。
未取得 v2.3 实际仓库，未修改既有案例、未声称209条都是新题。
跨系列的相同编号不代表同题；既有题库的题面指纹和语义去重留待合并时进行。

## 研发准则
1. 数学证明正确性是准入硬门槛，完整证明/适用条件/边界都须核查。
2. 在可靠性基础上提高题型和数学机制覆盖。不以多解数量为指标。
3. 一题一条有价值的完整解法即可入库；独立替代解法只在确有增益时补入。
4. 原始资料和修订版本不能互相覆盖；未复证内容只作研究候选。
5. 保留知识、操作、发现、理解四维的真实数学内容；不虚构学生实证。

## 离线使用
Python 3 标准库即可，无需网络或第三方包。
```
python kb.py stats
python kb.py verify
python kb.py list --series functional
python kb.py search "抽屉原理"
python kb.py case lecture24.complex61_80.061
python kb.py search "柯西" --research
python kb.py review
```
默认 list/search 仅返回具有本轮 AI 完整复导证明的记录。
case 不带 --research 时不展示未核原证明，但可显示状态、出处及问题提示。
--research 显示候选原文；PDF 文本层公式不是权威数学转录，须核对原页。
明确修订版本的证明只能用于其 statement 中定义的版本，不可引用为原题证明。
SQLite 的 trusted_proofs 视图只含本轮复导证明，cases 和 source_records 是研究索引。
完整专家复审未完成；AI复导与自动化检查均不等于独立专家审核。

## 目录
- sources/：18份字节去重后的原件（20次上传均记录在 sources.json）。
- text/：PDF逐页文本、原TeX。
- data/cases.json：209条按讲义编号建立的记录、229份出处记录。
- data/issues.json：25项问题/校勘提示，区分实证错误与来源自述。
- lecture_kb.sqlite：离线结构化查询快照。
- manifest.json：统计和证据边界。
- kb.py：标准库离线查询和校验。
- audit.md：内容及研发策略报告。
- test.log：实际测试记录。
