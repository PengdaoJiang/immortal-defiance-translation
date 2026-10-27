# M2 两条中文表层迁移：机械交接

状态：**未接受的候选**。本辅助只核对并投影两项既有裁定，不替代中文P/C/A，也未写入正式表。

## 候选差分

精确行对象和逐项hash见 [m2-local-repair-diff.json](m2-local-repair-diff.json)。数据只来自锁定的0078 adjudication（SHA-256 `55A437DB…B5278`）及同目录原字节P/C链。

- `FORM-000201` 仍归 `NOM-001840`，表层仍为“八极魔君”、关系仍为 `title-surface`；`first_source_unit/context_anchor` 从 `SU-000151/SU-000151-P0006` 改到 `SU-000145/SU-000145-P0047`。原 `SU-000151-P0006` 保留作同位/共指证据。该item subject由 `F800…2E72` 变为候选 `5B76…5714E`。
- 追加 `FORM-000552`（当前表最大号 `FORM-000551`，此号在锁定表中空缺），归 `NOM-001836`，新增“黑衣魔君” `title-surface`；首锚 `SU-000136-P0032`，并保留 `SU-000136-P0037` 与上官墨同现证据。不建新人。该item subject由 `0395…9E65` 变为候选 `DC84…32F7`。
- 第二行只建议追加到表尾；不重排或重编号。备注文本属于候选投影，仍需新P/C/A确认。

## 输入与继承边界

当前M2 accepted输入清单有3765项、2118组。受影响的是 `item:NOM-001836` 对应组 `M2-SCREEN-M329-0148` 和 `item:NOM-001840` 对应组 `M2-SCREEN-M329-0149`。二组均为 `no-additional-external`、`required_claim_ids=[]`；其组锁分别为 `251638…F7FC6`、`E1A2…A4FEB`。组内item附件、本书筛查disposition、证据、局部item锚 `SU-000136-P0034`／`SU-000151-P0004` 都不因新增/迁移title表层而变化。故不改组内容、census或输入去向。

一个必须重绑的顶层版本例外：当前stage-evidence文件锁为 `F7D0…02CC`，其 `prior_snapshot` 仍指向较早的 `E32D…7504`；它不能充当本次当前快照的stale前版。正式修订候选须由根在受控重开中保全当前captured快照，生成可验证的精确stale前版归档，并令候选stage-evidence顶层 `prior_snapshot` 指向该归档；随后更新 `manifest.screening_evidence` 的整文件锁。新archive尚不存在，hash未定。此元数据迁移会改变stage-evidence整锁、screening锁及PROJECT subject，但不改变dispositions数组和上列组锁。旧 `m2-external-project-20261004.inputs.json`（`9726…3B0F`）绑定旧projection，不能供新链沿用。

以下现行中文结论可在新PROJECT链明确按原锁继承：两个active item行、`ZHOR-005906/005910` supported本书义、`NAME-000914/000917` reviewed姓名结构、既有称名/披露限制及未受影响M2结论。历史superseded claims与未采纳的M2-N1-0092 dossier不升级成当前来源，也不因本次局部修订重开。中文critical、patch、item canonical anchor、来源语义、外证claim和全部3765条输入均不变。

完整中文projection从 `560728…8247` 改变；当前PROJECT subject `010B…0B00` 及snapshot `104BB…D29B` 只代表旧版本。新projection、新subject、新input manifest及新snapshot必须从最终候选按pipeline计算，本交接不猜值。M3批次的M2绑定随新snapshot重建；既有0078仍是rework-required，不因这份交接成为接受。

## 受控迁移次序与真实产物

1. 根在隔离候选副本仅应用上述两行，保留全部正式输入字节；确认FORM-000552仍空闲、锚点在锁定critical文本中逐字对应。复制stage-evidence时保留dispositions不变，只把顶层 `prior_snapshot` 绑定本次确切stale前版，并同步候选manifest筛查锁。
2. 按当前M2 v2受控重开契约准备旧接受快照的精确历史归档、当前snapshot stale状态和M2 gate reopened状态。现行 `_assemble_m2_external_repair` 要求正式snapshot已为 `stale`、gate中M2决定已关闭、prior archive与stale snapshot字节hash相符；它本身只接收该前置，不替v2创建重开前置。当前仓库状态仍为captured/accepted，本辅助没有重开，也没有发现可在本任务安全调用的v2 reopen命令。根须先完成受授权的治理重开；前置未齐不得跑装配。
3. 以最终候选重新计算M2中文投影、snapshot governed subject及PROJECT input manifest。只需一个新的PROJECT producer → 独立counter-reviewer → adjudicator三任务链，由它同时确认两处局部中文修订并审理新旧subject、stage-evidence版本和完整继承范围；不因这两行另造item/group/N1链。P锁实质差分和可继承项；C读锁P，复核差分、前版/subject/manifest、3765输入去向和有界继承范围；A读锁P/C，逐项明裁。三者为三个新真实task_id（如根参与P或C，另派真实第三A）；旧M2 PROJECT链只作历史依据并按标准候选registry生命周期关闭，不改写旧P/C/A。此处是本次版本与继承审理，不是重看1512组外证结论或旧N0范围。
4. 候选根需含完整 `nomenclature/`、full `research/sources.tsv` 和完整候选 `task-receipts.tsv`；保留N0 ledger与历史英文表，接入已完成的新PROJECT链。先运行 `python scripts/novel_pipeline.py m2-repair-assemble --candidate-root <候选根> --dry-run`，检查零错误、snapshot complete及完整原子写集；确认候选锁未漂移后才运行同命令去掉 `--dry-run`。该正式事务才可晋升正式表、manifest/source/registry、M2 snapshot及gate锁。之后按新snapshot为实际M3包重绑；M3英文接受另走双语P/C/A与QA。

## 本辅助完成/未执行

已读当前schema、v2投影/事务代码、现行表与输入dispositions、正式M2 snapshot/gate/registry、0078锁定P/C/A；核了FORM最大号、两个条目组及其局部锚；使用现有 `nomenclature_item_subject_sha256(stage="M2")` 对两项内存候选算出before/after item subject。输出及真实依赖hash列于 `handoff-locks.json`。

未改正式文件、候选根或他人稿；未生成stale archive、改stage-evidence/manifest、重开gate、做新P/C/A、计算整库projection/subject、运行全库验证、dry-run或正式事务；没有任何receipt、PROJECT subject、snapshot或M2/M3 acceptance由本辅助签发。
