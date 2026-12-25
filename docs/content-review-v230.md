# Olympiad-KB v2.30.0：后续深度研究归档（有限域差分 / p-adic 质量树 / 反射不变递推）

日期：2026-12-25。来源：其他 agent 发来的 `Olympiad-KB-deep-research-followup.md`（全文归档于 [deep-research-followup.md](deep-research-followup.md)）。

本版不改变原始题面、来源、旧证明、计数或 QA 结构，只把三组已给出证明的后续研究作为 **AI 待复核补充** 附加到已有记录上：

| 目标记录 | 新增字段 | 主要结果 |
|---|---|---|
| `algebra-four-202611.003` | `deep_research_followups[affine-invariants]` | 有限域仿射函数方程 `f(mx+b)=Σ f(x+jh)` 的解数为 `p^{(p−1)/ord_p(m)}`；给出解空间线性同构、轨道基与算子解释。 |
| `wang400.v1.021` | `deep_research_followups[padic-mass-tree]` | 任意长度精确递推、唯一最优向量的 p-adic 递归构造、精确缺口递推、极限 `L=(p−1)/(2(p−p^{−α}))`、`n=5` 的具体极值向量。 |
| `algebra100.043` | `deep_research_followups[reflection-invariant-recurrence]` | 任意偶次反射不变递推的余式判据与四阶实例（充分条件）。 |

## 放置位置与边界

- 全文：`docs/deep-research-followup.md`
- 结构化摘要：上述 discovery 记录的 `deep_research_followups` 数组（`docs/deep-research-followup.md §1/§2/§3`）。
- 原有 `review_additions`（review §4 的三组补充）和原证明保留不动；这些是新一层 AI follow-up，不是独立专家审定，也不改变既有计数/索引。
- 三条记录均保留验证说明；数字核验来自备忘录（共2982组线性方程组、p-adic 有理数精确计算至 n≤40、11个奇素数与多组 c,d）。

## 验收

- 全量测试、`kb.py validate --release`、`research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、wang400 分类层验证均通过。
- 当前 release：v2.30.0；随后 v2.30.1 只重建 identity/coverage 派生索引以修复 CI，不改变研究内容。
