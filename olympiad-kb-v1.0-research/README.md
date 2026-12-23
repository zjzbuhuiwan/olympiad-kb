# v1.0 研究增量包
解压后以独立 Skill 使用，或在完整旧包可用时按来源 ID/题面做显式合并。本包不包含两份原始大型数据库及七份原始 PDF；通过 data/sources.json 记录文件指纹、来源和页数，已链接题面保留原库文本快照。历史目录保留 55 页原始抽取文本。
- data/cases.json: 题目、解法、操作、发现线索、边界、等号、原库关联
- data/catalog.json: 12 章 115 节，保留来源目录、研究状态与档案 ID
- data/profiles.json: 12 个有案例支撑的专题研究摘要（不是新增12个基础定理）
- data/history-pages.json: 新资料逐页原文与坐标
- data/history-index-candidates.json: 待校勘的方法—出处分组
- data/sources.json: 原资料和题库指纹
- scripts/inequality_research.py: 独立查询入口
- scripts/test_research.py: 回归测试
- research-report.md: 全部题目研究档案的可读版本
- test.log: 实测日志
