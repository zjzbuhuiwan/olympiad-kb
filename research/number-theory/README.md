# 数论

第一本来源为罗炜译《数论：概念和问题》。见 [全书结构与解析示范](../../docs/titu-261.md)。

- [版本及目录](titu/book.json) 以 PDF 指纹固定扫描版本。纸页加 14 是从 1 起算的 PDF 页。
- [题位](titu/positions.jsonl) 每行一个书内位置。id 中 e 表示例，q 表示实战。title 是 AI 检索短语。section 为正文归属，实战题按书中分组回指正文节。question 中每段是纸页、上界、下界。answer_start 是纸页和解答起点。纵坐标从上向下按页高万分比记录。
- [节次提问](titu/guide.json) 和 [重讲关系](titu/links.json) 是备课建议，不能充当学生实证。候选变式的 keep_together 供构造留出集时参考，不自动改动已有试卷或评测。
- [案例目录](titu/cases/) 每份指向一个题位，保留证据状态。若干题位可关联同一命题。书中同题的复导分别保留其先修路径。未做全库身份合并。

原扫描本由使用者本地提供。索引中没有扫描图、学生数据或导入评分。

## 第一章

[逐题路径](titu/chapter1.json) 中 nodes 以题位为键，parents 指向更早的题或 anchors 中的书内工具。reference_printed 为明引所在纸页。inherited 与 new_step 是对整组来源的综合判断。order 为初评时的展示序号。三人原分、均值与极差只存这里，未并入评分库。见 [使用示例、判读与校勘](../../docs/titu-262.md)。

[第一章对库索引](titu/bank1.json) 以 position 和 source_id 为联合键。来源、题面指纹、关系、标签与考试排除状态可用 titu verify 校验。只有可比的已评分同题保留 raw_score。见 [逐项说明](../../docs/titu-263.md)。

[第二批初评](titu/estimates64.json) 与 [新增对库索引](titu/bank64.json) 按 position 连接。第二章全部题位与第三至六章定向抽样须分开解释。实战 5.18 仅对库。与第一章 bank1.json 合并后，对任一 source_id 只要有一条 exam_excluded 为真即禁用，不能让变式记录覆盖同题。见 [比较说明](../../docs/titu-264.md)。
