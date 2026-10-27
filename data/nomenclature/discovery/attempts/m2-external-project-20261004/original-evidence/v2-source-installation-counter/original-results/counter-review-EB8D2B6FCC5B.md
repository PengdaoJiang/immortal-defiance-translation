# v2 来源安装独立技术反审

本次 C 的真实身份为 `01a1057e-90fe-7810-bd7c-e6dcace21d0a`，取自本 job `stdout.jsonl` 首条 `thread.started`；本 job request 指定 GPT-6 Astra / xhigh。受审 P 为 `01a10565-212e-7003-89d7-90dd60116634`，其 request 为 completed，与其 `thread.started` 一致。未使用 owner 或继承环境 ID 署名。本稿是独立技术反审，等待主任务裁定；不签发文学接受、PROJECT 接受或正式安装。

已先读仓库 `AGENTS.md`，按宿主提供的现行入口及本份短任务执行，未重读入口历史。已全文核读 P 的 handoff、patch、tests，锁分别为：

| 受审文件 | SHA-256 |
| --- | --- |
| handoff.md | C8BD5FC0A4D2E58EBBF3EA2BFFF20B1E641DAD2AEAB1F9847A3C409FFE208C7F |
| candidate-source-registry-v2.patch | 7F26E89731801B6FDD4FD6700083FAEC937FE2AC65F44C36DB6EF3565CAFEBA6 |
| candidate-source-registry-v2-tests.py | A0679BF41E485FEA55EEE2659F6DFD413EA3082E8606517C753648722DA0B6E3 |

技术结论：建议原样采用 P 的补丁，限于修复 v2 来源安装的 route 错配。本 job 的 [adopted-source-registry-v2.patch](adopted-source-registry-v2.patch) 与 P patch 字节、哈希相同；无需代码返修。这里的 adopted 文件名仅表示 C 推荐的精确载荷，A 尚未作出裁定。该补丁不能使当前真实全池立即可安装：除已知整体 388 错误外，结构对账还识别出 17 个当前未选的追加来源，详见下表。

原函数 `_validate_m2_repair_source_registry` 确会在追加来源时读取旧 recall producer projection，并允许旧投影精确行或任意 supported Chinese-origin 引用进入后续检查。它没有当前 TP-only external_claims 的消费入口。P 将 v2 调用换到同次完整中文 `validate_nomenclature` 通过之后，来源选择改为当前 positive group 的 required_claim_ids，加上真正通过 inherited-chain 验证的 member source_ids。这解决了 v2 对旧来源追加投影的错误依赖，也使 TP-only 已审外部结论具有正常入口。

对 report 的信任边界已查清。新 helper 只有一个生产调用点，位于 `_assemble_m2_external_repair`；它拿到的是前一条 `validate_nomenclature(corpus, critical, nomenclature_dir=candidate_nom, research_sources_path=candidate_sources, receipt_path=candidate_registry, ..., _chinese_only=True)` 实际返回的同一对象。装配器先要求 valid 和 chinese_research_complete，helper 再要求 screening valid/complete。候选目录中伪造的 validation.json 不参与这个过程。独立测试断言对象 identity 和路径参数一致，并使无效实际候选在 helper 之前被拒绝。helper 是内部选择检查，单独传入自造 valid 字典不能当作安装凭据；本补丁没有增加这样的外部入口，也没有为此增设证明层。

来源表与当前解释的绑定来自现有 validator，而非一个有效标志：NOM required_claim_ids 必须真实存在、supported、归属于当前 group 的 item；member claim_ids/source_ids 必须等于当前选中 NOM claims 或 TP-only external_claims 的关系。继承验证继续检查真实 P/C/A 锁、独立身份、当前 member projection、来源元数据、局部锚点及已审范围。来源 ID 唯一性、元数据枚举组合、外证资格、语言与平台禁项也仍由同次 validator 执行。失锁、改源、伪加 member source_id、改 selected claim source 均在实际装配路径拒绝。

前缀比较覆盖正式 TSV 的全部字段和全部行序，不固定为一个宽松的“74 个 ID”集合；当前正式行数恰为 74。字段漂移、次序漂移分别有负例。重复来源在完整 validator 被拒。新 helper 也不因历史 supported claim 尚存在就放行未选追加来源，独立负例对此作了验证。

PROJECT 仍沿原顺序执行真实 receipt scope 解析、snapshot 独立 P/C/A 及覆盖检查，缺 PROJECT 链或缺当前 group 审查覆盖均拒绝。M0/M1、旧 snapshot 锁、旧英文表不得变更、原子事务及安装后 QA 的代码未改。AST 对照确认：除 `_assemble_m2_external_repair` 外，原有所有顶层函数源码完全相同；只新增一个 helper。非 v2 原函数和所有原非 v2 调用点保留，旧来源 projection 精确漂移负例继续拒绝。

真实候选只作本范围结构对账，未重新执行全池文学验证，也未展开 evidence 链或未选历史正文。[current-source-audit.json](current-source-audit.json) 记录了实际输入哈希。`root-m2-combined-20261004-m/validation.json` 保存的 screening 为 3765/3765，valid/complete=true，screening 锁与当前 dispositions 文件一致，1449 个已验证 inherited group ID 与当前声明一致；整体 valid=false，388 errors。本任务没有把该保存报告当作新的实际 validate 输出供安装使用。

来源共 840 行：正式前缀 74 行完全一致，无重复 ID；追加 766 行，749 行属于当前选择，17 行不属于。当前 required_claim_ids 为 1667，涉及 573 个 NOM 来源；TP external_claims 涉及 210 个来源，其中 177 个不在 NOM 来源集合。member source_ids 与相应所选 claim/source 集合无差异，所选来源均能在候选注册表找到。这是结构消费计数，不是额外研究完成数或新接受数量。

以下 17 行都没有当前 required_claim_ids 或 TP external_claims 的引用。表中的 supported/superseded 只是现有 TSV 状态原值，不表示本 C 认可历史结论；仅提取了 ID、item、source、status 字段，没有重读其 claim 正文。

| 未选追加来源 ID | 候选 chinese-origins 中现有引用事实 |
| --- | --- |
| SRC-CCDI-XIAOTI-RENZHI-BEN | ZHOR-003889 → NOM-002030，supported |
| SRC-EDUCLOUD-DAYIN-CHAOSHI | ZHOR-003990 → NOM-002121，supported |
| SRC-CPC-12371-XINGHUO-LIAOYUAN | ZHOR-004654 → NOM-002722，supported |
| SRC-GMW-QINGYUAN-KANSHAN | ZHOR-005312 → NOM-003285，supported |
| SRC-AHTCM-YUANYIN | ZHOR-003926 → NOM-002061，supported |
| SRC-BJ-LANDSCAPE-BLUE-ROSE | ZHOR-005042 → NOM-003059，supported |
| SRC-BUCM-SIX-QI-YINYANG | ZHOR-004396 → NOM-002494；ZHOR-004398 → NOM-002495，均 supported |
| SRC-CDA-NEIDAN-SHENWAI | ZHOR-003950 → NOM-002084，supported |
| SRC-GB-STANDARD | ZHOR-005053 → NOM-003068；ZHOR-005115 → NOM-003123，均 supported |
| SRC-HUBEI-ANCESTRAL-RESIDENCE-RITE | ZHOR-004632 → NOM-002703，supported |
| SRC-TCMB-METEOR-HAMMER | ZHOR-004495 → NOM-002585，supported |
| SRC-UCAS-CLASSICAL-SWORD-DANCE | ZHOR-004930 → NOM-002973，supported |
| SRC-UIBE-IZUMO-MEMORY | ZHOR-005143 → NOM-003146，supported |
| SRC-YAAN-MENGSHAN-DISCIPLE | ZHOR-003830 → NOM-001991，supported |
| SRC-M2-L499B-008 | ZHOR-012868 → NOM-000299，superseded |
| SRC-M2-L499B-009 | ZHOR-012869 → NOM-000299，superseded |
| SRC-M2-L499A-040 | 没有 Chinese-origin source_id 引用，也没有当前 TP external_claim 引用 |

因此，原星火来源的旧 projection 漂移诊断会从 v2 消失，但该来源仍因没有当前选择而不能追加。17 行差异不应被报告成已解决。14 个来源仍被 16 条历史 supported 行引用；按当前 `validate_nomenclature` 对 supported 行的 known source 检查，直接删除这 14 个来源会产生对应 unknown source_id 错误。因此此表不是删表指令，也不能用放行全部 unused、恢复旧 recall projection 或把历史 supported 等同当前采用来消错。主任务须沿已有审裁处理这些具体装配关系；本 C 未改候选来源表、历史 claim 状态或任何文学选择，未建立新研究队列。

实际执行 `python -B counter-source-tests.py`：85/85 通过，0 failure、0 error。其中复用 P 的 65 项检查，省略其两项真实历史文学 dossier 测试，避免为本技术任务重新读取无关锁稿；另有 19 项本 C 的实际装配正负检查和 1 项静态全函数/调用点检查。P 原测试只在内存加载新 helper，本 C 同时在内存加载完整 patch 的 helper 与装配调用点，未把“旧装配代码上的夹具通过”当作新路径验证。运行记录见 [test-results.txt](test-results.txt) 与 [test-results.json](test-results.json)。

测试中的 corpus、P/C/A task ID、receipt 与 gate 均为明确标记的合成夹具；M0/M1 基础读取使用夹具替身，不是一次新的正式 M0/M1 验收。有效 NOM 与 TP-only 的实际 validator、来源选择、PROJECT 解析和 snapshot 检查运行未被有效标志替代。英语、平台、unverified-web/unknown 低质元数据、来源重复、未选追加、失锁和 PROJECT 漏项都有真实拒绝路径。`git apply --check` 对冻结 pipeline 通过，未应用 patch。

测试前后 37 个受保护输入的 SHA-256 一致，清单在 test-results.json；包括底本、patches、pipeline、正式来源、正式 nomenclature 表、receipts、gate、milestones、snapshot 及 P 三锁。pipeline 保持 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。M0/M1 没有被重做或改写，正式 M2/M3 状态没有晋升。所有产物及夹具仅写本 job；没有外查、辅助任务、正式表写入、receipt 签发或新验证体系。

本稿、精确 patch、脚本、检查输出的最终哈希见 [sha256.json](sha256.json)。本 C 到交稿停止；补丁采用须由未参与本 P/C 的真实 A 裁定，正式装配和最终 PROJECT 仍由主任务按既有路线负责。
