# Olympiad-KB v2.33.0：深度研究续篇 04 归档与续篇 03 有限层归一化勘误

日期：2026-12-25。来源：其他 agent 发来的 `Olympiad-KB-deep-research-followup-04.md`（全文归档于 [deep-research-followup-04.md](deep-research-followup-04.md)）。

## 续篇 03 勘误

续篇 03 的有限层近似漏写了 `p^{βJ}`（β=α+1）。本版已：

- 在 `docs/deep-research-followup-03.md` 顶部加后继勘误提示；
- 在 `wang400.v1.021.followup-03.log-periodic-profile` 的 `erratum`、`proof_outline` 中改用
  `F_J(θ)=θ^β p^{βJ} Δ̂_J(θ)`，其中 `Δ̂_J` 是 Δ_n 在节点 `n=θp^J` 上的线性插值；
  网格点处 `F_J(a/p^J)=a^β Δ_a`。
- 连续对数周期轮廓结论仍成立，但须使用此修正归一化；漏写因子的旧式标记作废。

## 新增 follow-up-04 结果（三条原记录追加）

| 目标记录 | 新条目 | 主要成果 |
|---|---|---|
| `wang400.v1.021` | `followup-04.lipschitz-profile` | `F` 是 Lipschitz、绝对连续且非恒定；精确相邻差分递推使 `Δ_n−Δ_{n+1}=p^{−β}γ_b(a)δ_a`、`δ_n≤C n^{−(β+1)}`，归一化 `g_n=n^βΔ_n` 的相邻差 `O(1/n)`。 |
| `algebra-four-202611.003` | `followup-04.cyclic-group-operator-classification` | 循环群代数中全部兼容右端 `Q(T)=G_m(T)+cN_N(T)`；解空间维数为 `r(φ)−1`（`λ=1−m−cN≠0`）或 `r(φ)`（`λ=0`）。 |
| `algebra100.043` | `followup-04.legendre-exact-determinants` | 偶/奇基变换行列式 `det A_even`、`det A_odd` 的精确公式；模 p² 可逆的充要条件为相应中心二项式系数乘积不被 p 整除（旧 `p>4r−2` 为充分非必要）。 |

## 验证与边界

- 新增测试覆盖续篇 03 勘误、续篇 04 文档归档及三条目标记录的追加字段。
- 原有旧证明、`review_additions`、前四轮 `deep_research_followups` 均保留；追加不改题面/原计数/原索引。
- 备忘录计算核验：p-adic 至 `n≤999` 的精确有理数相邻差分、循环群 5732 个线性系统、Legendre r≤6 符号行列式。
- 所有结论均为 AI follow-up research，未独立专家审定；轮廓是否处处可微、角点结构等仍留待研究。

## 验收

全量测试、`kb.py validate --release`、`research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、wang400 分类层验证均通过。当前 release：v2.33.0。
