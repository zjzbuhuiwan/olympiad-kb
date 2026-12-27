# Olympiad-KB v2.34.0 研究与交接说明

2026-12-26 · 基线 v2.33.0 · a8369978bd2d1c252c81173513116fe8efd17a58

本轮保留原始资料和既有 ID，在 742 个讲义及题集收录位置上继续研究。全部新增证明为 AI 推导，尚未通过独立专家审稿。课堂设计和最低先修属于教学建议，无学生实证。题库的 22,798 行、讲义收录位置、主证明与研究档案采用不同口径。

## 增量

| 项目 | v2.33.0 | v2.34.0 | 变化 |
|---|---:|---:|---:|
| 讲义直接复导 | 190 | 196 | +6 |
| 默认可见讲义主解，含 16 条引用 | 206 | 212 | +6 |
| 讲义发现档案 | 193 | 199 | +6 |
| 讲义四维操作 | 481 | 499 | +18 |
| 讲义跨题方法 | 19 | 27 | +8 |
| 王永喜暂存复导 | 18 | 26 | +8 |
| 王永喜四维操作 | 43 | 59 | +16 |
| 有教学分层的研究记录，两库合计 | 40 | 73 | +33 |
| 明确提出最低先修的研究记录 | 2 | 35 | +33 |
| 三条主线的深度研究条目 | 12 | 15 | +3 |

新增 14 份证明分别对应 14 个原有位置，没有新增原始题号。199 份讲义发现档案对应 198 个位置，同一题的不同题面版本须保留。王永喜另有 1 个等价引用位置和 373 个待研究位置。暂存研究不计入 212 条讲义主解。补写的 19 份教学档案覆盖既有的 38 条操作，复用了旧记录，不计作新增操作。

## 优先复审的数学结论

1. **复数 010。** 补完任意项数下的推广。零和复数的目标 $\sum|z_j^3-1|$ 的最小值恰为项数除以 3 的余数。余数为 2 时，全部极值构型由若干组三次单位根和一对 $a,-a$ 组成，$a^3\in[-1,1]$ 为实数。原题 2023 项仍为 1。复审重点是活动点上的二阶变分和最近单位根的扇形估计。见 [教学补证第 2 节](v234-teaching.md)。
2. **凌禹 084、088。** 前者得到固定 $n\ge2$ 的精确阈值 $(n/(n-1))^{n-1}$ 及临界等号。后者研究所有维数共用的 $c=\lambda/n$，给出唯一的四次多项式极小值判据和 $1.3630<c_*<1.3631$ 的有理数夹逼。固定维数的最佳比例另需研究。详见 [教学笔记](v234-teaching.md) 和 [讲义复导](v234-lecture.md)。
3. **王永喜 021。** [续篇 05](deep-research-followup-05.md) 用倒数变换和严格凹性证明所有网格角点的斜率跳跃在细分极限中保留。比例周期延拓的接缝也有跳跃。该文还给出有限域退化循环的两行秩公式与奇素数幂下 Legendre 基变换的核大小。标准库实现见 src/olympiad_kb/followup05.py。素数参数由调用者给定。
4. **其余新增复导。** 讲义批次 05 含代数 096、097，基础不等式 168、172，凌禹 079、088。基础 168 的循环分式和上确界为 $33/4$，正变量下不达到。王永喜联赛一新增 022、024、028、038、045、062、069、087，逐题来源页码与推广见 [王永喜笔记](v234-wang.md)。

## 使用

在解压后的项目根目录运行，Python 3.10 及以上，标准库即可。首次需要原题库联合检索时先运行两个构建命令。study 和 collection 直接读取归档，不依赖派生数据库。

```bash
python tools/build_database.py
python tools/build_ratings.py
python kb.py study --followups
python kb.py study --id complex-poly-l6.010 --full
python kb.py study --id lecture24.functional.026
python kb.py study --prerequisite 均值不等式
python kb.py collection filter --tag 对称 --tag 分式 --research no
python kb.py collection filter --source-id 加试:418 --verdict same_statement
python kb.py collection case wang400.v1.069
```

study 检索 225 份讲义及暂存研究记录，支持精确 ID、关键词、最低先修和研究范围。用 --full 查看关联的证明编号、操作、教学层和扩展文档。默认不展开证明。字段 prerequisite_status 为 unknown 时表示没有明确标注，不能推断零门槛。尚有 190 份记录处于这一状态。

collection filter 重复传入 --tag 时取交集。题源反查覆盖 400 道题的 2,000 个候选配对，其中含已排除项。verdict 是单个配对的评估，source_status 是整个收录位置的状态。相似度不代表难度或确证出处。--research no 还会包含等价引用的 1 题。

独立 SQLite 快照新增 study_profiles 和 wang400_classification 表。前者的 scope 区分 lecture_discovery 与 research_only，后者以 occurrence_id 关联王永喜的标签、出处筛查、跨库关系和问题登记。完整数学备忘录、PDF 和程序在离线包内。批次 05 只存索引及证明指纹，避免重复存储证明。

## 复现验收

```bash
python kb.py validate --release
python kb.py lecture verify
python kb.py collection verify
python tools/research_lecture.py verify
python wang400-classification/validate_classification.py
python -m unittest discover -s tests -v
```

维护者更新发现档案后，先运行 python tools/build_discovery_indexes.py 重建三个倒排索引和统计，再运行 python tools/update_manifest.py 更新发布指纹。数学计算核验包含 6,624 个循环线性系统的直接消元、小模数的核穷举、角点增量比的精确有理数检验、凌禹 088 的 500 维反例及复数 010 的方向导数与格点检查。有限计算仅用于校验推导。

## 下一批工作

先复核复杂证明的取等和参数边界。讲义 25 仍有 14 个 pending_review，另有 2 个 missing_statement，须分开处理。王永喜下一批可从同时具备题源候选、同机制对照题和清晰题面的记录中挑选。保留待审队列，避免按相似度将题源自动晋升。
