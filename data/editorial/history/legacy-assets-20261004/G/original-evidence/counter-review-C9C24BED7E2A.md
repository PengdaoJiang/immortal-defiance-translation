# G 活动消费者退役：独立技术 C

2026-10-04。结论：**modify；采用本 C 窄修正后可交主任务 A。P 原包不可原样合入。** 本稿及候选不是 accepted，不构成 M2/M3 或英文命名接受；没有正式 merge、build、receipt 或 gate 写入。

P 真实 task_id：`01a10475-fe6a-7631-a421-a2630f4dc19d`。本 C 真实 task_id：`01a10499-5c6f-7fd1-b33a-60d134002101`，来自本 job 的 `thread.started`。没有使用 owner/环境继承 ID，没有派辅助。已读根 AGENTS，使用宿主摘入的当前入口，未展开入口历史。

## 锁与受审范围

完整读 P handoff、代码差分和两份测试，核对四份 P 包内锁、G 原文学/资产 C 全文及正式 G 裁定。锁清单见 [input-locks.json](evidence/input-locks.json)。其中 P handoff 为 `72AF0CDFE9186A5599B90BA3640D71713C0A86F4EE132D6CD76297EB380A9F67`，P pipeline 为 `896C88E934C53438C7CB6B57BF59931FA8B200DBF959AD324414B928961496BF`，原 G C 为 `D771A33084E70B3338E8F9C4A7137361724BD1F6F713060FFF2BC38EB95788DC`，均匹配。

8A68…6951 是 P 的基线，已从其已完成 stdout 的初始复制命令及实际哈希输出追证，并核 P `thread.started`，见 [producer-baseline-attestation.json](evidence/producer-baseline-attestation.json)。未找到独立完整 8A 字节副本，未把重构文本冒充该锁。进入本 job 时主线 8D79…E54 与提示匹配，随后宿主受控合入原 A 运行身份与 F2 五处计数清退，观测主线变为 `FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B`。本 C 在该锁的 job 内副本上移植 G，最终候选为 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。

只交 [g-only.patch](g-only.patch)／[g-edits.json](g-edits.json) 的窄 G 差分；全文件候选仅供复测，不可覆盖主线。AST 与字节重放核对见 [delta-audit.json](evidence/delta-audit.json)：并行 E、可读继承、新 ID 绑定、原 A runtime、core 七差分 fingerprint 入口及 F2 删除均保留。共享 `validate_nomenclature` 除 seed 循环外与上述主线一致；`m2_recovery_successor.py` 未修改。

## 必须修正的实际缺陷

P 删除了 fingerprint 的直接三路径和 schema 两表，却仍在 `build_input_fingerprint` 的两处间接入口消费它们：gate 的历史 `artifact_locks` 可再次追加三路径；递归兼容／manifest 证据遍历也可重新加入并读取旧 `corpus-manifest.json`。因此改变退役文件字节仍会改变当前 fingerprint。P 原测试把 `load_json` 一概 mock 为 `{}`，遮住了此缺陷。

C 在该函数内定义只含当前 `TERMBASE_DIR` 下三文件的解析后路径集合，在递归读取前及最终摘要读取前排除它们。仍哈希 gate/兼容记录本身及其他证据，五表每一表的字节变化仍改变指纹；未泛化为跳过全部历史锁、manifest、候选或其他目录的同名文件。

两条可执行回归分别保留 gate 锁和真实递归 evidence 结构，改变／移除三退役文件，断言其不再影响指纹；随后分别改变五表和证据文档，断言仍失效。相同最终 14 项 C 测试在原 P 上恰有上述两项失败，在修正候选上全过。原失败记录保留，未改成通过。

## 保住的执行边界

| 边界 | 判断及实际验证 |
| --- | --- |
| 旧三文件 | 当前 schema、计数、候选英文相等约束、报告统计、M3 subject、必需锁及新 M3 写包依赖均退出；正式旧字节不删不改。报告为 `retired-not-revalidated`，不报 0 条通过或历史已重验。 |
| 五表 QA | 五表字段／表头／ID 唯一／category/status、alias/variant/relation 外键、时间及中文锚检查保留。合成五表先全绿，再逐一注入空必填、重复 ID、非法类别、坏 owner 和坏锚，实际拒绝；既有真实数据外键、时间及锚测试继续通过。 |
| M2 seed | 仅 `external_route and v2_english_history` 读 entities/terms。实际执行五种布尔情形，观测表加载调用；其余路径仍读五表。未把 M3 缩成两表。 |
| M3 subject 与锁 | 当前 owner 整行、alias 英文/notes、variant、relation 及必要字段保留。英语输出、owner、notes 的变化改变 subject；现有 artifact validator 实际拒绝过期 input/output subject，M2 snapshot 锁保持。 |
| 独立前置与身份 | 当前 M1 或 M2 未接受时实际抛出拒绝。三角色缺任一、P/C、P/A 或 C/A task_id 任一重复均实际拒绝；未用字符串恰同旧英语或历史 approved 替代新链。 |
| 全 active 覆盖 | 实际 `validate_nomenclature` 对缺 active item 的 M3 dossier 报明确 missing。装配函数对缺／多声明批次、额外 receipt、覆盖计数不足及中文投影漂移均拒绝，正式模拟目录字节不变。 |
| 原子装配 | 运行真实 `assemble_m3_naming_system` 和真实 `_atomic_replace_file_set`，候选不含三退役文件仍能形成五表完整包；写后检查观察到全部新表，故意使其失败后整包恢复旧字节，临时 receipt 清理。此事务夹具 mock 了前置文学/receipt 校验结果，验证的是编排与回滚，不伪称完成真实 M3 文学接受；前置校验另有独立执行测试。 |

原 M4 style-freeze 对旧 manifest 的历史引用及旧 gate 锁原字节保留，未延伸至 M4 或复活旧 M3。通用锁诊断仍可显示历史条目的匹配状态；它们不再进入本次当前 fingerprint 或新 M3 必需路径。

## 三项 deliverables 的有限后继

父锁 `M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json` 为 `2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7`；现 milestones 为 `02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E`。

交 [milestones-G-only.json](candidate/milestones-G-only.json)，只移除 M3 deliverables 的 corpus-manifest、candidates、candidate-links 三行，其他字节含 CRLF 保留，后锁 `431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72`。标准 milestone contract 通过，删除任一 M1/M2 前置的反例被拒绝。

**此数据候选不可直接落地。** 对当前父兼容器作只读字节 overlay，真实运行得到 `legacy asset live target differs from the exact reviewed successor: data/editorial/milestones.json`。P 只提出了后继接口，尚无可供本 C 反审的后继消费者实现；本 C 不把自己生产的新兼容器自签为已独立审核。故按短任务允许边界，先交其余代码，另交 [milestone-interface.json](milestone-interface.json) 的精确三项操作及父锁接口，后继需独立技术 P/C 与根 A。不得扩旧七差分、刷新旧 M0 gate、使旧 P 签未来包或加文学接受层；该技术剩余不应阻断无关 M2 文学批次。

## 验证与实际限制

- 原 P 包本 job 副本：27 项通过；最终修正候选上的同组 27 项回归通过。
- 最终 C 测试：14 项通过；同一文件在原 P 上 12 通过／2 失败，失败仅为上述两条 fingerprint 路径。日志见 [原 P 反例](evidence/counter-tests-original-final.txt)、[修正后](evidence/counter-tests-final.txt)、[候选回归](evidence/candidate-producer-regression.txt)。五表字段/ID及角色对子另含子情形，未把它们冒计为方法数。
- 8 份 Python 源文件内存编译通过；26 个上下文差分精确重放得到最终代码哈希。没有用测试通过冒充文学接受。
- [只读实表检查](evidence/read-only-checks.json)：源锁不变、定本 D758；2283 receipts valid；M0 现行七差分兼容 valid、M1 中文校验 valid 且 complete_for_translation。五表 foundation_valid=true，但 overall valid=false，唯一错误仍是 `entities.tsv:349` 的“夜无忧”不在 SU-000899 当前锚。未删除或降低校验，交根按已有 813 身份裁定消费，不再研究身份或改文学。
- 只读检查前后逐文件核同底本、patch、gate、receipt、M2/M3 snapshot、milestones 及八份 termbase 文件；正式三历史文件原字节相同。本 job 未运行正式标准 build/doctor/merge，落地后的标准复验仍由根执行。
- 曾因 unittest 自动收集了被直接 import 的整类旧测试，产生 106 项的夹具运行失败；其多数依赖未装入隔离目录的 issues/旧证据，另有本 C 合成类别拼写错误。已改用模块引用限定 14 项并修正夹具类别，保留 [该次日志](evidence/test-harness-discovery-failure.txt)，不作为项目缺陷或通过证据。

交付由 `freeze-manifest.json` 和 `freeze.sha256` 锁定。根读取本 C 冻结差分后明确裁定；没有替根写 A，也没有借本次技术 C 给任何命名或 M2 外部结论签收。
