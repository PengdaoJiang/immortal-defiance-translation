# SU1964 三个源面完整联合：独立 C

role: counter-reviewer
counter_reviewer_task_id: /root/review_1913_local_joints
producer_task_id: /root/resume_1331_1338_drafts
stage: M5
scope: SU-001964-P0011 / P0037 / P0058 的完整 EN 与各自完整必注
formal_target: data/editorial/m5/local-20261102/v12-1961-1968/local-issues/counter-review/1964-three-source-surfaces-C.md
reviewed_at_utc: 2026-11-03T12:05:20Z
state: independent C candidate; pending distinct A; not formal acceptance

## 结论先行

- P11：支持原完整 EN142 B＋必注266 B。这段仍是实际源面；断裂读法由同句分份与紧邻断弓形成连续证据，不能宣布已校成折断。
- P37：**退回完整联合一项 R1**。假装不知的局部读法及原283 B整注可以保留；但实际 EN201 B 的 `Had House of Li known` 缺既准社会宗族称名 `the House of Li` 的定冠词，需原P提交完整后继英语与明确注态。不是退回其他两段，也不是要求把装做不做改成装作不知。
- P58：支持原完整 EN194 B＋必注258 B。甩修到袖部动作是有界解释，不是原文已写袖。使者不满、留下诏书、转身离去的行动及施事均保；不可把注删为无异议正文。

本C不是生产者、未代写正式稿；只在仓库外交候选，不改源、根、P、正式译文、收据或Git。本次没有重审整59段、重作全书词表或读现成英译。

## 1. 锁定对象及实际阅读

完整正式原P：
`data/editorial/m5/local-20261102/v12-1961-1968/local-issues/producer/1964-three-source-surfaces-P.md`
9526 B；SHA256 `6D3D89DDB20B94FAEA894FBC7F7EE421CE774357A77744341A5ECB9999B1EABD`。
本C从首至尾读了该正式P，包括三份完整英语、三份完整必注、对案、源/根声明及未决边。以下直接指向该原件的 A/B/C 节，不再复制三份全载体制造新镜像；长度和哈希不含展示换行，已从实际P重取计算。

|锚|完整EN UTF-8 B / SHA256|完整必注 UTF-8 B / SHA256|C|
|---|---|---|---|
|P11|142 / `B52EC6752E3BCCA2FC65469724F8C74A8CB3D947D101AA9FA90810797A3C23E4`|266 / `6FD820524865BE7C541698B91350E4F24F1178AC39AB0B75475BE6625EA4E28E`|support exact joint|
|P37|201 / `DE8AA2D16C0199509F6DDFE346E9A6FED97065C67BB596EC3F1877D9E5C66195`|283 / `A69959C86637610C78B0717966905CB13B74D87FCA88835A14B4CCAA9FE77804`|return whole joint, R1 only|
|P58|194 / `5542BFA75CBD751F9B228B81C421884BECB1E2FABA673AD7CB1C25C205169594`|258 / `24F872C543774AFC6B95C8F5789CD77432FC027E8985415223A9EDE8BE67931A`|support exact joint|

三项均有实质必注，不是 ABSENT 或 PRESENT-empty。支持仅随各自整注成立；P37保注也不代替新完整EN的独立核读。

本次新读 native：
`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 中 SU1964 P8–14、P26–39、P50–59，共31个完整段；另单读P21，核原P的既有patch说明。不是只检索三个字片段。unit完整记录另从 `data/source/history/source-units-8E0A7047DCB2.jsonl` 实读。

- 实际显示第1973章《白发跃天尊！》，occurrence 1，59段。
- unit critical SHA256 `7F2160B5229A3BD69A7019B60540F90882E4652E933C71000FD3943A9857FDA0`。
- source anchor SHA256 `7E6652357D72D5367F473DE675941672F69A9A16ED59AECA51DF869815796194`。
- P11，source_line119925，critical SHA256 `C9E83786CE129F1E2694837FBDED3E5EC053AC2D6AB57983EF404B4B55A5561B`。
- P37，source_line119951，critical SHA256 `D530D74DF88720BF64B683A74C8D01AB899CD7971F7C25052738326BFC1F0641`。
- P58，source_line119972，critical SHA256 `11F613A99EEDFA86B148C68E57E5E9B5D9F068DA5A209F4699D04806A4F5C5AA`。
- 三锚各自 patch_ids=[]，已逐段核，不借unit空patch推断。P21实际由 PATCH-GLOBAL-0047 把灌改贯，critical `8C9FABDD1F854E6D46539C968FD92211BECECD4DCE3175C18B77819B233FDA9E`；本C未扩审其英语。

## 2. 必要文学根：实际新读与继承分开

### 2.1 P37 李府的两种句法，今次实际新读

以下各根均在 `data/nomenclature/batches/attempts/` 下。

1. 当前 `M3-N2N4-20261011-PLACES.cultural-20261022.producer.reading.json` /document/item_records/178，原记录引用逐层实际展开，读完整 current projection、三个候选、选择、owner、有效旧链和用途边。展开原件为 `M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json` /item_records/178。NOM-001418／ENT-0679／REND-005260；subject SHA256 `A5411B5464FAC74469D03F33F371EED92217FD1CF1B49997611B8834DDD6D80E`。
2. 同stem `-counter/counter-review.json` /item_reviews/178及 `-adjudication/adjudication.json` /item_adjudications/178，今次完整实读。当前主头 `the Li Residence` 是宅第选择，并不撤销旧P的宗族转喻条件。
3. 直接旧P `M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` L477全行，以及L480、L505的完整实际用途说明。L477明确地理宅第 `the Li Residence`、宗族权势 `the House of Li`、门外题牌 `Li Residence`；不能把题牌无冠词规则反套P37叙述主语。L505明确本批成员、底蕴、不愿为敌用House转喻，进入大门、留宿、箭阁用Residence。
4. 直接旧C `M3-places-20261007-local-issues/original-evidence/01a11617-3144-7942-ac64-85f15ffa55a8/review-index.md` L187整行、同域 `counter-review.md` G6完整段今次实读。其明确 House of Li 只取宗族权势，Li Residence只取宅第；G1–G8整体已在此前1940本C必要根核读中读过，未冒称这次重读全部旧C。
5. `M3-places-20261011-delegated-final/item-form-adjudication.tsv` NOM1418整行（物理L180）新读；`adjudication.md` SHA256 `4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93` 的责任/优先序、A01–A04及A10必要部分实际读。A02又明确House作权势家门与Residence作宅第各有场合。A05及其他无关段不是新的全包重审；已准旧界限继续继承。
6. `M3-N2N4-20261011-PLACES.final-20261013/additional-current-use-projections.jsonl` 第一条 full locked record 新读，source key `DB9F2E3588327A93A473FD47A46E1E8DA9290FC3E71FA5A06F1C2D71385550E8`。它仅把损坏的词头抽取恢复为 `the Li Residence`，不是废除原完整P/C/A转喻语法。

导航限度：current record中的cultural/current-assets/.../exact-P-scope-handoffs.jsonl在本checkout未存在。本C没有重建该地址、没有假称读取；此处直接原P477、原C187/G6、原A逐项1418和可读current恢复记录已提供真实有效证据，不以缺失导航否定或重签旧根。

此外新读组织旧P `M3-organizations-20261007-complete/use-review.md` L235相关完整段及L247、旧C `group-opinions.md` G04完整段，确认1962–64都城李府是李广弓祖系所在家门，不凭同姓接古李家2015/南域李家2357，也不把李广定为创族始祖。此P/C所指完整组织A `FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16`已在1960本C整读，今次沿有效责任继承。检索同时显示的箭阁名不是三个待审EN中的名称，本C未借此新开箭阁复核。

### 2.2 已实际读过、今次直接继承的称号

P11 Heavenly Venerables 的NOM1497/TITLES120（TERM746／REND5300），及P37 Dark Dao Venerable 的NOM1404/TITLES107（ENT672／REND5248），沿此前1946/1949本C已读 current P/C/A、必要直接旧P/C及整A。

Dark Dao的精确subject为 `293A17F63BA0D17B1BAC4F242368FD0E9F5CE6E2CFD56301C18DF3A225766BE0`。直接旧P为 `M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md` L331，旧C为同local-issues下 `original-evidence/01a115c3-0f74-7f70-af99-79e0ecbfbb49/item-review.tsv` L328。完整称号A SHA256 `7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6`已读继承，不称本次新整读。

本段冥道尊仍是名号，不改冥道宗，不把Dark解释成邪恶或冥府神格。王林的White-Haired长号不在三份待审EN中，无需为本C重读WANGLIN整包、1956后所有用例。P58只有普通imperial edict，没有出现需要新绑定的仙皇姓名或名号；不借该普通名词扩大到其他诏书owner。

## 3. P11 独立文学判断：支持完整联合

实际源是“也是颤抖中这段，分出了数份”，不是折断。单凭近音猜字不够；但它的物理结果并非空白：同句已经说弓分成数份。P10低阶族人之弓崩溃成碎片，P12两名强老者之弓“同样折断”，P13另把跃天尊之弓“没断”与弦化灰对置。这组递进至少使P11的断裂结果成立；broke into把“分份”写成有界破裂，不需要宣布这段=折断。

强对案 `trembled, separating into several pieces` 少补一个断裂动词，但仍选择了物体裂开的连接读法；不是完全无解释的字面对译。把这段当“这一个时段”亦可讨论，却必须给缺乏先行项的时间短语安置句法，还不能取消后句分份事实。故此处保现行broke into有文学理由。

全句方面：Even保甚至，the nine为已在场九天尊，held/手中让弓而非修士身体破碎；several不变成每弓九段或无限碎屑；trembled与broke未造谁先施放新术；as though不把“仿若”压成作者认证绝对法则，gaze保眼光而不扩大成所有仙威。王林与弓之间施受清楚。

266 B整注明确显示源面zhe duan、分份/邻弓证据与补连接动作的代价，最后明确不是中文修正。该注不能被压成“typo for zheduan”，也不应从支持正文推导段级patch。支持的是142 B＋266 B现有整组。

## 4. P37 独立文学判断：猜读可保，完整联合R1

### 4.1 装做不做

“若是早就知晓”本来把已知/未知置于反事实条件，“定然装做不做”破损，“绝不敢去索要”是其明确后果。P27他们只从弓架知道祖弓出现在附近并派人索问；P29亲见压迫后才把旧传闻变成确信，P30–34转而礼遇赔偿；P38–39又保渴望弓与无力抢夺，只能期盼归还。feigned ignorance因此是对他们若早知道持弓者身份会怎样自保的具体读法，不是无凭新增秘密。

但“不做”仍有动作字面；装作没动作/作若无其事状可适配不索求，不能仅说与绝不敢重复便排除。P把伪装对象限定为不知，比该竞争读法更具体，这是应随全文保留的代价。283 B整注真写出了“pretend not to do”、feigned ignorance的选择和feigned inaction仍可能，并否认已作文本修正，足以支持这项有界英语解释。注态应继续必注，不转为空。

### 4.2 完整句法、名根及必须修复R1

首句firmly surpassed读死死压住为现时战力/地位占上风，P35–36冥道尊被各府敬畏而P33–34王林已经更强的叙述提供支点。不是现场再次压着冥道身体，也不替王林授大天尊头衔。Had…known earlier、would certainly have…保过去反事实与定然，never dared保绝不敢；ask for it back表示索还原祖系之弓，不声称已经归还。

然而实际EN是 `Had House of Li known earlier...`。本锚是已知具体家门作为知识与行动主体，不是门额、不是真空中的品牌名，也非King/Queen一类可裸用职称。直接有效P477明确本义式 `the House of Li`，C G6及A02继承；同段后用they也在说家门成员集体。`House of Li` 在此直接裸置主语读有缺词感，且越出了当前已准的定冠词句法条件。

**R1：请原P恢复本锚社会家门称名所需the，提交整句/整段EN与原283 B整注的明确保留或后继。** 本C不替P冻结一份新的全英文，也不预签未来哈希；不能仅用说明“这里指家族”解除当前载体的问题。plural they本身可按家门成员集合保留，不要求改it。不要求用Li Residence替代，那反会把能知晓、假装与索求的家门写作建筑。

此退回是实到完整EN的文学/句法接口，不是说feigned ignorance本身必错，也不据此撤销House/Li或Dark Dao的旧根。

## 5. P58 独立文学判断：支持完整联合

现行字是修，不是袖；本C没有用字形相近或袍服存在证明“作者一定写错”。修可与修为相连，在玄幻动作里不是零可能；然而此句没有力的对象、施法受力结果或新修行过程。P50拿布帛的青袍使者，P53因王林不露面而不悦，P54欲冷哼却未敢表露，至P58念完后仍不见对方出来而更不满。具体身体动作夹在转身与离去之间，把甩读为袖的扫动，比无对象地甩开修为更能接合目前连续行动。

强对案turned and strode away/swept away可以避免指定衣袖，但会把甩修的身体性或不齐抽象成走路方式；音写shuai xiu又可能使英语读者误认为一个新术名。原P的swept his sleeve采用较明确的实体袖动作，须承认是补读，不声称修字本身有袖义。现258 B整注准确区分cultivation/repair与sleeve，指出使者不满与动作结构只是解释的依据，并把bodily gesture标为interpretive，足以保留该限度。

全段四句中，第一句when-clause以青袍人为持续行动中心，Wang Lin still did not come out是他未见到的结果；下一句His displeasure deepened自然续接使者等候后的反应，之后He left the edict又把施事保持为持有诏书的使者。虽然Wang Lin是紧前主句主语，P50–54与本段持诏动作合读并不使本段实质变成王林愤怒、留下诏书、走出；不像另一次“王林看着某人。He松手”两个动作同样可由王林实施的情形。本C实际考虑了代词，不仅验甩修一词；此处不另立强制返工。

青的蓝/绿区间没有从单字唯一固定，blue-robed保持原P对同一来使的服色选取，不据此定新人物实体。still/did not保不见出来，displeasure deepened保更不满而不添怒吼；left the edict behind保原留下，不误写携走、甩毁或投掷给王林；turned…as he departed保转身和离去，不添加飞行、攻击或具体远去方向。省去直接的显式directly不丢掉后续行动，连续短句表达了不再等候的利落退出。支持完整194 B＋258 B联合。

## 6. 接收边界

本轮新增must-fix只有P37 R1。P11/P58独立支持，不因P37返工而重读重签；三处源形和三个整注的未决都不能被机械“纠错”抹去。P37若送完整后继，只核其实际新英语和注态及这个有效根即可，不扩张到其余56段。

1961名字间距共享链、P59连道真、箭阁跨包不同表述、P21既有源patch及整章最终装配均未被本C新签。没有本次外部字典/网页研究：此三处裁判所需的是已给实际源面和近邻文学关系，不新增方言、古籍出处或辞书等同声明。
