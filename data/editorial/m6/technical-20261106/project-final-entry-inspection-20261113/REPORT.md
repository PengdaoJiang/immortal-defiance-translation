# M6 PROJECT 最终接受入口：有限静态预查

实际检查任务：`/root/resume_translation_work/review_v10_whole_scope`。2026-11-13 UTC。检查期间主任务继续施工；最后只读见 HEAD `1e38a4809316b0d1362863f5bbd4c3227eae8e31`，不是冻结候选。此报告不是准入、文学批准、QA 或实际接受证据。

## 先给结论

1. **2079 单元滚动落稿不等于 PROJECT 接受。** 还须13卷及 TR-META 的完整有效 M6 链、全部正文/metadata 为 approved、跨卷全集连续性等有记录的独立文学审裁，以及真实独立的 M6 / PROJECT P→C→A 链。卷链可继承，不用重新换人重签未变全文；PROJECT 不能由协调者单凭百分比或技术 PASS 自授。
2. 已有正式阶段冻结命令 `freeze-stage M6`，以及只读最终状态命令 `milestones --m6-only`；它们都**不是现有轻量局部索引路径**。代码虽称 bounded，仍完整准备中文 corpus、检查完整当前目标、重放已接受 M5 归档。不能拿该命令做每片或日常进度查询，也不能因为本次发现入口而现在运行。
3. 最终接受至少新增/改变 M6 快照、确定性 ZIP、PROJECT approval、三项真实 PROJECT 收据/其领域 dossier、delivery decision+三锁。`master`、M7 approval/checksum/final-qa 和 build/master 均不在本任务范围；M6 accepted 后仍停。
4. 当前代码路径和 `data/editorial/milestones.json` 的一个归档展示路径不同，见下文。备份适配应跟实际最终字节和实际当前常量，不能提前放宽所有 history/build 文件或数据尺寸限制。

## A. 已有合同和当前小控制状态

依据 `docs/workflow/translation-production.md`：第85–102行规定 M6 继承 M5、全书条件、跨卷连续性、问题账本和真实三角色责任；第117–127行说明独立阶段历史归档、冻结命令、PROJECT 链；第5行及103–114行明确 M6 后停止和 M7边界。`data/editorial/milestones.json:224–257`规定 M6依赖M5、decision/lock均为 `bilingual_edit_approved`，不是单元落稿计数。

本人只读的三个当前小控制仍为：
- `data/editorial/bilingual-edit-approval.json`：not-started、无三收据/主体/时间。
- `data/editorial/m6-bilingual-approved-snapshot.json`：not-started、无文件集合/归档/机器事实。
- `data/editorial/delivery-gate.json`：full_draft_accepted=true；bilingual_edit_approved=false；local_master_accepted=false；后两锁组空。M5三项原锁已在位。

这只是字段观察，不是运行管线证明上游或当前质量通过。`translation-issues.tsv` 读了表头及现有一条 resolved 中等问题，**未运行问题账本验证，不能据此宣称所有高严重度清零**。

## B. 按已有流程排列的实际步骤（未来就绪后，非现在执行）

### 1. 收齐当前13卷与metadata的有效接受

每卷真实P/C/A、准确候选、局部后继和跨卷边界均要有现行有效证据。已有有效卷与 metadata 不因接管重签；局部返工只替代实际受影响的完整用法并保旧链。真正涉及全书术语、姓名、语域、人物声音及跨章/跨卷连续性的 PROJECT 阅读/裁决须保实质论证，不能用行数或自由文本“全部完成”代替。

`novel_pipeline.py:17725–17792` 的 `bilingual-approved-v1` 六个机器条件为：translation_qa_valid、all_source_units_approved、all_m6_work_packages_approved、metadata_approved、translation_issue_ledger_valid、no_unresolved_high_severity_translation_issues。实际段覆盖、英文非空、题名、状态和包链由下层验证器给出。当前最终事实须重新绑定最终版本，不能直接把最近一片 scoped QA 报告当全书报告。

### 2. 准备真实 PROJECT 候选及准确阶段快照

已有命令形状（此处只记录，未执行）：

`python -B -X pycache_prefix=<全新、未建立的外部路径> scripts/novel_pipeline.py freeze-stage M6`

入口 `command_freeze_stage` 在 `novel_pipeline.py:27409–27524`。无 `--m3-evidence-commit` 时调用 `m5_bounded_freeze.prepare_m6`；有该参数则退回 `run_build`，不是方便的轻量补文件开关。冻结要求 M5 accepted、M6尚未editorially accepted、六项机器事实全部通过和目标全集无缺文件。

冻结产物是：
- `data/editorial/history/M6-bilingual-approved.zip`
- `data/editorial/m6-bilingual-approved-snapshot.json`

快照绑定当前 critical SHA、M5 accepted evidence digest、完整 target-tree digest、ZIP SHA、2083项清单及机器事实。确定性ZIP写入由 `27378–27406` 完成；生成后调用实际 `validate_target_stage_snapshot` 验证，失败不能视为冻结成功。命令末尾明确说 stage record、Codex C/A receipts、artifact locks 仍是独立接受证据。因此 freeze 成功不是 PROJECT accepted。

完整 target tree 由 `17690–17707` 精确列为：2079个 `translation/en/units/SU-*.json`，另 `translation/en/metadata.json`、`data/alignment/status.tsv`、`data/editorial/translation-work-packages.json`、`data/editorial/translation-issues.tsv`，共2083文件。不是重新打包全Git/全部研究史。快照前的最终修改必须完成；若真实PROJECT审查又改这些目标文件，旧快照不能冒当前，必须按实际变化再处理最终冻结及依赖，不能改旧角色的签字。

### 3. PROJECT 的真实独立链和 approval

`validate_delivery_approval`（`novel_pipeline.py:18306–18428`）把 `bilingual-edit-approval.json` 映射到 **M6 / PROJECT**；通过 `validate_codex_artifact_receipts` 检查真实producer、review、accepted adjudication、引用和 governed subject，不能仅填写 approved。

现有approval固定字段为 schema_version、status、source_critical_sha256、translation_snapshot_sha256、producer_receipt_id、review_receipt_id、adjudication_receipt_id、dossier_path、updated_at、notes。最终三收据需实际不同任务、真实论证及准确输入/输出，source和snapshot绑定匹配；approved要时区明确时间及完整machine evidence。留文和未变卷责任可以精确继承，**本报告不替PROJECT角色指定虚构已读范围或伪造三收据**。

现有 `receipts-assemble --candidate <实际新收据TSV>`（`27809–27822`、`26459–26471`、`25224–25266`）可验证后原子追加真实incoming chains：全局只查registry结构，新输出及实际review ancestors查字节，不全历史重审；拒绝duplicate/overwrite，检测并发registry变化。它只登记收据，不自动把approval或delivery gate置为接受。所查CLI中未见“自动创建M6 PROJECT文学链”的命令；不得把这些技术函数当生产文学结论的替代。

### 4. 最后绑定delivery三锁，再核计算出的M6状态

`novel_pipeline.py:1275–1291`和`18258–18303`要求 `delivery-gate.json` 中 `bilingual_edit_approved` 对应三项准确artifact lock：
1. `data/editorial/bilingual-edit-approval.json`
2. `data/editorial/m6-bilingual-approved-snapshot.json`
3. `data/editorial/history/M6-bilingual-approved.zip`

必须真实PROJECT链及其冻结输入已经完成，才可由唯一正式出口做必要控制变更；保 full_draft_accepted 原锁和 local_master_accepted=false 不动。不能先设true逼验证器通过。

已有最终只读检查形状：

`python -B -X pycache_prefix=<另一个全新外部路径> scripts/novel_pipeline.py milestones --m6-only`

`27299–27345`返回实际M6 row、M5继承row、snapshot_complete、approval_complete；只有计算 `state == accepted` 才返回0。`19439–19506`把实际M6质量、快照与approval交 `_milestone_row`；`19100–19165`还要求M5 accepted、decision真、所有锁verified及machine_pass。任何一项不满足，不得用命令成功打印或coverage100%替代accepted。此路径不计算M7，不写build/reports全局报告；`--refresh`、`--m5-only`、editorial-store、alternate M3 evidence不能与`--m6-only`组合。

## C. 必须先解决的运行边界，不能把“bounded”误作无全源读取

实际静态展开：
- `m5_bounded_freeze.py:264–283`将 source/cleaning log/baseline/patches 等纳入guard，调用 `validate_baseline_manifest` 和 `_current_corpus_for_assembly`。
- `_current_corpus_for_assembly`（`novel_pipeline.py:24526–24535`）明确 `read_and_validate_baseline`、apply_patches、segment_corpus，然后拼接完整critical text并散列。**当前入口会做全源准备，不是复用此轮 pinned-source-index 的局部range读。**
- `m5_bounded_freeze.py:442–464`对全部2083当前target条目计算身份、校验全部units/metadata/work packages/issue ledger。
- `478–531`继承真正M5归档并调用原历史M5验证；不拿当前M6字节跟M5旧译稿要求相同。
- `validate_target_stage_snapshot`（`17897–18068`）核完整归档成员集/每项SHA及source/upstream身份，从临时归档重放units/metadata/packages/issues的质量事实，拒绝手填machine_facts自举。

所以，本报告**未证明现有freeze/status可直接遵守最新“不重扫全源、不例行全库重校验”约束**。全阶段验收确需其最终范围的真实机器证据，但调用之前必须明确区分必要最终验证与日常重复，并由正式出口确认受控执行路径与最新约束相容。若需要等价有界适配，只能针对这些实际入口依赖做后续独立技术处理，保同等源、当前全集、快照重放、上游与收据保证；本预查不设计新架构、未放宽任何检查、未授予全源扫描许可。不要为“看看状态”多跑上述命令，再冻结时重跑同一大工作。

可继承：已接受的M1–M5事实、真实旧P/C/A/不变卷scope/有效局部QA和固定源索引身份、明确旧源疑与现存完整注。不能继承成当前PASS：旧307 native、旧全书构建报告、M5旧target哈希、只覆盖单片的QA、未冻工作快照、未完成whole角色口头进度。最终CURRENT检查和独立PROJECT判断仍须针对最后准确版本；无需因取得新的主线程身份重签未变文学原件。

## D. 最终备份适配所需真实文件边界

### 确定会由阶段接受新增/改变的核心领域文件

- 上述 M6 snapshot JSON、M6 history ZIP。
- `data/editorial/bilingual-edit-approval.json`。
- `data/editorial/delivery-gate.json`，仅实际M6 decision与三锁必要差分。
- `data/governance/task-receipts.tsv`：真实PROJECT三条及确有必要的后继，旧前缀保留。
- 实际PROJECT P/C/A根、子件、必要真实输入及正式安装/验证记录，留在既有M6领域内；**确切路径、字节、大小和SHA现在尚不存在/未选，不预造名单或给泛域豁免**。
- 续作入口/完成记录按实际结果更新；这不是快照内目标正文的一部分。

整卷完成前的 units、alignment status、work-packages（以及真实需要时的metadata/issues）会按各卷安装变更；PROJECT冻结本身只是把它们纳入2083清单，不应无原因改写已批准正文。冻结/状态路径也不要求新增`build/master`、最终QA或M7控制。

### 一个现存路径不一致及尺寸未知

`data/editorial/milestones.json:240`仍列展示deliverable `build/stage-snapshots/M6-bilingual-approved.zip`；但实际常量`novel_pipeline.py:401–403`、冻结写入、快照validator和delivery required locks都使用 `data/editorial/history/M6-bilingual-approved.zip`。本次不改历史合同或造第二份ZIP。将来以实际受控写入/验证路径为准，并如需修正文档用最小明确处理，不借路径差异重建历史。

新M6 ZIP最终压缩尺寸及Git对象大小未测，不能据旧增量小包或M5归档体积认定现备份尺寸限制会通过。待真实冻结文件形成，才精确检查现备份路径白名单、对象/包上限及13/13和PROJECT状态边界，并独立审查必要适配；不得笼统解除保护或在未完成前装假archive。本次未读取备份builder，未判断其当前具体拒绝条件。

## E. M6后停止及本次非执行声明

M6 accepted 之后只交付准确结果/必要原频率备份；**不运行 `master`、M7全书总校、book-master-approval、local-master-checksums、final-qa、build/master、公开发布或共享变更**。`command_master`（27528起）虽以M6 accepted为技术前提，这不产生用户M7执行授权。

本次只读所述workflow、有关scripts代码及小控制/计划，未读取真实全源或全target、未全库/历史重扫；未运行QA、freeze、prepare、milestones、native、cold、安装或任何批准写入。未修改控制、正文、核心、旧锁；未commit/upload/派生/互投。只新增本REPORT。所有未来步骤仍以当时真实完成度、有效输入和用户最新约束为准。
