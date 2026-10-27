# M0 v6 最小操作性兼容提案与隔离验证

2026-10-03。本份已形成有据且有限的技术方案，交主任务受控采用；不是重新审理 M0，不是新文学接受。身份只由宿主本次 `thread.started.thread_id` 取得，本文与候选未用 owner／继承环境 ID 或旧作者代签。全部写入在本 job，未改主线、共享候选、基线、正式治理锁、收据或历史工件；未派生任务。交付冻结即停止。

**采用文件是 [minimal-operational.patch](minimal-operational.patch)，验证根是 [delivery/](delivery/)。** 补丁基于已含源生成修正的 pipeline `95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27`。它只修改两个程序并新增一份固定后继 JSON、一份可读技术依据；共 509 行 diff，保留原 LF。完整文件字节锁与 Git 应用记录见 [delivery-byte-locks.json](delivery-byte-locks.json)。此前 `minimal.patch`、`compatibility.patch`、`m0-compatibility.patch` 及各试验根均为保留的中间记录，不是采用版本。

| 最终交付 | SHA-256 |
| --- | --- |
| minimal-operational.patch | `20E0724CE2A9E39DB7B359D6D090BDA6F20B08F816BF2DBFB6918FD36897F6D2` |
| scripts/novel_pipeline.py | `A1739282AB944BF41B952A364F7825D32D758F4E5F83B318055E503670E512D4` |
| scripts/m2_recovery_successor.py | `AC1BA9848D88F2E277675FA0A94A167764C28B5DB83ED4E3E398761286939BA7` |
| 固定后继 JSON | `6CA0201A92993A439F05ED3D4C4A776D82BD4EC770CBE08AC0B4B6F676FEF48D` |
| 可读技术依据 MD | `33DA8D5216C249120418B1601986576B6B4FC33D1C4463FF25D3E7D0D603BFBA` |

确切依据已完整读过根 AGENTS、宿主指定的 [technical-review.md](../../resume-m1-technical-review-20261003-a/job-01/technical-review.md)、[recovery-successor.proposal.json](../../resume-sol-20261003-a/job-04/recovery-successor.proposal.json) 和相关现行合同、三份原 v6 档案及消费函数。沿宿主摘入的现行入口执行，未自行阅读 continuation 历史。上游技术依据的确切 SHA 和核读日期冻结在候选 `technical_inputs`。源生成前案只继承其已完成修正，没有运行共享 `prepare_inputs.py`，没有处理夜／叶或英文名。

接受边界仍是原 `RCP-20260919-0001 → 0002 → 0003`、原三任务及 `45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7`。当前 subject 仍为 `EA9B798DD1FDF8255B6945F080F1BD1FEA99157CB3E7247FEBB5EFEB4482B9AC`。没有把旧 receipt input 换成当前 subject，没有改旧 dossier 或锁。最终 build 报告同时输出两种 subject、原裁定 ID、兼容依据 path／SHA，并明确 `new_literary_acceptance=false`、`receipt_input_rewritten=false`、`historical_schema_bytes_recovered=false`。

| 已知操作性差异 | 原锁 SHA | 本次精确当前 SHA |
| --- | --- | --- |
| data/governance/schema.md | `B4ACD1D60C2894F486653622486276CF27E973E7D3BE1BCF7FC5BF57E4F82440` | `1AE3ADCC9CAAC64E421AF75DF83698413B7D5CE36786CE90D886FBBEE52868C3` |
| docs/workflow/route-revision-20260919.md | `3F74A9FA42EA9517182B0B7467465B0404CBCF0E9C08AA5A73F1F07C732139F5` | `27A1C9659F9D9E3C2933D02C925298CDD2234F4AB361FC463CA092DACDCE2F54` |

schema 的本次有限承接是实际 CLI 的精确 lowercase hyphenated UUID 语法及 thread.started 身份来源；历史 `/root` 路径、三任务互异、原 input／subject／output 与生命周期约束保持。离线语法检查不能证明某 UUID 的真实性。route 的当前授权将 M2 常规任务收敛到必要中文名物／文化上游，可信历史继承与真实缺口审理继续有效；不改变底本、语言、用途、全量中文前置闸门、最终 DAG 或文学责任。详细判断在 [固定技术依据](delivery/docs/workflow/m0-operational-compatibility-20261003.md)，候选在 [固定后继 JSON](delivery/data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json)。这是本次明确授权下的技术承接，不替 M2 作文学裁定。

旧 schema／route 原字节没有证得，没有精确逐字的历史 diff，也没有重造历史环境。仅将当前 payload 的 `receipt_contract_sha256` 摘要代回原锁可复现 v6 subject，是归因验证。候选明记这个证据限制，绝不将它写成旧文件正文恢复或原作者重审。有限方案的依据是两份确切当前文件、原 v6 所述基础意图与责任、冻结技术审查和本次真实授权；不能外推到未来版本。

`m0_foundation_payload()` 只将原 subject 构造的 payload 显露出来，原哈希算法与字段不改。固定依据同时锁当前完整 payload，并锁排除 receipt-contract 摘要后的稳定基础投影 `2FE3CF1704B6DFBFFB0CBAA07187DFF18AD00DD3AE3ACC6AC49E413174B6A013`。它仍约束真实 baseline 身份、稳定有序拓扑、范围、语言、用途、来源政策、治理原则、里程碑和卷计划稳定覆盖。当前两文件、根 AGENTS `596530D7103A92284DD9294EE4892F3D190414EA721C022D431C6A1C7AF9ABAB`、技术说明、原 incident／continuation／successor、原锁中的其余文件及原 M0 三份完整 13 列行均须精确匹配。任一未知变化失败，不是可配置的通用迁移白名单。

标准 build 先走原普通 current-subject 解析。只有该解析失败才尝试这一固定路径／raw SHA；依据缺失或不符，M0 chain 仍为 false，构建报告保留原失败和精确兼容失败理由。后继只是显式继承原 accepted v6 基础，不创建新的当前文学链。缓存指纹新增所有实际消费的兼容依据、route／授权及原事故三份固定文件，防止这些输入变动被旧报告遗漏。

恢复器的普通签名、原 successor 路径／SHA、`restore_registry_bytes()` 原 3 lifecycle／3 append 逆向及完整 current governance boundary 全部保留。仅遇到确切 schema／route 两锁差异才调用同一兼容检查；其他原锁仍按原 raw hash 拒绝。合成返回的 continuation 只有原有 governance prestate 合成，不添加或修改历史诊断／M1 authority／frozen plan／inherited evidence。旧 M2 两条固定入口及五锁、14 链／42 stale、139／167 的原边界没有放宽。本次没有新增新源恢复入口，也没有实做未来 M1 尾段或 182 包迁移。

**实际验证结果**见 [verification-summary.json](verification-summary.json)、[定向测试记录](directional-tests-delivery.log) 和 [test-results-delivery.json](test-results-delivery.json)：

- 从共享候选复制 3,737 个输入，补入现有 tests／schemas；不读取生成器来重投影源。最终已有输入差分恰为两份程序，全部基线、候选表、收据、锁及原工件保持原字节。主线与共享候选受保护输入的末次 hash 均等于起始记录。
- 在独立 `patch-verification/` 以 `git -c core.autocrlf=false apply --check` 和实际 `apply` 成功应用最终补丁，四份结果与 `delivery/` 逐字节一致。此选项仅本命令有效，没有修改全机 Git 配置。
- `delivery/` 标准 `python -B scripts/novel_pipeline.py build` 退出 0：13 卷、2,079 单元、120,697 段，定本 `E8066FE8CEAB63F68418CFA6E1A2B81471E96A919ABB5B190F71E4FA793C214D`，V12 参考字数 635601。
- M0 仅通过本次有限技术继承为 `accepted`。M1 仍 `stale`，有效中文 QA 为 false、完整性为 false，五锁漂移保留。M2 在解除 M0 依赖后显示 `in_progress`，其名物账、全文盘点、中文研究、快照捕获及阶段决定仍不通过；不是 M2 接受变化。M3 仍 `blocked`，M4–M7 均 blocked。
- registry 仍 1,737 行、441 个结构有效 accepted chains、errors=[]；这个数量不表示本轮文学完成率。严格 termbase `valid=false`，原当前首见词形错误仍在；foundation=true 继承前案职责分离。M3 和最终 gate 继续要求严格总结果。
- 最终标准 `gate` 读取新鲜缓存，实际输出 `NOT READY`、退出 1；`termbase_valid`、M1 漂移及其余真实障碍保留，见 [gate-cli.json](gate-cli.json)。没有运行装配、捕获快照或更改任何布尔决定。
- 18 项新增定向测试和 29 项相关既有回归全部通过，最终耗时 44.291 秒。覆盖缺失／错误 path 或 hash、未来 schema／route／授权、基线／拓扑／语言／用途／来源政策／治理原则／卷合同变动、全部原 13 列 provenance、非独立／额外接受链、旧固定分支、原逆向边界、完整历史字段保全及全部缓存依赖。已有回归包含 15 项恢复器、7 项卷投影、3 项 M0 subject／拓扑与 4 项 UUID／互异身份合同测试。

完整恢复器另作真实执行对照，记录在 [recovery-control-results.json](recovery-control-results.json)。`formal-source-control/` 复制当前正式中文源的五份输入，保留当前 schema／route 并消费本兼容；它是现行正式源对照，不是原历史环境。完整 `python -B scripts/m2_recovery_successor.py` 退出 0，准确保留原 1,737 行／2,190 错误／M1 回锁待办／`literary_acceptance=false`。原 1,734 行逆向字节仍为 838,209 bytes、`5D6D8E30C737084B96F8631F0B9C49CFEC0EB34681C38F0539C4DA5745F77109`。对照 helper 的 raw SHA 与最终交付相同，pipeline 与最终仅差三个缓存依赖路径，恢复函数完全相同。47 项单元验证中复用真实 build audit 来避免重复分段；完整对照另外走了无 audit 缓存的真实源读取路径。

25 行新源对照执行同一完整 helper 退出 1，明确拒绝 `M2 accidental-prewrite continuation critical transition has drifted`。不能因 M0 已兼容就消费旧 source boundary，更不能改原 2,190 错误摘要。此拒绝正是预期保留的下一实施边界，未填造更源后的 M1/M2 完成。

初轮有三项纯实施／夹具问题，全部历史记录保留：收据报告带内部解析字段，已改为精确比较 13 合同列；本机默认 autocrlf 令新增文件 raw hash 不符，最终补丁和应用显式保留 LF；新增测试先误绑定函数为实例方法，并用重复键而非新增第四个键测试旧逆向边界，已修夹具且未改旧函数。随后通过的最终代码／测试见上列锁。`isolated/`、`validated/`、`verified/`、`final/` 和旧测试 log 均不可冒充最终交付。最终固定 JSON 的 `formal_acceptance=false` 不因隔离 build 成功而改写。

主任务按既有单写入流程采用这四份文件即可，不需要另建 M0 文学批准层或用户审稿。采用前确认已具上述源生成前案的受修版本及本稿锁定的 schema／route／AGENTS；有真实不同版本须停止这个有限分支，不能更新常量冒充等价。以本次已有授权办理技术采用后，再跑标准 build 和本份定向测试，独立处理尚未完成的 M1/M2；本份不预签那些后继，也不要求重造全历史环境。M4／TP5、试译及翻译均未启动。

复核命令（均在本 job；已有测试结果文件保留，重跑需使用新的结果文件名）如下：

```powershell
python -B test_m0_compatibility.py
Set-Location ./delivery
python -B scripts/novel_pipeline.py gate
```

本稿、最终补丁、固定候选与测试证据冻结后停止，不继续施工其他包。
