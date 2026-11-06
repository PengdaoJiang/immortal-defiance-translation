# V12 SU1785–1788：已裁首片窄安装准备

技术辅助：`/root/m6_v12_install_support_sol`。2026-11-06，Asia/Shanghai。准确ready、两件实际payload身份和唯一一次最终QA结果已先交根。当前仅M6、无暂停，根 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 唯一派工、正式组合、ID、安装及Git出口。本件只新增本文，不改正式units、源、M5、状态、包、metadata、台账/收据、旧锁、代码、宿主或Git；无派生/互投、远端、M7、效率研究、全库QA或安装。根已完整读并接受本片最终A；本件只核版本、直接边、准确载荷和机械QA，不作文学新审读或第四次裁判。

## 1. 冻结输出与真实独立身份

P `01a1aeda-b345-7b23-91cc-34b417e38d73`、C `01a1aeea-de13-7c83-8f0b-b5b6ab66b3eb`、A `01a1aefe-6cf7-7a12-a1af-6952413b09db` 三实际UUID彼此不同。逐一实核各宿主日志第一行恰为自己的thread.started，request身份一致、completed/exit0，明确请求gpt-6-astra/xhigh/default。不冻结可变整日志，不冒称独立服务端模型证明，不把owner或环境身份作作者。

| 角色 | 首event bytes | 首event raw SHA256 |
|---|---:|---|
| P | 77 | 6936D6189502315B11FFA1347179463C097D709436AEEB23117B15611C3C933C |
| C | 77 | 3F3449B5455354783CFD41DCF46CD24F59576FC6C02C88428C2AA85DC06B223F |
| A | 77 | 1F035D3F900BD20DCC7ADBB438836161E1D5A5EA877ED291FC6164C978369DC8 |

三self-lock及其9输出全部本次新核bytes/SHA；输出集合使用现有 `pipeline_governance.verify_handoff_files`。P self按C `/producer_artifacts`、C self按A `/locked_role_manifests` 的准确引用核同；A self为本次实际所选原件，不自循环嵌hash。P producer-reading第80、82行本人确认准确三原件和冻结；C reviewer_confirmation、A adjudicator_confirmation本人确认各自准确三输出。

| 目录（前缀 data/editorial/m6/v12/，文件output-locks.json） | bytes | raw SHA256 |
|---|---:|---|
| read-1785-1788-20261106/job-01 | 6397 | 4AC185C952DF5D58CFDA52A09601A61D08FD4485D16A91B1BB58CC0F2663C15B |
| counter-1785-1788-20261106/job-01 | 4336 | E53CDEDCFC297CE0259C4953AA4788B9A943386BFCFB458D05CB568B3F0BC314 |
| adjudication-1785-1788-20261106/job-01 | 5299 | 058F45C7A3884CA199067350CCA1A427A44B9246C372F0E73A93503AE39AA590 |

A三输出实核如下；P/C其余输出准确集合保留在上述各self-lock，不重嵌整链：

| 文件（前缀 data/editorial/m6/v12/adjudication-1785-1788-20261106/job-01/） | bytes | raw SHA256 |
|---|---:|---|
| adjudication.md | 18713 | F76B72851AFD6973C9EFB9A8385A1DE7A348E4B29C1EE260D8B265A284667541 |
| reading-scope.md | 5528 | 68FC7D641979EF15F2D99B43453F84CA9AC0BCB661630E04991AD676F55C5E81 |
| input-locks.json | 6564 | CB2A0F4BEBC5304DB94FE6D29F6569CA1254394A082EE659A7638B0B675D5F75 |

## 2. 准确直接输入、Git选择和现有reader

P `input-locks.json` 22064B/SHA `08909909DD6E3F23C50525BBA3520F878A2EF3CB4A3D83D6356E5898129CC2A1` 的 `/files/0`—`/files/48` 共49项，本辅助全部本次新核，不借“曾核同hash”冒称自己先前新核。普通项核准确领域原件，带git_revision的四base及邻1784核明确 `edb8cca217b424e02b647f79716cbddfaba9e7fc:path` blob；四current base独立核与该blob原字节相等。whole-file hash不冒称全表文学阅读。

C `input-locks.json` 10834B/SHA `30995D8046917F1C7E6CF060667C5AC107C4652CEAFD4DD390EAE9C560FC68AB` 的四 `/producer_artifacts`、`/selected_original_identity_table`、`/actual_read_groups` 均按各显式reader核合；各group的索引并集恰为49项且无漏重。A `/selected_original_identity_table` 精确指同P `/files`，`/read_selection_reference` 精确指同C `/actual_read_groups`，其 `/selected_git_originals/0` 选择器指同C明确原件及四read_pointers。这些是本次实际读取的准确身份表，不另复制全表；没有另一个未知运行依赖。

C/A明定另选原件为 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json`，准确Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`，2201042B/SHA `61FFC1672077FE94288E7B9EAF353A188D84E82748D3B5957BDB326FAE01BD58`。本次新核blob及四对象pointer可达；不checkout历史树。

P `/files/41` 的现有ORGANIZATIONS cultural producer.reading为1864601B/SHA `088D433E8207FB4D9980D3C61DB4848F6E7F05EFEF355FBD90C972A44FA04C95`。本次调用现有 `judgment_references.read_judgment_view`，核其 `original` 为同域cultural producer.json，2899365B/SHA `52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16`、source_git_commit为上述340d9c4e；现有reader一跳展开后与该明确签定Git original完整对象等价通过。此为技术表示/身份核验，不是重新文学审读整包；独立原件的内容视为opaque，不递归旧历史IO、build地址或嵌套旧锁。

所有必要新核只沿所选表、显式reader和明确Git版本；无按hash全局搜索、build复原、旧地址复活、alias/relocation表或新交接系统。邻1784的四段只属既有接缝范围，排除于217，未授邻章接受。

## 3. 准确四after、反向恢复和保护字段

唯一组合为上述四精确base加P `changes.json` `/changes`，5626B/SHA `6D4C5637D9B227715A6AF5819DF0C712E0D176B6EA9196A9577503BF871AD6B8` 的四个en after。每项完整before、field=en、target ID、sourceIDs和pointer实核；对应段critical hash逐一核合。各before/after UTF-8身份也逐项核合P self-lock `/changed_field_identities`，没有第5改。

| 目标/源对应 | 准确en指针 |
|---|---|
| SU-001787-T0004 / P0004 | /segments/3/en |
| SU-001787-T0049 / P0049 | /segments/48/en |
| SU-001788-T0032 / P0032 | /segments/31/en |
| SU-001788-T0039 / P0039 | /segments/38/en |

在内存对候选反向恢复四en后，四对象逐一完全等于base。因此其余213 en、四题、九完整段注及全部notes缺键状态、四unit-notes、段序、源绑定、draft状态和所有非en字段不变。九notes逐条完整字符串的bytes/SHA全部对照P `/existing_segment_notes` 新核；无需把九注全文或整表复制到本文。1787P1/P3/P5仍无notes键，不规整成空值。

1788P50完整segment与base相等，并实比有效 `local-surfaces-02/producer-successor/1788-P50-P2-carrier.jsonl` 的en及notes：252B en SHA `3E2E89A8CB27CFF15CCBD33276BA9ECE64DB70E24581A85E658CD2797FAE9B96`、243B完整note SHA `DE4ADCB840995AAE6676A658E311E7982BCF5646F8C4A6424602D1FF89EFB26A`。P2/C2/A2有效链与原RETURN_P历史均保留。

1787P12/P13两处完整en、P12完整118B note均保持base并与既有nine-sects-field-diff的三个准确after字段核同；两处 `Nine Sects and Thirteen Schools` 和 `twenty-one` 并存，118B整注SHA `72B6A67CDC1981DC256C8630EB94FC75940769968E5FEB9470ECB0C839FB73A6` 保留。不回退旧英语、不改源数字，不把本次技术安装变成命名新裁判。其他旧联合、三处源未知及所有声音/披露/条件限制均由原P/C/A保留。

## 4. 217段首次且唯一一次最终scoped QA

只从 `data/source/history/source-units-8E0A7047DCB2.jsonl` 与 `paragraphs-BFB1F7BD9B4C.jsonl` 按稳定IDs选4unit/217段，数量51/58/53/55。所有217段zh_critical hash与空patch_ids新核，单元critical绑定、段数、题、按序唯一的一对一sourceIDs覆盖及非空英语均核合；没有源重建。两源文件也已作为上述49直接输入新核原文件身份：1370066B/SHA `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141` 与80836528B/SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。整体critical `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0` 是继承绑定，不冒称重建或重hash整critical/clean baseline。

候选4份JSON raw在内存只读file接口供现有validator读取；status也仅当前header加准确4行draft投影，source corpus对象只4unit/217段。`validate_translation_units(validation_only=True, pilot_entry_authorized=False, formal_entry_authorized=False)` 首次且只调用一次，结果valid true、4 files、217/217完整覆盖、0 errors、0 warnings；每unit非空段51/58/53/55，四题存在，entry_authorized及production_authorized均false。没有使用全库target/status或源构建。

既有同代码/入口测试按授权继承V09技术契约所载结果，本次不重跑全套测试、不跑文学QA或同态217QA、不新设门。当前novel_pipeline.py实核1385984B/SHA `CAA2629C4CC5EFCC24B9C7056D02FE0868B650FCAC2AFE2594470F6AE8EF689B`；本次代码未改。validation-only不另授施工或文学接受。

## 5. 四unit准确payload身份；只写两件

本次实际payload严格为 `json.dumps(candidate, ensure_ascii=False, indent=2)+'\n'` 的UTF-8字节；每件实证与P锁定的逐字符串替换raw候选完全相等，既不改变P候选也不额外规整字段。以下before为本次准备时点；根随后合法安装后不要求current仍等旧before。

| translation/en/units/单元.json | before bytes | before raw SHA256 | after bytes | after raw SHA256 | 实际写集 |
|---|---:|---|---:|---|---|
| SU-001785 | 18593 | DFE39DEB35928671114CB22254701A89AFBA82EAA37BB5FAD490DA225588D624 | 18593 | DFE39DEB35928671114CB22254701A89AFBA82EAA37BB5FAD490DA225588D624 | 不写 |
| SU-001786 | 20314 | 43521898A2A491429B2DA92E27432FCAF4229458A08D6918073FECFE67E1AA3D | 20314 | 43521898A2A491429B2DA92E27432FCAF4229458A08D6918073FECFE67E1AA3D | 不写 |
| SU-001787 | 19375 | B50EE6E16EA956061F462F2FCA127B72C59E0A279090B8678B9BFC2753E808EC | 19379 | C5AC6A0FB12E562F2A175698FD6E50731A48B4B687EBA5D99C482F9A6ED54C95 | 写 |
| SU-001788 | 18812 | EFEAE1C7DB4143E2C3395B99A2FA0FE82774CAB1A1A2C8C95168CD11F8DA46E9 | 18814 | CBB444EA08A25003B4874AD3EB60ADFB1747E6E207BD7F1E5271D6552C5B5568 | 写 |

## 6. 控制保护与原子安装接点

以下准备时点raw身份均本次新核，只读记录供根保护；若根另有合法正式变更由根协调，本文不授额外权限：

| 文件 | bytes | raw SHA256 |
|---|---:|---|
| data/alignment/status.tsv | 756146 | 045FCF5A0B05D9A4D499D25AF2A19E631226DFD3FFC293E1BACB6E90FB9C583D |
| data/editorial/translation-work-packages.json | 11964 | 21A632DA6AE84C53A91A2E8DA39C8A571185B2FADF4B41C899E73A0A9176B221 |
| data/editorial/m5-full-draft-snapshot.json | 602430 | 3E224D1F94F4E2829D60A7E3B89B1B3378C8A6580F4C880BEEC79BC65B33A794 |
| data/editorial/full-draft-approval.json | 1685 | E03297A258F28789DF65CA536D8B1C69DCE1279A496AE6315071668BFB313C36 |
| data/editorial/bilingual-edit-approval.json | 358 | 42973B6E5B7427E08090610B96D7266452C9DE5730C0C4F2250AF5D85537C278 |
| translation/en/metadata.json | 5425 | 2C1A10215BD1245D7D94BAF14DBD5E58503B0387DD6BA79114014F972D34226C |
| data/governance/task-receipts.tsv | 2068249 | 83AB7FDF74F099C1B8D0C6ADFE384236321EED0F24CF618B574B93A57C36B7F2 |
| data/editorial/patches.json | 200802 | CDF90672DFD571B45CC2343DF85C199446D38F3B8C7B49487DAFE507CA1FD08E |

M5 accepted baseline仍继承 `676cd0d2361d45efea7d6967ba5e46fd247fc569`；四M5 production、卷dossier、旧局部链与继承命名原件均已在49项中核合，全部不入写集。M5 ZIP不可变且不入写集，未把重hash整ZIP当新前置。当前四units/status均draft，TR-V12.m6实读仍not-started，三卷级receipt指针null；不造分片subject/收据，不以分片A升级整卷。

`_prepare_install_evidence_handoff(payloads, None)` 对仅两实际变更文件只读通过；没有调用writer。根可重放上述冻结P四after并核current before、准确after raw身份、两不写unit和保护字段，复用本次唯一最终217段QA，沿现有 `_install_with_evidence_handoff(payloads, handoff=None, verify=...)` 安装；保留原bytes捕获和进程内失败回滚，不夸称崩溃事务。postverify只核准确payload、反向恢复/非en及源/M5/控制保护，不重跑同态217QA或整链。

本片技术准备无阻断。报告回读并交锁后停止，只此片，不等待别卷或新增队列。
