# Olympiad-KB v2.17.0 评审响应：标签可复用性、合并与调用链

日期：2026-12-25（Asia/Shanghai）  
依据：用户提供的 **v2.14.0 独立评审**（重点：数学发现层标签 87.3% 仅用一次、同义标签未合并、研究层未接入统一检索等）。本版在 v2.16.0 工作树上实施，不新增发现档案数量，重点做标签治理与研究资产可调用性。

## 一、标签治理：原始 464 → canonical 371，主题层 16

### 1. 原样保留 raw，另建两层（不做破坏性替换）

每条 discovery record 的 `tags`（464 个原始标签、585 次标注）**完全保留**；新增：

- `canonical_tags`：合并同义/近义词后的受控检索词；
- `tag_themes`：更粗的主题层（16 个主题），用于跨题发现与检索。

新增文件：`taxonomy.json`（节点、kind、theme、aliases、raw→canonical 映射、统计、query_aliases）、`canonical-tag-index.json`、`tag-theme-index.json`。

### 2. 合并结果（v2.16 → v2.17）

| 指标 | 原始 tags | canonical | 
|---|---:|---:|
| 唯一标签 | 464 | **371** |
| 仅出现 1 次的标签 | 404 (87.1%) | **320 (86.3%)** |
| 标注总数 | 585 | 573（同记录内去重） |
| 属于复用标签的标注数 | 181 (30.9%) | **253 (44.2%)** |

- 建立 **23 个合并节点**，吸收 **119 个原始标签**，净减少 93 个重复/变体标签。
- 典型合并：`柯西/分式柯西/加权柯西/两次柯西 → 柯西不等式`（18 条记录）；`AM–GM/加权AM–GM/双重AM–GM/严格AM–GM → AM–GM`（14）；`等号/等号条件/等号判别/取等/边界等号/端点取等/… → 等号条件`（25）；`平方差/平方余量/平方因子/完全平方/配方/… → 平方结构与配方`（21）。
- 没有强行合并的 345 个 `specific` 叶节点保留；**不把“等号反推/等号配权/等号因子”这类发现操作强行并入等号义务标签**（这些仍是独立原标签/specific）。

### 3. 主题层（broader 复用）

16 个主题覆盖全部 371 个 canonical（`themed_tags=371`），每个主题覆盖 **14–53 条记录**：

| 主题 | 记录数 | | 主题 | 记录数 |
|---|---:|---|---|---:|
| 等号与最优性 | 41 | | 不等式与比较 | 37 |
| 对称、排序与凸性 | 23 | | 换元、归一化与平移 | 25 |
| 代数恒等式与平方结构 | 53 | | 函数、迭代与值域 | 29 |
| 多项式、根与单位根 | 33 | | 数论与整除 | 25 |
| 组合、计数与极值 | 30 | | 线性代数与内积 | 16 |
| 复数与几何 | 14 | | 生成函数、级数与积分 | 26 |
| 归纳、递推与离散 | 18 | | 反证、构造与存在性 | 19 |
| 局部放缩与比较 | 30 | | 参数、边界与严格性 | 21 |

总计 440 条 record–theme 关联，平均每条档案 3.33 个主题。主题是 AI 提出的分类（`status=AI-proposed ... not independently reviewed`），未声称专家审核。

### 4. 标签查询接口

`tools/research_lecture.py verify` 现在校验 canonical_tags/tag_themes、taxonomy raw 覆盖、canonical-theme 索引一致性；CLI 新增：

- `python tools/research_lecture.py tag-info 分式柯西` → canonical=柯西不等式，node 的 kind/theme/aliases、记录列表；
- `python tools/research_lecture.py tag 分式柯西` → 返回整个 canonical 簇的记录；
- `python tools/research_lecture.py theme 代数恒等式与平方结构` → 该主题下记录摘要；
- `python tools/research_lecture.py taxonomy` → 16 主题 + stats。

## 二、同时补齐的评审 P0

1. **根目录 SKILL 与正式 skill 不同步**：把 `skills/olympiad-kb/SKILL.md` 同步为根 `SKILL.md`；`tools/build_release.py` 现在总是从规范 skill 写 zip 根入口（不再使用旧的根文件内容）。新增一致性测试。
2. **proof-versions 漏掉 37/42 修订版**：`lecture.proof_versions()` 现在同时读取 `lecture25/data/variants.json`；`algebra100.042/037` 的 `statement_versions` 与 `attached_proofs` 分别出现 `corrected_theorem` / `corrected_non_strict`，并带 variant、proof_sha256。原有 `lecture24.functional.026` exp2 行为保留。
3. **统一检索不包含 discovery**：`unified.search` 新增 `discovery_records`、`discovery_methods`、`discovery_tags`。示例实测：`search 离散消去证书 --limit 2` → discovery_methods.total=1（有限差分与离散消去证书）；`search 共同辅助变量 --limit 2` → discovery_records.total=1（经 taxonomy query_aliases→共同辅助值）；`search 柯西` → records 21。
4. **文本质量清理（v2.14 评审 6.1–6.4）**：
   - `lecture24.functional.038` 的 boundary/transfer/exploration 已改正：仅存在二周期点不足以排除平方根（四循环 f=(1 2 3 4) 的平方为两个二字循环）；补入“偶数长度循环出现次数为偶数”的有限置换平方根判据；
   - `lecture24.algebra100.073` 清理 `We just state …？` 草稿，改为由 A、B 正且求和项≤0 直接推端点系数正；
   - `lecture24.polynomial.054` 的 3 处 U+0008 控制字符恢复为 `\bar`；新增全数据控制字符/草稿句扫描测试。

## 三、验证

- `kb.py validate --release` → **ok**（version 2.17.0；manifest 509 文件指纹）。
- `python tools/research_lecture.py verify` → **ok**（132 records / 341 ops / 464 raw tags / 13 methods / 3 version proofs；新增 taxonomy 校验通过）。
- 全量测试 **97 项通过**（原 88 + v2.17 的 8 项）。
- 现有内容计数未变：132 发现档案、341 四维操作、36 核心方法、108 类型化方法关系。
- 本地 offline 包：`dist/Olympiad-KB-v2.17.0-offline.zip`。

## 四、边界

-标签合并与主题映射是 AI 提出的受控词表，**不是独立专家审定的本体**；`kind` 中 345 个叶节点保留 `specific`，未伪称都已分类。建议下一轮由人工审核合并组（尤其是“等号条件/平方结构/Gram矩阵与正定核”边界）。
- 各主题边界有交叉（同一记录可属于多个主题），这是有意保留多维检索；不可当作互斥分类统计。
- 外部来源授权、独立数学审稿、学生实证仍缺；本版未重新联网核验来源授权。
