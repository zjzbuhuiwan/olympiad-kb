# Olympiad-KB v2.29.1：v2.28.1 review 修订记录

日期：2026-12-25。本版在 v2.29.0 增量之上应用《Olympiad-KB-v2.28.1-review.md》的修订。

## 三处实质问题

1. **v3.037 同题误判已降级**：`wang400.v3.037` 的 `source_provenance` 由 `candidate_same_statement` 改为 `candidate_statement_difference`（保留 `加试:1326`、原分数与候选，不改 `original_source`）。理由记录差异：王卷为三层迭代 `a_{a_{a_i}}≤n+i−1`，IMOSL 2013 A4 为两层 `a_{a_i}≤n+i−1`；反例 `n=2,(a1,a2)=(2,3)` 满足王题且和 `5>4=n²`，但不满足候选。分组、计数、queue 与报告同步：同题面 55→54，差异 20→21，候选级 same_statement 80→79 / same_core_different_statement 25→26。`source_provenance.json`/`source_candidate_groups.json` 版本为 0.3.1。
2. **函数方程 011 等价链修复**：`lecture24.functional.011.proof.01` 中“f(x)≡f(y) ⇔ p|f(x)+f(T)”的错误行已删除；先用 `d|(x+T)` 得到 `f(T)≡−f(x) (mod p)`，再由 `f(x)≡f(y) ⇔ p|f(y)+f(T) ⇔ p|f(y+T) ⇔ d|(y+T) ⇔ y≡x (mod d)`。同步更新 `lecture24/data/cases.json`、`342-research-batch-01.json`、`discovery/cases.json` 的 `proof_sha256`（新值 `c0c75e24f97f855192a02e14a56674b8a6c932fd4ac3c8c5e65217da3cf8ce26`）。
3. **王永喜 008 教学公式纠正**：`learning_layers.target_operations[0].operation` 由 `k^k(k−2)^{k−2}a_k²/4` 改为 `k^k a_k²/[4(k−2)^{k−2}]`。`k=4,a_k=1` 时原误写为 `16≥256`，正确式为 `16≥16`。保留原书/复导正文与两条补证。

## 三组数学补充（保留旧解，作为 AI 待复核研究）

- `discovery.algebra-four-202611.003` 新增 `review_additions`：一次差分 `g(x)=f(x+2h)−f(x)` 的初等解法及 `m` 元推广，结论 `p^{(p−1)/ord_p(m)}`；`review_additions` 中记录最低先修、方法、适用范围及报告中的 812 组高斯消元核对说明。旧群代数证明保留。
- `wang400.v1.021` 新增 `review_additions.arbitrary-length`：任意长度按模 `p` 类长的精确递推 `C(n)=1/2(1−1/H)`，其中 `D_s=1−2rC(n_s)`、`H=ΣD_s^{-1}`、最优类质量 `A_s=D_s^{-1}/H`；`n=3` 得 `2/7`，最优 `(2,3,2)/7`，均匀向量 `5/18` 非最优。`boundary` 中“不声称任意长度精确最优值已知”的旧措辞已同步修订，旧 `p^m` 闭式保留。
- `discovery.algebra100.043` 新增 `review_additions.general-b`：递推系数放宽为任意整数 `b`，`U_{k+2}=U_{k+1}+bU_k`，`t²−t−b` 仍关于 `t↦1−t` 对称；初值条件与报告中的 216 组核对说明保留。

## 合并与验收

- v2.29.0 增量：5 道研究、5 份复导、5 份发现档案、10 条四维操作；合并后 `lecture_import_trusted_proofs=190`、`lecture_discovery_records=193`、`lecture_discovery_operations=481`、`lecture_discovery_tags=502`；直接证明 lecture24 97 + lecture25 93；默认可见 206（104 + 102）。
- 保留本地 v2.27.1/v2.28.1 的 review、分类层、题源候选/相似题和 SQLite 快照；22 条 `learning_layers` 保留。
- 新增回归测试覆盖：v3.037 负样本、011 错误链不存在且指纹同步、008 正确公式、三组 review_additions 存在且旧解保留。
- 全量 `192 tests OK`；`kb.py validate --release`、`research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、wang400 分类层验证均需以本地运行结果为准。
