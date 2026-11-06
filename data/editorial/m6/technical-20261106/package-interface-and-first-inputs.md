# M6 窄机械接口与首批输入核对

技术辅助：`/root/m6_entry_support_sol`。核对时间：2026-11-06 00:53 UTC（Asia/Shanghai 08:53）。实查 HEAD：`edb8cca217b424e02b647f79716cbddfaba9e7fc`。

本件只解释现有接口、列首批文件身份与现存读者，不作文学判断、不分正式 ID、不登记收据或状态。继承主任务已通过的 `milestones --m6-only` 准入及 accepted M5 `676cd0d2361d45efea7d6967ba5e46fd247fc569`；本辅助没有重跑全量 QA、准入或冻结，也没有读整页执行入口、重审 M5、修改英文/正式表/Git index。

## 1. 连续分片与最终十四包：接口的准确边界

依据 `docs/workflow/translation-production.md` 的“Codex 独立任务链”“卷级三态”“M6”及现有实现：

- 固定交付包仍为 `TR-V01`—`TR-V13` 与 `TR-META`；卷内连续场景分片是安排审读、修订、反审和裁定的内部范围，不产生另一个正式里程碑或逐段 P/C/A 表。分片领域原件保留各自实际范围、准确版本、真实身份、独立判断与限制；不复制整链到每件输出。
- 主任务可以逐片滚动保留/交审，但最终组合必须覆盖包的完整有效正文、章题、源锚、适用 M5/命名/风格证据及必要交界。未变的真实生产与既有有效局部 A 保留原责任，不因组合换名重签。最终独立职责仍须实际读完整有效链及其适用实际用法；主任务的组合/核接口不代替文学终裁。
- 当前控制结构每包只有一组 M6 `producer_receipt_id` / `review_receipt_id` / `adjudication_receipt_id` 和一个指向 **producer** dossier 的 `dossier_path`。没有分片数组、自动多 A 合并或分片 subject 收据拼接接口；分片成果应作为最终有效包的领域证据被明确处置/引用，不得冒填另一包或直接把分片 subject 当完整卷 subject。
- 最终卷级 M6 三收据都必须是 `stage=M6`、同一 `scope_id`，P/C 为 `completed`，A 为 `accepted`，`task_id` 三者不同，三个输出路径不同，C 的 `review_of_receipt_id` 指 P，A 的该字段指 C。M5 producer 责任是继承输入，不是把 M5 收据直接填进要求 `stage=M6` 的字段。`scripts/pipeline_governance.py::validate_receipt_chain` 负责这些机器检查；没有自动判断文学覆盖或具体异议是否真正处置。
- 当前允许安全保留部分锁稿，但不能提前把卷状态登记成完成；也不能在部分交付时冻结 M6 全书快照或建立 M6 PROJECT 接受。最终全书接受另有 PROJECT 链，不由分片/十四包派单替代。

## 2. subject 与状态：哪些变化真正影响绑定

`scripts/novel_pipeline.py:17302` 的 `translation_work_package_scopes()` 从已验证卷计划按源顺序导出 `scope_id/kind/volume_id/source_unit_ids`；`TR-META` 则按 metadata source 顺序导出 `metadata_source_ids`。`translation_work_package_subject_sha256()`（17339）计算：

`canonical_payload_sha256({milestone_id, scope: 上述成员字段, target_documents: 按成员顺序的 governed_subject_payload(document)})`。

投影细则（`governed_subject_payload()`，1578）：递归剔除 `producer_receipt_id`、`review_receipt_id`、`adjudication_receipt_id`、`dossier_path`、`evidence_receipt_id`、`updated_at`、`captured_at`、`frozen_at` 和 `status`；其余字段保留。因而源 hash、单元/segment ID、源段对齐数组、英语、章题和 **notes（含 segment.notes）都在 subject 内**；数组次序也保留。仅状态或上述治理元数据变化不改变 subject，但仍改变文件 raw SHA。M5/M6 的 `milestone_id` 不同，故不能混用二者 subject。控制包本身的 notes 不在传入的 target documents 内，unit/metadata 内的 notes 则在。

状态需区分四层：

| 层 | 当前接口与要求 |
|---|---|
| segment | schema 没有 segment `status`，只允许 `target_segment_id/source_paragraph_ids/en/notes`；metadata 使用 `source_ids`。不要新增段状态字段。 |
| unit | JSON 顶层 `status` 为 `pilot-draft/draft/review/approved/stale`；`data/alignment/status.tsv` 的对应 `translation_status`、源 hash、卷与显示章号必须一致。不是 `translation/en/status.tsv`。 |
| package M6 | `not-started/in-review/approved/stale`。`not-started` 的五项 evidence 字段必须为 null。`in-review` 已要求 **整包所有 unit 至少 review**（完整覆盖、非空、所需章题齐）；只完成本批不能登记它。`approved` 要整包所有 unit approved 加完整有效三身份链。 |
| volume rollup | `build_translation_volume_rollup()`（18987）要求 unit 全数达到对应级别，且 package 的 `m6_reviewed` / `m6_approved` 为真；不是看平均数。`m6_reviewed` 还必须确有 C receipt，只有 in-review + P 不算 REVIEW complete。 |

`validate_translation_units()`（4062）不要求 unit 微型收据链，但 review/approved 必须覆盖完整源段、英文非空、有序且所需章题存在。单元 JSON 与 status.tsv 不一致会报错。`_translation_package_content_state()`（17367）及 `validate_translation_work_packages()`（17408）对完整卷成员布尔合取，不支持跳过尚未审过的成员。metadata 的单一顶层状态覆盖其全部 23 项，没有逐项状态；`TR-META` 的 in-review/approved 亦分别要求该完整文档为 review/approved。

只有真正完成整卷适用双语反审、修订闭合及连续性检查后，才登记卷 REVIEW 完成；只有最终完整有效链、metadata 卷题条件及全部 unit approved 满足时，才登记卷 APPROVED。旧 M5 archive/锁/producer 字节不随当前 M6 正文编辑回写或重冻；现有 `m5_historical=True` 分支刻意不拿现译文 subject 反向否认 M5 历史事实。

## 3. 问题账本与现有入口/测试

`validate_translation_issues()`（18413）读 `data/editorial/translation-issues.tsv`，固定字段为：`issue_id,scope_kind,scope_id,severity,category,status,summary,owner_task_id,resolution,updated_at,notes`（制表符分隔）。ID 为 `TGT-000001` 形；scope 是已知 `source-unit` / `target-segment` / `metadata-segment`，或 `book/BOOK`，不是卷包 scope。severity 为 low/medium/high/critical；status 为 open/in-review/resolved/waived；category 为 accuracy/omission/terminology/name/style/register/continuity/formatting/other。owner 必须是真实 canonical task 路径或 runtime UUID，updated_at 须带时区；resolved/waived 必须有 resolution。open/in-review 且 high/critical 才计入 `unresolved_high_severity_count`。这些检查不代替问题处置的文学证据。

现有可调用接口：

- `validate_translation_units(..., translation_dir=..., status_path=..., validation_only=True)`：适用于准确的窄临时 fixture；不会替分片释放命名 hold 或授予新写作权限。
- `validate_metadata_translation(metadata_source, translation_path=...)`：整份 metadata 的结构/覆盖/源 hash 检查。
- `validate_translation_work_packages(..., path=..., translation_dir=..., metadata_path=..., m5_historical=True)`：包级状态、subject 和实际所选收据链；不是分片安装命令。
- CLI `translation-qa` 默认只读已存单元源/对齐检查，不读 metadata 或做完整阶段接受；`--full-stage` 才走全局构建。本次未运行任一模式。
- CLI `milestones --m6-only` 是已有只读 bounded M6 准入/状态入口，不重放全局 M0–M4、不评 M7；主任务已运行，本次不重复。
- `freeze-stage M6` 是完整阶段归档入口，不用于首批或部分卷。全量 M6 完成时再按既有接收点执行；本件不触发。

已定位、可按需要选用的现有测试（本辅助只定位名称，未重跑）：

- `tests.test_pipeline.IntegrationTests.test_m6_chain_governs_a_continuous_package_not_each_unit`
- `tests.test_pipeline.IntegrationTests.test_work_package_scope_and_receipt_cap_are_derived_from_the_plan`
- `tests.test_pipeline.IntegrationTests.test_approved_unit_does_not_require_a_micro_receipt_chain`
- `tests.test_pipeline.IntegrationTests.test_translation_validator_rejects_schema_and_review_bypasses`
- `tests.test_current_qa_scope.WorkPackageReceiptScopeTests.test_actual_selected_chain_survives_unrelated_missing_history`
- `tests.test_current_qa_scope.WorkPackageReceiptScopeTests.test_selected_drift_identity_and_missing_receipt_cannot_inherit`
- `tests.test_milestones.MilestoneTests.test_open_high_severity_translation_issue_is_a_machine_blocker`
- `tests.test_milestones.MilestoneTests.test_translation_issue_owner_requires_canonical_codex_task_id`
- `tests.test_milestones.MilestoneTests.test_accepted_target_snapshot_is_historical_not_the_mutable_next_stage`
- `tests.test_m5_archive_rollback.ArchiveGuardTests`：原归档接受、过程中漂移和失败回滚的既有四项测试。

## 4. 首批准确分母与当前目标 bytes

以下 raw SHA256 均直接从当前文件计算。19 个 unit 均为 `draft`；其 paragraph_count 用已留源 `data/source/history/source-units-8E0A7047DCB2.jsonl` 仅匹配这 19 行取得，逐一等于当前目标唯一源段 ID 数，且 unit 内 source_critical_sha256 与该源行完全一致。这不是新全书 QA 或文学审读声明。

| 目标（均在 translation/en/units/） | 源段数 | 当前 raw SHA256 |
|---|---:|---|
| SU-000001.json | 100 | 08ECB9FA7DA64385083551D754C388B8678B52730C7B4B892ECE36729EAF13A2 |
| SU-000002.json | 40 | D73DC7F800D7EC75485FFB6A12E55FE57325E52EEC89988F5161EB99F368A3AA |
| SU-000003.json | 46 | 3074E1A8B238AE77F70517A52E614E493E9C0DF8B3DE2F3D0C5178642879F06C |
| SU-000004.json | 36 | 05F20AC2B56F5C188739657C531DEBBE0962EF81BC774BEE655BE754A82371EB |
| SU-000005.json | 37 | 5A6B6ECF2CFA594F7C67D248BB6F2DFD323A3698A61A68E63A6B7D6C05B8B7CC |
| SU-000006.json | 26 | C1730BD7CA6EC6260968DFF01E5484BAD12C2C26DC8294B984F730F091FE9AB8 |
| SU-000057.json | 35 | 234B9AC87C07348713E2B7659C2B9DC34B96EEEBC26298C4379DA2586619D8DC |
| SU-000058.json | 38 | 52E70DB1B0EDE9ADC0224E13FFB1D7B89A05FD54125F8F260A9E5C05BF74A781 |
| SU-000059.json | 37 | C7B910FBB77F0C3114760AADA184DF92600B7D8450B4AD2E227F2B4A0DED6C12 |
| SU-000060.json | 35 | 38511C98372B3F1FC85E07CD3501B6EBDA2A184E01E47C99DADE0230559246DC |
| SU-000061.json | 38 | BDDB45E9CA59A0F2F0D64A86F70F20794F8EC086F77E4E5EAF564DCAF3B60E47 |
| SU-000062.json | 38 | 010AA195D050A451518C1092BA6578964536D0E4E1205CA5E023E79614793DDB |
| SU-000063.json | 34 | E500D5F822102DC3317D98C1635E22D1A5641325FD371F942AA49287315EA3DE |
| SU-000126.json | 87 | 3BF28DE0AB6277C2C2D3348BA237572939AB924AB6064D77CF193EF1B8FDA107 |
| SU-000127.json | 52 | BCE45D3AF34EEAC102B45F38DA69635D6632C7CF74C5105E70EAB7703A49510D |
| SU-000128.json | 46 | 4A14AC54754BA5B44DAF4B0F1F8E618D406A992D642D82FCE8A001695C2004F2 |
| SU-000129.json | 95 | 4311CE6870B31A10DE7FB02F669C5B928B60F8AF8AD685D3858CE3C72382D0CC |
| SU-000130.json | 100 | 92F3C925A4B0F1D9BD4845E6CFDDA729DEB5F5A61E6F6CEB712DB9652A3B421A |
| SU-000131.json | 48 | 18DBB47F9242B84962156B217CFE97179133BB84397E95A256CA203D5C541CEB |

三片合计：`TR-V01 SU1–6 = 285`，`TR-V02 SU57–63 = 255`，`TR-V03 SU126–131 = 428`，共 `968` 源段。`translation/en/metadata.json` 为 draft、23 源项/23 segments，raw SHA256 `C0F0E0B1392EB2495494113312504F29AE6C5BF6FD6F0F9DE986DC4D8BD2F517`；其 source metadata hash 为 `E9B94EB1FFF5D5F5206A9360D5989966943240B22326CE91B5A07378054415B8`。23 项为 `PT-000001-P0001`—`P0010` 与 `V01-H`—`V13-H`。

## 5. 首批有效 M5/命名读者：精确现存入口，不恢复 build

下列是现有领域原件；它们的内容判断由原文学责任承担。本辅助仅定位读者和直接必要引用，没有把整个命名大表或完整上游链当新文学输入。

| 首批范围 | 直接 M5 生产说明（项目相对路径） |
|---|---|
| SU1 | `data/editorial/m5/local-20261025/early-new16-resumption/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU001.md`（SHA `0F533C87EA747B7037C5813456685EED575A7059108E1D8DD22629BA58BD7D7F`）；同域 `input-locks-SU001.json` 列完整 NEW16 直接输入路径/hash。 |
| SU2–4 | `data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/production-notes.md`（SHA `935F193D346BF0CDA99A72152494C9579AEB5672935FE22955293AE118496563`）；其中旧历史 hold 不能覆盖后继闭合。 |
| SU5 | `data/editorial/m5/local-20261028/v01-eight/production-notes.md`（SHA `D4CAB79FA1BD1A533C623B8020FDBB2111705773A417479A9F3283C4686BFC30`）。 |
| SU6 | `data/editorial/m5/local-20261025/early-su6-38-49/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU006.md`（SHA `13731BDCFF49A67F8F491C0A5CDF3DF89B15C7495B300A371DB2B0FCD36F370D`）；是卷 P 指定后继，不读更早版本替代它。 |
| SU57/59/60/62/63 | `data/editorial/m5/local-20261028/v02-six/production-notes.md`（SHA `197F3E555B5724025FC50874AD01277B405D800BDBE79518AB0C6C34B1EC92BA`），必须读其后继段至 SU060 最终闭合，不能停在前缀旧 hold。 |
| SU58 | `data/editorial/pilots/attempts/M4-20261018/m5-v02-20261022/production-notes.md`（SHA `B455AA69112A78763DBB89920CAF82A7F6155A12E2137E2816AF3A9726938F4D`）。 |
| SU61 | `data/editorial/m5/local-20261022/v02/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU61.md`（SHA `D1983B9AE54FF38887E4BA32536E7BC90C067CEDB91CA82489983760AA6973E2`）。 |
| SU126–131 | `data/editorial/m5/local-20261028/v03-126-134/production-notes.md`（SHA `A021F2775511ACEB6CC25CB5070487D6E78167BF0C8D039CE135B308FA65F9CF`）；该同域 `local-issues-01/`、`local-issues-02/` 下 P/C/A 是实际局部准用原件，完整路径与 SHA 由该说明第17、55行给出，不需另造镜像。 |
| TR-META 23项 | `data/editorial/m5/local-20261028/metadata/production-notes.md`（SHA `2FEFF6B64A53DED33D29E84D9B0FEA3DEFE0FBB0D1CFEFCF940CB088859CD788`）及同域 `input-manifest.json`（SHA `F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA`）；后者保全部23中文项、具体命名输入路径/hash，前者列 selected item 与适用理由。该 manifest 48条输入 path 当前全部存在；本辅助只核存在性，不冒重新哈希/文学复审48输入。 |

卷级当前 M5 导航保持原包，不作为分片文学验收：V01 `data/editorial/m5/local-20261028/v01-eight/volume-producer-reference-correction.md` → 原 `volume-producer-dossier.md` 与 `volume-input-manifest-reference-corrected.json`；V02 `data/editorial/m5/local-20261028/v02-119-125/volume-producer-dossier.md`；V03 `data/editorial/m5/local-20261028/v03-180-184/producer-registration.md` → 原 `volume-producer-dossier.md` 与 `volume-input-manifest-root-successor.json`。仅需按具体分片找相应直接领域读者，不要求辅助展开整卷其他章节的 backlog。

必要命名/源义边：

- SU1/SU6 的 NEW16 当前原件为 `data/nomenclature/batches/attempts/M3-N2N4-M5-NEW16-20261024.producer.json`、`.counter-review.json`、`.adjudication.json`；对应 SHA 及 actual-use 条目位置已在上述 SU1 input-locks 和 SU6 说明列明，按适用对象读，不全包重审。
- V02 当前说明明确：部分历史 actual-use/current-assets 使用现成 `scripts/editorial_delta.py::GitPinnedEditorialView`，固定 commit `242df26b1efe6139c420bf3d34b7f1e602ccaccb`，以说明所列原路径/fullSHA作 binding。该 reader 用 `git cat-file blob commit:path` 并校 SHA，不 checkout、不回落搜索、不恢复 build。不要把缺失旧地址变成“全文找 hash”任务。
- SU060P25 当前必须保目标完整正文 **和 segment.notes**。已有域 `data/editorial/m5/local-20261028/v02-six/local-issues/adjudication/adjudication.md`（SHA `B3DC04F6073E5BEC1BEA51FB88B12C3C0CDB39076D44EB3AEFCB50277D5EBD86`）及其锁定 `producer/proposals.jsonl`（SHA `94A37840EC239B988ED17C9E53241AB18C30467DD94094F98B0434D2867B82E9`）直接可读；只解除该段翻译消费 hold，中文残损仍 unresolved，不得删注或猜补。旧中文 A 仍在 `data/editorial/pilots/attempts/M4-20261018/m5-su60-local-interfaces-20261022/adjudication.md`。这不是新问题或重开 upstream。
- 风格的现存入口仍是 `docs/editorial/translation-style-guide.md` 与 `docs/editorial/taste-profile.md`；源文只消费生成 critical text/稳定锚。引用的旧 logs 中显示旧全局状态不自动形成当前 hold。

本批直接领域生产读者未发现缺口；没有建立任何 alias/迁移表。此结论只限上述实查入口，不证明每个继承 artifact 内每条历史地址均可作为当前运行依赖；具体后续实际消费者若遇一条必要边缺失，按该边原路径/fullSHA/明确 Git 版本报告即可。

## 6. 已启动四文学进程的窄参数核对

按主任务随后授权，读取四个准确 `job-01/request.json` 的 requested_model/requested_effort/pid，且只检查对应 Windows 进程的模型/effort 参数，不读凭据、全局配置、日志思考或其他工作内容：

| job相对目录 | PID | request 与实际启动命令 |
|---|---:|---|
| data/editorial/m6/v01/read-001-006-20261106/job-01 | 49648 | gpt-6-astra / xhigh，进程运行中，两参数均见于命令 |
| data/editorial/m6/v02/read-057-063-20261106/job-01 | 48012 | 同上 |
| data/editorial/m6/v03/read-126-131-20261106/job-01 | 28900 | 同上 |
| data/editorial/m6/metadata/read-20261106/job-01 | 25092 | 同上 |

这是宿主请求与本机启动参数一致性，不是独立服务端模型身份/实际推理档位证明。文学结果与独立职责由主任务后续实际接收，本辅助不等待或干预它们。

## 7. 结论与停止边界

首批输入身份/分母与上述直接读者足够进行既定范围的安全文学工作；本次没有发现需暂停首批的技术缺口。唯一需明确遵守的接口约束是：部分分片不能登记整包 in-review/approved，完整包正式链不能用分片 subject/旧 M5 stage 收据替代，unit/ledger 状态须同步，mandatory notes 属于有效受审 payload。是否文学接受仍由真实独立链决定。

本辅助至此停止；没有新增实现、框架、后台服务、持久协调系统或自动化，没有运行 M7、上传、push 或出版。
