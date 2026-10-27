# M3 退役 owner 闭合：producer

状态：本 job 的精确候选，待独立反审与主任务裁定；未写正式表、收据或 gate。本稿只处理五条旧实体记录及 NOM-001729 的无 owner 归宿。

## 核定边界

现行 `items.tsv` 中 NOM-000620、NOM-000683、NOM-000813、NOM-001052、NOM-001082 均已 `deprecated` 且 `canonical_owner_id` 为空。既有中文裁定分别为 620→530、683→682、813→514、1052→431、1082→969。NOM-001729 也已 `deprecated`，没有旧 owner 指针；其现有活动归宿是 NOM-000878。

五条旧实体行仍为 `approved`，且各自旧 M3 item adjudication 曾记录对应 owner：0031/ENT-0237、0035/ENT-0272、0041/ENT-0348、0053/ENT-0491、0055/ENT-0501。此处只确认这些历史工件实际做过什么；不改写或倒签其锁稿。它们的历史 accepted 标签及首选英文值不随本候选成为当前可用命名。M2 当前正式接受尚未恢复，最终 M3 必须依正式新版本和完整独立链绑定。

## 精确实体表候选

`candidate-entities.tsv` 使用 `data/termbase/entities.tsv` 原列，不增列，只载五条 after 行。每条仅改 `status` 与 `description`；`entity_id`、中文主形、拼音、类别、`en_preferred`、首见单元、`notes` 均原样保留。

| ENT | 当前指向／理由 | `status` before → after | `description` before → after |
| --- | --- | --- | --- |
| ENT-0237 | NOM-000620 → NOM-000530 / ENT-0206；M2-N1-0027 的身份链与其独立反审已采纳，不靠同形自动合并。 | `approved` → `deprecated` | `Canonical M3 owner for NOM-000620; bounded to the accepted M2 person-name sense at SU-000616-P0014.` → `Retired historical M3 owner record for NOM-000620. Existing Chinese adjudication routes NOM-000620 to active NOM-000530 / ENT-0206. Preserve this record and its original name/rendering fields as history only; it is no longer a canonical owner.` |
| ENT-0272 | NOM-000683 → NOM-000682 / ENT-0271；仅同一落月村山体链。FORM-000533 已把受限表层“祁连山”挂到 NOM-000682。 | `approved` → `deprecated` | `Canonical M3 owner for NOM-000683; bounded to the accepted M2 place sense at SU-000674-P0009.` → `Retired historical M3 owner record for NOM-000683. Existing Chinese adjudication routes NOM-000683 to active NOM-000682 / ENT-0271. FORM-000533 keeps 祁连山 on NOM-000682 within the local mountain boundary; this entity and its prior rendering remain history only.` |
| ENT-0348 | NOM-000813 → NOM-000514 / ENT-0199；现行 item 是 M1 校后的“叶无忧”。旧 `夜无忧` 不再支持第二当前身份。 | `approved` → `deprecated` | `Canonical M3 owner for NOM-000813; bounded to the accepted M2 person-name sense at SU-000899-P0039.` → `Retired historical M3 owner record for NOM-000813. Existing identity adjudication routes NOM-000813 to NOM-000514 / ENT-0199. The pre-M1 夜无忧 record and its former M3 rendering are history only, not a current form, alias, variant, or second person.` |
| ENT-0491 | NOM-001052 → NOM-000431 / ENT-0166；射神车制作者同指；FORM-000535 已在目标项保留受限称形。 | `approved` → `deprecated` | `Canonical M3 owner for NOM-001052; bounded to the accepted M2 epithet sense at SU-001261-P0001.` → `Retired historical M3 owner record for NOM-001052. Existing Chinese adjudication routes NOM-001052 to NOM-000431 / ENT-0166. FORM-000535 retains 多宝上人 as a bounded form on NOM-000431; it does not reinstate this standalone owner or its former M3 rendering.` |
| ENT-0501 | NOM-001082 → NOM-000969 / ENT-0442；仅李倩梅失忆身份及父女称呼链；FORM-000423、000536 均留在目标项。 | `approved` → `deprecated` | `Canonical M3 owner for NOM-001082; bounded to the accepted M2 person-name sense at SU-001303-P0052.` → `Retired historical M3 owner record for NOM-001082. Existing Chinese adjudication routes NOM-001082 to NOM-000969 / ENT-0442. FORM-000536 (蓝月) and FORM-000423 (月儿) remain bounded forms on NOM-000969; neither reinstates this standalone owner or its former M3 rendering.` |

## 既有中文裁定锚（沿用，不重开研究）

- NOM-000620 → NOM-000530：`SU-000463-P0035`、`SU-000616-P0014`、`SU-000619-P0038`、`SU-000636-P0061`；沿用 M2-N1-0027 的同一紫系／天运子／天运七子经历链。
- NOM-000683 → NOM-000682：`SU-000674-P0002/P0009`、`SU-000677-P0027/P0037`；同一落月村山体，FORM-000533 保留受限表层。
- NOM-000813 → NOM-000514：活动姓名锚 `SU-000409-P0044`，身份照应 `SU-000425-P0025`；校前行锚 `SU-000899-P0039`，M1 已修复段为 `SU-000899-P0039/P0040/P0041/P0043`。旧夜字、旧姓夜分析、雷吉回忆及其披露限制仍按既有裁定保留为历史证据。
- NOM-001052 → NOM-000431：`SU-000291-P0029/P0036`、`SU-001261-P0001/P0002/P0003`；沿用射神车制作者生平互证，不将其它多宝称号或一般炼器者并入。
- NOM-001082 → NOM-000969：`SU-001213-P0047`、`SU-001303-P0046/P0047/P0052`、`SU-001305-P0046`；披露与父女称呼边界沿用既有裁定。
- NOM-001729 → NOM-000878：`SU-000524-P0006/P0007`、`SU-000986-P0001/P0002–P0006`；部落长式与后续改制称名属同一妖灵组织链，毗卢国 NOM-000189 和术法 NOM-000188 仍排除。
## 其它表行和实际消费

- `aliases.tsv`、`relations.tsv`、`terms.tsv`、`term-variants.tsv` 均未发现以这五个旧 ENT 为外键的行，也未发现将五个退役表层登记成术语或术语变体的行。无需新增 alias、relation 或 variant；不通过“无引用”删除旧实体，而以 `deprecated` 保留其历史记录。
- 目标实体行不改：NOM-000530/ENT-0206（旧 M3-N2N4-0027）、NOM-000682/ENT-0271（M3-N2N4-0035）、NOM-000514/ENT-0199（M3-N2N4-0026）、NOM-000431/ENT-0166（M3-N2N4-0022）、NOM-000969/ENT-0442（M3-N2N4-0049）。这些文件只锁定当时 owner 结果，不在此恢复 current acceptance。620 的合并不扩及 NOM-000951；683 不扩及别处山脉；813 的旧夜形不挂成叶无忧 alias；1052 与 1082 的旧 M3 首选值均不自动成为目标 owner 的英语 alias。
- NOM-001729 没有 `canonical_owner_id`，五表中也没有对应的旧 ENT 记录，因此没有第六条 owner 可退役。NOM-000878 当前由 ENT-0391 承载（旧 item adjudication 见 M3-N2N4-0044）；既有 FORM-000546 将“炼魂部落”以受限 `alias-surface` 归于 NOM-000878，FORM-000547 记录同一妖灵组织后续“炼魂宗”改制称名。二者均不改。该归宿不合并毗卢国 NOM-000189，也不合并术法 NOM-000188；不新造部落 owner 或英语表层。

## 检查与范围

对差分逐行核对：候选恰含五个已分配实体 ID，所有改动只在 `status`、`description`；目标 owner 和所有现有 forms、aliases、relations、terms、variants 行均未改。NOM-001729 的既有 NOM-000878/FORM-000546 归宿已核。未运行全库测试或宣布文学接受。输入与输出 SHA-256 见 `handoff-locks.json`。

本运行真实 `task_id` 为 `01a1145d-0557-7501-8841-39fe91c70315`，仅取自本 job 宿主 `stdout.jsonl` 的 `thread.started.thread_id`；未用 owner task ID 或继承环境值代签。交接仍需独立 C 审核和主任务显式裁定。