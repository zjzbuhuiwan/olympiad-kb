# knowledge/ — 通用数学知识体系

`nodes.json`：35 个跨专题共享的数学知识节点（stable id：`A.*` 代数、`G.*` 几何、`N.*` 数论、`C.*` 组合）。

每个节点：

| 字段 | 含义 |
|---|---|
| `id`, `name`, `aliases[]` | 稳定 ID、名称、别名 |
| `domain` | algebra / geometry / number_theory / combinatorics |
| `definition`, `practice`, `diagnostic` | 定义、可做的操作、诊断问题 |
| `prerequisites[]` | 教学意义上的先修知识节点 id（不是严格数学必要条件） |
| `related[]` | 相关但非先修的节点 |
| `operation_evidence_ids[]` | 直接支撑该节点的教学操作 id |
| `coverage_status` | 覆盖状态（来自 v0.5 建设） |
| `annotation_origin`, `student_evidence`, `review` | 证据层级：AI 教学假设 / 无学生证据 / 待人工审核 |

先修/相关关系是**教学假设**，不要当作课程大纲或必要性证明。节点不是从课程树出发强造的，而是从真实问题与解法中抽取的（见 docs/archive/v06/knowledge-map.md 与 v05.md）。

教学操作/题目/解法在 `pedagogy/`；不等式专题的方法目录在 `research/algebra/inequalities/catalog/`。
节点里的 `operation_evidence_ids` 指向 `pedagogy/operations.json`。
