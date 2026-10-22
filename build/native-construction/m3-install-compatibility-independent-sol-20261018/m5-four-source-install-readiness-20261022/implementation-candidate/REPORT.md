# 四源修最小技术部件候选（未接入）

责任 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol／xhigh／ordinary。

**可安全交接：两项私有可测代码差分已完成；不是完整源后继接线或安装就绪结论。** 根确认按此安全分界先交部件。正式 `scripts/novel_pipeline.py` 仍为 `4946CF6ECA18C65097FB166A4CC338B7FF5697F56C6074AC3F4AE304C88603A8`，未改代码／测试正式路径、收据、任何接受状态或M5稿。未运行guard、全QA、装配、源重生成或Git；未启用暂停研究。

## 实际候选和覆盖

`candidate.patch` 是相对4946的准确单hunk差分：只新增两个函数，108行；不复制整份源码。`source_delta_helpers.py`为同一108行的可测试文本。两函数目前**没有生产调用点**，不应只把它们合入就宣称缺口已闭。

- `_source_anchored_patch_delta` 复用既有 `validate_patch_ledger`。要求前态全部旧记录和ledger头完全保留，新增数量与已锁reviewed payload相同；逐条严格核kind／source_line／expected／singleton replacement／reason、approved、已存在issue与唯一ID。仅允许唯一组合出口为原null ID物化编号；若reviewed已有ID则不可改号。保原基线／应用模型，不允许第五补丁或悄改旧账。函数不判文学、不验证可读A的语义或自行签发收据；调用方必须先绑定真正P/C/A与准确前后见证。代码未硬编码四处中文，也未预纳未来源修。
- `_m1_reconstruct_unchanged_input_sha256` 保当前完整manifest，只将四个全局账本字节锁还原为准确旧manifest中的原锁；随后整个manifest必须等于旧物。段落hash、patch_ids、scope集合／顺序、邻域、其他字段一概不丢。还核真实旧P／receipt input、subject、distinct P/C/A及accepted链、selected输出字节覆盖，并按原path+hash读回比对原P，不能替代其可读档案。**它仅给必要相等性，不自行授予跨源继承；三个变化包不能借它免掉真正后继。** 新调用方须另验四账本确实只承接已接受的精确源差分，否则不得使用这一候选函数。

完整虚拟源码已编译；AST比较证明除新增两函数外原节点零变，所有原调用、M2同源限制、M3当前验证与无delta路线均未改。`test-results.json`中的虚拟候选SHA按LF重构计算，不冒作已落盘生产源码hash；后续实际落点仍须独立复验。

`targeted_tests.py`实际运行8个方法、51子例（8正／43拒绝），0 failure／0 error：

- 当前433记录ledger正常验证；准确四payload在明确 `FIXTURE-ONLY-*` 编号下通过既有补丁引擎，只有四行被改，段数不变。测试周边是合成字符串，不是重生成全书或新文学工件，未分配生产ID。
- 实读M1-V01-01／02／04／05四个旧canonical manifest与十二份真实P/C/A输出，采用既有selected reader逐份核字节，不重跑全registry输出／全M1。四原链无delta均过；V01-02保持全scope且只换四锁可精确还原旧input。
- 根据原manifest的实际source_line，四修对应V01-01一段、V01-04两段、V01-05一段；把其critical段hash改为已裁replacement的UTF-8 hash，三包都拒绝旧输入继承。这里不是完整新unit hash生成或未来三链通过证明。
- 错锚、错expected／replacement／reason、未批准、unknown issue、重复ID／锚、第五／漏修、旧记录修改、错基线；段／scope／邻域／patch_ids／锁集合或hash shape改变；同身份、错scope／review edge／input、未接受、未覆盖或漂移P/C/A输出、替换旧P可读内容，均拒绝。明细在结果文件。

初跑仅夹具带多余CRLF导致一个anchor error，已按既有接口修正夹具；事实保存在 `initial-run-note.md`。候选正文／正式引擎未因此改变。九项直接相关正式输入逐项前后hash一致（代码、四账本、M1 ledger、M2/M3 snapshots、registry），详见结果；并行M4／M5状态不是本次输入，不据其进展判漂移。

## 唯一组合出口下一步确需交付

无需重审全M1—M3；应物化准确变化，并由原文学作者确认精确输出，C/A处理真实变化及完整有效继承。当前四候选仍 `proposed`、null IDs；不得以测试fixture替换生产工件。

1. **四条准确源修与账本。** 复用原 `patch-candidates.json`（780D6326…B5117A）及原P/C/A；P1只为SU5P23／47P21／48P12／55P13分配真实patch_id、issue_id，并物化相应patches／issues／issue-scopes／typo候选所需真实增量及其锁。保持原expected／replacement／reason与四单行边界；48P20保原不是第五修。须交每个改变文件的不可变前态ref及候选ref（现成 `{path, sha256}`／output-locks `files`格式），不是只有总hash或事后覆盖的活路径。旧不可变文件可直接复用，不复制整树。
2. **三个实际M1后继及未变原链。** V01-01、04、05用既有 `m1-alignment-batch` P、counter-review、adjudication格式及receipt合同，锁真实新canonical input、subject及全包scope_records，明确局部改段／邻域与其余旧责任继承。原scope／段ID、分包稳定性须用真正生成结果确认；SU5的L264未决、SU55的64—70复合章界未决继续保留。其他包不因四个全局账本byte hash单独重签；需有准确前后账本见证后，按现成canonical manifest计算和原链核承。不能凭“未变”字符串放行。
3. **M2真实跨源前后见证。** 由实际新M2 P签署的既有input manifest／candidate output locks锁定旧新critical hash、以上四账本、生成段落／拓扑证据、三M1新链与未变链引用，以及原M2 snapshot／24目标前态和确切后继。既有 `accepted_successor.predecessor_files` 当前严格只有24目标，须原样保护；额外源／M1见证不能未经接线就塞进这张严格列表假称现函数已支持。可在既有P input manifest的普通锁定引用内承载必要文件；准确落点待真实组合工件到件后再最小接线、复验。必须由真实新M2 P/C/A承担实际跨源依赖／继承，不伪造未来链。NOM103／FORM266、NOM2029等实际源消费要逐项核承，不从critical总hash推导全池重裁，也不以词形未变跳过真实用途变化。
4. **M3后继沿上项证据承接。** 未变M3包仍保原P/C/A、原M2 input；只有在真实新M2链、准确源delta和当前完整item／shared claim／source／实际用途均核对后，才能扩展现 `_m2_accepted_successor_evidence`／`_m3_inherited_m2_input_sha256` 的跨源分支。有实际变化者另接其真实局部后继，不能普遍删source hash条件。当前同源限制仍原封不动；本稿没有造一个“跨源已批准”布尔值。M4没有被本稿改真，之后仅按其真实依赖与后继处理。

这些是现成工件合同的所需输入与尚缺接线边界，不是新文学门禁、统一installer框架、要求重新通读全书或全池重签。源重生成／M1三新链／跨源M2与M3分支实际接入／正式事务均未做，也不能由51个部件测试推定成功。此部件交根后安全停止，生产接入仍等文化M4闭合及不同技术核验。

实读和保护版本见本目录 `input-locks.json`；未变文学及只读readiness结论引用上级原REPORT与原锁，不复制旧源码／证据树。输出锁只覆盖本次私有成果。
