# 独立技术反审：固定 M3 三项旧清单删除

结论：认可 P 的三项删除目标及其 JSON 结构差分；拒绝原 successor 补丁和新 manifest 协议原样安装。提供本 C 的有限更正候选，实际候选代码的 38 项定向检查通过，交主任务独立裁定。尚未安装，不自动 accepted，不表示 M2/M3 已通过。

本 C：`01a10554-e400-7440-8bca-b92be55b6848`；P：`01a1052f-6829-7372-8b01-6fa93db337a8`。两者均由各 job stdout.jsonl 首条 thread.started 核实，身份不同。P request.json 为 completed、exit_code=0。本任务未使用 owner 或继承环境 ID 代签。遵守根 AGENTS.md 及宿主现行入口；无辅助、无外查、无主线写入。

## P 的具体问题及可保留部分

1. P 的 milestones.diff 正好删除 M3 deliverables 的三项，完整 LF JSON 与该三行删除后的结构一致。其余实际 M0—M7 定义、依赖、质量条件、M3 其他字段和五张保留表均不变。任务所称 M0—M6 范围之外的既有 M7 也未改变。
2. P 提议约 205 行独立验证器、新 child proof 和独立 P/C JSON manifest，扩大了本次仅一个固定后继的实现面。更具体的阻断是 `_validate_legacy_deliverables_technical_evidence` 要求 P artifact 可解析为含 subject 等字段的 JSON，但现存 P artifact 是冻结的 Markdown handoff，也不存在该 JSON producer manifest。其 subject 又覆盖未来 C installed_code 等字段。不能由宿主或本 C 给旧 P 生成这份未来签名。
3. P 的定向脚本验证自定义 predicate，另有补丁内存应用及 compile；这些不足以证明新运行时链可以消费实际锁稿。本 C 没有把 P 的测试结论当成运行时通过。
4. P 完整候选为 LF，SHA `F555E653AA9E1C334D3D6AFCDF638EF8BB0FF23AB4C214FF735D6DDA5E27B767`，不可作为实际拟安装文件。已由本 C 从锁定 CRLF before 独立物化 byte-exact after。

P 的五件指定锁逐一匹配；详细清单及本次真实 C 的可读判断见 [technical-review.md](technical-review.md)，该文件被更正代码固定哈希绑定。没有修改原 P、旧七项 P/C、父证明或任何已冻稿。

## 更正候选

实际安装仅涉及 milestones.json 三行删除和 m2_recovery_successor.py 有限更正。后者净增 41 行，复用 `_legacy_locked_ref`、`_legacy_thread_id` 及完整 `validate_legacy_asset_successor`；没有新证明文件、注册表或门禁。

原验证器仍复算七项历史字节差分，核对历史前驱、父 payload、receipts 及旧 P/C。只在 live milestones 不等于父 after 时检查固定父证明哈希、固定 before、P handoff/diff、本 C 可读证据及两个真实任务身份；精确删除三条带 CRLF 的完整行，要求固定 after 哈希，再与 live 字节比较。先验证父 payload 未改，随后仅为 live 比较更新内存副本中的 milestone hash。历史证据始终以原字节、原 subject 验证。

| 文件 | SHA256 |
| --- | --- |
| before/milestones.json | 02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E |
| corrected/milestones.json | 431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72 |
| before/m2_recovery_successor.py | FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81 |
| corrected/m2_recovery_successor.py | 6B88C81286804E0BF92C2FAA82D33EB5C98ACB4EEB7B2C8DA10727D68701BEF6 |
| corrected/m2_recovery_successor.py.patch | 18F52D75CFAF718CAC34B302A2B478ACF92AE3F43A3F822C6610767D3920B293 |
| corrected/milestones.diff | CF2062D35D46D2B964A2D32FD0FD96ECD3B159F9ADE95ECBCA6FC15C98434608 |
| technical-review.md | C4B035EC0C73F5E55A7ACBF0C32ADF042E48A102D4D92D53EEA4BF9FB54B6C97 |
| test-results.json | AEDB4BF78468A555CFB41669A6E0A62D9567DE172C92028699F5B87B2FFAD665 |

after 为 16,535 bytes，全 CRLF，较 before 仅少三完整行。五表 entities、terms、aliases、relations、term-variants 全保留。主 pipeline 仍为 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`；父兼容证明仍为 `2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7`。

## 实际验证与限界

`python -B verify_corrected.py` 在本 job 运行成功，38 项通过。脚本导入物化的完整更正模块及锁定现行 pipeline，只用只读 Path.open 覆盖模拟拟安装字节和负例；没有替换任何 validator、伪造返回值或使用 P 自造 predicate。三份已退材料的正文路径设有拒读断言，实际未读。`git apply --check` 对两份 diff 均通过，不需要忽略空白选项。

覆盖：

- 原父 live 路径、更正 after 路径和现有 pipeline 的 M0 公开解析函数均通过；M0 继承仍指向 `RCP-20260919-0003` 和原历史 subject `45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7`。新 live subject 为 `09E5B87FEE9A4D1B0E8438672D62F14DE5B2D9E54D27794C43F7B52D2BBEC7CC`，未给旧任务重签。
- 对 M0—M7 每个 milestone 的额外字段改动、LF after、额外 JSON 空白、缺失 milestones 均拒绝；固定父 proof 或父 after witness 漂移拒绝。
- C 可读证据缺失／伪造、C stdout 缺失／冒用 P ID／其他假 UUID 均拒绝；伪造 P handoff、P 未 completed 也拒绝。
- 真实 receipt validator 通过 2283 行；改变既有 M0 accepted receipt 时实际运行时继承拒绝。source 变动由现行 baseline validator 拒绝，patch 字节漂移由原 M1 artifact lock 拒绝，M1 gate 锁漂移由原 gate validator 拒绝，source-policy 漂移由原兼容链拒绝。
- 安装前全部锁的逐字节检查另行验证 source、patch、receipt、gate 各追加一字节即拒绝。这是本次安装的 exact-before 条件；不宣称 M0 函数单独逐字节冻结所有未来 receipt/gate，也不新增这种全局冻结。将来独立授权的 M2 正式装配仍走原管线。
- 用标准 pipeline 从现有 baseline/patch 重建 audit，critical 为 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。重核四个 active M0/M1 gate 决定及全部对应 artifact locks；复用现有 milestones 报告中未变 M0/M1 machine facts，由原 `_milestone_row` 计算仍为 accepted。报告中的 before contract、source、critical 均与本次锁和实算一致，报告本身哈希及 active lock 状态记入 test-results.json。此为接受可继承的定向技术证明，没有重读或重验收 2093 项 M1 文学产物。

没有执行全库恢复、M3 命名或全套未来阶段验收；未运行正式安装后的 QA。测试结束时所有输入锁与初始一致。原 M0/M1 acceptance 没有写入变化；M2/M3 没有新增接受。

## 主任务有限安装说明

1. 读取 P 锁稿和本 C 的更正、测试、可读证据，明确作独立技术裁定；本 C 不替主任务作 A。旧 P 只对原交稿负责，修正代码归本 C。
2. 安装前核对本 job 的真实首条 thread.started 及宿主完成状态，核对交付文件 SHA 和 input-locks.json 的全部 exact-before 条件。可在主线仍为 before 时重跑 materialize.py（既有同字节产物仅校验，不覆盖）与 verify_corrected.py。任一 before 漂移须停止本次安装，不复用此证明批准额外变化。
3. 仅将本 job corrected/milestones.json 与 corrected/m2_recovery_successor.py 的原始字节安装到各自正式路径。建议使用完整候选字节，避免文本工具重编码换行；diff 供逐行审阅。保留当前 job 的 technical-review.md、stdout 首事件和 P handoff/diff 等原路径证据，因为代码固定读取它们。不新建 P 的 JSON manifest，不新建 child proof，不改父 proof、receipt、gate 或 pipeline。
4. 两个文件在同一次受控安装中完成，安装后分别必须达到表列 SHA。两份 before 可供失败时精确恢复；不在只装了 milestones 的中间态宣布 M0 失效或接受完成。
5. 用正式已安装模块调用现有 `m0_external_route_compatibility`／`resolve_m0_foundation_chain` 及既有 active M0/M1 gate 检查，再按主任务既有标准 QA 流程验证。主任务的裁定／安装记录应附本 C 锁链；不得用局部 valid 替代 M2 正式接受。

所有产物仅在本 job。生成脚本与可读稿通过 apply_patch 编写；物化脚本只在本 job 生成精确原字节 before/after 和派生 diff，不改正式输入或 host 文件。提交本稿后停止。
