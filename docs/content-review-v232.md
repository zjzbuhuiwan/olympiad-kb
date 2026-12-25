# Olympiad-KB v2.32.0：深度研究续篇 03 归档（对数周期轮廓 / 循环群函数方程 / Legendre 模 p² 边界）

日期：2026-12-25。来源：其他 agent 发来的 `Olympiad-KB-deep-research-followup-03.md`（全文归档于 [deep-research-followup-03.md](deep-research-followup-03.md)）。

沿用前两份备忘录的归档方式：不修改旧证明、题面、来源或计数，只在原记录的 `deep_research_followups` 后追加 `followup-03` 条目，状态均为 AI follow-up research、未独立专家审定。

| 目标记录 | 新条目 | 主要成果 |
|---|---|---|
| `wang400.v1.021` | `followup-03.log-periodic-profile` | 证明 `n^{α+1}(L−C_n)` 渐近跟随连续的对数周期轮廓：`F(θ_n)+o(1)`，`Ψ({log_p n})+o(1)`；稠密精确取值 `F(a/p^r)=a^{α+1}Δ_a`；`F` 非常数。 |
| `algebra-four-202611.003` | `followup-03.cyclic-group-equation` | 推广到任意有限循环指标群 `Z/NZ` 和值域 `K=F_q`：解空间维数 `r(φ)−1`、解数 `q^{r(φ)−1}`。`N=p,K=F_p,h=1` 回到原公式。 |
| `algebra100.043` | `followup-03.legendre-modp2-boundary` | 明确 Legendre 奇偶子族的充要性在特征零成立；模 p² 下 `s^j,(2t−1)s^j` 条件是充分的，若 `p>4r−2` 则基变换矩阵 mod p² 可逆，有限组 Legendre 条件也成为充要。 |

## 关键边界

- 所有新条目沿用来源备忘录的计算核验说明：p=2,3 多组 α/J 的轮廓误差几何下降、p-进有理尺度取值一致、4280 个循环群线性系统、Legendre 基变换行列式条件与 r≤6 满列秩。
- 对于有限循环群版本，条件为：`h` 为单位、`gcd(m,N)=1`、`m≠1`（在 K 中）、K 为有限域。
- 模 p² 的 Legendre 充要性不能不经基变换可逆性检查直接使用；p>4r−2 是备忘录给出的充分可逆条件。
- 原旧证明、`review_additions` 与前两轮 `deep_research_followups` 均保留；没有把 AI 推导提升为独立审稿。

## 验收

全量测试、`kb.py validate --release`、`research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、wang400 分类层验证均通过。当前 release：v2.32.0。
