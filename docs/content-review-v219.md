# Olympiad-KB v2.19.0（Stage 2 合并发布）：跨层同题链接与最终打包

日期：2026-12-25（Asia/Shanghai）  
本发布合并两个本地迭代：**v2.18.0 Stage 1**（723 操作类型）与 **v2.19.0 Stage 2**（核心不等式研究 ↔ 讲义发现层的跨层链接）。最终 manifest/离线包只有 v2.19.0；不单独为 v2.18 发布资产。

## 一、Stage 2：跨层链接（7 same_problem + 2 related_mechanism）

新增 `research/algebra/inequalities/cross-layer-links.json`。方法：对当前默认可用讲义题面（149 条有直接题面）与 246 个 core case 的题面做归一化（去 LaTeX、去标点、空白），计算字符 bigram Jaccard 与 SequenceMatcher；对高相似对人工读题面确认。**不把高相似但不同题面强行标为同题。**

### 真正同题（same_problem，7）

| lecture discovery | core case | SequenceMatcher |
|---|---|---:|
| lingyu-ineq.094（指数核积分/Cauchy） | ineq.v12.bulgaria2009 | 1.000 |
| complex-poly-l6.012（二次多项式系数乘积） | ineq.v16.cmo2010p3 | 1.000 |
| basic-ineq.162（循环平方差/最大割） | ineq.v12.cmo2011p1 | 0.972 |
| basic-ineq.165（逐项放缩的分式和） | ineq.v1.japan2010 | 0.923 |
| lecture24.complex61_80.073（最优常数λ(n)） | ineq.v16.ctst2014p17 | 0.800 |
| lecture24.functional.041（凸性+次可加性） | ineq.v14.romania2016 | 0.777 |
| complex-poly-l6.003（单位模复数子集） | ineq.v16.cmo1986p3 | 0.720 |

每条链接包含 lecture discovery id / proof_ref、core case id / solution_ids、归一化相似度、人工读题面的 evidence、core operation_types、lecture tag_themes 与 AI review 状态。

### 相关机制但**不是**同题（related_mechanism，2）

- `lecture24.algebra100.006` ↔ `ineq.v12.baltic1990`：前者 `Σa_i a_j/(1+|i−j|)≥0`，后者 `Σa_i a_j/(i+j−1)≥0`；共同机制是积分表示正定核→平方范数（分别用 t^{|i−j|} 与 t^{i+j−2}）。**题面不同，不是同题。**
- `lingyu-ineq.085` ↔ `ineq.v11.usatst2004`：前者正交归一向量和平方界，后者 Gram/内积条件不等式；共同机制为内积与 Gram 正定/正交投影。**不是同题。**

这是第一版候选链接，`review` 明示 AI 对比、非独立专家审定；不能当成历史出处/同一题号的证明。

## 二、本地两轮合并后的总增量（v2.17 → v2.18/v2.19）

- **v2.18 Stage 1**：723 条 core inequality operations 全部进入 22 个受控操作类型（1585 条 type 标注，平均2.19/op），并将 540 个前提标签轻量归一为 513；不修改原 case 文件，用 overlay。
- **v2.19 Stage 2**：建立 7 对跨层同题链接与 2 对相关机制链接，涉及 9 个 lecture 题与 9 个 core case；每对带 discovery/proof/core-solution anchors。
- 发现层、核心方法、原有 723 操作内容未改；v2.17 的 canonical taxonomy（464→371、16 主题）仍有效。

## 三、最终验证（v2.19.0）

- `kb.py validate --release` → **ok**（2.19.0；manifest 文件指纹）。
- `kb.py stats` / `tools/research_lecture.py verify` → ok。
- 全量测试见最终值（v2.17 97 项 + v2.18/2.19 新 7 项 = 104 tests OK）。
- 最终 offline 包见 `dist/Olympiad-KB-v2.19.0-offline.zip`（连同 latest 别名与 SHA256SUMS.txt）。

## 四、边界与未完成

- 只做了 **Stage 1–2 的受控标签与链接候选**，没有把 22,798 题库全量深度标注（评审明确建议不要这么做）。
- 操作类型与同题链接是 AI 归纳，不是独立专家审核；“same_problem”是文本相同/同题判断，不是历史来源证明。
- 教学/认知层（L5）仍缺；来源授权/发行白名单仍未解决。
- 后续轮次可基于 Stage 1–2 的标签做反向检索：用新的类型/主题回到 723 操作与 246 核心题中查找遗漏模式、验证边界、再做候选标签生命周期审核。
