# SU-001551 P34：含烟称名与烟丝回声——独立 C

- counter_reviewer_task_id: `/root/review_1470_1475_surfaces`
- producer_task_id: `/root/resume_1323_1330_drafts`
- formal_target: `data/editorial/m5/local-20261031/v10-1548-1555/local-issues/counter-review/1551-hanyan-name-echo-C.md`
- 阅读及成稿日：2026-10-31 UTC。
- 状态：完整独立 C 候选；root 原字节放域后由本 C 本人 cmp 确认冻结。本文仅给 C 意见，不充作 A，不写正式项目。

## 1. 处分先行：支持完整 P34 与原 47 字节必注

**支持本 P34 完整英语及完整短注联合交独立 A；没有必改字。** Hanyan 作为既准完整名沿原边继承，本次不改成释义诗名、不补姓界。新增的是本段已经明说的“烟丝—如她的名字一样”回声怎样进入完整英语：正文保烟的具体比喻和名字并比，短注让不识中文的读者知道回声落在哪个字上。

该支持不是“拼音姓名自动免审”，也不是“有 smoke 就把含烟认作烟气组成的人”。正文的 like、seemed 和尚在渐逝的过程都须保；注只说明名字含烟字，不宣称她的存在由名字决定，不写呼名可以留魂，不认证复活或新增身份。注会短暂打断悲情现场，也没有完整传达“含”的诗性，这是实际损失，而不是透明注释天然无成本；本次仍认为为源明示回声提供最小桥接的收益更大。

唯一所审冻结 P：
`data/editorial/m5/local-20261031/v10-1548-1555/local-issues/producer/1551-hanyan-name-echo-P.json`，5105 B，SHA256 `295F2C7F6D507D149B0EA5C1B97DB899435E9C10AB27BE231D48B6FF345C4205`。已完整实际读，字节锁核同。P 内 status 保留冻结前候选字样；原 P 本人已经正式域 cmp 确认是本次派单的事实，不以旧 status 倒推出未冻，也不改旧 P。

实际注为47个 ASCII字符，即47个 UTF-8字节，**不计 JSON 引号、不计文件换行**；先前口报45不是另一版本，此处不沿用。完整注内容 SHA256 为 `A027865DAC9D8D719B9EA7FDCDE91BF17DFE05021E6D7C8539DF98EBA181E261`。

## 2. 完整联合载体及当前源绑定

source_unit_id：`SU-001551`；unit critical SHA256：`6ED3EC2095E9A3F5AD1D17E1709C5AE42C8355B365B142056EBDE4BF7105F287`。

anchor：`SU-001551-P0034`；source_line：95457；paragraph critical SHA256：`88E708AF4200F192C8D97639730F3D7AB53111B172B1FE68B6793F97D8DAF373`；patch_ids：`[]`。

完整现行中文：

　　他眼睁睁的看着怀里的女子，慢慢的穿透了自己的手臂，向后退去，似有一股吸力吸撤，将其身子慢慢拉远，她的身子就如用烟丝一样，如她的名字一样，慢慢的要消失了。

完整 P 英语（本 C 不改字）：

He watched helplessly as she slowly passed through his arms and drew away. A suction seemed to be pulling her farther and farther back. Her body was like a wisp of smoke—like her name—slowly fading away.

完整 P 必注（本 C 不改字）：

Hanyan's name contains the character for smoke.

注态为上列完整字符串，**不是 null，不是空串，也不是可任删的备选注**。不能只批准 Hanyan 头项或 smoke 一个词而漏审整句的施受、比喻与渐消过程。

源读取使用现行 `scripts/novel_pipeline.py::_current_corpus_for_assembly()` 的只读生成中文，不以原始 `仙逆.txt` 直接替 critical。此次生成 unit hash 与 P 核同，P34 中文和段 hash 亦核同；本 C 没有校“如用”、吸撤或其他中文字。持久原件为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B，SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`，现行 corpus critical SHA256 为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。

本次实际读的必要源范围是 SU-001551 P26–P38、P41–P46，共19段，不是全56段。P所述自己的全章源阅读不冒作我的读量；先前1548/1549或1549P2/P3的独立链也不在此重审。19段只作本段领属、接触/不接触、明示称名、存在状态和后续施救限度的上下文，不另签这些段的英语。

## 3. Hanyan 的完整既准边：如何继承而不重裁

### 3.1 本次实读的精确当前记录

当前 PERSONS cultural-20261022 P `/item_records/157`（reader 文档位置 `/document/item_records/157`）已完整实际读；item为 NOM-002467，中文“含烟”，规范 owner ENT-1284，主形 REND-006143 `Hanyan`。完整记录包括中文 M2 最低义、NAME-000651 的结构/关系/披露限度、英语主选、current exact field 操作、继承原链及 actual-use 范围说明，并非只读 rendering 字段。

当前 C `/item_reviews/157` 与 A `/item_adjudications/157` 及其整包继承范围亦实际读：该项是 unchanged-effective-chain-inherited / unchanged-effective-adjudication-inherited，接受准确当前绑定，同时保留原判断、声源、条件及未决；它们没有宣称本轮重读该名全书全部锚。actual_uses 的空结构索引也明示不等于没有用法，本 C 不作这种负推理。

沿记录所指，实际读完整旧 P 行 `M3-persons-20261007-complete/inherited-decisions.md:49`、完整旧 C 行 `item-review.md:164`、旧 A `adjudication.md` 全文；并读旧 inherited-producer 的共享关系约束和必要称名/披露意见、旧 C use-review E1/E2 的名称、身体与字义回声边、sources-review 的来源资格范围。旧任务自己的正文读量只继承原责任，不冒作我又通读了其全部原段或所有已退休 build 资料。

### 3.2 从实际旧边得出的限度

旧 P49 已明确：Hanyan 保整名，不强定烟气身体；清水妻子与花妃同链，魂形另层；`Hanyan's soul` 不自动意味着活人；亲密呼喊可重复名；不把帝妃身份回填939初呼，也不消去妻子关系。旧 C164支持保女子名称、不强释姿态，普通“含烟”景物描写与人物名分开。当前中文 NAME 亦明示姓氏结构未证，不因汉字可作姓或拼音拆分而造姓界；它记“烟气含蓄未散”的诗性语感，但并不据名解释花妃性情。

旧 A 接受符合这些条件的完整姓名路线与各具体用法，不把199项当无条件安装。其姓名音写、已证姓—名、号、亲称与可释义名字分路、身体/魂/占体状态不合并、原专业资料不证明人物身份的约束继续有效。当前 P157的确切Hanyan拼写继承不是新“作者亲定发音”的结论。

**这些旧边允许名字保留，不等于早已批准本次 P34 的具体英文与这条47字节注。** 在本次读到的准确当前记录及所指旧行中，未见直接预签这一联合字节；这是有限已读范围的说明，不是全历史“从无类似许可”的断言。本次真正新增的回声、句法和注释得失仍由下面的独立 C 判断及后续独立 A 承担。

Hanyan 不重裁，`Han Yan` 不因两音节就取得姓—名分界；`Veiled in Mist` 是旧 P 真比较方案，不是可随手恢复的第二规范名。既准人物身份链也不让本句提前冠以花妃身份、附加未明魂属或宣告已复生。

## 4. 实际场景：烟与姓名相连，而不是由烟创造人物

### 4.1 人称和名字的正面证据

P26 清水看着女子、伸右手；P27 她走到其右臂弯并被抱，P29 清水抱得很紧，怕她消失。P30–P31 写魂无实泪与“魂悲”；P32 女子伸右手似擦泪却碰不到，P33 清水抬左手欲摸她头发也做不到。故 P34 “他”及“自己的手臂”承清水，“女子/她”承他怀中同一人；不是王林在抱她，也不是她穿透自己的手臂。

P35 当场直呼“含烟”，P36 直接叙“他的妻子，含烟”。这是本处认名、夫妻指向的直接源面，毋须靠后卷另一个女角或音近拼名。烟丝意象出现本身不承担认人的证据；反过来，既已由呼名与夫妻链定位，正文“如她的名字一样”才有可核的具体所指。

P34的“烟丝”与已明人名“含烟”共享烟字，而且叙述者自己点出名字比较，因此这是**显性构形回声**，不是C凭诗意自由添加的谜解。它不是必然同音双关、不是名字全义的词典定义；本案不新寻外部典故，不声称作者取名源于某诗、某神话或某命理。

### 4.2 存在状态和施救不倒灌

P37–P38明说该残魂随空之大门出现、杀戮本源大成而幻化，不完整，只是虚弱投影。它们限制把P34读成普通肉身烟化、完整本人当场复活；但本段英语仍只说 she/her body，没有擅把后段解释性名词全部提前塞入。既有“魂”与投影层级也不能把女子消为一团无人格烟雾。

P41王林明确“不知道此物能不能帮助”而尝试，P42–P45以古息叶、禁制、血等封住渐退女子，P46再相抱。这是后续动作，不能使P34的 helplessly 变成译错：它描述当刻眼见而不能留住，不是宣告清水与任何援手永远无能力；同样不能倒写P34已经能实触、已经成功留下或呼名自身产生封魂效果。

## 5. 完整英语的独立句法与文学审查

### 5.1 看着、穿臂、后退：人物和动作未交换

`He watched helplessly` 对应“眼睁睁的看着”。helplessly 比字面对“睁眼”更显当刻无能为力，但紧前两段双方都碰不到、当前女子离臂远退，给这个语用色彩实际支持；不是添永久无能或替人物决定放弃。`she slowly passed through his arms` 的 she 是怀中女子，his 是清水；没有反向写清水穿过她，也不是只从怀抱侧面脱出。

源“手臂”本身未标单复数，P27有右臂怀抱、P33左手又抬起；英语复数 arms 可以自然称其抱持范围，不替源凭空补第三只手或指定左右同时穿透的机制。当前句不另重复“怀里的女子”，但通过 she 的连续近指与 through his arms 保住抱持/穿透关系，不变成另一个新女性。

`and drew away` 是渐退的运动表述，不独立断她主动弃夫。紧接 `A suction seemed to be pulling her farther and farther back` 正面保一股吸力的解释及似有的限度。seemed 统摄拉退的判断，未将幕后操控者、确知吸力源或重力定律补入；farther and farther back 在距离渐增中保慢慢拉远，不是一下被吞走。`a suction` 有些技术性和陌生感，但原词本是吸力，当前句仍可读，不构成需另造名称或强制改字的冲突。

### 5.2 烟丝与“如用”的表面不被静校

源实际是“就如用烟丝一样”，不是本 C 另拟的“就如同烟丝一样”；此处保源不改。整段有如、一样两个比拟标记，英语 `was like a wisp of smoke` 取细缕烟的形态比较，而不把“用”落实成某人真以烟丝制造身体。若将它硬写成 `was made of smoke`，便把比拟升级为构材机制，超过近源所证。

`wisp` 保细缕、轻薄而将散的可感形态；源丝的细线感较明显，wisp把它收为一缕漂散烟的英语意象，确有微小构形压缩，却没有将烟换成雾/云、增加火源或固定数量。这里没有卷烟/烟草物件，女子穿臂、渐消和明示名字比较使空气中烟缕读有实际场景支持；不是见普通烟字就一概免审。

### 5.3 名字并比的语法与渐消

`Her body was like a wisp of smoke—like her name—slowly fading away.` 的主语始终是 Her body。两个破折号标出名字并比，最后 fading away 回到身体渐逝，不把“她的名字”另立成正在被所有人遗忘的主语。源本来就把“如烟丝”和“如她的名字”紧贴，英语保这一略带跳跃的比喻，比改成名字的散文解释更接近此处情绪冲击；代价是英语读者若不见注，尚不知 name 与 smoke 有何关系。

该句不能读成“身体就是名字”，也不说名字的发音是风烟声。短注提供的是名字书写构件的桥，而不是补一条词义因果律。原“慢慢的要消失了”有渐进和将要完全消失的边缘态；`slowly fading away` 写进行中的减退，没有写 `had vanished`、`was gone forever`，也未替后续救援保证结局。它弱化了显式 about to 的门槛词，却在渐逝而非已逝的进行义中保住当前未完成性，适合本段已在逐渐拉远的过程。

中文一长句拆成三句，三处慢慢未逐处同词重复：首尾 slowly，中间 farther and farther 传递渐进。节奏由目睹—似吸力—烟/名渐消逐层推进；它不是快速跳跃，也未加无源的哀叹台词。支持的是这条完整推进，不是只承认 `smoke` 合词义。

## 6. 整条必注：有用而有损的最小桥接

### 6.1 内容真确与限度

这条完整短注说明的是已准人名的一个书写构件。源的人名“含烟”与此段“烟丝”确有同一个烟字；这足以让注的有限陈述可核，不需要拼出某现实典故或外部姓名学结论。它没有说Hanyan这个整个名字只等于Smoke，未把 `contains` 当作“含”字的逐字释义，也不确定哪个字是姓或名。

注不新解释“含”为含有、包藏、笼罩的哪一种，不另译完整诗名，不把朦胧、含蓄推成人物性格。它也没有替Hanyan拟声、规定作者读音或新增别名。这里“character”特指中文姓名的字，并非给这个人物贴一种“smoky character/性格”；结合 “name” 和 smoke，此句可明确区分文字与人身。

### 6.2 收益和损失均真实

收益是原叙述已经特地说“如她的名字”，而英语音写 Hanyan 不自行让读者听出烟；注以一句最小事实恢复读者把意象和姓名连起来的可能。不需要先把全名改成英文意象，既保识别连续性，也不让正文凭空发出一个无从理解的比较。

损失有三点：一是读者视线可能暂离清水正在失去妻子的场景；二是源字一眼可感的回声变成页下注解，文学即时性不可能完全等价；三是只有烟字获得解释，“含”的整体诗性仍留空。第三点不宜以“名全义已完整传达”掩盖，但此句显性桥恰在烟丝与烟字，无须为了补足全部名义而强塞一个未经准的完整词源。仅47字节既减少解释负担，也不是以字数短作批准理由。

因此支持原整注原字节、作为必注同正文交A；如果删注、改成全名译义、增加身份/复活解释，或把注改作作者借诗结论，就是另一候选，不能借此次支持越过独立判断。

## 7. 真竞争：不用一个较弱替代掩盖路线选择

1. **正文保 `like her name`，不注。** 优点是不中断场景，源和译的动作节奏接近；后面马上呼Hanyan也有情绪接续。问题是普通英语读者仍没有烟字这一联系，不能要求他自行从声音推知中文书写。源明说的比较因此可能成为不明所以的修辞，故本次不取无注，不是任何音写人名都必须注释。

2. **在正文作最小显释，不用 fragile：例如 `Her body was like a wisp of smoke—the smoke in her name—slowly fading away.`** 这比P列的 `as fragile as the smoke in her name` 更强：并不必然添“脆弱”判断，能即时指出关联，也可避免脚注跳出。它是真正可行竞争，不应以fragile这个可删除词的成本将整条“正文显释”路线判掉。剩余代价是正文叙述者被迫直接讲姓名字义，比源轻轻一比更解释性；重复 smoke 把意象转作语言教学，也会局部改变声调。当前选择将极少量说明放注，保住主文短促并比；不是唯一可能合格方案。

3. **以 `wisps/threads of smoke` 强化丝感，或写 `as though made of smoke`。** 前者可保线缕的形态，有真实构形收益，但不因此证明wisp失实；后者若仍保 as though 可以作为材料比拟，不等于直接本体断言，却更突出“身体由烟制成”的想象。现选like减少构材暗示，对既准“不强定烟气身体”的边更稳妥。不能把这些所有方案一律判成事实烟体，也不能把本次wisp定为今后烟丝唯一译法。

4. **另造 `Veiled in Mist`、Smoke，或拆 `Han Yan`。** 可使某些英文称呼直接有意象，却改动已经有效的整名/结构；mist与smoke又并不相同，Veiled会另增笼罩姿态。此次只处理一处显性回声，无必要或授权重裁名根。保旧名不是终身禁止其他文学路线，而是此局部可通过较小代价准确传达，不为一处回声推翻全名。

C自己的支持建立于真实正证与这些可行比较，不以“拼音最安全”“普通词没有文化”“加注总能救正文”等一般口号代替判断。

## 8. 最终范围与交审边界

**建议独立A接受冻结P的本完整P34 + 原47字节必注。** Hanyan的主形、未证姓界、夫妻链与魂形另层继续沿旧有效边，未重新立名或并人。三句英语中的 she/his、似吸力、烟缕比拟、名字并比及尚未完成的消退一并属于所审对象；短注不得与正文分拆后宣称仍是本C已支持组合。

无本C必改字，无中文patch，无新增外部正面文化命题，故无必要新研究附件。对已有专业来源只继承原研究层级与责任，未宣称本次重访旧网页。不会因未新做外访而把音写作为免审理由：本处的有界正证正是当前中文明确“如她的名字”与当前原名中同一烟字，而非待外证的古典借用或姓氏断定。

我未审全56段；P41–P46只限定不能倒写的救援结果，未给后续古息叶术名或相拥句另签新链。此文是C独立建议而非最终A，通过本C并不等于整章正式译文已批准。正式依赖以以下原域内容锁和本C正式落域后本人cmp为准；临时阅读提取不成为新永久镜像。

### 必要输入锁

当前PERSONS reader的 `original.path` 是 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json`，3574418 B，原签名SHA256 `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`；`source_git_commit` 为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。reader文件SHA只锁读取载体，不冒原签名。下表文件全字节hash不代表其中所有无关项被本案重新文学阅读；实际读取范围如第3节。

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json` — 1963574 B / `57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-counter/counter-review.json` — 53763 B / `F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-adjudication/adjudication.json` — 142149 B / `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9`。
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/inherited-decisions.md` — 39430 B / `C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966`。
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/inherited-producer.md` — 62920 B / `3162554030AF5E430D97F93AFE24011A8CDF2310493117B2B27939C005E52F16`。
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/item-review.md` — 41171 B / `B332E7CAA4A3318A6E31B4041C8DF035B224D55CC86E3747EA58D4C0A41C316D`。
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/use-review.md` — 11421 B / `BBA64C564E273F7C5D2E9BFBD1327655040A5741FF248EEA6CC33D888131124E`。
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/sources-review.md` — 5995 B / `3CFBD00C9EB0EFF8666254401CA6134DC93909C943E06D6B152DF9235F7A8EB4`。
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md` — 5883 B / `3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1`。

### 本次实际必要源锚锁

- `SU-001551-P0026` — `FE098AC2D1E59DA0D82DBEE6709A2AEE6093C85E6E11F9FCBB17F2B42F7D4B89`。
- `SU-001551-P0027` — `5DCFF70EE0DF346F3893A66E2FE4A4BB49D733DEA658D36A60B5AA196EDBEF32`。
- `SU-001551-P0028` — `1F915E1EB060401C88FC8EA0CCC67330562CD89E1396A0E172D1146BE689FB42`。
- `SU-001551-P0029` — `DF88A3D3DB87307EEDD03B921F934FBA785E4FF62D5E41C96E60F867F3214410`。
- `SU-001551-P0030` — `CA3398598FC19FC1A116D2F1784C6B78779DC048F028DB139C6489D8F757C0B1`。
- `SU-001551-P0031` — `D233D924FB50D5CD0D75822C44C351F0E9C5DFE23E5D1AB9CABE95B278059817`。
- `SU-001551-P0032` — `16B839C4140CF842869F569524B2C5414F506E1C5CFFA3ED294B741863DBA1CC`。
- `SU-001551-P0033` — `B6BB2C6C1105E983D1784880A706432B7EA2320D7B70320D593F512E5026D380`。
- `SU-001551-P0034` — `88E708AF4200F192C8D97639730F3D7AB53111B172B1FE68B6793F97D8DAF373`。
- `SU-001551-P0035` — `FB2BCDA05FDCE36F91386A4EC23B13D23D14504869C1DE6E24FA11BD77D5430A`。
- `SU-001551-P0036` — `E4513BA6D115DA253180B201C50669980C11EEF42A36DC3E8ED3C36E6822052D`。
- `SU-001551-P0037` — `179A0742A0BF6FC8F5F61EC0F30B8FE02E6215797E8FEFC70082D07207205587`。
- `SU-001551-P0038` — `8FA8E3A9591BE220B238E45267111BCCCEF8707FED84D72A934EED4B82544F16`。
- `SU-001551-P0041` — `CD65DB735CF7B4CF08693C924B01D72F1EDD6E1C59DE887A28477295A6E6FB28`。
- `SU-001551-P0042` — `BCB809F5294F758A9D6477D826F1537A84C32081DDE96AB2A188081AAA5976BE`。
- `SU-001551-P0043` — `A08C2A2016051F47F8D5E21FB081AC34E8E1680CF1983872CF2865D4AD81F19A`。
- `SU-001551-P0044` — `E8D3DE2AF87921BD374390F1BB079BB5605FC74EDB775781D590012039C5E2A6`。
- `SU-001551-P0045` — `06780161391AB9A1D4069F710D46EE4747BDE6FA6FE01ED6C7951987EE9E08D5`。
- `SU-001551-P0046` — `3FD851D3448EF436C92E647EF36352AC2B0A656A5A06C111B3758409C0B0C81B`。

正式冻结另由本人核验root所放完整文件与本候选cmp相同后报告；不以已派单、已读或此处候选状态冒称已正式交付。
