---
name: olympiad-kb-lecture-import
description: 查询本批竞赛讲义的已复证案例、题面候选、出处及审校问题。
---
默认使用 `python kb.py search 关键词` 或 `python kb.py case ID`，仅返回 reviewed_ai。`--research` 显式打开候选档；不能把其中的原文、修订或待审证明当作正确结论。见 IMPORT_POLICY.md。使用前运行 `python kb.py verify`。所有数学公式以原PDF页为准；只有已复导 statement/proof 为本轮重写的规范文本。
