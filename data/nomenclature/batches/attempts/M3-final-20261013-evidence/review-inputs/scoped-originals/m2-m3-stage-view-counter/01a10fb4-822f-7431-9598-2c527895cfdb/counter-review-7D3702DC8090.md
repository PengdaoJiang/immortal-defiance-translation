# M2/M3 阶段视图有限独立技术反审

本次真实 task_id：`01a10fb4-822f-7431-9598-2c527895cfdb`，取自本 job `stdout.jsonl` 的首条 `thread.started`。宿主 `request.json` 的调用参数为 `gpt-6-astra`、`xhigh`。本稿为独立技术 C；未派 helper，未代签 owner，未作文学研究或接受裁定。

**结论：修订采用。** P 的因果诊断成立，但其候选不能原样解决 M3 受控晋升入口。建议根在另作技术 A 后采用本 job 的完整 after / patch。这里的“采用”是反审建议，不是已合入、M2 重审或 M3 accepted。

## 受审版本与问题

已完整阅读锁 P 的 `diagnosis.md`、实际 patch、测试，核对 before/after 与根代码。P 任务为 `01a1061c-0d0c-79c2-962b-b125dac2e585`。全部声明哈希吻合，具体见 `handoff-locks.json`。P 诊断的“A 仍在运行”仅是旧派工时态；本次以已经完成标准 dry_run、正式事务及写后复验的 M2 为准。

`validate_nomenclature` 的全阶段 `errors` 同时影响 `chinese_research_complete`，PROJECT row receipt 链尾部还会再次据同一错误集清零。M2 已正式接受后，英语许可放开，旧或未完成英语记录进入默认校验。于是默认全阶段报告的英语失败会令 M2 snapshot 报“中文未完成”，即使中文投影及已接受链均未改变。既有 `_chinese_only=True` 重新执行中文校验，不是从报错结果里删错误，也不是只信 captured 状态。

P 已将 build 的 M2 snapshot、M2 milestone、中文状态显示和 seed 输出接至这个中文视图，同时保留全阶段报告给 M3。此方向正确。但原 `assemble_m3_naming_system` 首先拿默认 `current_report` 验证 M2 snapshot；失败时尚未到 `require_m2_external_acceptance_for_m3`。因此 P 补丁只覆盖 build 和显示，遗漏了真实晋升的必要入口。

## 修订范围

保留 P 的逻辑改动；另仅作两处修改：

1. `assemble_m3_naming_system` 的当前 M2 前置报告调用加入 `_chinese_only=True`。其后独立 M0/M1/M2 入口复验、N0 字节检查、receipt 合并与完整包覆盖、candidate termbase、candidate 全阶段 nomenclature、M2 投影不变和写后复验都保持原逻辑。
2. `command_m2_repair_assemble` 在 v2 分支只打印实际返回的 item_count、snapshot_complete、formal_acceptance 及 dry_run 状态。v1 原打印保留。没有伪造 replacement_scope_count 或 formal_write_count，没有更改事务、返回结构或已完成 M2 事实。

AST 对比确认最终仅改变 8 个顶层函数：P 原有 6 个消费/显示函数，加上述 2 个函数。M3 assembler 去掉新增的一个关键字参数后，与根原函数 AST 完全相同；所有 validator、source 判断、独立链判断、snapshot 规则和事务函数均未改变。完整 after 沿 P 使用 CRLF；根原文件存在混合换行。`candidate.patch` 是按逻辑行生成的最小差分，完整 after 的字节锁以 handoff 为准。

## 同因接口核查

| 消费路径 | 判定与处理 |
| --- | --- |
| `run_build` → M2 snapshot / M2 milestone / 中文报告、manifest、gate 事实 | 采用 P 分流；全阶段 `audit.nomenclature` 保留，另用真实中文 `audit.m2_nomenclature`。 |
| `assemble_m3_naming_system` 当前 snapshot 前置检查 | 必要新增修订，避免尚未开始 candidate 验证就被旧英语挡住。 |
| `require_m2_external_acceptance_for_m3`、M3 input manifest 的 v2 入口 | 原来即用真正中文报告及正式路径、真实链、M1、M0、gate/locks；不改。 |
| `_assemble_m2_external_repair` 的候选 snapshot 及写后 snapshot | 原来即为中文视图；已成功事务无须重做。 |
| `_preflight_m2_external_receipts` | 已用中文视图；不改。 |
| `_preflight_m3_project_receipts` | 这里要求的是**已经完整的正式 M3**，同时检查全英语完成、canonical promotion、全部包和 M2 snapshot。英语不完整就应拒绝；不为它另开通道。 |
| v1 repair prestate / replacement snapshot / 写后检查 | v2 在 dispatcher 提前分流，当前问题无需改旧 v1 修复语义。 |
| `capture_m2_nomenclature_snapshot` / CLI | 属于 M2 捕获操作，保留“英语已开始不得重新捕获 M2-only snapshot”的原限制；不是读取既有 M2 以进入 M3 的接口，不扩大本次修复。 |
| M3 snapshot、candidate validator、formal post-write validator | 继续消费完整英文报告，不改为中文视图。 |

检索了 `scripts/` 内全部 `validate_m2_nomenclature_snapshot` 调用点；直接调用均在 pipeline。未增加验收 profile、注册层、缓存、泛化框架或文学环节。全局 full-translation gate 仍受 M3/M4 等条件阻断；M2 视图修复不等于开放后续翻译。

## 验证与边界

`python -B test_counter_review.py`：10 项通过，详见 `verification-tests.txt` / `.json`。重用 P 合成夹具及两个测试方法，并新增装配与消费路径验证。合成 receipt 明示为测试数据，只在本 job 临时目录出现，不是实际任务或实际 A。

合成测试中的 M1 alignment 结果、gate 决定/锁及 M0 compatibility 使用 mock；M2 资料、链与 snapshot 则调用实际 validator。M1 的负向测试证明拒绝接线保留，不冒称构造并跑完了真实 M1 全链失效。正式数据正向复验不 mock 这些判断。

- 英语 precedent 无效时，全阶段 invalid，中文视图及 M2 snapshot 保持 complete；M2 milestone 可保持 accepted，而 M3 ledger 检查及状态仍不通过。
- 实际中文锚点正文变化、中文来源缺失、M2 adjudication 非 accepted、P/C 同任务身份、snapshot 投影漂移均被拒绝；M1 不完整仍被入口及 assembler 拒绝。
- 执行 assembler 的真实前置控制流：根版先失败于 M2 snapshot；修订版通过中文入口后到达缺失 N0 的拒绝点；不同 N0 字节仍拒绝。
- 在明确 mock 包拓扑与 termbase 以到达 candidate validator 的测试中，真正完整英文 validator 仍读取合成坏英语并拒绝，且未调用原子写入。此项不是完整合格 M3 package 的装配测试。
- 执行 `run_build` 到两个 snapshot 消费点，确认分别使用中文和全阶段结果；上游构建资料、输出函数被 mock，并在 M3 snapshot 点主动停止。**没有执行完整真实 run_build。**
- v1 合成空表及错误英语行在默认/`_chinese_only=True` 下报告逐值一致；v1 CLI 输出一致。此为定向兼容性检查，不冒称运行全部历史 v1 回归套件。
- AST 对比补充确认 M3 完整英语、已接受包链、来源、canonical promotion、M2 projection、N0 和事务回滚代码仍在原控制路径；没有把模拟通过等同于真实包通过。

`python -B verify_actual.py`：实际正式数据只读复验通过，耗时 595.58 秒。定本、正式 M0/M1/M2 入口、现行独立链及 gate/locks 都由原函数执行；只把已经在内存重建的真实 corpus 复用于后续调用，没有替换文学结果或造实际回执。

实际中文报告 `valid=true`、`chinese_research_complete=true`；3338 行、3318 active；M2 snapshot `valid=true`、`complete=true`。中文投影仍为 `56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247`，snapshot 文件仍为 `104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B`。全阶段报告实际有 6 项错误，`valid=false`、中文完成位为 false、英文完成位为 false，但中文 projection 与上述报告一致；故原 M2 snapshot 消费者报 incomplete。

在真实正式数据上调用 assembler 前置路径，根版确实先报 `Cannot assemble M3 without a current accepted M2 snapshot`；修订版通过真实中文 snapshot 及独立入口，随后正确报空候选缺少 frozen N0 census。这里没有完整合格 M3 候选，故不主张完成真实 M3 装配或写后复验；完整 candidate 和正式写后逻辑均如上保持不变。

最终结果见 `verification-actual.json`，包括保护文件前后哈希一致的记录，不输出旧英语候选正文。实际标准库校验可在内存读表；未向模型展示英语候选正文，未借用既有本书英译。

全部测试均启用本 job 写入边界，禁止 Python 文件写入越出本 job；没有改根 build、正式表、receipts、gate、baseline、patch、历史 N0 或锁 P。合成测试与实际检查使用 `-B`，不向根创建 bytecode。

## 交接

交付 `candidate/after/novel_pipeline.py`、`candidate.patch`、本反审稿、复跑脚本、verification 文件与 `handoff-locks.json`。补丁在本 job 的隔离根代码副本上通过 `git apply --check` 并干净应用；应用结果与完整 after 逻辑逐字一致，LF/CRLF 字节差异如 `verification-patch.json` 所记。精确合入版本以完整 after 的哈希为准。

生成命令为 `python -B build_candidate.py`；定向测试及只读正式核查分别使用上列两个命令。冻结后若需复跑，应将脚本及候选副本放入新的隔离 job，避免改写本次 verification 锁。生产/反审版本不得回写；根须读锁 P/C 并另作技术 A 后才可正式实施。此交稿不启动 N2–N4，也不改变任何文学接受状态。
