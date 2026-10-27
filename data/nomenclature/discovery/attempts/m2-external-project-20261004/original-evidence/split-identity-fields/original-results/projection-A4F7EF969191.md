# 33项 kind 字段审查投影（草稿）

**状态：** 供独立 Astra 反审及第三裁使用；不是 `accepted`，未写收据或正式控制件。本文不代填本任务身份，宿主以本次 `thread.started` 为准。

## 范围与输入锁

只取正式表与候选表的共同 `item_id`，且旧／新 kind 配对属于 `artifact→material`、`material→artifact`、`ability→material`。锁与实际数量如下：

- 正式 [items.tsv](../../../../data/nomenclature/items.tsv)：`72ACEAC00A61C131B08EDC2E6A11D80F6FB79BF9706DC5CEB0732B663CC3DB7F`。
- 候选 [items.tsv](../../../staging/m2-repair-20260828-candidate/nomenclature/items.tsv)：`A47C164CD62E64C4E46A5F843E80A66B28F9D628A7A68D76B303B8EA21DB7048`。
- 当前中文定本 [zh-critical.txt](../../../zh-critical.txt)：`D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。
- 恰筛得33项：29项 artifact→material、1项 material→artifact、3项 ability→material。未纳入 notes-only／owner-only差异或新增ID。
- 仅改 kind 的提案字段；`zh_form`、首锚、`source_status`、owner及其他字段均保持正式值。本文件和JSON都不写正式表。

## 类别口径与总体提案

本稿采用“所指物及其在小说中的功能”区分：可消耗的丹药成品及可吸收、取得的气息资源归 `material`；完整穿着物及承担攻击功能的武器／弹药归 `artifact`。生产完成或可以计数本身不自动决定类别；含“丹”也不自动意味着药剂。schema只列受控 kind 值，本稿的这一划分是待独立审理的局部文学判断。既有N0文学P/C范围行提供可继承的类别线索：SU-000208 producer/counter明确“以丹为中心且可炼制、服用、发生药效”的项属丹药材料；SU-000209把六道灵丹称作丹药物质、非器具；SU-001365明确龙崩丹为爆开伤敌的消耗性爆破器，应属artifact。该规则只作局部类别证据，不复开N0阶段验收。旧M2 item-specific G2仍有31个药／气息类旧kind被裁为artifact或ability；本稿明确提出kind修订，必须重新独立审理，不能把旧kind判定冒称沿用。

提出31项为 `material`、2项为 `artifact`。本稿沿用候选 kind 提出32项类别建议；唯一例外是 NOM-001129 龙崩丹，建议保留正式 `artifact`，因为首锚明言它不供吞服、以爆开伤敌。

## 本书义、类别理由与原链定位

下表旧链主定位为正式 `notes` 所引的 M2 global-v2 反审行；JSON逐项保存全部正式 notes 中的 producer／counter-review／global-v1／global-v2 `path#row` 指针，以及 global-v2 行内实际核读的 P/C 行指针和原类别裁定。具体候选本书义与未决限制完整保存在 JSON 的 `candidate_local_sense_evidence_and_limits_as_received`。

| ID／词形 | 正式→候选→本稿提案 | 本稿类别理由与边界 | 既有N0 P/C范围行 | 旧M2 global-v2行 | 已裁文化C成员 | 现有M3 owner类别 |
|---|---|---|---|---|---|---|
| NOM-000061 夺灵丹 | artifact→material→material | 按月、按粒配给并增加灵气的可消耗丹药；按剂量消费的药物指称，不是持用器具。药效限于本书明文。 | SU-000020 P#21/C#307 | M2G-ITEM-000061 | r1-20261004-first-positive-four.counter-review.md#L208 | ENT-0023 (artifact)；待授权清理 |
| NOM-000069 造化丹 | artifact→material→material | 一炉换取修为增长的珍贵修炼丹药，承担消耗性药剂功能；未披露的配方、品阶和突破保证不补写。 | SU-000031 P#32/C#991 | M2G-ITEM-000069 | r1-20261004-first-positive-four.counter-review.md#L212 | ENT-0024 (artifact)；待授权清理 |
| NOM-000242 天离丹 | artifact→material→material | 可按粒领取的稀少灵丹，用于助结丹并稳固进阶；奖赏制度不是丹药本体，成功率与余量仍未详。 | SU-000123 P#125/C#19 | M2G-ITEM-000242 | r1-20261004-first-positive-four.counter-review.md#L235 | ENT-0075 (artifact)；待授权清理 |
| NOM-000263 修丹 | artifact→material→material | 当前条目锁定SU-000135-P0041中“修丹”为被炼成并服用的药；早期SU-000135 N0范围稿曾按“修习丹道”解释，但后续M2A-00366/C→M2G-000263已明确纠正为丹药sense。本稿沿用此精确sense，提案material，不并入技艺义。 | SU-000135 P#138/C#354 | M2G-ITEM-000263 | r1-20261004-first-positive-four.counter-review.md#L237 | ENT-0085 (artifact)；待授权清理 |
| NOM-000267 黑色谭布长衫 | material→artifact→artifact | 整词指男子所穿的长衫，是服饰成品而非织物材料。仅将kind改为artifact；“谭布”字形与材质词源仍按M1未决保留。 | SU-000144 P#147/C#1015 | M2G-ITEM-000267 | 无上述三份裁稿的该ID成员 | TERM-0183 (material)；待授权清理 |
| NOM-000270 疗伤丹 | artifact→material→material | 受伤时按粒吞服的伤药，属于消耗性丹剂；不推定即时痊愈、起效时长或完整疗效。 | SU-000146 P#149/C#1017 | M2G-ITEM-000270 | r1-20261004-first-positive-four.counter-review.md#L238 | TERM-0185 (artifact-class)；待授权清理 |
| NOM-000271 化地丹 | artifact→material→material | 针对结丹期小境、成功率有高低且失败仍增厚灵力的药；名称不使它成为遁术，概率和配方不外推。 | SU-000147 P#150/C#1018 | M2G-ITEM-000271 | r1-20261004-first-positive-four.counter-review.md#L239 | ENT-0088 (artifact)；待授权清理 |
| NOM-000272 婴变丹 | artifact→material→material | 一粒可提供跃入婴变期的机会，所指为传说中的晋阶丹药；机会不等于必成，配方及实例未明。 | SU-000147 P#150/C#1018 | M2G-ITEM-000272 | r1-20261004-first-positive-four.counter-review.md#L240 | ENT-0089 (artifact)；待授权清理 |
| NOM-000273 立婴丹 | artifact→material→material | 结婴时服用、略增成功机会的稀有药剂；保留“略增”与层级稀有，不把它当保证成婴的器物。 | SU-000147 P#150/C#1018 | M2G-ITEM-000273 | r1-20261004-first-positive-four.counter-review.md#L241 | ENT-0090 (artifact)；待授权清理 |
| NOM-000281 防毒丹 | artifact→material→material | 含在口中抵毒且随防护缩小的丹体，表现为消耗性药物；不泛化为护身器具或全毒免疫。 | SU-000155 P#158/C#362 | M2G-ITEM-000281 | r1-20261004-first-positive-four.counter-review.md#L242 | TERM-0191 (artifact-class)；待授权清理 |
| NOM-000335 修魔丹 | artifact→material→material | 本书明示的五品丹药，具体药效未披露；“修魔”不把药物改成能力或法器。 | SU-000199 P#203/C#383 | M2G-ITEM-000335 | r1-20261004-first-positive-four.counter-review.md#L245 | ENT-0118 (artifact)；待授权清理 |
| NOM-000337 筑基丹 | artifact→material→material | 辅助凝气修士冲击筑基的丹药，作为可消耗药剂；与筑基境及筑基过程分开，不能推为必成。 | SU-000200 P#204/C#384 | M2G-ITEM-000337 | r1-20261004-first-positive-four.counter-review.md#L246 | TERM-0218 (artifact-class)；待授权清理 |
| NOM-000338 一品灵丹 | artifact→material→material | 灵丹体系中的第一品药物类别，不是独立器具或“一枚”计数；品阶标准只按小说使用。 | SU-000200 P#204/C#384 | M2G-ITEM-000338 | r1-20261004-first-positive-four.counter-review.md#L247 | TERM-0219 (artifact-class)；待授权清理 |
| NOM-000339 培元丹 | artifact→material→material | 王林炼制并按枚服用、用于增进修为的丹药成品；七枚是实际服量，不因此变为器具。 | SU-000198 P#202/C#382 | M2G-ITEM-000339 | r1-20261004-first-positive-four.counter-review.md#L248 | TERM-0220 (artifact-class)；待授权清理 |
| NOM-000340 初婴之气 | ability→material→material | 正文直接称金丹中生出的紫气为促使金丹碎裂成婴的“重要物质”；是转化所需的气息资源，不是可调用能力。 | SU-000202 P#206/C#386 | M2G-ITEM-000340 | r1-20261004-first-positive-four.counter-review.md#L249 | TERM-0221 (ability)；待授权清理 |
| NOM-000343 岐左丹 | artifact→material→material | 二品上阶、由药材炼成且增灵力与扩经脉的丹药；药性仅取小说明文，不从“岐”推出岐伯或古方。 | SU-000206 P#210/C#390 | M2G-ITEM-000343 | r1-20261004-first-positive-four.counter-review.md#L251 | ENT-0122 (artifact)；待授权清理 |
| NOM-000344 锁明丹 | artifact→material→material | 有服用阶段和过量风险的强效丹药，按药剂资源归类；“锁明”的命名机制仍未说明。 | SU-000207 P#211/C#391 | M2G-ITEM-000344 | r1-20261004-first-positive-four.counter-review.md#L252 | ENT-0123 (artifact)；待授权清理 |
| NOM-000345 解障丹 | artifact→material→material | 帮助身体吸收灵力、间接应对体障的丹药；不能因效果写成直接破障法术或可反复驱使的法器。 | SU-000207 P#211/C#391 | M2G-ITEM-000345 | r1-20261004-first-positive-four.counter-review.md#L253 | ENT-0124 (artifact)；待授权清理 |
| NOM-000349 五品灵丹 | artifact→material→material | 指第五品灵丹这一药物品阶；丹药作为祭品不使其成为祭祀器具，六名炼丹师也不是祭品。 | SU-000208 P#212/C#392 | M2G-ITEM-000349 | r1-20261004-first-positive-four.counter-review.md#L256 | TERM-0223 (artifact-class)；待授权清理 |
| NOM-000352 七品灵丹 | artifact→material→material | 指第七品药物层级的灵丹；“七品”是小说丹药等级，不是枚数、宗教数制或器具等级。 | SU-000208 P#212/C#392 | M2G-ITEM-000352 | r1-20261004-first-positive-four.counter-review.md#L257 | TERM-0226 (artifact-class)；待授权清理 |
| NOM-000353 六道灵丹 | artifact→material→material | 锚段将其称为由炼丹所得的丹，并以六位道友命名祭奠；没有证据显示它另作可操作器具或武器，故保丹药成品的material类，是否服用不补断。 | SU-000209 P#213/C#393 | M2G-ITEM-000353 | r1-20261004-first-positive-four.counter-review.md#L258 | ENT-0127 (artifact)；待授权清理 |
| NOM-000449 碎地丹 | artifact→material→material | 一瓶三粒、对结丹修士价值极高的丹药；“碎地”是未获实证的威势命名，不能据名改判为爆裂武器。 | SU-000312 P#316/C#472 | M2G-ITEM-000449 | r1-20261004-first-positive-four.counter-review.md#L264 | ENT-0173 (artifact)；待授权清理 |
| NOM-000453 六品归元丹 | artifact→material→material | 第六品归元丹是短时加快吸纳灵力的药剂；增益及多服代价是本书机制，不是施术能力。 | SU-000321 P#325/C#493 | M2G-ITEM-000453 | r1-20261004-first-positive-four.counter-review.md#L265 | TERM-0276 (artifact-class)；待授权清理 |
| NOM-000493 古神之气 | ability→material→material | 所需的是“一道成年古神之气”这一难得资源，语法上作可取得之物；归material，不延续被C撤回的古神外源类比。 | SU-000414 P#419/C#573 | M2G-ITEM-000493 | r1-20261004-first-positive-four.counter-review.md#L266 | TERM-0301 (ability)；待授权清理 |
| NOM-000568 血魂丹 | artifact→material→material | 人物计划借丹冲击问鼎，并估计成功率八成；丹是消耗性助进阶药剂，不据“血魂”推配方、人祭或保证成功。 | SU-000535 P#541/C#1596 | M2G-ITEM-000568 | r1-20261004-first-positive-four.counter-review.md#L267 | ENT-0217 (artifact)；待授权清理 |
| NOM-000579 龙气 | ability→material→material | 首锚明示它是山脉散出的晨雾、被称为龙气且可吐纳增修为；这是可吸收资源，不是吐纳能力或真龙物质。 | SU-000553 P#559/C#609 | M2G-ITEM-000579 | 无上述三份裁稿的该ID成员 | TERM-0356 (ability)；待授权清理 |
| NOM-000657 仙丹 | artifact→material→material | 此sense是小说九品丹药制中的七品称号；归药物类别，不把它与真正仙界丹药同义，也不视为器具。 | SU-000651 P#658/C#703 | M2G-ITEM-000657 | r1-20261004-first-positive-four.counter-review.md#L270 | TERM-0393 (artifact-class)；待授权清理 |
| NOM-000658 次神丹 | artifact→material→material | 此sense是同一小说丹制中的八品称号；“次”不是残次品，所指仍是药物类别，不是独立器具。 | SU-000651 P#658/C#703 | M2G-ITEM-000658 | r1-20261004-first-positive-four.counter-review.md#L271 | TERM-0394 (artifact-class)；待授权清理 |
| NOM-000659 神丹 | artifact→material→material | 此sense是小说丹制中的九品丹药称号；“神丹”不证明仙神来源或特定药效，归药物类别。 | SU-000208 P#212/C#392 | M2G-ITEM-000659 | r1-20261004-first-positive-four.counter-review.md#L272 | TERM-0395 (artifact-class)；待授权清理 |
| NOM-000914 藏天丹 | artifact→material→material | 瓶中五粒、按粒服用以缓解元神伤势的四品仙丹；不从“藏天”臆造遮蔽天机，也不把瓶与丹混成可驱使法器。 | 无对应N0成员行 | M2G-ITEM-000914 | r1-20261004-first-positive-four.counter-review.md#L275 | ENT-0412 (artifact)；待授权清理 |
| NOM-000963 涅空丹 | artifact→material→material | 当前所指为传说中的高阶丹药；丹方及载方兽骨是争夺与炼制条件，不等于成丹本体。成丹效力未披露，仍按丹药材料类归类。 | SU-001136 P#1118/C#1400 | M2G-ITEM-000963 | 无上述三份裁稿的该ID成员 | ENT-0439 (artifact)；待授权清理 |
| NOM-000988 轮回丹 | artifact→material→material | 传闻中可取得、后文可服用以进入轮回寻天道的丹药；外审只保名称回环联想，不证明已取得、必然返生或真实成功率。 | SU-001165 P#1147/C#738 | M2G-ITEM-000988 | r1-20261004-first-remaining-positive.counter-review.md#L169 | ENT-0456 (artifact)；待授权清理 |
| NOM-001129 龙崩丹 | artifact→material→artifact | 首锚明言不供吞服、靠爆开伤敌，百千枚可叠加威力，是专门的消耗性爆裂武器/弹药。其攻击器具功能使artifact更合适；颗粒形状与一次性消耗不足以改成material。 | SU-001365 P#1323/C#939 | M2G-ITEM-001131 | 无上述三份裁稿的该ID成员 | ENT-0527 (artifact)；相容 |
### 关键例外与局部核字

- **NOM-000263 修丹历史分歧：** SU-000135的早期N0生产行将“修丹”解释为修习丹道，C只对该范围inventory作整体复审；后续item-specific M2A-ITEM-00366 producer/C及M2G-ITEM-000263明确P0041用例是被炼成并服用的丹药，不是技艺。本稿只沿当前条目锁定的药物sense作material提案，保留两条历史记录，不合并也不改旧稿。
- **NOM-000267 黑色谭布长衫：** 候选把整词改为 `artifact` 合理，因为首锚指一件穿着的长衫；M1 issue `ISSUE-M1-FOR-U002` 和 `unresolvable-source` 必须原样保留，不猜改“谭布”字形或确定材质。
- **NOM-000340 初婴之气：** `SU-000202-P0006` 直接称其为促使金丹碎裂成婴的“重要物质”，支持material；文化C只保丹／婴相邻母题，不接“紫气东来”或现实生成机制。
- **NOM-000353 六道灵丹：** `SU-000209-P0015` 是炼丹者命名并祭奠六位道友；按丹药成品提案material，但本稿不声称它已被服用，也不把“六道”挂成佛教六道。
- **NOM-000493 古神之气：** `SU-000414-P0024` 把一道成年古神之气说成四星所需、难以取得之物，故提案material；first-positive-four C 第266行撤回古神属性的泛外源，不能把类别判断冒作已获外部支持。
- **NOM-000579 龙气：** `SU-000553-P0009` 明示晨雾可吐纳增修为，指资源而非能力；不因“龙”字断定真龙物质。
- **NOM-001129 龙崩丹：** 当前D758锁下 `SU-001365-P0001` 明言“不供吞服，以爆开伤敌”。因此它是弹药／攻击武器，建议 `artifact`；不把一次性消耗等同material。这个分类是本稿对候选通改的窄拒绝。
- **丹药类共同限制：** first-positive-four 的C逐项只限用炼丹语域及其具体背景；它不批准kind，不证现实药效、配方或历史炼制。first-remaining-positive C 对NOM-000988只保名称回环联想，不证明已取得、固定返生药效或成功率。

## 外部链实际使用范围

精确C成员范围为 first-positive-four C 的28个目标行（本稿表中标记其行号）及 first-remaining-positive C 的NOM-000988一行；alchemy-body裁稿对这33个ID没有成员命中。alchemy-body只提供“不得研究现实药理、配方或修炼操作”的总体限界，本稿不借其结论。文化挂接均只作为已审的受限背景／排误使用，不作为 kind 的批准。没有网页外查，也没有扩展到其他词形、全部用例、药效史或物史。

## 旧 M3 owner 挂接冲突（只标注）

若上述 kind 提案经后续独立审裁采用，32个当前 canonical-owner category 将与 proposed kind 不兼容：31个拟改为material的owner仍属旧 `artifact`／`artifact-class` 或 `ability`，NOM-000267的拟改artifact仍挂旧 `material` owner。NOM-001129建议保留artifact，其owner category为artifact，相容。此处不改owner、拼音或任何英语字段，不直接清空或重定向；主任务须沿已授权恢复／受控清理路线处理过时挂接。

冲突owner逐项见JSON的 `owner_pointer_check`，并保留owner ID和当前category以便正式整理。JSON中P/C旧行refs、C成员原行及候选本书义、限制随条目保存。

## 本次实际阅读与未决

读取 `data/nomenclature/schema.md` 的受控kind列表与 owner／修复约定；两份指定items锁；33个筛中正式／候选条目；逐ID过滤取得的25个旧N0 producer/counter literary scope行（覆盖32个目标成员，NOM-000914无对应N0成员行）；所需旧item-specific M2 producer/counter/global行；first-positive-four、first-remaining-positive、alchemy-body三份已裁材料及确切C成员。当前定本短读仅围绕分类争点的 SU-000202-P0006、SU-000209-P0015、SU-000414-P0024、SU-000553-P0009、SU-001365-P0001。无全词族重读、无全部用法盘点、无书外新研究。

仍未决的仅是独立审查是否同意类别投影，以及后续如何清理旧owner挂接；本稿不声称零未决、完整N1或M2接受。

## 输入与链文件锁

- `data/nomenclature/discovery/m2-curated-a-items-v1.jsonl` — `74B02B967297ED883D38C8D51F88B618B7C612455A28D67A34574B16A5287038`；本任务按ID取18条旧P/C/G记录。
- `data/nomenclature/discovery/m2-curated-a-counter-v1.jsonl` — `1924571B834B249409609B8DE4FA014D16A029FFABBC29FB9C5E7E15E9511760`；本任务按ID取18条旧P/C/G记录。
- `data/nomenclature/discovery/m2-global-counter-review-v1.jsonl` — `13B3B0BA7E3CFA56FE55480CE8D0C4D4483B8CD538873C97FDF166819ABCAF0E`；本任务按ID取28条旧P/C/G记录。
- `data/nomenclature/discovery/m2-global-counter-review-v2.jsonl` — `F191B4EDF3D35DB79CE759532A9E58BE21FAB6BE55866724E199518BBE7D6A56`；本任务按ID取28条旧P/C/G记录。
- `data/nomenclature/discovery/r1-20261004-first-positive-four.counter-review.md` — `35D1262281C00E4FC25C328E15DAB4C53139C7FCF65F519DA8EBBD07A413577C`；目标成员命中28行。
- `data/nomenclature/discovery/r1-20261004-first-remaining-positive.counter-review.md` — `4DA5F88F3171F385E47E47C78324013461C32829A5D5FDAE5865800F98749645`；目标成员命中0行。
- `data/nomenclature/discovery/r1-20261004-alchemy-body.counter-review.md` — `6B7B0FB0432BE7F3913E17E0CB4A0550639960B8E0BAD57DB608C6E84921FCA0`；目标成员命中0行。
- `data/nomenclature/discovery/r1-20261004-alchemy-body.adjudication.md` — `69568CFDC4467064542675466EA370E85676B85056DB4DA555BFCA969E1652E2`。
- `data/nomenclature/discovery/r1-20261004-first-positive-four.adjudication.md` — `EE11727CC6C2C541299EA33DE00083B6879AF5355CD26FE7B203632695836957`。
- `data/nomenclature/discovery/r1-20261004-first-remaining-positive.adjudication.md` — `A16DFDB6583B2A620ABAD9F00B3334E86CF1767CEF69506570B12DE6D7E5D16E`。
- `data/nomenclature/schema.md` — `46C402F0B2E15BAFE3C82E7E5D2AD600E956D3B47297CB46BD1041458D8C5273`。
- `data/termbase/entities.tsv` — `A8AF362868122E57ECC730BA86B153C88165E37DE2A2A4A71654E4B40CCE1E5B`。
- `data/termbase/terms.tsv` — `EEFE6792F30050B823BE08E402F662A114BE9E4E8FFB3D972A644A8961DF34CC`。

- `data/nomenclature/discovery/m2-n0-final-producer-literary-ledger.jsonl` — `ACBAE9E17235ECDFDDFBE89FAE2F568567F31F76DF9FD53047C72B6E21B4FC5F`；目标范围行25、目标成员32。
- `data/nomenclature/discovery/m2-n0-final-counter-review-literary-ledger.jsonl` — `3FE8FDBB6BD1ACE90C03AB32B642EA60882522D2FE9A680D10F4C8B13D5A3E92`；对应C范围行25。

逐项结构化内容与计数：[projection.json](projection.json)。
