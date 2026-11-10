# 可复用整卷 M6 接收助手：独立窄技术审查

审查者：`/root/continue_m6_translation/review_volume_reception_reuse`。
唯一正式文学出口：`/root/continue_m6_translation`。

## 结论

**v1 有真实阻断问题，不可使用；v2 已以最小修复消除该问题。对下列准确 v2 字节，未发现其余本次范围内的技术集成 blocker。** 可由正式父保留为已审查的参数化接收助手，在各卷真实完整 P/C/A 到齐后另行给定准确外置合同和 pins。

本结论不证明 V02/V03/V05 已完成整卷接收，也不证明任何真实最终 A 的 prepare、approved scoped QA 或 installation 已通过。V03 实际整卷 C 仍在进行，未制造其真实最终 A。正常未完成文学链不是技术缺陷。

可用候选：`volume-reception-reuse-20261110/v2/receive_volume.py`，54049B，SHA256 `f79f0f417c1dea3e262663363fb11b13480611827bb26c42d29aa429394d05c8`。

## F1：冻结成员归属把可选 Git 字段误当必填，已在 v2 修复

原 v1 的 `same_row`（257–261）比较 path/bytes/SHA 时还强求两侧 git_blob 相等；prepare 593–594 用它核实各 role 根自有的 input-lock 成员。

实际 V03 P 根为 7461B、SHA256 `297b06cd45a2d59ccb0e6b16617fcfbb7c271f021b29e52ea21d96be81498660`。其中 input-lock 成员只有 path/bytes/sha256；实际 input 为 55233B、SHA256 `d09dd90753584d51a1cad78b54b52c9e6fa8fb322a95e4b4d1afb46887bb2172`。它们三项内容身份准确一致。外置合同依法强制带 git_blob，因此原比较必然返回 false，并在 `one exact frozen role input lock required` 处拒绝真实有效 P。

本审查直接只读上述准确原件并独立复现，不依赖作者的复现或日志。已立即报告正式父，没有修改冻结文学、原 v1 或项目。

v2 新增 `same_frozen_input_member`（264–270），仅用于 prepare 598 的成员归属比较：比较 path/bytes/SHA，成员自己若提供 git_blob 仍必须与外部值相同。外部合同的 git_blob 仍为必填，`verify_row` 仍单独认证 snapshot blob 和当前工作字节。独立增量反例实测：真实无 blob 成员通过；错 bytes、SHA、成员自带冲突 blob、外部错 blob、外部缺 blob 和重复成员均拒绝。没有通过重签 P 或放松外部 pin 修复。

独立 AST 比较证明 v2 只有一个新增函数和 prepare 内一个函数名替换，所有其他函数、顶层内容完全相同。`same_row`、`check_row`、`configure`、`verify_row`、apply、subject/receipt 调用与 writer 路径未改。因此继承本次已通过的其余窄测，不把旧测试冒称 v2 全套重跑。

## 实际检查和结果

保留的本次独立测试脚本为 `test_independent_reuse.py`，所有可变合成文件只在本审查目录内创建，临时 fixtures 正常清除。

1. `tests-v1-fixture-corrected.log`：7 项独立诊断/测试通过，0.057s。包含 F1 的预期失败复现，因此这不是原 v1 可用声明。
2. `tests-v2-membership.log`：只运行修复点的真实 P 成员增量测试，1 项通过，0.011s。
3. `tests-v2-remaining.log`：3 项尚未执行的窄测通过，0.065s。覆盖完整 AST 最小差异、外部 blob/唯一归属拒绝，以及正常 en 更改、旧 after 保护与最终 A 自有冻结处分摘录。

第一轮 `tests-v1.log` 有本审查 synthetic receipt fixture 少填 status 字段的错误，导致 6 个 fixture/setup errors；当时尚未调用 writer。已只修复审查 fixture，原始失败日志保留。修正后上述 7 项通过，不把首次失败写成成功。

### 独立实测的重点

- mock apply 实际调用当前项目已有 `_install_with_evidence_handoff`/`_atomic_replace_file_set`，但 payload 全部为本审查目录内的虚构两单元资料。成功时准确替换五个合成 payload；仅升 root status，不改变受保护合成 M5 文件。
- 在最终 selected-chain verifier 注入普通 RuntimeError，真实现有 writer 回滚全部合成 payload；原始 bytes 与文件集合恢复，helper 的回滚后 guards/status/HEAD 再检查也完成。只证明普通 Exception 的进程内恢复，不声称 KeyboardInterrupt、进程退出、崩溃或断电级多文件原子性。
- mock HEAD、受保护 prestate、payload 和 QA 证据漂移均在 writer 前拒绝，writer 调用数为 0。apply 成功和失败测试均实测 QA 调用数为 0；没有伪造实际 QA 执行。
- subject 使用真实现有 `translation_work_package_subject_sha256`：生命周期 status-only 保持 subject；完整 unit note、segment note missing/null/empty、title 变化被反向 census 拒绝且改变 subject。没有另造 subject 语义。
- 正常 existing-en replacement 通过完整 census；旧 installed after 必须与 baseline 相同。其后继需 exact accepted before/after、明确选择、真实最终 A 自有输出归属及准确摘录；无处分、找不到摘录或原 after 已失，均拒绝。
- 仅只读真实 V03 selected_installed_changes 第 6 项及其一条实际地址形状，确认正确 `read-149-156-20261106/job-01/changes.json`、`/changes` 选择及 paragraph_id/current-source-bound TID 的协议可被地址读取器消费。未重新校验全 86 项或整卷文学，也未读取其历史 target Git 对象。
- bootstrap stale HEAD 拒绝、启动 guard 在代码 bootstrap 之前拒绝，以及 code bootstrap 在 project import 之前拒绝已实测。实际 project modules 导入前先运行外部 legacy-pyc shell precheck，再按独立已知 scripts identity 认证全部实际 Python 源。

每个 Python process 使用 `-B` 和全新不存在的外置 `[historical staging path omitted]…` prefix，运行前后均确认该 prefix 不存在。没有删缓存或更改全局缓存设置。

## 静态边界审查

已读 AGENTS、optimized/combined 合同、必要治理/subject/selected-receipt/writer 实现、原 V01 receiver、V01 独立 subject 审查及真实已保留 approved QA 摘要，以及相关 bytecode/writer 独立审查。继承有效不变算法与历史测试，不重跑全库或旧文学链。

- 外置合同严格配置已观察 V02/V03/V05；精确 scope、volume plan/count、三个独立实际身份、真实最终 A 完成状态、P current/candidate subject 与实际整卷 subject 各有独立绑定。未知协议停止，不做猜测兜底。
- 一个整卷 P/C 组件可选 explicit retained_scope 零改或准确 A 选定的正常 existing-en replacements。反向比较完整 unit，保护非选中 en、完整 notes presence/content、标题、source/TID/order/其他字段，只在最终层升级 unit root status。
- payload allowlist 限本卷 units、全局 alignment 的仅本卷 status、workpackages 的仅本卷 m6，以及 append 三条真实 receipts。alignment 其他行 bytes、旧 receipt 前缀、其他包、所选卷 M5/控制顶层均保全。
- 代码只有一个 final-approved scoped validator 调用；selected receipt/artifact 验证保留现有函数。apply 依准确 externally pinned manifest/script/contract/code/payload/QA 复用，没有第二次 QA 或重复应用旧 delta；唯一 writer 仍是现有 writer，bindings=None 不创建 alias/证据镜像。
- 全局控制从当前 reception baseline 保全，不自动提升成所有卷文学冻结依赖；combined 的真实 selected current direct edge 如有漂移，仍明确拒绝，不能删边或静默降级。已冻结真实冲突须报告正式父，不通过修改旧文学绕过。

## 身份与证据边界

原 v1（不可用）仍为 53504B/SHA256 `93e969af935933a1dc3cdac3212e2f67d7383c610c3a57c47bcc5b0d620d103e`。原作者 21 项测试源 SHA256 `1a653261d20ad8911d972bb4975fa2a0948f33bb76f01161ef890101b975b5ea`，其最终日志 SHA256 `b97345530b9c14868748184f7aac7d02c6d45935dd74597b84c767336a66dedb`，只是已读证据，未在本次重复运行。作者 v2 7 项精准测试同样只读，不替代本审查的独立反例。

原 V01 receiver SHA256 `dc00de1f292df07c6a473325bd3b27b7b9e73ce355020de32bdd71c51aa3e018`，保持未改。v1/v2 作者所有 manifest 条目由正确 H 基目录 `sha256sum -c` 实际通过，结果在 `candidate-artifact-check.log`。

实际项目代码认证 identity 各轮均为 scripts tree `fe8ceb9c8743fd8acc4691f8d88d59db8fae5859`、75 Python files、3091041B。测试导入前实际 HEAD 分别记录在每个日志；正式父在审查期间继续推进 mainline，HEAD 不是本报告对未来调用的固定 pin。最后只读观察为 `db745af029607ee516211f979cb2472e99ef767f`、tracked worktree/index clean。

未运行真实卷 prepare/QA/apply，未分配正式 receipt，未写 R、正式源/target、旧锁、status、registry、Git/remote、native；未启动 CLI agents、未派生/互投、未做 cold/fullbook/full-suite/source rebuild/M7。后续真实接收仍须正式父提供实际完整最终链、当前准确外部合同/code/HEAD pins，先完成一次实际 final-approved scoped QA 和 selected chain 验证，再以同一 manifest 显式 apply。
