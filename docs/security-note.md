# 关于旧 v0.6 归档的说明

## 事实

- 旧公开文件 `olympiad-kb-v06.7z` 的**压缩包根目录**中有一个与知识库无关的文件：
  `operator_lecture05_final.pdf`（363,215 字节），位于 `olympiad-kb/` 题库文件夹之外。
- 该文件不是 Olympiad-KB 的一部分，也没有出现在 `sources/` 的预期资料清单里。
- 同一问题也存在于 v0.6 的 ZIP 归档（`olympiad-kb-v06.zip`）中。它来自用户本地的算子理论讲义草稿。

## v2.0 已做的处理

1. v2.0 提交把**主分支上的所有旧交付压缩包与旧目录**移除：
   `olympiad-kb-v06.7z`、`olympiad-kb-v1.5-skill.zip`、`olympiad-kb-v1.2-skill.zip`、
   `olympiad-kb-v1.0-research-skill.zip`、`olympiad-kb-v1.0-research/`。
2. 新的 `sources/` 只收纳知识库的 2 个数据库、7 份来源 PDF 与来源目录；
   `manifest.json` 的 `files` 指纹只覆盖 v2.0 仓库当前文件。
3. 新仓库中没有任何 `operator_*.pdf` 文件。

## 尚未解决 / 需要决定

- **Git 历史里的旧 blob 仍然存在。** v2.0 的提交是建立在旧 `main` 之上的普通提交；
  `archive/pre-v2.0` 标签（以及旧提交的 SHA）仍能检出那个 7z，进而解出 `operator_lecture05_final.pdf`。
  GitHub 的旧提交、缓存视图、可能的 fork 都可能还看得到它。**从 main 删除并不等于从历史中抹去。**
- 如果这份讲义不打算公开，可以选择：
  1. 使用 git 历史重写工具（如 `git filter-repo`）删除该 blob，然后 force-push，并联系 GitHub 支持清理缓存/旧对象；或
  2. 更彻底地重建仓库历史（new orphan commit 取消所有旧祖先）并移除旧 tag / 依赖它的一切引用；
  3. 同时检查是否还有本地副本、其他分支或 fork。
- 在此之前，如果讲义仍敏感，建议不要在公开说明中继续扩散文件名/内容；可先将仓库转为私有或限制访问，再安排清理。
- 反过来，如果这份讲义本来就打算公开，可以忽略本条；但 v2.0 仍按「与知识库无关的文件不进 sources」处理。

## 复查

```bash
# 当前 main 的文件树里不应出现 operator 字样
git ls-tree -r --name-only HEAD | grep -i operator   # 应无输出
# 历史标签里仍可见（预期）
git ls-tree -r --name-only archive/pre-v2.0 | head
```
