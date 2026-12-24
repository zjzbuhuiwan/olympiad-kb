# src/ — 统一查询程序

Python 3.10+，仅标准库。全包只读数据；不写入任何文件（构建在 `tools/`）。

```
src/olympiad_kb/
  paths.py        仓库路径常量（不依赖当前工作目录）
  store.py        只读 JSON 加载器（cases 按 index 拼装）
  problem_bank.py  题库：search-problems / get-problem / similar-problems / scope-evidence / catalog
  ratings.py       数之谜评分精确查询
  teaching.py     教学层：search / profile / get / compare / ladder / audit-db / validate
  inequality.py   115 节方法目录（v0.6 风格）+ 出处映射
  research.py     不等式研究全套（v1.5 风格 + v1.9 methods/audit）
  unified.py      跨板块统一检索（identity/教学/小节/案例/工具/增补/题库）
  validate.py     完整性校验：默认 dev，--release 加 counts+指纹
  cli.py          统一入口 dispatch
  identity.py     跨模块题目身份联查（lookup）
  coverage.py     覆盖率查询（coverage）
  version.py      __version__ = 2.2.0
```

入口有两个等价形式：

```bash
python3 kb.py --help
python3 -m olympiad_kb --help     # 需要 PYTHONPATH=src 或 pip -e 安装（不随本仓库提供打包配置）
```

环境变量：
- `OLYMPIAD_DB`：覆盖 `build/problems.sqlite` 的路径。
- `OLYMPIAD_KB_BUILD`：覆盖派生目录 `build/` 的位置（默认仓库根/build）。

模块内部沿用原工具的输出 JSON 结构；`problems` 的子命令名由 `search_problems` 改为 `search-problems`（连字符）。
