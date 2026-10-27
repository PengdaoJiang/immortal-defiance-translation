# M2挂接诊断与最小候选

**状态：未接受的诊断交接稿。** 只读核查；未修改源码、正式表、receipt、gate、锁稿或草稿数据，也未签发receipt。本稿不判定姓名或M2通过。

## 核查版本与边界

- 草稿：`build/cli-construction/root-m2-combined-20261004-l`，输入表3765/3765；manifest所锁 `input-dispositions.json` SHA-256：`1310A11211EDE2B36F0C7C15C2FDCC1C2FB2C2B696A91524312925056E097833`。
- 只读诊断：`validation.json` SHA-256 `DCF2CE8842A1C08D59D49F3A19799911B49C160E3A5860765671A74B6EE7493F`，报告388项错误；其中本任务范围为106条姓名receipt错配、13条NOM claim缺当前receipt、40条DOS历史链错误。
- 实际读取的 `scripts/novel_pipeline.py` SHA-256 为 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`，与冻结锁一致。
- 未读英文候选；未外查；不处理91项左右来源标签错误及121条uncertain源资格错误；不重审其他历史任务或整池输入。

## 1. 姓名C与文化C被错误合并

### 代码与数据事实

`_validate_m2_external_inherited_chain`（约6824行）把当前文化继承成员的 `name_analysis_ids` 列为成员投影。随后 `validate_nomenclature`（约8620行）对 `status=reviewed` 的姓名行取该 item 的 `accepted_m2_membership`；若它是文化 `inherited` membership，就要求 `name_analysis.review_receipt_id` 等于**当前文化继承链的counter-reviewer输出**。106条错误全部来自这项等同检查。它把“文化C接受了这个item的文化背景”误当成“文化C复审了该姓名结构”。

106行的旧 `review_receipt_id` 均可在草稿 `dossiers.tsv` 中按同一 `item_id` 找到完全相等的旧M2-N1 C receipt，且对应DOS行标为 `accepted`。结构分布为：title 78、daoist-name 17、meaning-name 4、han-surname-given 3、nickname 2、non-han-or-uncertain 2。三条 surname-given 记录是 NAME-000862「杨／森」、NAME-000886「李／广」、NAME-000689「幻／无相」。这些字段没有因当前文化C而变更。

我逐项定位了58个旧M2-N1批次：58个旧P、C文件均存在；每个C的 `item_reviews` 覆盖对应姓名行的item，且C锁定P的实际字节哈希。**这只证明旧P/C证据存在，不构成已接受的姓名审裁链。** 当前正式 `task-receipts.tsv` 不含这58条旧姓名C receipt。链结尾也不成立：14批虽有A文件，全部未锁当前C字节及subject；其中4批的P/C receipt编号看似相符但哈希与subject不符，另10批A指向其他旧P/C receipt。其余44批没有对应A文件。因此这106条旧姓名C不可按现有材料合法继承为已审姓名；这不是对106条中文结构逐项判错，也不能由当前文化C替代。

| 旧A状态 | 批次 | 对应NAME行数 |
|---|---|---:|
| A存在但错锁 | M2-N1-0077、0081、0082、0083、0085、0086、0087、0091、0093、0094、0096、0097、0099、0100 | 21 |
| A缺失 | M2-N1-0101、0103–0108、0110、0114–0115、0118、0120–0124、0126–0127、0129、0132–0139、0143–0149、0150–0151、0153–0155、0158–0161、0165 | 85 |

### 最小代码候选

保留 `name_analysis_ids` 的成员投影核对，但不要把姓名行原 `review_receipt_id` 与文化C收据作相等比较。对 `reviewed` 姓名沿既有 `dossiers.tsv` 与M2-N1 receipt链单独核对：同一item、确切C receipt、当前注册的P→C→A关系、accepted A、输出哈希与subject均须成立。不要仅凭DOS的 `accepted` 字样放行。该窄核对在当前草稿应继续拒绝这106行；不要清空receipt、把状态改为proposed，或将文化C换填成姓名C。

### 针对性正负验证

- 正例条件：独立姓名N1链的P/C/A及正式receipt有效，且C确实覆盖该姓名行；即使文化C不同，也应通过两条链各自的核验。
- 负例条件：姓名receipt不存在、属于别的item、旧A缺失／rework-required、A锁错C/subject、只提供当前文化C；都应拒绝姓名审核继承。
- 当前实测：58个item的P/C有证据，14个A错锁、44个A缺失；正式receipt表中没有这些旧M2-N1链的2026-08-28收据。不得报告106项通过。

## 2. TP96新NOM claims没有当前receipt

### 代码与数据事实

13条新增／修正claims为 `ZHOR-019252`–`ZHOR-019263` 与 `ZHOR-019266`，均为supported且 `evidence_receipt_id` 为空。它们恰好各自落在一个当前disposition组、共8组；group已锁定TP96的P/C/A与逐项证据，组内 `required_claim_ids`、`item_ids`、`input_ids` 对应准确，且这些组不伪称旧NOM文化C审过新claim字节。019266留在NOM-001154的TP-274组，019256辞书claim仍在同组，未撤掉李白来源。

现有schema已有合法表达：`chinese-origins.evidence_receipt_id` 是Task receipt外键，scope允许 `PROJECT`；M2 v2规定当前PROJECT producer绑定全部screening组，`group_reviews`／`group_adjudications`记录真实检查范围。因此无需为一个item新造多链注册表。错在claim级校验（约8517–8550行）把 `accepted_m2_membership` 当成每item唯一claim来源：新claim不属于旧 `inherited_chain.members.claim_ids`，却继承同item membership后仍被要求使用该membership的package producer；它没有 `batch_id`，也不接受PROJECT producer。故空receipt报错；填旧文化C也会倒署旧C审过新字节。

当前正式receipt表里唯一M2 PROJECT P/C/A分别为旧RCP-20260811-0900/0901/0902（superseded）及RCP-20260826-0301/0302/0303（stale）；没有可引用的本轮PROJECT receipt。不可用这些旧收据或自造ID填13格。

### 最小数据／代码候选

待真实当前PROJECT P/C/A形成后，仅给上述13条claim填当前PROJECT producer的真实receipt ID。校验器对每条claim沿现有 `required_claim_ids` 反查唯一disposition group，核对该group所列item/input及当前PROJECT对该组的实际检查；仅当claim不在旧inherited成员claim集合、而确在当前PROJECT受审组内时，按 `stage=M2, scope_id=PROJECT, role=producer, status=completed` 校验receipt，并跳过旧item-package producer相等式。其他claim继续走现有item-package／inherited分支。

### 针对性正负验证

- 正例：13条claim分别在上述8个组内、item与input匹配、当前PROJECT P有效且对应组确由C/A检查；PROJECT producer receipt通过。
- 负例：claim不在 `required_claim_ids`、item不匹配、claim非supported、组不在当前PROJECT实际检查范围，或引用旧stale/superseded PROJECT receipt；均拒绝。不得用“item有其他链”放行任意supported claim。
- 当前实测：13/13 claim映射唯一、组数8；本轮PROJECT receipt尚不存在，故数据层暂不应填值。

## 3. 0046历史附件被外层误算成直接采用

### 已有锁与误触发位置

`M2-SCREEN-M391-0341`当前组自身的P/C/A是2026-10-04 buddhist-stages链。组内 `inherited_chain.attachments` 又精确锁了旧 `M2-N1-0046` 的A、C、P三文件。`_validate_m2_external_inherited_chain`（约6824行）已检查：每附件在组 `evidence` 中、附件路径字节哈希正确、locked_by父件哈希正确、父件文本含附件SHA、且附件按旧A→C→P顺序接链。本次只读复核三项全部通过。旧原正式链也在receipt表中：0228 producer completed → 0527 counter-reviewer completed → 0827 adjudicator accepted，scope均为M2-N1-0046，输出路径与三个附件哈希一致。

误触发在 `validate_nomenclature` 约7877行：`referenced_paths` 当前取组全部 `evidence` 路径，包含三条纯附件；随后按dossier路径或receipt输出路径映射回整个 `research_batch_id=M2-N1-0046`。草稿中该batch共60条DOS：20条accepted，40条旧重做行在DOS表为superseded，正好导致40条 `referenced historical M2 chain is not accepted` 错误。被当前组锁作附件的旧链与后来同batch ID的非accepted重做行因此混同。

### 最小代码候选

只缩小外层“直接引用”集合：对每个组从 `evidence` 中剔除 `inherited_chain.attachments[*].artifact.path`，但将当前链 `producer`／`counter_review`／`adjudication` 的role artifact路径强制保留；其余未声明为附件的引用照旧检查。用此集合计算 `referenced_m2_batches`，其余直接采用判断不变。M391的三个旧原件仍在 `evidence` 并由内层哈希锁验证；当前P/C/A role路径仍直接审查。

### 针对性正负验证

- 正例：M391-0341的2026-10-04 P/C/A保持直接引用；三条0046附件哈希／父链仍全部有效；只排除40条由附件误引出的非accepted DOS错误。
- 负例：若不accepted的0046文件作为当前组P/C/A role artifact或未声明附件的直接evidence引用，路径仍进入 `referenced_m2_batches`，40条非accepted行继续报错。附件缺失于evidence、哈希错或父件未锁也仍由内层拒绝。

## 交接结论

本轮只提出上述窄修正。第一项旧姓名链的证据检查不能放宽：文化C错配是代码误判，但106条旧姓名审核自身目前也缺有效A／receipt链，不能全部继承。第二项应在当前PROJECT真实producer receipt生成后复用既有PROJECT路径。第三项保留直接采用非accepted旧链的拒绝，只把精确锁定的附件从外层直接采用推断中分开。`external_screening valid=true complete=true`及任何局部代码验证均不表示M2接受。

## 已执行的只读针对性核对

- 确认冻结pipeline哈希；从现有 `validation.json` 复核本范围106／13／40错误数；逐项映射106个姓名行至58个旧批次，核对P/C文件存在、C→P哈希、item覆盖及A文件状态。
- 对13条TP96 claims逐条确认：13/13均在唯一required-claim组内，组数8，item/input映射无重复，receipt当前均为空；当前正式表无新鲜M2 PROJECT receipt。
- 对M391-0341逐附件核对文件SHA、evidence成员、父件SHA与父文含子SHA，三条均通过。
- 对第三项候选路径规则做了只读内存正负断言：M391-0341的3个当前P/C/A role路径保留，3条0046附件仅从“直接引用推断”剔除；负例把旧0046 producer当直接引用，仍能反查M2-N1-0046并触发全部40条非accepted DOS。没有运行完整测试套件，也没有改动pipeline。
