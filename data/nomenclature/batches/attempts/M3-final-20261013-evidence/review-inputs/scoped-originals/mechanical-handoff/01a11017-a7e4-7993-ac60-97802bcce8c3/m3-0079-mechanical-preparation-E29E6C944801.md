# M3-N2N4-0079 机械准备交接

日期：2026-10-06  
本 job 身份：`thread.started` 第 1 行的 `thread_id` `01a11017-a7e4-7993-ac60-97802bcce8c3`（沿项目交接约定作为本次 task 身份）。  
状态：未接受的机械准备稿；不是文学 P/C/A，不含 0079 正式行或批准决定。

## 版本与可复用验证

- Pipeline `scripts/novel_pipeline.py`：`E5162A5ABACFB8EA2B7CC0B9EDA42935030DD0651584B45ABF4CD18C0B6D156C`。实际文件哈希相符。
- 继承 M1 定本锁：`D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。本任务未重建中文 critical text。
- M2 snapshot：`104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B`；中文 projection：`56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247`。实际 snapshot 文件哈希相符。
- 复用根已完成的同版本入口结果 `build/cli-construction/root-m2-project-pca-receipted-20261004-t/m3-entry-chinese-validation.json`，文件 SHA-256 `0CC9F9B3FF7C351C33C47F415B7ADD4423D9EB2F7E86190CEE557A724983ACC9`。报告为 `valid=true`、`chinese_research_complete=true`、3338 项（3318 active）、零 errors、24 项有界 warnings；`english_naming_complete=false`、接受的 M3 包为 0。故它只证明 M3 中文入口，不证明任何 M3 英文选择。依现行入口及 stage-view 裁定复用此结果；本任务未重跑 M0/M1/M2 全库校验。

## 0079 锁定输入与范围

- 0079 输入投影 `m3-first-production-20261006-a/job-01/m3-n2n4-0079-input.json`：`80ECF2CA4BE1B84AEA5F2AF4E5D1C815A37DF79857AC6C2B405EB7829C21E532`；该 job 的 `handoff-locks.json`：`48DF96EADA4FA335835D39D4CA9A0B6819FAE97847D560B3221411767897471E`。锁定范围为 94 个 active realm 项和 14 个现有 forms。
- 同 job 全书命中定位 `m3-n2n4-0079-hits.jsonl`：`746E87EB1AB4F32FDCD72621063B9CDF471433521C56772526847B5E7DD6C8CD`；输入交接记有 10,663 hit rows、12,168 occurrences、108 个 unique surfaces。命中只作定位，不能算 N4 已读或自动分配英文。
- N2：`n2-correspondence-research.md` `9DF1CD205492148B1447864C757701A701D2C7E9006606C13B34E169C0A5E45E`；`item-family-map.jsonl` `86E5C64B96741954A99AA429E66E4E6687DAE598659A4C2FEAB4F3BF5597CB0A`；handoff `8C8E29DD990D7178AC67AA9254ADF3120C148F3F2E3A452D3F122B1ED00A7229`。
- N3：`naming.md` `B2E4BECBEE7274639B3FD005B273BFB1BB6534DD9A66FF3D311C0DF6FC6A3856`；handoff `5F4295697C5116EA11ADD9A5CF97366A3E115AACBC188F60BE792F5DAD8796F3`。
- N4 已冻结部分：首批 job-05 的 `use-review.md` `28203A07127C7D2413E80979E7BADC960E30DF263952605BFCFA42EB5075CA51`、handoff `DD0283E53010F4FFBE598DE80641B9A6D8D1573B4628E200F3F1286505D5CC2D`、`reading-status.tsv` `BC527698E89B4D08B31C33A268BB5DAB2A3E53384C94B615ECFE710DB5F138E4`。它只完成部分实际用法；早期 d/job-01 续读未冻结，本任务未读取或消费。
- N4 已完成后期续读 d/job-02：`use-review.md` `BAE58F47A86EAFEF5B99CC485E7AD016A21296654EC5D80BE5250343657BD3FB`、`use-map.md` `4C69494B3F94893ADD9431315185DE37E388C3BD6BE84071167E9FB4C1679359`、`ordinal-map.md` `0061D47B45D7BC6BC1AAFCC4EB0E5FD8E333D45939B00FBF693F8974FA219BB0`、handoff `4F039360E7596469B5DA5B042AC7FD6FE6515EB2522446C5625B62BDA974A7E0`。完整 P 仍须吸收已读结果、接上后续早期用法，并把全量确切用例映射到其确认的英文方案。未冻结的早期用法附件不应阻挡已就绪文学内容送独立 C；根接齐后再并入。

以上列出的现存锁均按实际文件复核。未把宿主 request/stdout 作为研究输入，也未重写任何输入或他人稿。

## 预留编号核验

只读取 0078 `M3-N2N4-0078-row-proposals.json` 的正式 ID 元数据列用于避冲突，未读取或消费其文学内容。0078 当前新增范围为 ENPR-001712—001724、REND-003452—003461、ENT-000744—000753，与 0079 预留段不相交。

| 表 / ID | 当前正式行数与最大 ID | 0079 预留段 | 正式表冲突 |
|---|---:|---|---|
| english-precedents / ENPR | 1,711 / ENPR-001711 | ENPR-001801—002300 | 无 |
| rendering-candidates / REND | 3,451 / REND-003451 | REND-003601—004100 | 无 |
| terms / TERM | 760 / TERM-0760 | TERM-0801—1000 | 无 |
| entities / ENT | 743 / ENT-000743 | ENT-000801—000850 | 无 |
| dossiers / DOS | 8,008 / DOS-008008 | DOS-008101—008300 | 无 |

预留只防止并发碰号，不是必须用满的数量配额。只有完整 P 明确选择了新候选或新 owner 时才分配对应 ID；优先沿用经 P 确认的现有 canonical owner。此次未生成任何行或 ID。

## 现有投影接口

`data/nomenclature/schema.md` 与 pipeline 当前校验共同规定：M3 producer 根字段为 `schema_version`, `dossier_type`, `stage`, `batch_id`, `input_manifest_sha256`, `subject_sha256`, `item_records`；0079 的 `item_records` 须精确覆盖 94 个 item，每项锁 `m2_item_subject_sha256` 和 `item_subject_sha256`。`nomenclature_item_subject_sha256`（M3）包含项目的 M3 字段、英文 precedent/rendering 行、英文 `name-analysis`、所引 source metadata，以及 `m3_item_promotion_projection` 中的 owner、匹配 alias/variant 和 entity relation。包 subject 由 `m3_n2n4_batch_subject_sha256` 按稳定 item ID 集计算。不能在文学 P 锁定前制造 M3 subject 或假选择。

输入 manifest 沿用 `m3_n2n4_batch_input_manifest_sha256` 的现有协议：精确 M2 snapshot 文件哈希、已捕获中文 projection 哈希、以及排序后的每个 item 的 M2 subject；不另造哈希字段或语义。最终 producer 中的 `selected_rendering_id` 必须与最终候选表中该 item 唯一 approved rendering 相符；若记录 `n3_rendering_design.candidate_ids`，它须恰好覆盖该 item 的候选集。机械映射只转录 P 明确选择及其解释，不选择首选词、增写理由或批准新结论。

本次核对的实际 TSV 表头如下（均以正式文件首行复核）：

- `english-precedents.tsv`: `precedent_id, item_id, domain, english_form, sense_scope, source_id, locator, evidence_type, cultural_assumptions, strengths, risks, status, notes`
- `rendering-candidates.tsv`: `rendering_id, item_id, english_form, strategy, register, semantic_review, ecological_review, phonology_review, morphology_review, false_association_review, derivatives, status, review_receipt_id, notes`
- `name-analysis.tsv`: `name_analysis_id, item_id, structure_type, surname_zh, given_name_zh, pinyin_form, literal_elements, allusion_or_resonance, relationship_scope, disclosure_constraint, recommended_strategy, status, review_receipt_id, notes`
- `dossiers.tsv`: `dossier_id, item_id, stage, research_batch_id, dossier_path, producer_receipt_id, review_receipt_id, adjudication_receipt_id, status, notes`
- canonical promotion 表：`terms.tsv` (`term_id, zh, pinyin, category, en_preferred, en_forbidden, status, first_source_unit, definition_or_scope, evidence, notes`)、`entities.tsv` (`entity_id, zh_canonical, pinyin, category, en_preferred, status, first_source_unit, description, notes`)、`aliases.tsv` (`alias_id, entity_id, relation_type, zh_alias, en_alias, valid_from_unit, valid_to_unit, status, notes`)、`term-variants.tsv` (`term_variant_id, term_id, zh_variant, relation_type, first_source_unit, status, notes`)、`relations.tsv` (`relation_id, subject_entity_id, relation_type, object_entity_id, valid_from_unit, valid_to_unit, status, evidence_or_note`)。

中文 `items/forms/chinese-origins` 及 N0 coverage 属 M2 锁定输入，不由本机械投影改写。正式晋升仍需完整 candidate root（`nomenclature/`, `termbase/`, `research/sources.tsv`, 包 receipts）和现有 `m3-assemble` 原子校验；包 receipts 不单独并入。之后才走 `m3-receipts-assemble` 的 PROJECT 链和 `m3-snapshot-capture`。

## 同版本复用边界与接口缺口

静态核读发现当前没有安全的显式复用入口：对 schema v2 snapshot，`m3_n2n4_batch_input_manifest_sha256` 每次都会调用 `require_m2_external_acceptance_for_m3`；后者重建当前 corpus，并重验中文命名、snapshot、gate、M1 alignment 及 M0 继承。`validate_m3_n2n4_batch_artifacts` 又逐个 accepted package 调用该 manifest 函数。`assemble_m3_naming_system` 已在装配入口实际跑过一次相同 M2 检查，候选完整校验又会沿包逐次进入。因此直接复用同版本根报告的路径不存在；再次调用 manifest API 会重复未变中文基线校验。

最小候选接口供根另行裁定：以显式、只读、调用级参数把已锁定且与当前 pipeline、M2 snapshot 哈希和中文 projection 相符的 M2 验证结果传过 `m3_n2n4_batch_input_manifest_sha256` 与包验证调用链；默认无参数时保持现行严格行为。正式 `m3-assemble` 仍必须进行真实当前 M2 入口/漂移校验和完整 M3 candidate、receipt 检查，不能用旧报告跳过最终验证。此任务未改根代码、未造缓存，也未加绕过；没有必要的安全接口变更由根决定是否审理合入，且不应阻断就绪的文学 P/C 流转。

本任务没有冻结的完整 0079 文学 P，故没有生成行、候选 ID、producer subject/input-manifest hash、receipt 或 assembly candidate；这些字段不得用占位 hash 补齐。未运行测试或最终装配，仅复核锁、表头、ID 占用及上述现有函数调用路径。
