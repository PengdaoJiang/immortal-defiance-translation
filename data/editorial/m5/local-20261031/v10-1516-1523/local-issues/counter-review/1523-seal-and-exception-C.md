# SU-001523 P15／P35：独立 C（新印名与破损例外）

- counter_reviewer_task_id: `/root/review_1470_1475_surfaces`
- producer_task_id: `/root/resume_1323_1330_drafts`
- 日期：2026-10-31（UTC）
- formal_target: `data/editorial/m5/local-20261031/v10-1516-1523/local-issues/counter-review/1523-seal-and-exception-C.md`
- 所审 P：`data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1523-seal-and-exception-P.json`，28920 B，SHA256 `C32E819E8BE8D2D4B419A3A3B6834C2E94E52AA90AA81A36B46A9CA8C55D9A59`。已按 root 转达的原 P 本人域内 cmp 冻结状态消费；P 内先前制作进度不是撤销该冻结。
- 身份和范围：本人独立审完整 P，以及其中两个完整英文载体、各自注态和必要现行源/旧边。这里是 C 的支持或限制，不是 A 的终裁，不是全章验收。仅候选写入 `[historical staging path omitted]`；root 唯一正式放域，待本人 cmp 后才确认本 C 域内冻结。

## 1. 先列处分

1. **P15：支持所交完整引语及实际 `complete_reader_note: null`。** 支持新组合 **Million-Cultivator Spirit Seal**，不是以某个已有 seal、spirit 或人物词头自动授权。选择「百万之修／灵印」方向，承担把修落实为修炼者、灵偏向 spirit 而非单纯灵效的代价。保留修灵为修炼活动、百万灵性对象、numinous 限定等真正竞争；不认定这印收了百万魂、由百万修士共同施作或就是现场某一个已经另称的阵/封禁。P 的竞争说明有一处过强：Cultivation 不必然表示“修复那些灵”，本 C 不沿用该弱化对手的理由。
2. **P35：支持所交完整段与整条必注的联合对象。** `except someone it accepted` 是对破损处的有界解释，不是现有中文逐字已有“认可”。其→弓、任何之人→接受者这两步均有代价；其／他的人员、特指某男、全无例外和保残句路线不能抹去。支持以本句认主/排斥的关系、明确的例外标记、未点名资格者和显明编者注共同承担该解释；不能仅凭注把任意补文变成合格译文。**移走或实质削弱该注，便不在本支持范围。** 不补李族、李广、王林、旧主人、血脉或他人族别；不恢复原 P 交锁前已弃的 `chose to accept`。

没有要求此冻结 P 返工。以上支持仍须不同身份 A 对两个实际联合对象独立处分。若 A 选另一分词或例外读法，须经真实 P 后继，不准把本 C 静默改签到新载体。

## 2. 实际读取与源身份

完整 P 的两载体、全部必要近文、既有根说明与竞争论证已读；没有把 producer_reading 中的全章阅读声明冒成本 C 的阅读或放行。以安装中的 `scripts.novel_pipeline._current_corpus_for_assembly()` 只读生成当前 critical corpus，按 `corpus.paragraphs` 的实际 paragraph_id 复核 P 中源记录。P 的 28 个源记录（两载体加 26 条 context，26 个唯一段落）与 native 当前源的正文、critical SHA256、patch_ids 全部一致；另定点实读 SU-001523 P17–P22 六段。实际源窗为 **SU-001523 P8–P38 和 SU-001522 P50，共 32 个唯一段落**，不是 P 全 56 段，也不是先前两章 107 段的双核。

- retained source original：`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`；80836528 B；SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。这是留存源原件身份；实际现行校订态以上述 native 装配核出，不能单读 `仙逆.txt` 替代。
- 当前 corpus critical SHA256：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。
- SU-001523 critical SHA256：`3ABB1255D2B095F757693C2D0586ABCEBBAC328F1D7E51216BD92EFD669CFF7A`。
- 两目标段 patch_ids 都是 `[]`，没有任何获准中文补丁把修灵拆开或把任何改成认可。中文原字不改、不删、不在注中伪装为已校正。
- SU-001522 P50 的现行 SHA256 `0BDEBED469F1BEE8D555207521B563FAF3D412D28EE36EFD5F6F6BF3657FD1B3`，实际带 `PATCH-GLOBAL-0156`；这里消费其现行正文，不把旧基线或某个角色话语升格为本段校勘原字。

P 内已经给出的 26 条 context 精确源锚直接留在该冻结 P，不再复制整个近文库。新增六锚只为检查印的场景和后接变化：

| 新增实读锚 | critical SHA256 | 本次实际用途 |
|---|---|---|
| SU-001523-P0017 | B7C9AD2BF61596418E2628D5015E616904683E3FBBD7E66AAFBEB449E2058D61 | 弓弦使封界大阵开裂，不能反推每个“印”都是此阵的完整同义名称 |
| SU-001523-P0018 | F9716ADA46B76F0DDD5EF27B08636C26601DA6C9E09D17895A44D5B18255DEA7 | 近处被封的是数万界外修士；不是本印“百万”的实数验明 |
| SU-001523-P0019 | D92F2F024AD922F743BE326E3FFECA431FF1DB837BC3EC93158A484E4390EF5D | 弦破古息之叶封印并杀人；不能据此造百万魂制印的因果 |
| SU-001523-P0020 | 8322B7909A6D562DAC3A471AD1594FC160EC9AFA6A390A851912AB95571F77C7 | 模糊战老鬼消失，发言者离场 |
| SU-001523-P0021 | 334B3443B6F18C5063560126C02490EA1A711A7EF3C5A67A228960459FBA7923 | 叙事只是“似”来见证/送弓的解释，非完整计划已揭明 |
| SU-001523-P0022 | 5BBDC52F6B957551D60D931DD1AB62310F8951AB593BE9AB1533F6E6BC6AB3D6 | 他视修士如蝼蚁的当场视角，不是印名机制定义 |

## 3. 实际载体：P15（整引语＋null）

- paragraph_id: `SU-001523-P0015`；source_line: 93792；critical SHA256: `8AD29BF49F3FD475BDF56B07AD30B7BB8791DAFDC64B1699C48B9EA548378849`；patch_ids: `[]`。

**现行中文（原字保留）：**

　　“七彩道人，你果然还是出手了，这是你第三次机会，也是最后一次！百万修灵印……既然你要主动破开此印，老夫便等着就是！”

**所审完整英文：**

“Seven-Colored Daoist, you have acted after all. This is your third chance—and your last! The Million-Cultivator Spirit Seal… Since you mean to break this seal yourself, I shall wait!”

**所审完整注态：** `null`（JSON null；没有空串或隐含译注）。

### 3.1 完整话语先于词头

P8–P14 实际发生的是七彩之芒与断弦、老人抛弓退走、七个战字抵挡失败及最后退入阵内；P15 是老人向七彩道人发话。这里 **explicit named address** 直接支持该名参与，不是 C 看见七彩光便自行宣布七彩道人肉身在场。人物根可承接 direct-address 的无冠词形态，不能连带把光、弓弦、七彩道人实体和所有后来历史身份合成一人一物。

`you have acted after all` 保终于/果然出手的确认语气；它把“果然还是”的预期与结果压成一个自然语气，未另补挑衅的“you could not resist”或某种违约。`This is your third chance—and your last!` 保第三次和最后一次同指，仍是老人对七彩道人的计数/断言；不与掌尊叫王林取弓的其他次数制度自动合并，也不由 C 认证三次均已成功使用。`I` 承老夫自称，不造 `Lord` 等身份；较“this old man”少了显式年老自谓，但全引语中直斥、末次警告和 `I shall wait` 足以保老者强硬的本人话语，不变为旁白。

`Since you mean to break this seal yourself` 选择主动介入、意欲破印，未写成已完成破印。`yourself` 的强项是对“你要主动”的主动承担，风险是英语还可凸显亲手而非使役；本次支持其**由你自己主动出手**的读法，不把它解释为肉身亲至、不得借弦/光传力或完全不用代理。近文显示的正是力量介入，不证明某具身体必须亲自在印前。`of your own accord` 是更显主动而较弱个人施事的实在替案，不因不在 P 最终句中就不存在；所交句在此直接对话中尚未强添物理施作方式。`I shall wait` 是对其主动破印的回应与等待姿态，不补必胜、相助、允许或迫不及待。

### 3.2 百万／修／灵／印：独立选择和竞争

**正面选择依据：** 百万提供清楚的大数量；同一冲突窗反复有作为人的修士群体，而“修”可在这一修炼者叙事里按人类属缩接。`Cultivator` 因而有句内外可理解的人物类别，不靠英文数词自行创造人。末尾印随后明确回指“此印”，且受“破开”支配，支持一个可被破开的封印类对象；不是把“印”译成行政公章、掌印人或手指印。`Spirit` 留住灵所带的灵性/精神面而不在题面直接换成严格的 soul-count。`Million-Cultivator` 作复合定语，数词不删，单数 `Seal` 与此印相接；词间不写 of the souls of，因而不预定所属、原料或施法机制。

这不是说原字只有一种语法：

- **修＝修炼活动，灵与该活动相接。** `Million-Spirit Cultivation Seal`、`Millionfold Spirit-Cultivation Seal` 可以把中心转向灵的修炼或某种修灵过程，不以缩略人称为前提。前者会把百万较直接落在 spirits，后者则把百万趋向程度/次数；各比 P 的人群计数少一个假定，却在百万落点或修灵活动上增加另一个假定。本句没有明说百万个灵体、百万重/次、或具体培养程序。P 把这一路概括为“cultivate/repair them”过强：**cultivation 本身不必是修复，也不必详定受术机制**。本 C 即使撤掉该理由，仍较倾向人类属＋灵印：近文的修炼者类别实际可见，而某种修灵工序未被解释；这只是局部优势，不是对竞争读法作语言学不可能裁断。
- **`Seal of a Million Cultivators’ Spirits`。** 这一解法也能衔接修士类别，甚至能使“灵”有直观受体；但属格把灵属于那些人的关系写实，读者还容易推成魂已聚/已囚在印中。源只给浓缩名称，不给收魂动作或百万魂数量。不能用这种更清楚的英语关系替中文的不明关系；所交紧缩 compound 少做一步。
- **`Million-Cultivator Numinous Seal`。** 这是保“灵”之灵妙/效力而不必独立灵体化的真正竞争，不是因词偏学术就应排除。此处没有对灵效与 spirit 的显式定义。选择 Spirit 是为保小说此类力量/灵性物的可感面和标题紧凑度；仍须防读者把 Spirit 自动等同某个可点数魂。所交名本身不说 a million spirits，未把这种误解钉成机制。C 不宣称 Numinous 在文化上不准，更不提出某个传统给本名唯一标准译名。
- **`Million-Cultivator Seal` / `Million-Spirit Seal`。** 前者确可简洁，但丢灵；后者保灵却不保修，并更直接计灵。除非另有源证证明修灵仅为冗余或同义连缀，本次不以短为优。
- **`Baiwan Xiuling Seal`。** 拼音可留未定词界，却同时遮住百万这个明确的读者信息，也未免除修灵究竟名、动作或类属的解释责任。本次不因拼音显得“未解释”就判更忠实。

所选名须作为**整体新文学对象**在此 C/A 消费，不能仅列既有 Cultivator、Spirit、Seal 而宣告自动通过。此印可能有复杂背景，但本 C 没有沿名字追全书身份谱系、以未来场景证实机制、或作“全历史绝无此名旧准”的否定保证。有限现行名表导航没有提供该完整名的可直接继承准边，故本次自行承担组合判断；这不等于重新认证整个名表。

### 3.3 源内封禁关系与无注选择

后接 P17 是封界大阵被撕开；P18–P19 又有古息之叶封着的数万界外修士和被破的封印。它们证明场景有真实的封禁和破开动作，**不能反证“百万修灵印”就是上述任一完整名称，也不能把数万人当成百万的缩略统计**。没有本 C 所读明文说印内有百万魂，不能由“修士死亡＋灵字”拼造取魂设定。老人此语带既知而不解释的神秘信息；新英语名同样不解释谁造、谁被封、怎样运作，符合当前披露量。

这里支持 null 是实审后的选择，不是“新名只要普通字组成就无须注”。若给注说明修可指修炼者也可作修炼活动，确能揭出编辑选择，但会在这句陡然点名、末次警告的对白旁加入一层未被小说当场展开的名词拆解。当前名已保明确数词、修炼类别、灵、印，未通过长属格或说明句虚构机制；其有限语义偏向在可承担范围，故不要求给读者附语法谜注。反过来，此 null 不能被解释为名的分词已无争议、百万魂机制已实证，或其他损坏处也可不注。

本案没有提出“百万修灵印出自某经典/宗教术名”“作者借用某传统封印”或词的唯一专业文化对应等正面外部结论。因而不虚列外部资料，也不把缺少研究当成外部无源证明。支持的是上面有界的小说用法及英语设计；若后继要新增宗教本源/机制断言，须另给真实来源并经过独立链，不能由本 C 借签。

## 4. 实际载体：P35（整段＋整条必注）

- paragraph_id: `SU-001523-P0035`；source_line: 93812；critical SHA256: `A137847078C2C8646FC15B9EE3E1D3088F57A99A85B7A21E577B6A6DB2563963`；patch_ids: `[]`。

**现行中文（原字保留）：**

　　他的眼前已然模糊，拿到这把弓的代价，实在是太大，就在其身子随着弓内大力抛出的刹那，王林清晰的感受到，在那弓内，有一股极强的排斥之力，似天下间，除了其任何之人，无人可以让其认主！

**所审完整英文：**

His vision was blurring. The price of taking the bow was far too great. As its force hurled him back, Wang Lin distinctly sensed an immense repulsion within it—as though no one in the world could make it acknowledge a master except someone it accepted!

**所审完整必注：**

The Chinese phrase after “except” contains “its/his” followed by “any person,” leaving the exception unclear. The translation takes it as someone the bow accepts; no eligible person is identified here.

### 4.1 先判未损部分的完整动作和视角

P23 的余音宣称若能认主才是真宝、又断言无人能认、继而提拿命换资格；P24–P29 王林决定并拿到弓，不等于弓认他为主。P30 右手被震碎后左手再抓，P31 左手仍在持弓而弦到腰，P32–P34 断体且上半身被力卷着倒退。P35 的 blurred vision、取得代价和被弓力掷退都有相邻正面动作来源，不是泛用“战斗应有此伤”补写。完整段未重复上段全部伤势不构成删去本段原词；也没有在本段补出右手完整、握弓无伤或身体已经恢复。

`The price of taking the bow` 是取到这把弓的代价，不是掌握/驯服的代价。`As its force hurled him back` 保抛出刹那与感知同时；back 有 P34 卷着倒退支撑，不无端另添相反方向。`Wang Lin distinctly sensed an immense repulsion within it` 将“清晰”落实在弓内极强的排斥感，不能因后文需保不确定就把真实感受到的排斥也写成纯猜测。破折号后的 `as though` 则把“天下间……无人可以……”留在王林当下由排斥所作的推知/感觉，不升格为作者已经证明的世界法则。这一区别是全段支持的重要条件。

### 4.2 真正破损在哪里，所选路线补了什么

“除了”提出例外；“其”可以是其物/其人，也可属格；“任何之人”表面是 any person 一路，后接“无人”却不能靠直接拼接得到一条明白自洽的资格规则。**实际源没有“认可”两字。** 同句末的认主可以提示与资格/接受相关的思路，却不能把任何这个实际字串取消，也不能证明作者必写了认可而传抄错了。

所交英语以 `except someone it accepted` 建出“弓接受的那类人”这一未点名例外：一是把其的关键回指落在弓；二是将乱码例外解释为接受资格；三是保留例外未必实现的可能。它不写 `except the man`、不写 one particular person，故不是从不明处造出一个已知唯一人。但它仍是**语义修复假说**，不可以称作“只是照译原文”“没有新增任何判断”。本 C 正是在承认这一代价后选择支持。

正面支持不只来自“弓会认主”这一常识或一个旧词头：

1. 同一句给出弓内排斥、其认主这两个相关动作，接受/不接受正是同一关系的正反面，不是从无关情节移入一种新测试。
2. 明文“除了”确实要求处理一个例外结构；所交句保住它，不把末尾无人直接扩写为绝对无人而令原字消失。
3. 接受者不被指认为王林等任何角色；英语容纳条件式人类属，不保证已经有人符合或即将符合。
4. 整条说明明确承认字面 any person 与其的 its/his 两岔，并把 chosen reading 明称为 translation takes it as，而不是拿“正确中文是……”盖过原字。

但这四点只让它成为可辩护的局部落地，不把原句逻辑损坏抹平。`accepted` 与 `acknowledge a master` 相邻，英语有近乎循环定义的成本：“能使它认主的是它肯接受的人。”这一读法提供的只是准入边界，**不提供新的准入条件**。如果译者为使它“不循环”而加血脉、某族、灵魂等级或主人的意志，反而跨越本句。所交读法保这种未说明恰合当前信息边界，不能据英语通顺程度把推测认证成事实。

### 4.3 未获选路线必须保真的竞争

- **其＝他的，`except his people` / `except anyone of his ...`。** 其可以回到某男性或他的人员/所属。这一路不必是毫无来源的瞎猜；弓有前史，上文有旧人称和代收，SU1522 P50 更有李族说法。但“他的谁/什么群体”在此残句并未写清，英语必须补 people、kin 等关系，或保一个未闭合短语。当前 P 的接受者路线避免把所属具体化，代价则是舍弃其作男性属格的可能。本 C 不以“找不到唯一男先行词”便宣布此路不可能，也不让 earlier 李族 claim 自动填空。
- **`except him`。** 直接立一个例外男可保“其”的某一路指人，却把“任何之人”改掉，并须决定 him 是谁。王林刚受强烈排斥，不能简单因他在场就认定他是唯一已获承认者；反过来，排斥也不数学证明一切未来资格为零。所交句不锁定他，较符合当前未定。
- **无例外：`as though no one in the world could make it acknowledge a master`。** P23 的“只是无人可以”、P37 感受无法认主气息为此提供真实、具体的叙事压力，并非一个无源极端候选。但删除除了或当无义噪声，是另一种编辑裁断。当前 P 选择保它，把无人作为“除所接受者外”的否定；这与局部绝望语气能并存，却不是由上下文强制出来的唯一解析。
- **普遍例外/保残句：`except any person of its/his ...` 或显式 broken exception。** 它更忠于字面坏相，未决其与任何的相连方式。代价是不能给英语读者一条完整可读的当前感受，还可能从 of its/his 误造“某物所属的任何人”。把不明残句留在正文、在注里列可能读法是可以提交的另一整套文学方案，不因不够顺就自动无效。本次选择正文给最低限度可读关系、注中保残句的代价；不能混成“正文任补而注列原字即可”的一般许可。

对这些竞争，本 C 没有把接受者读法包装成音近、形近即铁证。尤其不把“任何”说成合法的“认可”异体，不将中文校改申请夹带进英译审核。

### 4.4 李族旧声源、旧认主准边与本段注

已实际读现行 SU1522 P50：“此弓除了李族外，无人可以让其认主”，是前一单元模糊声音在当场的宣称。它能证明书中确曾有人提出血族资格，不证明本段受损字串就是李族，更不能仅因后来人物身份更明就倒灌回来。本次支持既不加入 Li clan，也不假装 P50 不存在；P35 是王林受力时的感知/推知，而不是给前一话者立场作注释式复述。P23、P37 的无人/无法同样保原说话人或当下感觉，不能强行整合成毫无张力的一套全知规则。

当前 **CULTURE item 120 / NOM-002053 / TERM-0990 / REND-005780** 已准 `acknowledge a master`。本人实读该项完整设计、M2/用法与现行 C/A，以及其精确旧链中的认主条和用法段。旧 P 区分器物主动 `accept someone as its master`、使用者使器物 `acknowledge him` 和普通名词 `acknowledgment of a master`；认主后仍可另需本命炼化，持有、借用和认主也不是同一步。这支持所交段把“拿到”与“认主”分开，以及以接受解释器物关系的语义资源；**它没有预先准过本段“除了其任何之人”的整句修复**。

旧用法确提 1522–1526 弓与李姓血脉；本 C 已看到这个真实范围，不能谎称旧根全无此资料。但全用法概括不等于每个源位都能写全资格条件，更不替现段确定其的先行项。这里不再审 Li Guang 根、不把 artifact 名与 owner 关系反推人物资格。本次完整句 `make it acknowledge a master` 保泛指认主关系，源未另明写认第三者作主人；也不据英语 generic a master 创设某人强制为另一个人授主权的程序。

`except someone it accepted` 没有 `chose`：它仍借器物“接受”作通常的人格化表达，但不额外说弓有自觉甄选意志、已挑中某人或正作出某个决定。该 past 受 as though 的叙事框架和泛指 someone 支配，不能被用来断言实际已有一名先被接受者。作者交锁前删去 chose 的处理现已真实进入冻结载体；本 C 审的是这些现字，不把未冻结旧尝试当当前待返工物，也不把它偷回最终英语。

必注逐项合格：第一句确披露 after except 中其的 its/his 竞争和任何之人的 any person 表面；没有把中文说成已经是“accepted”。第二句直说 translation takes it as，承认译者所选，不说唯一正确。末句 `no eligible person is identified here` 的 here 是这一受损例外/当前载体，不抹掉前章李族这一类别声称，也不否认小说可能在其他处另给条件。若把 here 扩读为“此前/全书从未说资格”，便超出该注可承担范围。

因此支持的是当前**整段＋这整条注**：注不只附带一个“有歧义”标签，而说明了被跨过的字面问题与实际落地的选择。它仍不能告诉读者全部中文文字学争论；这里以最小必要披露维护阅读，而非伪造校定中文。若后续移除该注、将 accepted 改回 chose to accept、把 someone 定名或删 as though，均需重新交真实后继。

## 5. 当前旧边的实际绑定与有限读取范围

以下锁为阅读身份，不是新的许可表。reader 的文件 hash 与原签 P 的 hash 分开；wrapper 保留的 `original` 及 `source_git_commit` 是追读精确旧字节的凭据，不能把 reader hash 写成 P 签名。现行 item 用 native `scripts.editorial_delta.read_evidence_selection` 展开实际 record；没有恢复退休 build 别名。

### 5.1 PERSONS／CULTURE：本次定点完整项

- PERSONS current `/item_records/79`；C `/item_reviews/79`（现行文档实际 item 对应）；A `/item_adjudications/79`：Seven-Colored Daoist。完整 design/M2/current C/A 本次实读。选择继承 **the Seven-Colored Daoist**，不是翻出旧 shortlist 的 Seven-Hued 自立后继。旧 current-decisions.md L48 整行实读，其传闻/历史人与七彩光、不同魂/身份的区别随根保留；旧 A 本人前案已实读且锁未变，继承有效部分而不重复全人物包。这里 direct address 的无 the 是语法，不另立脱根称号。
- CULTURE current `/item_records/120`；C 对应 `/item_reviews/120`；A `/item_adjudications/120`：认主。现行完整 record 与 C/A 本次实读；旧 `P-CU-item-index.tsv` L122 精确引至 `P-BL-producer.md` L281–301（条目在 L294），以及 `P-BL-use-decisions.md`「破境、损劫与逆修（10项）」/ L176–188；这些相关完整段均实读。旧 `C-DD-item-review.md` L131 对 NOM-002053 的支持原组合及限定也实读，`C-DD-use-review.md` U2 实读。**U2 是一般修炼/认识动作限制，不能冒称该节逐字又给了本段认主例外的独立许可**；认主专门意见在 item 行。旧 `adjudication.md` 全文实读，继承原 BL/BZ 有效条件，未把其接受整包当作本次损坏句已审。
- 当前两个 reader 的 `source_git_commit` 均为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。PERSONS 原 P `M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json`：3574418 B / `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`。CULTURE 原 P `M3-N2N4-20261011-CULTURE.cultural-20261022.producer.json`：2525413 B / `F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851`。原 P 均在 `data/nomenclature/batches/attempts/`；读取通过下列真实 reader 的 document，不重建原失效地址。

### 5.2 ARTIFACTS：已读有效边的窄继承

本人前一 1520 案已完整实读现行 ARTIFACTS 99/100、C/A、真实 W L534/535 及旧 A §8；本次重核锁不变，继承弓/原箭与幻化箭分离、名字不保证已认主或主人资格等有效边，不重开 Li Guang 或重审整器物包。两个当前载体只说 the bow / it，并未凭该根添加完整长名。此继承不等于为本段 broken exception 省略文学审理。

ARTIFACTS reader 原 P：`data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.json`，3126239 B / `6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD`；source_git_commit 同上。Old Ghost Zhan 只在近文识别声源中使用，不在所交两个英文载体新立该名或合并人物；不因此打开额外人名案。

### 5.3 本次消费文件的字节锁

所有下表路径相对 repo；它们保留原件，不是可改写镜像。只声称上述准确 item/section 的文学读取；对大 reader 的整个文件验 hash 不声称逐字文学重读全包。

| 文件 | bytes | SHA256 |
|---|---:|---|
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json` | 1963574 | `57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-counter/counter-review.json` | 53763 | `F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-adjudication/adjudication.json` | 142149 | `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022.producer.reading.json` | 1659486 | `BE1F82187D184280A685CB1043C979A839CD8EE9A74D4774943546A29EEF4511` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022-counter/counter-review.json` | 54601 | `4CC634E8D312E91A34FECA443CFA5067D513A52E5DD3C88652F8ED8CBDB3E161` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022-adjudication/adjudication.json` | 147054 | `EDA46B39BBF684565392E57376C1EE9CBFAB107E56A5C342B3B4949DB72D206C` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.reading.json` | 2081478 | `9110A3F6864E71E3757A9DE2DC5F16CB7ADDCABCA1337873A4D862F7B1A79A66` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023-counter/counter-review.json` | 148307 | `6D2F9B63E9CE82B2419EC48CAA936D4FB58C7B55739A87961CC6C6CF2D06FE50` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023-adjudication/adjudication.json` | 263566 | `32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6` |
| `data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md` | 33733 | `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478` |
| `data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md` | 5883 | `3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-item-index.tsv` | 267502 | `C0FE404AF887B498C69B32543EEB2C51A53573EC4A3910496240C6EC5364C280` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BL-producer.md` | 104421 | `7A73C0747FC0142E010EAE0790D6D082E80BFDDBA0EFE0FC39B9702556E784F4` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BL-use-decisions.md` | 52880 | `F11CF34B3658F73D03253F4D1339F671B3DDDD6FFABFCBFDDAA66452B9CF0F65` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-item-review.md` | 76886 | `485163DC7FCC2924BE7959C9A8AFD4F53E96F7E4D86FCBFFAACBC0DD3C092E44` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-use-review.md` | 15930 | `3E4F3180D557975684D17EAE9B33DB21EAEC4A7FD53B7800605D15F1F25A6461` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md` | 13044 | `0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3` |
| `data/nomenclature/batches/attempts/m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md` | 225104 | `E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7` |
| `data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md` | 13681 | `B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B` |

## 6. 终端范围与交付限制

本次两个支持都只作用于第 3／4 节逐字载体及实际注态。新印名没有被升格为全书百万魂机制；接受者例外没有被升格为修定中文、已知李族资格、王林必能认主或弓有自由意志。当前名根只提供其已准语义与施受边，不代替完整句。没有声称所有旧历史不存在其他材料；亦未将仅读有限索引当作文学许可。

SU1523 P4 的 abode/seal 链另案，未重复判断；其他 54 段、整章双核、全书器物机制及任何 M6/M7 不在本 C。全书资料可作为既有根的限制保留，但不借后见解谜替原字。未调用任何现成英文版、平台目录、全史搜索或额外工作人员。没有新外部正面文化结论，故本次不新增研究附件。

候选供 root 原字节落到 formal_target；本人随后比对候选和正式域、核本文件全长 SHA256 再确认冻结。此行不是提前域冻或 A 准入声明。
