# Olympiad-KB v2.35.0 覆盖率与复核说明

2026-12-26，基于 v2.34.0。本次只提供增量补丁。所有复导均属 AI 推导，未经独立数学专家审定。建议先修、发现过程与课堂提问均为教学假设，没有学生实证。

## 统计口径

| 项目 | v2.34.0 | v2.35.0 |
|---|---:|---:|
| 讲义原有收录位置 | 342 | 342 |
| 默认可见主解（含 16 个引用位置） | 212 | 242 |
| 讲义直接复导 | 196 | 226 |
| 发现档案 | 199 | 233 |
| 发现档案对应位置 | 198 | 232 |
| 单列版本证明 | 3 | 7 |
| 讲义四维操作 | 499 | 601 |
| 跨题方法 | 27 | 31 |
| 王永喜暂存复导 | 26 | 40 |
| 王永喜四维操作 | 59 | 87 |
| 两库明确提出最低先修的记录 | 35 | 121 |

新增 48 份证明和 130 项四维操作。新增记录均有针对该解法的先修说明，另为 38 份旧档案补齐先修、核查点与课堂问题，未标注先修的记录从 190 降到 152。旧值存入 previous_v234 以供审计。研究记录按证明版本计数，覆盖率按收录位置计数。原件、收录 ID 和原有证明保持不变。

## 三批复导

1. 讲义第 06 批对应 lecture25 的 14 个待审位置。10 份可按原题使用，另 4 份限定条件如下。尚有两处原本缺失题面，不作猜补。具体来源见 research/lecture-imports/342-research-batch-06.json。
2. 第 07 批对照原始 TeX，补入《代数 100 题》第 002、008、010、011、016、017、018、027、028、030、033、049、051、055、068、070、079、081、085、088 题。批次索引保留源文件 ID、行定位和题面与证明指纹，见同目录 342-research-batch-07.json。
3. 王永喜四册新增 3、3、4、4 题，分别保留研究范围和 PDF 定位，详见 [王永喜复导笔记](v235-wang.md)。目前有 40 份直接复导、1 处等价引用、359 处待研究。均不纳入讲义主解。

| 限定版本 | 必须说明的条件 |
|---|---|
| basic-ineq.189 | 实根式要求 0 < d ≤ 1，保留讲义 a ≤ 1 条件 |
| lingyu-ineq.090 | 末项使用循环下标 |
| lingyu-ineq.091 | 输出可为有理数，每对至少存在一个有定义的整商 |
| mock-20261107.001 | 排除 G = D，交点及相关圆须存在且非退化 |

这四处原记录仍是 pending_review。须通过 proof-versions 读取对应条件。模拟卷第 3 题的原讲义明确按不同奇素因子计，本轮直接证明同时覆盖计重的另一解释，不依赖原讲义的高等数论引用。详见 [研究笔记](v235-mathematics.md)，其中还有易湃代数 099 的全部一次解分类。

## 使用与核验

在 v2.34.0 根目录执行，补丁置于上级目录。保留原始换行符，预检冲突时先核对本地基线。

```bash
git -c core.whitespace=cr-at-eol apply --check ../Olympiad-KB-v2.34.0-to-v2.35.0.patch
git -c core.whitespace=cr-at-eol apply ../Olympiad-KB-v2.34.0-to-v2.35.0.patch
python tools/build_database.py
python tools/build_ratings.py
python kb.py validate --release
python kb.py study --coverage
python kb.py lecture proof-versions mock-20261107.001
python kb.py lecture case mock-20261107.003
python kb.py study --id lecture24.algebra100.068 --full
python kb.py collection case wang400.v3.074
python wang400-classification/validate_classification.py
python -m unittest discover -s tests -v
```

study --coverage 按册或专题分别统计。pending_without_record 只计算待审且没有研究记录的位置，不包含缺题、已判伪或已单列修订版。完整档案可按 proof_ref 查询。同步检查中加入修订版本题面与证明的指纹，防止修订后仍返回过期证明。
