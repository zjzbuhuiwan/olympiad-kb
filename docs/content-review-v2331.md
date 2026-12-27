# Olympiad-KB v2.33.1（本地）：原342题批次06十题AI复导入库

日期：2026-12-25。来源：其他 agent 的 `Olympiad-KB-v2.33.0-342-research-batch-06.md`，全文归档于 [research-batch-06.md](research-batch-06.md)。本地更新，**尚未上传 GitHub**。

## 入库内容

- `lecture25` 中以下 10 题的 `pending_review` 状态改为 `reviewed_ai`，写入 AI 复导证明并绑定来源页：
  `algebra100.096`、`algebra100.097`、`basic-ineq.168`、`basic-ineq.169`、`basic-ineq.172`、`basic-ineq.182`、`basic-ineq.189`、`lingyu-ineq.077`、`lingyu-ineq.079`、`lingyu-ineq.083`。
- 新增 10 条 `discovery` 档案、20 条四维操作；复用既有原始标签，标签总数不变。
- 新增 `research/lecture-imports/342-research-batch-06.json` 结构化交付档。
- 新计数：直接证明 **200**（lecture24 97 + lecture25 103）；引用主解 16；默认可见 **216**；发现档案 **203**；四维操作 **501**；标签 **502**；跨题方法 19；新版本证明 3。
- 复导编号 `research_batch = v2.33.1-342-batch-06`；`proof_origin`、`review` 明示 AI 独立复导、非独立专家审稿；原题面、来源、`original_source` 与已有点未改。
- `docs/research-batch-06.md` 保留交付报告原文（含“本报告是待合并交付件”的原始定位）并作为本版接入来源。

## 十题与方法

| 题目 | 研究重点 | 建议层级 |
|---|---|---|
| algebra100.096 | AM–GM 差的双中心方差界；对数余项积分、最佳常数 | 教师拓展 |
| algebra100.097 | 三角形加权正弦乘积；余切等斜率、凹性切线界、加权 AM–GM | 教师拓展 |
| basic-ineq.168 | 根式→有理式逐项桥接；循环排序强迫一项降界 | 核心 |
| basic-ineq.169 | 对称中间界 9/(2q)；平方差 + 排序 + 切比雪夫 | 进阶 |
| basic-ineq.172 | 两两乘积换元；循环立方和 | 核心 |
| basic-ineq.182 | 局部四次平方差；整体反向切比雪夫 | 核心 |
| basic-ineq.189 | 条件配权柯西；`a≤1` 可删除；常数 1/2 锐 | 核心 |
| lingyu-ineq.077 | 取整分组；小数部分首尾配对与递减权 | 进阶 |
| lingyu-ineq.079 | λ 仿射端点归约；前缀平方差 | 核心 |
| lingyu-ineq.083 | 部分和乘积；`∏S_k²/x_k≥4^n n!` 与阶乘常数 | 核心 |

## 边界与核验

- 096 用对数余项积分估计，097 用正弦凹性/切线界；两者成果可靠但不是“无微积分竞赛核心”的纯初等证明。
- 复导保留以下锐性/边界：096 两点比值使常数 1/2 最佳；189 删除冗余条件 `a≤1`；077 上界为最佳上确界但不取到；079 λ 上端点 2 锐；083 整数条件可放宽到实数 `x_i≥1`，推广下界未必最优。
- 本批 10 题均为 `as_stated`；没有新增 `method_profiles`，旧证明/旧发现层保持原样。
- 来源报告称每题随机数值抽查通过（不作证明）；本轮入库未新增独立数学专家审定。

## 验收

全量测试、`kb.py validate --release`、`research_lecture.py verify`、`kb.py lecture verify`、`kb.py collection verify`、wang400 分类层验证均须通过；本地包版本为 v2.33.1。
