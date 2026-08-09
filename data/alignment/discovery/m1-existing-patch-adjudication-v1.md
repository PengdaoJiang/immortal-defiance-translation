# M1 既有补丁第三方裁定 v1

- task_id: `/root/m1_patch_adjud`
- stage: `M1`
- role: independent adjudicator
- producer/counter artifact: `data/alignment/discovery/m1-existing-patch-audit-v1.md`
- producer/counter artifact sha256: `09D7C190F0012027EAA731F84D2D43B4D53F72C652ADAA0259572CACD5F50796`
- additional counter evidence: `data/alignment/discovery/m1-forensics-counter-review-v1.md`
- additional counter evidence sha256: `38213D6FA7C26C1B74FBF500F9F75982CC3ED0B54EA7BBACC267E6201D0E0257`
- candidate producer evidence: `data/alignment/discovery/m1-candidate-resolution-v1.md`
- candidate producer evidence sha256: `0256442C152D1477B1E0CDDD137DE6E7C0AF6DC8D00D07F25A9F058BEF36669B`
- adjudicated patch snapshot: `data/editorial/patches.json`
- patch snapshot sha256: `BD8C0A06F1959E57774A9FD27F9E09F9771175E368D541C2FCD5F4D132A57160`
- immutable baseline sha256: `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`
- examined critical sha256: `DB8287B5156B6D3331DC56A1B143720CE627B268716B651BFA5976C2F0C9EC04`
- examined source-units manifest sha256: `BB266DB43C218415B497DA9ADB1AC2DA0728CDD7A09CA7F4010A26DD556DC451`
- source restriction: 只使用不可变底本、当前 critical、当前 manifests 与全书内部平行用例；未使用外部中文见证、平台目录或任何英文版
- overall disposition: `changes-required`

## 1. 裁定结论

本裁定覆盖上述哈希锁定快照中的 **204 条补丁、958 个实际 occurrence**。最终分配为：

- **keep-approved：191 条，936 occurrence**；
- **withdraw：12 条，21 occurrence**；
- **rework：1 条，1 occurrence**。

`keep-approved` 的精确集合定义为：该 204 条快照中的全部 patch ID，减去下文逐项列明的 12 条 `withdraw` 与唯一的 `PATCH-STRUCT-0003`。这个补集定义绑定快照哈希，因而不存在遗漏或把日后新增补丁误纳入本次裁定的问题。

本裁定同意反审对八条非唯一修复的核心质疑，但不把“现形可成立”与“现形损坏而恢复不唯一”混成一种状态；同时推翻反审对 `PATCH-GLOBAL-0176` 的接受，并采纳另一独立反审对 `PATCH-M1-CAND-0030` 的反例。另有两条只是抹平文学动词／字形的规则 `PATCH-GLOBAL-0115`、`PATCH-GLOBAL-0116`，也应撤回。其余规则在本快照内维持批准。

## 2. 十二条 withdraw

| patch_id | occurrence / stable scope | 最终裁定 | 独立理由与落账动作 |
|---|---|---|---|
| `PATCH-GLOBAL-0043` | 1；L114592；`SU-001876` | **withdraw / unresolvable** | `最终，让走进了……`确定损坏，叙事施事可知是王林；但表层可补“他／王林”，逗号也有不止一种最小处理，单一底本不能证明现 replacement 恰为原字。恢复 diplomatic，修订既有 `ISSUE-MISSING-0001` 为未决，并新增 `ISSUE-MISSING-0001 → SU-001876 → unresolved-source-condition`。 |
| `PATCH-GLOBAL-0069` | 1；L44355；`SU-000688` | **withdraw / unresolvable** | `凌天候的剑气不再体内`可最小修为“不在体内”，也可补作“不再在体内”；二者分别保留位置义与时间变化义，邻文不能排他。恢复 diplomatic；新增专项 `ISSUE-M1-PATCH-0069`，并链接 `SU-000688 / unresolved-source-condition`。 |
| `PATCH-GLOBAL-0105` | 5；`SU-000255, SU-000277, SU-000284, SU-000591, SU-001163` | **withdraw / preserve** | `天之娇女`在题头及红蝶、李倩梅等女性角色语境中稳定复现，可作为有性别色彩的文学构词；`天之骄女`的内部多数形不能证明这五处均是讹字。恢复五处 diplomatic，留待 N1 作为中文异形／构词现象考据，不设 M1 未决阻断。 |
| `PATCH-GLOBAL-0115` | 2；L41840/L43682；`SU-000648, SU-000677` | **withdraw / preserve** | 两处均紧扣“夺目光芒”“彩虹七色”，`炫`本身承担炫目、闪耀意象；改为`绚丽`只是把透明的文学字形归一到高频形，不能称为唯一恢复。恢复 diplomatic。 |
| `PATCH-GLOBAL-0116` | 1；L121590；`SU-001992` | **withdraw / preserve** | 雪花先被写成“飞卷老高”，再“随风而散，漂落大地”；`漂落`可以同时承载漂移与落下，改`飘落`会削去动作复合，不是唯一校勘。恢复 diplomatic。 |
| `PATCH-GLOBAL-0121` | 4；`SU-000930, SU-001160, SU-001392, SU-001856` | **withdraw / preserve** | 四处都写速度或威力以爆发方式陡增，`爆增`是语义透明且与场景相合的强动作词；`暴增`只是另一常见字形。恢复 diplomatic，不按频次压平作者性动词。 |
| `PATCH-GLOBAL-0157` | 1；L8106；`SU-000160` | **withdraw / preserve** | 毒血穿入飓风并杀死其内小兽，`侵透`可把“侵入／穿透”压为攻击性动词；`浸透`会改写成浸泡式解释。现形可成立，恢复 diplomatic。 |
| `PATCH-GLOBAL-0159` | 1；L62731；`SU-000997` | **withdraw / preserve** | 黑虎盯住鹿群、下一刻将扑起；它可能伏低，也可能贴地爬行逼近。`爬在地上`本身是完整动作，改`趴`会替作者裁定姿态。恢复 diplomatic。 |
| `PATCH-GLOBAL-0171` | 1；L27435；`SU-000425` | **withdraw / preserve** | `门坎`可作为`门槛`的通行异形／口语字形，句义完整；同段`门砍`才是确定形误，故 `PATCH-GLOBAL-0172` 继续 keep-approved，不能由后者反推前者也错。恢复本条 diplomatic。 |
| `PATCH-GLOBAL-0176` | 2；L54996/L95451；`SU-000867, SU-001551` | **withdraw / preserve** | L54996 的“他这一生，留下眼泪的次数”可以表达一生曾留下泪水的次数；L95451 的否定式“没有留下眼泪”也可表达未留下／未显出泪水。全书还多次使用“眼中留下泪水”，说明这是作者性搭配而非两个孤立坏字。`PATCH-GLOBAL-0177` 对同段明确方向结构“从王林眼中留下→流下”仍 keep-approved；具体运动槽成立，不足以把泛用搭配全局改掉。 |
| `PATCH-GLOBAL-0185` | 1；L82082；`SU-001330` | **withdraw / preserve** | `无以伦比`可按近文言句法读作“无从与之伦比”，语义和节奏都完整；改为固定成语`无与伦比`会消去古典语气。恢复 diplomatic。 |
| `PATCH-M1-CAND-0030` | 1；L20340；`SU-000323` | **withdraw / preserve** | `露出一副奇异的景象`本身可成立，`副`可统摄整体面貌／情状；L7312 的“一幅奇异的景象”只证明另一量词也存在，不能排除本处。恢复 diplomatic；把候选状态改为 `preserve`，修订 `ISSUE-M1-CAND-0030` 为保留结论，并把现有 `repair-applied` 链改为 `review-context`，不得保留虚假的修复关系。 |

其中只有 `PATCH-GLOBAL-0043` 与 `PATCH-GLOBAL-0069` 属于“正文确定损坏、但字面恢复不唯一”，必须形成 `unresolved-source-condition` 并令相应 M1 scope 以 `unresolvable` 结案。其余十条的 diplomatic 字面均有正面可成立解释，结论是 `preserve`，不应为了显示谨慎而制造虚假的未决正文损坏；可在相应候选／问题说明或 `review-context` 中保存本裁定证据。

## 3. `PATCH-STRUCT-0003`：rework，不撤回删除

L41591 同时载有第七卷题和第659章题；补丁拆分后，`V07 名震罗天`与`SU-000644 第659章 离去`已经在这里开始。L41655 位于该单元结束与 `SU-000645 第660章 初入罗天`之间，只重复一次旧字形卷题。故删除 L41655 的文本判断唯一成立，`PATCH-STRUCT-0003` 不应 withdraw。

问题在追溯而非正文：删除行自然不会落入任何 paragraph/source-unit 的 `patch_ids`，现有台账又没有把这个跨界判断显式留给稳定 scope。实施时保持相同删除语义，并为既有 `ISSUE-STRUCT-0002` 新增三条关系：

1. `ISSUE-STRUCT-0002 → V07 → repair-applied`：卷题已在 L41591 建立，L41655 为重复；
2. `ISSUE-STRUCT-0002 → SU-000644 → review-context`：记录第659章是卷首及其结束边界；
3. `ISSUE-STRUCT-0002 → SU-000645 → review-context`：记录第660章前重复卷题被删。

补足三条关系后，本 patch 可从 `rework` 回到批准状态；不得为了获得自动映射而把已删卷题硬挂到任一正文段落。

## 4. 对其余 191 条的边界复核

其余 191 条为 `keep-approved`。这里不是以“反审没有点名”代替裁定，而是按修复类型复核后未发现需要再开者：

- 结构、章号、引号、空格和“罗云→罗天”均由紧邻卷章闭合或全书唯一设定锁定；
- 缺字、重字、施受关系和时序项均由句内语法及平行句排除了实质竞争恢复；
- 固定正字项只在没有可成立文学反义、异形或动作差别时保留，例如`一摸一样→一模一样`；
- `一副画／地图／星图／雷图`等量词项的中心语就是可展开的图画／图表，和 `PATCH-M1-CAND-0030` 的抽象`景象`不同，故前者维持；
- 泪水相关规则不作整族一刀切：`PATCH-GLOBAL-0012` 的具体“眼角……泪水”运动槽、`PATCH-GLOBAL-0023` 的正在流血泪状态及 `PATCH-GLOBAL-0177` 的“从眼中……”方向槽保留；只有泛化的 `PATCH-GLOBAL-0176` 撤回；
- `PATCH-M1-CAND-0007/0026/0034`分别由同场景词形、同句集合中心语和紧邻千年时间线唯一锁定，维持批准。

## 5. 实施顺序与失效约束

1. 先撤回十二条 active patch，完成两个 unresolved scope、十条 preserve 记录及 `PATCH-STRUCT-0003` 的三条追溯关系。
2. 重建 critical、paragraph/source-unit manifests 和 SQLite；不得沿用本报告所列旧 critical/manifests 哈希作为新快照。
3. 本裁定绑定的是旧 204 条输入快照；撤回后应由生产任务形成新的补丁审计工件，再由独立 counter-review 和后续 M1 批次链锁定。
4. 本裁定不批准 M1 闸门，不代表其余全文发现项已经处理，也不授权进入 M2、试译或正式翻译。
5. 本任务只新增本档案，未编辑 `patches.json`、issues、gate、script、receipts、baseline 或 generated artifacts。

## 6. 可复核断言

- adjudicated patch IDs：204 个；无重复；
- exact partition：191 keep-approved + 12 withdraw + 1 rework = 204；
- occurrence partition：936 + 21 + 1 = 958；
- withdraw exact IDs：`PATCH-GLOBAL-0043`, `PATCH-GLOBAL-0069`, `PATCH-GLOBAL-0105`, `PATCH-GLOBAL-0115`, `PATCH-GLOBAL-0116`, `PATCH-GLOBAL-0121`, `PATCH-GLOBAL-0157`, `PATCH-GLOBAL-0159`, `PATCH-GLOBAL-0171`, `PATCH-GLOBAL-0176`, `PATCH-GLOBAL-0185`, `PATCH-M1-CAND-0030`；
- rework exact ID：`PATCH-STRUCT-0003`；
- keep-approved exact IDs：上述 204 条哈希锁定快照的补集；
- immutable baseline 未被本任务修改。
