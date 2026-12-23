> v0.3 增量变更与当前统计见 [v03.md](v03.md)。以下保留 v0.2 设计基线。

# olympiad-kb v0.2 · 设计、数据与兼容性

## 1. 范围与部署

在上传的原 Skill 上增量开发。原包只有 9 个文件；包含 3,321 条数之谜评分、少量边界证据及原查询程序，不含 `problems.sqlite` 或两份原始 SQLite。保留原包全部 9 个路径；仅更新 SKILL.md 与 agents/openai.yaml，其他原始文件保持字节级不变。不修改任何外部 Agent、Prompt 或精选对话。无需联网即可查询新增子集和原评分。Python 3.10+，仅标准库，无向量库、网络服务或新数据库依赖。

解压完整包，保留 olympiad-kb 根目录；在支持 Skills 的宿主上传 ZIP 或将该目录放在其技能目录。命令行可直接运行 `python3 scripts/teaching.py validate`。原题全文/相似题/解答/范围统计仍需要用户授权提供的原合并库，或按原 build.py/prepare.py 生成后设置 OLYMPIAD_DB；新层不创建假的合并库。未在用户实际宿主执行安装测试。

## 2. 数据模型

四张小型 JSON 表，一对多关系：problem → solutions → operations；operations → knowledge；knowledge → knowledge（先修 DAG）。原题 source_id 关联评分索引、可选原数据库。原始 source、raw_score、calibrated_score、difficulty 不复制写入新表，查询时按 source_id 和 source 双键核对后返回原记录。public statement checked 只确认公开题面与题号，尚不能确认缺失的本地题面逐字一致。原包评级快照保持原值，不能当实时评分或能力数据。

| 表/文件 | 主键及关键字段 | 含义 |
|---|---|---|
| data/knowledge.json | id, domain, name, aliases, prerequisites, definition, practice, diagnostic, annotation_origin, student_evidence, review | 知识节点、教学任务与推荐先修关系（并非普适数学必要性） |
| data/problems.json | id, source_id, source, contest, domain, statement_evidence, structures, selection_reason, student_evidence | 锚点、来源定位、题意摘要、结构与选择理由 |
| data/solutions.json | id, problem_id, methods, prerequisites, proof, tradeoff, alternatives, origin, source_note, math_review, teaching_review, student_evidence | 解法与依赖、证明文本、替代解法 ID；null 表示未登记其他解法，不表示不存在 |
| data/operations.json | id, solution_id, knowledge_id, name, aliases, application_level, role, cue, action, obstacle, scaffold, dimensions, origin, review, student_evidence | 可检索的最小教学操作及四维任务分析 |

稳定 ID：知识 `A/G/N/C.*`，题目 `IMOyyyyPn`，解法 `<problem>.<method>`，操作 `op.*`。domain 为 algebra/geometry/number_theory/combinatorics。结构是题目层标签，方法与先修是解法层标签，操作、level、role 在同一操作上合取。各方法/先修字段内部使用 ID、名称及别名，结构仅用结构标签。空格 AND、竖线 OR、标准化大小写与部分连接符，有限子串匹配；不把字符串命中当语义证明。不含自动向量或全库方法索引。先修传递闭包按所选教学路径计算，不能当严格数学必要条件。

## 3. 证据与治理

- 题面：`public_statement_checked` 为本次对公开试卷/机构页面核对题号和题意。来源 URL、位置、日期逐条记录；`local_text_status=not_available` 明确没有原题库全文。摘要为本次中文概述，不是原题面转录。
- 评分：原 ratings.jsonl，查询时读取，不人工换算。旧 evidence.json、同题别名与联赛评分提示保留。
- 解法：`ai_derivation`/`ai_reconstruction`/`inherited_and_reconstructed`，非官方解答声明；`ai_self_checked_not_independent` 指本轮数学推理自检，不是人类或独立专家认证。AM–GM 路径注明对照解法；2011 P4 继承原证据但未重新检查旧解析。
- 教学标注：`ai_teaching_hypothesis`, `pending_human`, `student_evidence=none`；不推断群体掌握率，不声称真实学生体验。未来引入教师审核与真实匿名诊断时，保留证据 ID、任务、提示条件、训练样本、日期、审核者与变更记录；独立记录数学审核与教学审核，保留争议和撤销记录。

新增锚点流程：从原库筛候选→核对公开试卷及原 source_id→独立证明→对每个解法选择必要先修和关键操作→明确实际题面启发→写四维与脚手架→标注证据类型和审核状态→运行 validate 和 tests→版本化记录变化。未核对来源或未证明正确的条目暂不加入默认教学索引。不能把 AI 草稿标成教师经验。新增表应保持旧数据只读。

## 4. 查询及兼容

新入口 `teaching.py search/profile/get/compare/validate`；详见 SKILL.md。默认 search 只返回摘要、出处、评分、关键操作命中及审核状态；用 get 展开证明，compare 展开同题解法对比。按需旧 get_problem 核对全文（若原库存在）。CLI 与 Python API 原 `kb.py`、`ratings.py`、`prepare.py`、`build.py` 未修改，原环境变量、参数、输出、排序和告警保留。原 `scope_evidence` 为字面证据，不是教学层检索。无数据库时旧题面查询仍不可运行，绝不静默将锚点摘要冒充原库内容。

## 5. 当前局限与后续优先级

- 七道锚点全部为 IMO，非均衡样本；几何和数论各一题，代数三题、组合两题。档案仅 14 个，不能代表完整中学竞赛知识图谱，尚未覆盖高联、CMO、TST、IMOSL 等阶段证据。
- 未获取原 SQLite、教师评审、学生诊断样本或独立数学审核。不可验证原库题面与解法内容，不能给训练阶段常见掌握率或规则定论；暂无检索效果人工评估。
- 下一阶段优先导入授权原库，逐题核对现有锚点，增加低门槛与中阶锚点（尤其高联/CMO），再选同一方法四级应用的多题对照。加入教师双审与匿名、有提示/无提示的诊断记录；建立检索金标准和漏检、误检评价。最后考虑同义词扩充或全文索引，确有收益再引入向量检索。
