# 来源字段映射 P（2026-10-04）

状态：供独立反审的未接受草稿。真实 producer 身份由宿主从本次 `thread.started` 记录；本文不以 owner 或继承环境 ID 代签，也不写 receipt。

## 输入与锁

- 当前受审包：`build/cli-construction/root-m2-combined-20261004-l`。
- 原 `research/sources.tsv` SHA-256：`6943478E313B4CEC86BE935A4B80342D28CDB595FFDC8145233D805F6C8EAFA0`。
- 输入 `validation.json` SHA-256：`DCF2CE8842A1C08D59D49F3A19799911B49C160E3A5860765671A74B6EE7493F`；其中来源表错误占91行、106条错误。
- 冻结 `scripts/novel_pipeline.py` SHA-256：`31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。
- 逐行校验锁、当前 `required_claim_ids`、成员 `external_claims` 的最小链接、C/A证据路径和哈希均记在 [source-fields.patch.json](source-fields.patch.json)。完整候选在 [sources.candidate.tsv](sources.candidate.tsv)，SHA-256：`386AFD366DF6FDB747A9A1C35EEFDB29ED8EAAA0E598E9AA839F0CAD3292DF19`。

## 判断与投影

校验报错中的73行确为教育部辞书，保留 `dictionary` 与 `institutional`，只将不受现行组合表允许的 `institutional-terminology` 调整为 `authoritative-reference`。此映射没有提高 authority。另18行只把来源细分类型映射到现有广义枚举：经文载体归 `scripture-edition`，古籍转录归 `classical-text`，辞书聚合归 `dictionary`，政府、馆藏、个人转录页和学术／当代网页载体归 `institutional-reference`。其实际出版者、页面性质、转录版本、核读范围及资格限界继续由原 title、publisher、locator、allowed_use 和 notes 表达；不声称期刊已核为同行评审，也不把网页转录说成原刻或校勘本。

唯一连 tier 一并调整的是 `SRC-M2-L115-003`：它是台大托管、CBETA 2023.Q4 重排电子书，C/A明确不是大正藏原页影印。故将 `primary-source/classical-text/institutional` 投影为现有 `authoritative-reference/institutional-reference/institutional`，保留机构资格而不升为 primary authority。其他来源的 authority_level 均原样保留。

91行仅改 `tier` 和／或 `source_kind`：74行改 tier，18行改 source_kind；authority_level、source ID、语言、标题、出版者、URL、访问日期、allowed_use、notes及所有claim/disposition字节均不变。73条辞书中有2条当前没有被 `required_claim_ids` 或成员 external_claims选用；它们仍是候选来源登记行，故仅修正其来源类别，不新建或恢复claim。`SRC-M2-F198-0008` 另被一条 TP-only R07 inherited member external_claim引用；该claim与映射不动，source row类型改为广义枚举时仍保留其论文载体和二手资格。

来源资格复核限定在当前输入关系指向的C/A来源段，包括 religious-remaining、social-institutions、late-titles、cosmology-components、alchemy-body 与 literary115 的现行锁段；具体路径和锁哈希按source row收录于补丁。未外查、未增加来源或研究结论，也未改变小说适用、中文解释或TP内容。

## 验证

完整候选经冻结 pipeline 的 `validate_nomenclature`、中文only模式验证，来源表错误从106条降为0。锁定输入 `validation.json` 记388条总错误；这次向完整候选目录显式传入新sources文件的调用回报609条总错误、`valid=false`。两份报告总数不一致，本P不诊断其差额，也不裁定或关闭其余错误、不宣告M2接受。该结果不构成来源claim的文学接受；仍须独立反审本P，并由第三任务明确裁定。

没有发现需要新增枚举或改变来源事实才能表达的未决字段冲突；广义枚举的具体载体与资格仍由现存来源字段保留。正式root可据逐行补丁映射完整sources候选并重算member projections。
