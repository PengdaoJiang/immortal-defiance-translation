# Dawn 既裁字段挂接提案

状态：实施提案，**不是 PROJECT 验收或 M2 接收**。仅含本 job 草稿；没有写正式表、receipt、gate、patch、旧锁稿或他人文件。本文及 JSON 不代签本任务身份；宿主按 `thread.started` 记录真实身份。

## 产物

- `item-fields.patch.json`：相对当前候选 `items.tsv` 的逐字段原值／采用值差分；每字段绑定 dawn P JSON 组件路径、整文件锁、canonical 组件锁、适用 C/A 与锚。
- `forms.append.tsv`：五条裁定称形，使用空闲 FORM-000546–000550。
- `identity-attachments.json`：既裁 P/C/A 责任链和身份挂接；1189、1199 当前值相符，只附链不改字段。

输入锁与宿主声明相符：当前 items `BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF`；forms `4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04`。

## 实际差分

| 条目 | 本提案差分 |
| --- | --- |
| NOM-000875 残夜 | 只更新 notes：区分题头短名、诗句、正文施术锚；保留初创耗力／日初借力条件及后期不作永久限制。 |
| NOM-000877 欲仙欲死 | 只更新 notes：保留常态毒程、暂压与转用例外、人物归因边界及未证最终根治。 |
| NOM-000878 炼魂 | 更新 notes、first_source_unit、context_anchor、depth、cultural_density、recurrence_scope、mistranslation_risk；由 524 P6 命名行为承接唯一活动中文 owner。 |
| NOM-000880 火妖灵军 | 只更新 notes：已有两位妖帅、八妖将及木韵／蝎金不再列作未知；保留未穷尽项和形态边界。 |
| NOM-000881 黑色石像 | 只更新 notes：区分活着的组织老祖、普通石材雕刻、膜拜变化、云妖残识及后炼分身阶段。 |
| NOM-001729 炼魂部落 | 只把 research_status 改为 deprecated，并在 notes 追加受限历史退出说明；旧 N1、批次、原作者／receipt 历史及原值空白的 canonical_owner_id 均保留。 |
| NOM-001189 三命之术、NOM-001199 三命神通 | 当前均已 deprecated，目标 NOM-001289 和限制说明与既裁相合；item-fields.patch 不含这两项字段改动，只在 identity-attachments 补实际 P/C/A 链。 |

NOM-000878 的“炼魂部落”及“炼魂宗”称形挂回同一妖灵组织，分别受限于部落阶段与 986 后改制称名。NOM-001729 保留历史身份并退出重复活动 owner。NOM-000189 毗卢旧宗、NOM-000188 炼魂术继续独立；没有改英文术语、NAME 或 M3 关系。没有重收 FORM-11/12，也未按重复锚造 form。

五个 proposed surface 在当前 forms 中均无同 item／surface 记录；FORM-000546–000550 均未使用。每条 form 在 JSON 中绑定其 producer 组件 C hash 与相应 C/A。

## 真实既裁链

Dawn 五项及 1729：

- P：`/root/r1_v06_rework_producer`；producer MD SHA `3F05E1D1413A353AB240E8BAF79B42B489DE274B57EDAAB931301116C409E15B`，JSON SHA `590B19D59569C4E6BA0FAE2D228569E5B18DD88B7417173303568AD0DF796A92`，payload SHA `117E0AA63BB93DC2E7ADD6E24F00AFB269CC861386FCAA700C8E7790BDFF9866`。
- C：`/root`，counter MD SHA `FF5AB1A600C2508D295DE1ABA5C95D0AAA06269C247CB62B3346134246C80E5E`。
- A：`/root/r1_n0_530_541_counter`，adjudication SHA `64167D2B40E75DE434706C9B53D51E3F4262CD81706B947E7E2CFDDF4EB3127A`；接受范围含五项新 N1 与明列有限附件，非 0044／0087 整批、非 M2 接收。

1189／1199 退出链：

- P：`/root/m2_178_200_close_read`，producer ledger SHA `69052F0C9793D992B0659C122CE825895B8AD613CDAD67D9F33832D46E3C9293`；两条记录 canonical C 分别为 `1FDDA94EB0B365412541E8E99D910FBE2A03DC838BFE4EE021090D32CE53DB67`、`EDC6D179585DE8879C2D3BAC185A2E83F501D57E10E08FB56D6151B1A6272728`。
- C：`/root`，counter MD SHA `5FAF0372EF0631E75351303FB1F486B6468C1333C0FAB6877DB83C3309100554`。
- A：`/root/r1_n1_seven_counter`，adjudication SHA `27C506A4658ACF91D1C6DFE1E6277D3A037E185C7B1508FD34A9F3DCEFEB9BBB`。

上述都是旧锁稿中的真实身份；本提案不冒用它们作为本次身份。

## 锚与字段核验

当前 critical 为 D758：`D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`，paragraph manifest SHA `86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB`。

- Dawn P JSON 的 78 个锁定段落锚，逐一核对当前 `critical_sha256` 和 source_line，均相同；SU-000973 与 SU-000986 两个题头文字及锁也相同。
- 1189／1199 使用的 SU-001450 P39–40、SU-001702 题头／P37–39、SU-001487 P55、SU-001711 P5 当前均无 patch_ids。其 D758 锚 hash 记录在两个 JSON 产物中。
- 退出链锁稿只给 AF047 全局／manifest 锁和选读集合摘要，没有为这些旧锚保存逐锚 historical hash。因此如实记录 D758 当前 hash 与“无局部 patch”；不宣称存在无法复算的逐锚旧／新摘要比较。没有发现影响本提案的局部锚差异。

仅用现行 pipeline `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294` 做字段／锚验证：`novel_pipeline.py` canonical payload hash 校核了 6 个 item 组件、5 个 form 组件及两条退出 P 记录，均与原锁相符；字段差分逐项对照当前原值及 producer revised_fields。没有运行 assembly，不以机械校验替代文学接受。
