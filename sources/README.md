# sources/ — 原始资料（只读）

本目录保存知识库的原始来源，**全库只保留一份**。原始资料不做人工改写；
它的版本与指纹（sha256）记录在同目录的 `manifest.json` 中。

```
sources/
  manifest.json          原始资料清单（databases[] + literature[]，含 sha256 / bytes）
  databases/aops.db      AoPS 原始题库（19,477 条，无评分）
  databases/shuzhimi.db  数之谜原始题库（3,321 条，含七分制评分）
  literature/            7 份 PDF：6 份《数竞史学》相关 + 《目录（数竞题史）》
  catalog/source_catalog.json  文献的领域/角色/页数等元数据
```

## 约定

- `sources/manifest.json` 是原始资料版本的权威清单。sha256 不符即视为不同版本；
  替换来源必须新增版本并同步更新清单与根目录 `manifest.json`。
- 派生数据（合并 SQLite、评分索引）**不在**这里，而是由 `tools/` 生成到 `build/`。
- 原始数据库的 `bank` 值为 `aops` / `数之谜`；AoPS 无评分，不得跨库借分。
- 数据可能包含未审核的题面与解答；引用前请按 docs/architecture.md 的「证据层级」核对。
- 不要把与知识库无关的文件（例如个人讲义）放进这里或仓库任何位置。

## 重建

```bash
python3 tools/build_database.py   # -> build/problems.sqlite（22,798 条）
python3 tools/build_ratings.py    # -> build/ratings.jsonl（3,321 条）
```
