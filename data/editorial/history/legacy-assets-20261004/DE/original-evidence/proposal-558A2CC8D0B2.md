# E组旧资产去冗余提案

**状态：待独立 Astra 审查；未合并、未接受。** 本 job 只提交提案，没有改动输入表、正式表、收据、gate 或主线代码。

## 输入范围与完整粗筛

六个输入均取自 scope 的 `snapshot_root`，逐一核对 SHA-256、字节数、表头并解析了全部数据行。六个路径合计 17,413 行出现次数；两份 seed 表逐字节相同，去重后是 17,278 行、五份不同内容。行数只表示已筛过的记录，不代表应重新做文学审读的配额。

| 路径（snapshot 内相对路径） | 锁定 SHA-256 | 全部行数 | 全池处置 |
|---|---|---:|---|
| `data/nomenclature/dossiers.tsv` | `2EE8478B4D99057F0B972BE71E1ED942C036A4E4E9B729F522B87482D70A9EFC` | 4,949 | 原字节保留；按状态和注记功能完整分流。继续作为逐项 M2/M3 判断的索引，只在当前选中且适用的判断链需要时消费；不因历史失效行恢复整包。 |
| `data/nomenclature/n0-inventory-coverage.tsv` | `B93C2175CA90613D30191767C1403BE0E9CA6C7A1E4E324A9EE021DBBC91083A` | 2,093 | 原字节保留为旧 N0 记录；不再要求全量重审/恢复，也不把旧义务记为已完成。逐范围 notes 保留作历史定位，不据其推导新考据任务。 |
| `data/nomenclature/m2-seed-obligations.tsv` | `0E94F394990F73016A37874B207883A52E945E5C9762A0AA31B85DAA1964D0F8` | 135 | 原字节保留为冻结旧 seed 输入；不强制为每个 seed 新建条目或填 canonical owner。100 个空 owner 槽不构成欠账。 |
| `build/staging/m2-repair-20260828-candidate/nomenclature/dossiers.tsv` | `C06343A60DA85CFDA157609ACC7686E20DC2B053C752407D5ABE83235F4C3BAC` | 8,008 | 原字节保留为候选/历史 dossier 索引；行内有效身份、关系、声源及限制说明不删，不据历史 status 自动恢复接受。 |
| `build/staging/m2-repair-20260828-candidate/nomenclature/n0-inventory-coverage.tsv` | `4C02DDE139E8383A6EADE33ECF666D329B1EE01D5F8DB4650EC2AF43D4EE5CAB` | 2,093 | 原字节保留为候选旧 N0 记录；不要求把候选与正式表统一成一次新文学审查。 |
| `build/staging/m2-repair-20260828-candidate/nomenclature/m2-seed-obligations.tsv` | `0E94F394990F73016A37874B207883A52E945E5C9762A0AA31B85DAA1964D0F8` | 135 | 与正式 seed 文件 SHA-256 完全相同，作为同一内容只审一次；保留原字节。 |

全表分流依据及范围：

- 两份 `dossiers.tsv` 的全部 12,957 行均核对了唯一 `dossier_id`、stage、status、batch 与逐行 notes。正式表为 M2 3,423／M3 1,526，accepted 1,970／superseded 2,979；候选表为 M2 6,482／M3 1,526，accepted 3,298／superseded 4,710。正式表 632 种 notes、候选表 2,387 种 notes 均作内容类目筛查：旧 producer 与生命周期/重连说明、replacement 链说明、计划包指针及其逐行文学/关系补注、M3 旧接受重开说明、final-recall 记录、候选全文补回记录、明确归并/同指记录。逐行文学注记和关系事实各不相同的部分全部保留；没有把状态或历史收据改写成当前接受。
- 正式 N0 表 2,093 个唯一 scope 中，`inventoried` 1,016、`no-new-items` 1,077；notes 有 1,046 个值，逐范围列名或无新称名声明。候选 N0 表同样覆盖 2,093 个唯一 scope，`inventoried` 1,337、`no-new-items` 756；2,093 条 notes 均不同，分别列出本书称名/条目 ID，或明确该范围未建立独立称名。整份保留，未从某些范围外推其他范围。
- 唯一 seed 文件的 135 个 obligation ID 均已解析；115 个不同中文表层、15 种 kind、A–D 深度及 100 个空 owner 槽均纳入分流。两个路径不重复计作 270 个独立文学判断。

## 实际消费口与提议差分

只读检查 `scripts/novel_pipeline.py`（观察时 SHA-256：`3DB91D5A904DC1CF00655EF8EC4A12D74A75C9B1FDF2D529A1626EB6DC8B0E71`）。附件 `edits.json` 为 Astra 提供逐字 old/new 片段和行号定位。

1. **旧 N0 全量重验与旧义务误标：建议修正 v2 报告路径。** `validate_nomenclature` 在约 8683 行仍对所有 profile 调用 `validate_n0_inventory_coverage`；v2 虽丢弃其 errors/warnings，却把全表/批次诊断写进 `historical_n0`，`nomenclature_markdown` 又将该账簿的 `complete` 称为“历史义务完成”。建议仅在 legacy v1 调用该 validator；v2 返回“保留、未重验”，并明确旧 2,093 范围复审/恢复义务已退役且没有被记作完成。这样保留历史事实，不运行无关旧批次诊断，也不制造完成声明。
2. **仍须保留的精确字节依赖。** v2 `m2-repair-assemble` 在 `_assemble_m2_external_repair` 对正式与候选 N0 文件作逐字节相等检查（约 7454–55 行）；M3 候选也检查冻结 N0 字节相等（约 16698–703 行）。建议保留这两处：它们只保护历史输入不被改写，不要求重新判读、恢复旧 N0 包或声称旧复审完成。M1 的独立对齐检查仍在 v2 事务的 `validate_chinese_alignment` 调用中（约 7469–74 行），本提案不触碰 M1。
3. **seed 无需再改。** v2 已在 `validate_nomenclature` 中以 `not external_route` 限定旧 seed 表加载（约 7919–22 行），并在 v2 中文投影中移除 `seed_obligations`（约 8978–83 行）。保留此现状即可；不要把 135 行重新引入 M2 v2 门禁或要求补 100 个 owner 空槽。
4. **dossier 表原样保留；不重复做在途兼容工作。** v2 `m2-repair-assemble` 进入 `_assemble_m2_external_repair` 后会调用 `validate_nomenclature`（约 15914–17、7459–63 行）；PROJECT 收据预检也调用同一 validator（约 7385–95 行）。其中 dossier 遍历和 active-row/批次链检查在约 7758–86 行，完成态覆盖检查在约 7792–800 行，故无关旧 active dossier 错误仍可能进入通用 report 并阻断收据接收。用户入口说明所述 `resume-m2-inherited-chain-decouple-20261004-c` 正在处理此问题。本稿不改这些 dossier 检查、不重建已裁 P/C/A 挂接、不提第二套绕过方案；只提出独立的旧 N0 消费修正。

### 保留边界

提案不删除任何 TSV 行或 notes，不改 status、task/receipt ID、source anchor、identity 或 owner，不恢复/补签旧历史链，也不把 N0 退役工作记成已完成。所选 M2 正向外源结论仍须其适用的独立 N1 链；dossier 内实际文学判断、主体、声源、关系、条件、歧义与证据定位继续供后续准确消费。纯索引与完全重复文字可共享审核判断，但这里没有将逐项不同的注记合并改写。

这份提案只到可审差分；不构成 M2 接受、正式表变更或 M3 授权。
