# tools/ — 构建与维护工具

| 脚本 | 作用 | 输出 |
|---|---|---|
| `build_database.py` | 从 `sources/databases/{aops,shuzhimi}.db` 重建合并只读快照 | `build/problems.sqlite`（22,798 行） |
| `build_ratings.py` | 从数之谜原始 DB 重建评分索引 | `build/ratings.jsonl`（3,321 条） |
| `update_manifest.py` | 重算 `manifest.json`：counts + 全文件 sha256 | `manifest.json` |
| `build_identity.py` | 生成跨模块题目身份索引（教学 source_id / 研究 database_links） | `identity/problems.json` |
| `build_coverage.py` | 逐节研究覆盖率（含缺口/独立审核/学生实证=0） | `research/algebra/inequalities/coverage.json`、`docs/coverage.md` |
| `build_release.py` | 生成离线 Skill zip、SQLite 快照、SHA256SUMS | `dist/`（不入库） |

`build/` 是派生物、已 gitignore，**不要提交**。

```bash
python3 tools/build_database.py
python3 tools/build_ratings.py
python3 tools/build_identity.py
python3 tools/build_coverage.py
python3 tools/update_manifest.py
python3 kb.py validate --release
```

`update_manifest.py` 排除 `manifest.json` 自身、`build/`、`__pycache__/`、`.git/`。
改了仓库内**任何**文件（数据、代码、文档、schemas）后都请重新运行它，再运行 `validate`。
