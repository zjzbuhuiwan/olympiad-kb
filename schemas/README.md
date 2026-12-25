# schemas/ — 数据格式规范

JSON Schema（draft 2020-12）描述 v2.0 各数据集的最小合同：
`required` 只列**所有记录共有**的字段，`additionalProperties` 允许扩展，嵌套结构只声明类型（不锁死）。

| schema | 对应数据 |
|---|---|
| `manifest.schema.json` | 根目录 `manifest.json`（版本/计数/指纹） |
| `sources-manifest.schema.json` | `sources/manifest.json`（原始资料清单） |
| `knowledge-node.schema.json` | `knowledge/nodes.json` |
| `pedagogy-problem.schema.json` | `pedagogy/problems.json` |
| `pedagogy-solution.schema.json` | `pedagogy/solutions.json` |
| `pedagogy-operation.schema.json` | `pedagogy/operations.json` |
| `inequality-section.schema.json` | `research/algebra/inequalities/catalog/sections.json`（合并后） |
| `research-case.schema.json` | `research/algebra/inequalities/cases/<id>.json` |
| `research-profile.schema.json` | `.../profiles.json` |
| `research-supplement.schema.json` | `.../supplements.json` |
| `lecture-discovery.schema.json` | `research/lecture-imports/discovery/cases.json`（v2.11+，每份研究档案） |
| `lecture-import-case.schema.json` | `research/lecture-imports/lecture*/data/cases.json`（两种导入 case 的并集最小合同） |
| `lecture-import-issue.schema.json` | `research/lecture-imports/lecture*/data/issues.json` |

字段的语义与证据状态说明见 `docs/architecture.md`。语义完整性由 `python3 kb.py validate` 检查（引用、唯一 ID、指纹、计数）。
