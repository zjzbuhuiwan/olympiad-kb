# Olympiad-KB v2.31.0：深度研究续篇 02 归档（p-adic 尺度轮廓 / 差分兼容算子族 / Legendre 充要判据）

日期：2026-12-25。来源：其他 agent 发来的 `Olympiad-KB-deep-research-followup-02.md`（全文归档于 [deep-research-followup-02.md](deep-research-followup-02.md)）。

沿用 v2.30.0 的归档方式：不修改旧证明、题面、来源或计数，只在原记录的 `deep_research_followups` 后追加 `followup-02` 条目，状态均为 AI follow-up research、未独立专家审定。

| 目标记录 | 新条目 | 主要成果 |
|---|---|---|
| `wang400.v1.021` | `followup-02.padic-scale-profile` | 按模 p 类长的质量树、叶概率递推；精确尺度轮廓公式；`L−C_n=Θ(n^{−(α+1)})`；归一化缺口 `n^{α+1}(L−C_n)` 无单一极限，至少有 `1/3` 与 `3/7` 两个聚点（p=2,α=1）。 |
| `algebra-four-202611.003` | `followup-02.difference-compatible-operator-family` | 在任何 c∈F_p 下加入整圈平移和 `cΣ_{j=0}^{p−1}f(x+jh)` 后，方程仍恰有 `p^{(p−1)/ord_p(m)}` 个解；右端算子族 `Q(T)=I+…+T^{m−1}+cN(T)`。 |
| `algebra100.043` | `followup-02.legendre-parity-iff` | `J_m=P_m^{Leg}(1−2t)`；把反射不变偶多项式空间的两组基等同，给出 Legendre 偶/奇子族的充要初值条件及显式线性方程。 |

## 关键边界

- `followup-02` 保留了第一份备忘录的证明和原有 `review_additions` / `deep_research_followups`（追加，不覆盖）。
- wang400.v1.021 的 `Theta` 下界与无单一极限结论写入该条目的 `normalization_nonlimit`/`statement`/`proof_outline` 字段。
- 有限域算子族要求 `p` 奇、`2≤m≤p−1`、`h≠0`、`c∈F_p`；整圈项不是常数。
- Legendre 的充要性针对整个奇/偶子族的泛函消失，不误写为固定素数单条同余的充要性。
- 所有结论保留“AI 研究、未独立审稿”的状态；来源备忘录的数字核验（p-adic 至 n≤120、12678 个方程组、r≤6 满列秩）随条目保留。

## 验收

- 全量测试、`kb.py validate --release`、`research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、wang400 分类层验证均通过。
- 当前 release：v2.31.0。
