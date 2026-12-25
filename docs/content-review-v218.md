# Olympiad-KB v2.18.0（本地 Stage 1）：723 条数学操作的受控类型与先修归一

日期：2026-12-25（Asia/Shanghai）  
依据 v2.14 评审的分层标签路线：**Stage 1 = 整理已有 723 条核心不等式数学操作的类型和同义词**。本阶段只在本地推进，与 v2.19 Stage 2 合并为一个最终 GitHub 发布（v2.19.0）；不单独为 v2.18 打 tag。

## 一、不改历史 case 文件，新增 operation-level overlay

723 条 operation 分散在 246 个 core case 中。为保护历史数学资产、不改写原 case 文件，新增以 operation id 为键的 overlay：

- `research/algebra/inequalities/operation-taxonomy.json`：22 个受控操作类型（id、主题、关键词依据、说明、操作数、统计）；
- `research/algebra/inequalities/operation-tags.json`：每条 operation 的 `primary_type`、`operation_types`、`operation_themes`、`prerequisites_canonical`；
- `operation-type-index.json`：类型 → operation ids；
- `operation-theme-index.json`：主题 → operation ids（复用 v2.17 的 16 个主题）。

原 `cases/*.json` 的 operation 文本与证明未改；这些索引是附加层。

## 二、覆盖与分布

- 723 / 723 条 operation 均被分入受控类型（`other_operations` = 0）。
- 22 个类型；1585 条类型标注（平均每条 2.19 个类型，多标签保留一个操作同时涉及的机制）。
- 主要类型（可多选）：放缩与估计 220、因式分解与展开 138、端点与极值 124、形式与结构 93、参数与条件 92、几何与三角 76、凸性与单调 75、数论与整除 71、配方与平方结构 70、反证与构造 66、计数与双计数 65、分母与分式 65、多项式与根 59、补项与配权 56、换元与归一化 54、求和与换序 49、归纳与递推 49、排序与重排 45、消元与降维 41、内积与向量 35、求导与积分 21、赋值与代入 21。
- primary type 前5：因式分解与展开 119、放缩与估计 109、端点与极值 76、配方与平方结构 66、补项与配权 56。

## 三、先修标签的轻量归一

723 条 operation 有 1184 个 prerequisite 标注，540 个不同原始前置词；归一后 513 个 canonical（合并 27 个；不改 raw prerequisites）。例子：

- `AM-GM` → `AM–GM`（与已有 36 次 `AM–GM` 合并，共64）
- `双重计数` → `双计数`
- `Abel变换`/`Abel` → `Abel分部求和`
- `强归纳` → `归纳`
- `基本对称多项式`/`基本对称量` → `基本对称式`
- `多项式因式分解` → `因式分解`
- `分式通分` → `通分`
- `几何级数` → `等比数列`
- `线性和` → `线性求和`
- `和角`/`倍角`/`三角恒等式` → `三角恒等式`
- `韦达` → `韦达定理`
- 此外，对 v2.17 discovery raw_to_canonical 中已有的69个词直接复用（如 柯西→柯西不等式）。

`prerequisite_canonical` 是轻量同义归一，不是声称它们都是同一个数学概念；带“context-specific”的项（如 `Jensen`）保留原词。

## 四、验证

- 新增 `tests/test_v218_ops_crosslinks.py` 的 Stage 1 测试（后续与 Stage 2 测试同文件）：723 typed、22 types、索引为精确投影、prereq 540→513、示例标签。
- 本地运行全部 v2.18 新测试通过；全量最终数字见 v2.19 报告。

## 五、边界

- 类型是关键词+四维文本的 AI 归纳，`status=AI-proposed ... not independently reviewed`；多标签是候选，不是专家共识。
- primary_type 仅用于展示/排序，不表示唯一归属。
- 操作类型关键词表保存在 taxonomy 中，可回审计；未来应由人工审核并允许拆分/合并。
