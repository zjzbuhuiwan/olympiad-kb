# Olympiad-KB v2.5 讲义导入候选包
本包为独立增量，未覆盖 v2.4/v2.3；使用 Python 3 标准库，无网络依赖。
```
python kb.py stats
python kb.py verify
python kb.py list
python kb.py search 柯西
python kb.py list --series yipai-algebra --research
python kb.py case algebra100.038 --research
python kb.py review
python kb.py variants
```
SQLite 默认可信视图为 `trusted_cases`。`cases.record_json` 含定位文本和状态，`sources/` 是原件，`text/` 是页级提取索引（不是规范公式库）。`variants` 仅记录候选修订线索。正式合并须遵循 IMPORT_POLICY.md。
