# M1 既有补丁独立反审 v1

- task_id: `/root/m1_existing_patch_audit`
- stage: `M1`
- role: independent counter-audit / discovery
- audited_patch_snapshot: `data/editorial/patches.json`
- patch_snapshot_sha256: `BD8C0A06F1959E57774A9FD27F9E09F9771175E368D541C2FCD5F4D132A57160`
- immutable_baseline: `仙逆.txt`
- baseline_sha256: `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`
- rebuilt_critical_sha256: `DB8287B5156B6D3331DC56A1B143720CE627B268716B651BFA5976C2F0C9EC04`
- source_units_manifest_sha256: `BB266DB43C218415B497DA9ADB1AC2DA0728CDD7A09CA7F4010A26DD556DC451`
- paragraphs_manifest_sha256: `7627D59E7ACCF32BDE5A41C5BA3CA7A453BD014A8C5D88FF56FBA5FE6A67C224`
- volumes_manifest_sha256: `7AF50FDDF0B3C4DC26473CA1BD4D2BC1EBA2B66218B885553C27046AD4DE3180`
- exclusion: 未使用外部中文见证本、平台目录或任何既有英译

## 1. 结论先行

本快照含 **204 条 approved patch record、958 个实际替换 occurrence**。逐条重放后，baseline hash、种类、锚点、声明次数、顺序与唯一显式依赖链均能成立；当前 manifests 可把除一条删除行以外的补丁追到 **692 个不同 source-unit scope**。

文学与校勘反审的结论是：

- **accepted：195 条，942 occurrence**。替换前字面在全部不同语境簇中均不能承担原句所需功能，或有相邻原文／全书同构用例把最小修复唯一化。
- **rework：1 条，1 occurrence**。`PATCH-STRUCT-0003` 的删除判断本身成立，但删除后的行不再进入 paragraph/source-unit manifest，现有数据没有留下显式跨 scope 追溯，不能以“机器不报错”代替证据链。
- **unresolvable：8 条，15 occurrence**。这些原字面或竞争修法具有可成立的文学、异形或句法解释，当前单一本地见证不能唯一支持现有 replacement；应撤回补丁、恢复 diplomatic 字面并登记未决条件。

因此，本报告**不接受当前 204 条补丁整体原样进入最终 M1 锁定**。须先处理下列九条净问题，再重建 critical text 和后续批次 subject hash。

## 2. 反审方法

1. 以不可变 baseline 逐行核验 17 条 `replace_line` 和 9 条 `replace_text` 的 `source_line`、完整 expected、同一行 occurrence 与上下文。
2. 按仓库规定顺序先应用行锚补丁，再依次重放 178 条 `replace_global`；不是在未修 baseline 上孤立计数。唯一依赖为 `PATCH-GLOBAL-0005 → PATCH-GLOBAL-0004`：完整短语先修后，余下 `冒然` 恰为 15 次。
3. 对每个 global rule 阅读全部命中；高频项按句法槽和左右搭配聚类后逐簇核读。`一摸一样` 290 次全属固定同一义，没有一次是“摸”动词边界；`至始至终` 115 次全属起讫副词；`不由的` 86 次全属趋向／情态补语；`说道这里` 28 次全是话语推进，不含“说：这里”的断句反例。
4. 对天然可能合法的叠词逐次人工排反例。`让让`、`没有没有`、`好似好似`、`王林王林` 等在本次命中中都处在单一语法槽内，不是对话复沓、叠用修辞或两个分句的边界；故 `PATCH-GLOBAL-0186–0207` 均可接受。
5. scope 映射以当前 `paragraphs.jsonl`、`source-units.jsonl`、`volumes.jsonl` 的稳定 ID 和 `patch_ids` 反向核验；多 scope 项在总表以数量、首末 ID 和 scope-set SHA256 前 16 位锁定集合。集合摘要算法为：按 scope ID 排序、以 `\n` 连接后取 UTF-8 SHA256。
6. “常见”“规范”或频次优势只作线索。若 diplomatic 字面本身可通、竞争修法无法排除，或替换会消去有意义的文学动词，结论必须是 `unresolvable`，不能把语言偏好冒充原文恢复。

## 3. 须撤回或返工的九条

| patch_id | scope / anchor | 结论 | 反例与裁定理由 | 净动作 |
|---|---|---|---|---|
| `PATCH-STRUCT-0003` | `V07/HEADING`；L41655；边界 `SU-000644→SU-000645` | **rework** | L41591 已同时给出第七卷题与659章，L41655 在660章前重复；删除内容正确。但删除后该 patch 不见于任何 paragraph/source-unit `patch_ids`，`issue-scopes.tsv` 也未给 `V07` 及相邻单元留下关系，故现有 scope mapping 不完整。 | 保留删除语义；为 `ISSUE-STRUCT-0002` 增加 `V07` 的 `repair-applied`，并以 `SU-000644`、`SU-000645` 的 `review-context` 明记跨界依据。 |
| `PATCH-GLOBAL-0043` | `SU-001876` / L114592 | **unresolvable** | `最终，让走进了……` 确定损坏，前文也确定施事是王林；但表层可恢复为“他走进了”“王林走进了”等，删逗号位置也有不同方案。单一本不能证明补入的恰是“他”。 | 撤回；保留原字面并登记缺字未决，翻译时只能按已知命题处理，不能伪称恢复了原词。 |
| `PATCH-GLOBAL-0069` | `SU-000688` / L44355 | **unresolvable** | `凌天候的剑气不再体内` 可最小修作“不在体内”，也可补作“不再在体内”；两者都与“否则早就全部放出”相容，均只需一次最小编辑。 | 撤回并登记二解，不替作者裁掉时间义。 |
| `PATCH-GLOBAL-0105` | `SU-000255, SU-000277, SU-000284, SU-000591, SU-001163`（题头1、正文4；5次） | **unresolvable** | `天之娇女` 在题头和不同女性角色语境中反复出现，本身可作有意的性别化构词；全书 `天之骄女` 26 次只证明另一字形占优，不能排除文学性“娇女”。 | 撤回五次归一化；将两种字形作为中文内部异体／构词问题留待名词考据，不先改原文。 |
| `PATCH-GLOBAL-0121` | `SU-000930, SU-001160, SU-001392, SU-001856`（4次） | **unresolvable** | 四处均写速度或威力骤然爆发，`爆增` 可作为透明而有力度的文学动词；改成 `暴增` 不是唯一纠错，并会削弱“爆”的动作意象。 | 撤回四次；保留作者性用词。 |
| `PATCH-GLOBAL-0157` | `SU-000160` / L8106 | **unresolvable** | 毒血进入飓风并杀死其中小兽，`侵透` 可把“侵入”与“透过”压成一词，正合攻击性；`浸透` 只是另一种“浸泡／渗透”解释。 | 撤回；保留文学性临时构词，不以全文 22 次“浸透”压平本处。 |
| `PATCH-GLOBAL-0159` | `SU-000997` / L62731 | **unresolvable** | 黑虎盯着鹿群、下一刻将扑起；它既可能伏趴，也可能正在贴地爬行／潜近。`爬在地上` 是可成立动作，改 `趴` 会实质裁定姿态。 | 撤回并保留 diplomatic 动作。 |
| `PATCH-GLOBAL-0171` | `SU-000425` / L27435 | **unresolvable** | `门坎` 可作“门槛”的通行异形／口语字形，且句义完整；同句的 `门砍` 确为形误，故 `PATCH-GLOBAL-0172` 接受，但不能反推前一个本来也错。 | 只撤回0171；保留0172。 |
| `PATCH-GLOBAL-0185` | `SU-001330` / L82082 | **unresolvable** | `其速之快，无以伦比` 可按文言句法理解为“无从与之相比”，并非必须误写成固定成语 `无与伦比`。现修会消去古典语气。 | 撤回并保留原句。 |

## 4. 证据码

- `A1`：卷章结构、题头、标点或版式由相邻结构闭合唯一支持。
- `A2`：固定搭配、量词、形近／音近字在全部命中中均为同一语法功能，且无文学反例。
- `A3`：句内施受、指代、时序或全文同构句把最小修复唯一化。
- `A5`：人名、境界名或典故由本书内部稳定用例唯一支持。
- `A6`：逐次核读后确认是机械重字，不是有意复沓。
- `A7`：M1 新候选；由相邻句和至少一个内部平行用例复核通过。
- `R1`：修复语义成立，但删除造成的 scope 证据链需返工。
- `U1–U8`：依次对应上一节八条不可唯一恢复项。

## 5. 逐补丁 disposition 与 scope 锁

下表覆盖快照中的全部 204 个 patch ID。`PROJECT/n SU` 行的 16 位摘要是完整 scope 集合的锁，不是抽样；单 scope／少量 scope 直接列出稳定 ID。

| patch_id | occurrence | affected scope | disposition | evidence |
|---|---:|---|---|---|
| `PATCH-STRUCT-0001` | 1 | `SU-000126` | **accepted** | A1 |
| `PATCH-STRUCT-0002` | 1 | `SU-000127` | **accepted** | A1 |
| `PATCH-NUM-0001` | 1 | `SU-000541` | **accepted** | A1 |
| `PATCH-NUM-0002` | 1 | `SU-000549` | **accepted** | A1 |
| `PATCH-NUM-0003` | 1 | `SU-000628` | **accepted** | A1 |
| `PATCH-TERM-0001` | 1 | `SU-000644` | **accepted** | A1 |
| `PATCH-STRUCT-0003` | 1 | `V07/HEADING`; `SU-000644→SU-000645` | **rework** | R1 |
| `PATCH-TERM-0002` | 1 | `SU-000645` | **accepted** | A1 |
| `PATCH-TERM-0003` | 1 | `SU-000645` | **accepted** | A1 |
| `PATCH-TERM-0004` | 2 | `SU-000645` | **accepted** | A1 |
| `PATCH-PUNCT-0001` | 1 | `SU-000869` | **accepted** | A1 |
| `PATCH-NUM-0004` | 1 | `SU-000885` | **accepted** | A1 |
| `PATCH-NUM-0005` | 1 | `SU-000962` | **accepted** | A1 |
| `PATCH-NUM-0006` | 1 | `SU-001114` | **accepted** | A1 |
| `PATCH-NUM-0007` | 1 | `SU-001251` | **accepted** | A1 |
| `PATCH-NUM-0008` | 1 | `SU-001383` | **accepted** | A1 |
| `PATCH-SPACE-0001` | 1 | `SU-001580` | **accepted** | A1 |
| `PATCH-NUM-0009` | 1 | `SU-001679` | **accepted** | A1 |
| `PATCH-STRUCT-0004` | 1 | `SU-001737` | **accepted** | A1 |
| `PATCH-TYPO-0001` | 1 | `SU-001737` | **accepted** | A3 |
| `PATCH-STRUCT-0005` | 1 | `SU-002008` | **accepted** | A1 |
| `PATCH-PUNCT-0002` | 1 | `SU-002078` | **accepted** | A1 |
| `PATCH-GLOBAL-0001` | 290 | `PROJECT/238 SU` (`SU-000032`…`SU-002079`; `D86CA3BE9F2E27FF`) | **accepted** | A3 |
| `PATCH-GLOBAL-0002` | 6 | `SU-001095`, `SU-001381`, `SU-001477`, `SU-001720`, `SU-002064`, `SU-002073` | **accepted** | A3 |
| `PATCH-GLOBAL-0003` | 8 | `PROJECT/8 SU` (`SU-000102`…`SU-001462`; `0662EFD8E678DC96`) | **accepted** | A3 |
| `PATCH-GLOBAL-0004` | 1 | `SU-000189` | **accepted** | A3 |
| `PATCH-GLOBAL-0005` | 15 | `PROJECT/15 SU` (`SU-000127`…`SU-001449`; `A04FAB280F3F0AF7`) | **accepted** | A3 |
| `PATCH-GLOBAL-0006` | 4 | `SU-000611`, `SU-000771`, `SU-001845`, `SU-002069` | **accepted** | A3 |
| `PATCH-GLOBAL-0007` | 2 | `SU-000953`, `SU-000955` | **accepted** | A3 |
| `PATCH-GLOBAL-0008` | 2 | `SU-002012` | **accepted** | A3 |
| `PATCH-GLOBAL-0009` | 1 | `SU-000075` | **accepted** | A3 |
| `PATCH-GLOBAL-0010` | 1 | `SU-000161` | **accepted** | A3 |
| `PATCH-GLOBAL-0011` | 1 | `SU-000713` | **accepted** | A3 |
| `PATCH-GLOBAL-0012` | 2 | `SU-001777`, `SU-002079` | **accepted** | A3 |
| `PATCH-GLOBAL-0013` | 1 | `SU-000001` | **accepted** | A3 |
| `PATCH-GLOBAL-0014` | 1 | `SU-000001` | **accepted** | A2 |
| `PATCH-GLOBAL-0015` | 2 | `SU-000001`, `SU-000018` | **accepted** | A2 |
| `PATCH-GLOBAL-0016` | 2 | `SU-000052` | **accepted** | A2 |
| `PATCH-GLOBAL-0017` | 3 | `SU-000018`, `SU-000053`, `SU-000265` | **accepted** | A2 |
| `PATCH-GLOBAL-0018` | 1 | `SU-000055` | **accepted** | A2 |
| `PATCH-GLOBAL-0019` | 1 | `SU-000001` | **accepted** | A2 |
| `PATCH-GLOBAL-0020` | 1 | `SU-000075` | **accepted** | A2 |
| `PATCH-GLOBAL-0021` | 12 | `PROJECT/11 SU` (`SU-000055`…`SU-002048`; `2EC69EDB78A126E3`) | **accepted** | A2 |
| `PATCH-GLOBAL-0022` | 1 | `SU-000001` | **accepted** | A2 |
| `PATCH-GLOBAL-0023` | 1 | `SU-000102` | **accepted** | A2 |
| `PATCH-GLOBAL-0024` | 1 | `SU-000001` | **accepted** | A2 |
| `PATCH-GLOBAL-0025` | 4 | `SU-000034`, `SU-000035`, `SU-000277`, `SU-001388` | **accepted** | A2 |
| `PATCH-GLOBAL-0026` | 2 | `SU-000058`, `SU-000596` | **accepted** | A2 |
| `PATCH-GLOBAL-0027` | 1 | `SU-000070` | **accepted** | A2 |
| `PATCH-GLOBAL-0028` | 1 | `SU-000176` | **accepted** | A2 |
| `PATCH-GLOBAL-0029` | 1 | `SU-000200` | **accepted** | A2 |
| `PATCH-GLOBAL-0030` | 1 | `SU-000246` | **accepted** | A2 |
| `PATCH-GLOBAL-0031` | 1 | `SU-000265` | **accepted** | A2 |
| `PATCH-GLOBAL-0032` | 1 | `SU-000853` | **accepted** | A2 |
| `PATCH-GLOBAL-0033` | 5 | `SU-000009`, `SU-000103`, `SU-000430`, `SU-001384`, `SU-001430` | **accepted** | A3 |
| `PATCH-GLOBAL-0034` | 2 | `SU-000103`, `SU-000104` | **accepted** | A3 |
| `PATCH-GLOBAL-0035` | 1 | `SU-000104` | **accepted** | A3 |
| `PATCH-GLOBAL-0036` | 3 | `SU-000104` | **accepted** | A3 |
| `PATCH-GLOBAL-0037` | 1 | `SU-000104` | **accepted** | A3 |
| `PATCH-GLOBAL-0038` | 1 | `SU-001081` | **accepted** | A3 |
| `PATCH-GLOBAL-0039` | 1 | `SU-000103` | **accepted** | A3 |
| `PATCH-GLOBAL-0040` | 1 | `SU-001083` | **accepted** | A3 |
| `PATCH-GLOBAL-0041` | 1 | `SU-001160` | **accepted** | A3 |
| `PATCH-GLOBAL-0042` | 1 | `SU-001876` | **accepted** | A3 |
| `PATCH-GLOBAL-0043` | 1 | `SU-001876` | **unresolvable** | U1 |
| `PATCH-GLOBAL-0044` | 1 | `SU-000283` | **accepted** | A2 |
| `PATCH-GLOBAL-0045` | 1 | `SU-000164` | **accepted** | A2 |
| `PATCH-GLOBAL-0046` | 1 | `SU-001135` | **accepted** | A3 |
| `PATCH-GLOBAL-0047` | 2 | `SU-001964`, `SU-002001` | **accepted** | A2 |
| `PATCH-GLOBAL-0048` | 1 | `SU-000674` | **accepted** | A2 |
| `PATCH-GLOBAL-0049` | 3 | `SU-000118`, `SU-000176`, `SU-000559` | **accepted** | A2 |
| `PATCH-GLOBAL-0050` | 1 | `SU-001002` | **accepted** | A2 |
| `PATCH-GLOBAL-0051` | 3 | `SU-000685`, `SU-000686` | **accepted** | A2 |
| `PATCH-GLOBAL-0052` | 1 | `SU-000147` | **accepted** | A2 |
| `PATCH-GLOBAL-0053` | 1 | `SU-001798` | **accepted** | A2 |
| `PATCH-GLOBAL-0054` | 1 | `SU-000190` | **accepted** | A3 |
| `PATCH-GLOBAL-0056` | 3 | `SU-000029`, `SU-001892`, `SU-001993` | **accepted** | A3 |
| `PATCH-GLOBAL-0057` | 1 | `SU-000985` | **accepted** | A2 |
| `PATCH-GLOBAL-0058` | 1 | `SU-002047` | **accepted** | A3 |
| `PATCH-GLOBAL-0059` | 1 | `SU-000390` | **accepted** | A3 |
| `PATCH-GLOBAL-0060` | 1 | `SU-000513` | **accepted** | A3 |
| `PATCH-GLOBAL-0061` | 1 | `SU-000156` | **accepted** | A3 |
| `PATCH-GLOBAL-0062` | 1 | `SU-000205` | **accepted** | A3 |
| `PATCH-GLOBAL-0063` | 1 | `SU-000230` | **accepted** | A3 |
| `PATCH-GLOBAL-0064` | 1 | `SU-000533` | **accepted** | A3 |
| `PATCH-GLOBAL-0065` | 1 | `SU-000880` | **accepted** | A3 |
| `PATCH-GLOBAL-0066` | 1 | `SU-000945` | **accepted** | A3 |
| `PATCH-GLOBAL-0069` | 1 | `SU-000688` | **unresolvable** | U2 |
| `PATCH-GLOBAL-0070` | 1 | `SU-000419` | **accepted** | A2 |
| `PATCH-GLOBAL-0071` | 5 | `SU-000061`, `SU-000066`, `SU-000117`, `SU-000125`, `SU-000146` | **accepted** | A3 |
| `PATCH-GLOBAL-0072` | 1 | `SU-000979` | **accepted** | A2 |
| `PATCH-GLOBAL-0073` | 3 | `SU-001330`, `SU-001413`, `SU-001444` | **accepted** | A2 |
| `PATCH-GLOBAL-0100` | 115 | `PROJECT/111 SU` (`SU-000080`…`SU-002026`; `F22C3A6A21B4E689`) | **accepted** | A2 |
| `PATCH-GLOBAL-0101` | 14 | `PROJECT/14 SU` (`SU-000299`…`SU-001968`; `D2356AF9DB5BDE22`) | **accepted** | A2 |
| `PATCH-GLOBAL-0102` | 3 | `SU-000279`, `SU-000563`, `SU-000877` | **accepted** | A2 |
| `PATCH-GLOBAL-0103` | 28 | `PROJECT/28 SU` (`SU-000001`…`SU-002068`; `D67F7CE10CD80B19`) | **accepted** | A2 |
| `PATCH-GLOBAL-0104` | 4 | `SU-000225`, `SU-000243`, `SU-001246`, `SU-002025` | **accepted** | A2 |
| `PATCH-GLOBAL-0105` | 5 | `SU-000255`, `SU-000277`, `SU-000284`, `SU-000591`, `SU-001163` | **unresolvable** | U3 |
| `PATCH-GLOBAL-0106` | 1 | `SU-000165` | **accepted** | A2 |
| `PATCH-GLOBAL-0107` | 1 | `SU-000713` | **accepted** | A2 |
| `PATCH-GLOBAL-0108` | 3 | `SU-000009`, `SU-000117`, `SU-002034` | **accepted** | A2 |
| `PATCH-GLOBAL-0109` | 1 | `SU-001757` | **accepted** | A2 |
| `PATCH-GLOBAL-0110` | 1 | `SU-000073` | **accepted** | A2 |
| `PATCH-GLOBAL-0111` | 25 | `PROJECT/25 SU` (`SU-000008`…`SU-001997`; `AE73F6044FD003F5`) | **accepted** | A2 |
| `PATCH-GLOBAL-0112` | 9 | `PROJECT/9 SU` (`SU-000185`…`SU-002016`; `14AEC3A001433F4C`) | **accepted** | A2 |
| `PATCH-GLOBAL-0113` | 1 | `SU-000055` | **accepted** | A2 |
| `PATCH-GLOBAL-0114` | 1 | `SU-000312` | **accepted** | A2 |
| `PATCH-GLOBAL-0115` | 2 | `SU-000648`, `SU-000677` | **accepted** | A2 |
| `PATCH-GLOBAL-0116` | 1 | `SU-001992` | **accepted** | A3 |
| `PATCH-GLOBAL-0117` | 25 | `PROJECT/17 SU` (`SU-000181`…`SU-000643`; `97E8F8736AF82795`) | **accepted** | A2 |
| `PATCH-GLOBAL-0118` | 1 | `SU-001160` | **accepted** | A5 |
| `PATCH-GLOBAL-0119` | 1 | `SU-000088` | **accepted** | A5 |
| `PATCH-GLOBAL-0120` | 11 | `PROJECT/11 SU` (`SU-000170`…`SU-001835`; `C96380F9F503E7EF`) | **accepted** | A2 |
| `PATCH-GLOBAL-0121` | 4 | `SU-000930`, `SU-001160`, `SU-001392`, `SU-001856` | **unresolvable** | U4 |
| `PATCH-GLOBAL-0122` | 2 | `SU-000956`, `SU-001549` | **accepted** | A2 |
| `PATCH-GLOBAL-0123` | 2 | `SU-001514`, `SU-001821` | **accepted** | A2 |
| `PATCH-GLOBAL-0124` | 1 | `SU-000601` | **accepted** | A2 |
| `PATCH-GLOBAL-0125` | 1 | `SU-000648` | **accepted** | A2 |
| `PATCH-GLOBAL-0126` | 2 | `SU-000376`, `SU-000423` | **accepted** | A2 |
| `PATCH-GLOBAL-0127` | 1 | `SU-000198` | **accepted** | A2 |
| `PATCH-GLOBAL-0128` | 1 | `SU-000326` | **accepted** | A2 |
| `PATCH-GLOBAL-0129` | 2 | `SU-000715`, `SU-001493` | **accepted** | A2 |
| `PATCH-GLOBAL-0130` | 1 | `SU-000789` | **accepted** | A3 |
| `PATCH-GLOBAL-0131` | 1 | `SU-000979` | **accepted** | A3 |
| `PATCH-GLOBAL-0132` | 86 | `PROJECT/81 SU` (`SU-000093`…`SU-002042`; `6210A95F888E8D98`) | **accepted** | A2 |
| `PATCH-GLOBAL-0133` | 5 | `SU-000108`, `SU-001588`, `SU-001637`, `SU-001697`, `SU-001716` | **accepted** | A2 |
| `PATCH-GLOBAL-0134` | 3 | `SU-001485`, `SU-001555`, `SU-001781` | **accepted** | A2 |
| `PATCH-GLOBAL-0135` | 1 | `SU-001594` | **accepted** | A2 |
| `PATCH-GLOBAL-0136` | 3 | `SU-000213`, `SU-000219`, `SU-002031` | **accepted** | A3 |
| `PATCH-GLOBAL-0137` | 1 | `SU-000456` | **accepted** | A3 |
| `PATCH-GLOBAL-0138` | 9 | `PROJECT/7 SU` (`SU-000060`…`SU-001933`; `1DF80671EDC252FB`) | **accepted** | A2 |
| `PATCH-GLOBAL-0139` | 1 | `SU-000619` | **accepted** | A2 |
| `PATCH-GLOBAL-0140` | 22 | `PROJECT/21 SU` (`SU-000071`…`SU-001974`; `5E377953CA7AED73`) | **accepted** | A2 |
| `PATCH-GLOBAL-0141` | 7 | `PROJECT/7 SU` (`SU-000167`…`SU-002061`; `3E63B10BA451D8DC`) | **accepted** | A2 |
| `PATCH-GLOBAL-0142` | 2 | `SU-000249`, `SU-001088` | **accepted** | A2 |
| `PATCH-GLOBAL-0143` | 10 | `SU-000660`, `SU-000661`, `SU-000666`, `SU-000688`, `SU-000710` | **accepted** | A5 |
| `PATCH-GLOBAL-0144` | 1 | `SU-000718` | **accepted** | A5 |
| `PATCH-GLOBAL-0145` | 1 | `SU-000918` | **accepted** | A5 |
| `PATCH-GLOBAL-0146` | 1 | `SU-000996` | **accepted** | A5 |
| `PATCH-GLOBAL-0147` | 1 | `SU-001797` | **accepted** | A3 |
| `PATCH-GLOBAL-0148` | 1 | `SU-001797` | **accepted** | A3 |
| `PATCH-GLOBAL-0149` | 1 | `SU-001797` | **accepted** | A3 |
| `PATCH-GLOBAL-0150` | 2 | `SU-001781`, `SU-001798` | **accepted** | A2 |
| `PATCH-GLOBAL-0151` | 1 | `SU-001798` | **accepted** | A3 |
| `PATCH-GLOBAL-0152` | 1 | `SU-000221` | **accepted** | A3 |
| `PATCH-GLOBAL-0153` | 1 | `SU-000508` | **accepted** | A3 |
| `PATCH-GLOBAL-0154` | 1 | `SU-001948` | **accepted** | A3 |
| `PATCH-GLOBAL-0155` | 1 | `SU-001974` | **accepted** | A3 |
| `PATCH-GLOBAL-0156` | 1 | `SU-001522` | **accepted** | A3 |
| `PATCH-GLOBAL-0157` | 1 | `SU-000160` | **unresolvable** | U5 |
| `PATCH-GLOBAL-0158` | 1 | `SU-000534` | **accepted** | A2 |
| `PATCH-GLOBAL-0159` | 1 | `SU-000997` | **unresolvable** | U6 |
| `PATCH-GLOBAL-0160` | 1 | `SU-000957` | **accepted** | A2 |
| `PATCH-GLOBAL-0161` | 1 | `SU-001484` | **accepted** | A2 |
| `PATCH-GLOBAL-0162` | 1 | `SU-000575` | **accepted** | A2 |
| `PATCH-GLOBAL-0163` | 1 | `SU-001978` | **accepted** | A2 |
| `PATCH-GLOBAL-0164` | 1 | `SU-001355` | **accepted** | A2 |
| `PATCH-GLOBAL-0165` | 1 | `SU-001437` | **accepted** | A2 |
| `PATCH-GLOBAL-0166` | 1 | `SU-002055` | **accepted** | A2 |
| `PATCH-GLOBAL-0167` | 1 | `SU-000217` | **accepted** | A2 |
| `PATCH-GLOBAL-0168` | 1 | `SU-000935` | **accepted** | A2 |
| `PATCH-GLOBAL-0169` | 1 | `SU-000771` | **accepted** | A2 |
| `PATCH-GLOBAL-0170` | 1 | `SU-000607` | **accepted** | A2 |
| `PATCH-GLOBAL-0171` | 1 | `SU-000425` | **unresolvable** | U7 |
| `PATCH-GLOBAL-0172` | 1 | `SU-000425` | **accepted** | A2 |
| `PATCH-GLOBAL-0173` | 1 | `SU-000004` | **accepted** | A2 |
| `PATCH-GLOBAL-0174` | 1 | `SU-000018` | **accepted** | A2 |
| `PATCH-GLOBAL-0175` | 4 | `SU-000020`, `SU-000022`, `SU-000023`, `SU-000036` | **accepted** | A2 |
| `PATCH-GLOBAL-0176` | 2 | `SU-000867`, `SU-001551` | **accepted** | A2 |
| `PATCH-GLOBAL-0177` | 1 | `SU-000867` | **accepted** | A2 |
| `PATCH-GLOBAL-0178` | 1 | `SU-000456` | **accepted** | A3 |
| `PATCH-GLOBAL-0179` | 1 | `SU-000268` | **accepted** | A3 |
| `PATCH-GLOBAL-0180` | 1 | `SU-000125` | **accepted** | A2 |
| `PATCH-GLOBAL-0181` | 1 | `SU-000446` | **accepted** | A3 |
| `PATCH-GLOBAL-0182` | 1 | `SU-000715` | **accepted** | A2 |
| `PATCH-GLOBAL-0183` | 1 | `SU-000071` | **accepted** | A2 |
| `PATCH-GLOBAL-0184` | 1 | `SU-000263` | **accepted** | A3 |
| `PATCH-GLOBAL-0185` | 1 | `SU-001330` | **unresolvable** | U8 |
| `PATCH-GLOBAL-0186` | 5 | `SU-000688`, `SU-001056`, `SU-001565`, `SU-001623`, `SU-001980` | **accepted** | A6 |
| `PATCH-GLOBAL-0187` | 2 | `SU-000585`, `SU-000849` | **accepted** | A6 |
| `PATCH-GLOBAL-0188` | 3 | `SU-001495`, `SU-001506`, `SU-001714` | **accepted** | A6 |
| `PATCH-GLOBAL-0189` | 3 | `SU-001220`, `SU-001311`, `SU-001734` | **accepted** | A6 |
| `PATCH-GLOBAL-0190` | 1 | `SU-001996` | **accepted** | A6 |
| `PATCH-GLOBAL-0191` | 1 | `SU-000886` | **accepted** | A6 |
| `PATCH-GLOBAL-0192` | 1 | `SU-000357` | **accepted** | A6 |
| `PATCH-GLOBAL-0193` | 1 | `SU-000804` | **accepted** | A6 |
| `PATCH-GLOBAL-0194` | 1 | `SU-001804` | **accepted** | A6 |
| `PATCH-GLOBAL-0195` | 1 | `SU-001053` | **accepted** | A6 |
| `PATCH-GLOBAL-0196` | 1 | `SU-001499` | **accepted** | A6 |
| `PATCH-GLOBAL-0197` | 1 | `SU-001177` | **accepted** | A6 |
| `PATCH-GLOBAL-0198` | 1 | `SU-002033` | **accepted** | A6 |
| `PATCH-GLOBAL-0199` | 1 | `SU-000425` | **accepted** | A6 |
| `PATCH-GLOBAL-0200` | 1 | `SU-000084` | **accepted** | A6 |
| `PATCH-GLOBAL-0201` | 1 | `SU-000224` | **accepted** | A6 |
| `PATCH-GLOBAL-0202` | 2 | `SU-001367`, `SU-002054` | **accepted** | A6 |
| `PATCH-GLOBAL-0203` | 2 | `SU-001624`, `SU-001653` | **accepted** | A6 |
| `PATCH-GLOBAL-0204` | 1 | `SU-001217` | **accepted** | A6 |
| `PATCH-GLOBAL-0205` | 1 | `SU-000403` | **accepted** | A6 |
| `PATCH-GLOBAL-0206` | 1 | `SU-001428` | **accepted** | A6 |
| `PATCH-GLOBAL-0207` | 1 | `SU-001942` | **accepted** | A6 |
| `PATCH-M1-CAND-0007` | 1 | `SU-000126` | **accepted** | A7 |
| `PATCH-M1-CAND-0026` | 1 | `SU-001797` | **accepted** | A7 |
| `PATCH-M1-CAND-0030` | 1 | `SU-000323` | **accepted** | A7 |
| `PATCH-M1-CAND-0034` | 1 | `SU-001720` | **accepted** | A7 |

## 6. 重点接受项说明

### 6.1 结构与题头

九条章号修复分别落在连续序列中的单个缺号槽：556、564、643、899、976、1128、1265、1394、1689；每处前后单元恰闭合，且没有触碰项目已知的六组来源重号。第三卷 L5887/L5977 的合行与重复卷题拆分后仍保留两章原题。第七卷 L41591 的卷首必须落在659章，L41655 才是660章前的重复卷题；此判断与“罗天”词形修复分属结构和设定名两层，不混作一条推断。

两条引号补丁都由话语开合唯一支持；ASCII 四空格只在 L97177 这一正文段落出现，替成项目其余正文使用的两个全角空格不改变任何文字。两条章题空格也只恢复题头格式。

### 6.2 有针对性的 `replace_global`

全局并不等于粗暴归一。可接受规则均以足够长的 expected 限定语法槽：例如只改 `彼此撕杀` 和 `撕杀已经结束`，没有触碰“撕天术”语境中的作者性 `撕杀`；只改 `一副画／地图／星图` 及明确图像名目，没有把所有 `副` 替成 `幅`；只改 `脚指血肉模糊` 和 `添脚指头`，没有全局替换单字。

高频规则也未发现误杀：290处 `一摸一样` 均为同一固定成语；115处 `至始至终` 均表全程；86处 `不由的` 均要求 `得` 引出不自主反应；25处 `历啸` 均是尖厉啸声；25处 `砰然心动` 均是心动而非爆响。`PATCH-GLOBAL-0008` 和 `0105` 是少数同时触及题头与正文的规则；前者两处 `暮然回首` 都可唯一修作 `蓦然`，后者则因“娇女”文学构词可能性被本反审否决。

### 6.3 显式依赖与同段多补丁

`PATCH-GLOBAL-0004` 先把唯一的 `不管冒然开启` 修成 `不敢贸然开启`；`PATCH-GLOBAL-0005` 明确依赖它，随后只剩15个 `冒然`，不存在重复计数。L109982 同时有 `PATCH-GLOBAL-0148` 删除重复“去”与 `PATCH-M1-CAND-0026` 补回中心语“物品”，两项责任可分离；L105421 的“千”由紧邻 L105422 的“一千多年”唯一锁定。L20340 位于画轴揭开后呈现画面之处，且本书另有逐字同构的“一幅奇异的景象”，故 `PATCH-M1-CAND-0030` 可接受，不等同于无差别量词规范化。

## 7. 净问题清单与下游约束

1. 将八条 `unresolvable` patch 从 active/approved 修订层撤回；在 `issues.tsv` 与对应 `issue-scopes.tsv` 登记来源未决，并让这些 scope 的 M1 最终状态反映未决事实。不得另猜 replacement。
2. 为 `PATCH-STRUCT-0003` 补足 `V07/HEADING` 与 `SU-000644→SU-000645` 的可读追溯；这只修证据链，不推翻删除判断。
3. 以上变化会改变 critical hash、相关 scope subject hash、batch input manifest 和所有依赖 dossier。必须先重建，再开展最终 producer → counter-reviewer → adjudicator 锁定；不得沿用旧 hash 收据。
4. 本报告只反审当前 204 条快照，不宣称其余全文已完成校勘，也不批准 M1 闸门。

## 8. 可复核断言

- patch ID 覆盖：报告总表中的 204 个 ID 与快照集合完全相等，无缺失、无额外、无重复。
- occurrence 合计：`942 accepted + 1 rework + 15 unresolvable = 958`。
- kind 合计：`17 replace_line + 9 replace_text + 178 replace_global = 204`。
- 当前 manifest 映射：203 条补丁可由 `patch_ids` 反查；唯一空映射是删除行 `PATCH-STRUCT-0003`，其外交锚 L41655 及相邻边界已在本报告人工锁定。
- baseline 未被修改；本任务只新增本报告。
