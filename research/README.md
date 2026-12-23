# research/ — 专题研究

每个数学板块一个目录；每个专题内部使用相同的结构：

```
research/<domain>/<topic>/
  README.md
  catalog/       来源方法目录（按小节）
  cases/         一题一文件的研究案例（<稳定 id>.json）
  profiles.json  跨题研究专题
  supplements.json
  crosswalk/     出处标签与题目链接
  reviews/       审核、勘误、来源订正、证明依赖试点
  history/       历史索引候选（未核验）
```

当前已建设：

- [algebra/inequalities/](algebra/inequalities/README.md) — 代数不等式（152 案；来自 v1.5）

尚未建设（保留位置，等待对应专题研究；不要在未研究前伪造数据）：

- `algebra/polynomials/` 多项式
- `algebra/functional-equations/` 函数方程
- `algebra/sequences/` 数列
- `number-theory/` 数论
- `geometry/` 几何
- `combinatorics/graph-theory/` 图论
- `combinatorics/operations/` 组合操作
- `combinatorics/counting/` 组合计数
- `combinatorics/sets/` 集合

新专题的准入、证据与审核要求见根目录 `AGENTS.md` 与 `docs/architecture.md`。
目前只有 algebra/inequalities 有数据；其它方向的参考 PDF 已在 `sources/literature/`。
