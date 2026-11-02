# SU1781 龙皇天一：独立 C

C task：`/root/review_1781_dragon_emperor`；2026-11-02 UTC。正式拟目标：`data/editorial/m5/local-20261102/v11-1780-1784/local-issues/counter-review/1781-dragon-emperor-C.md`。仅 root 可正式安装；本件不是 A，不改锁定 P，也不签整章。

## 1. 结论与精确范围

独立建议：**题名原样通过；P41、P54 含 Tianyi 的现提案整载体返修。** 本 C 优选 **Dragon Emperor Heaven-One**，并保留 P41 的 **Spirit of …** 呼告层。理由不是“非人名必须意译”，而是独立读到的最小后证已经使“一”具有可识别的编号关系。无注 Tianyi 隐去该关系的成本，高于 Heaven-One 保留它的成本。

审的是原 P 第2节的三个完整无注载体：题；SU-001781-P0041 全呼令及漩涡叙述；SU-001781-P0054 全自释。逐项处分见第5节。所有“通过”均为 C 建议，仍待不同真实任务的 A。P55–58、1782所列后证仅作中文解释证据，不批准这些段落的英文。1781其余段落、1782三新完整称名及别章句、中文校改、M6/M7均不在本件范围。

## 2. 实读输入及版本

### 2.1 锁定原 P

已完整读取：`data/editorial/m5/local-20261102/v11-1780-1784/local-issues/producer/1781-dragon-emperor-P.md`，8194 bytes，SHA-256 `7F5CDA8A6EE6525221108AB9DBEFDA561325C83CE40467D80F377E6E67AF3A31`；原 P 为 `/root/resume_1331_1338_drafts`。本 C 处分该原件全部判断，不把其摘要另拼成当前 P。后到源证是本 C 独立实读，未假称原 P 已考虑它，原 P 字节未动。

### 2.2 Native 中文

实读 `data/source/history/source-units-8E0A7047DCB2.jsonl` 的 SU-001781：实际第1790章，题《龙皇一现仙罡开》，occurrence1，58段；单元 critical SHA-256 `6D78B6901245AACC366A836AE7BAD87939220708F1B0595FE691EA7CAD0744B4`。段落取自 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，按精确 ID 读取 SU-001781-P0037–P0058 及 SU-001782-P0001/P0007/P0012/P0016；不是扫描整部正文或以其他英译为据。

本案两个正文对象及后证均无 patch，critical/diplomatic 同字：

| 段 ID | source_line | critical SHA-256 | 本件作用 |
|---|---:|---|---|
| SU-001781-P0041 | 109040 | `FFDF9377F06E237C3E94DC2D52FA92C05F26D3D6782A91780FF28AD798AB01EA` | 龙皇天一灵全呼令及漩涡 |
| SU-001781-P0054 | 109053 | `57F877F8109062509E7E7BCEDB48D9544D0C7671DEABBD963D0EB71FF7CE3FEF` | 九兵之一及来源自释 |
| SU-001782-P0001 | 109061 | `13C103AC1B649208103FEF36D1BF8173E672208A7067E96C1619D8B1C9DC63AD` | 裸“龙皇鞭”承接同物 |
| SU-001782-P0007 | 109067 | `9706DF4CAD37B52682DFAAE696E25489358A1470CC2A3CC902B04A5DB29358E9` | 山妖天二灵，同式呼令 |
| SU-001782-P0012 | 109072 | `B8EEC34448BBC3F56B904514F7D5E1119A35AF78C189C1F1F52E0799F1C8C7AD` | 剑仙天三灵，同式呼令 |
| SU-001782-P0016 | 109076 | `38964298D55662C1D99E0E97C4D8C90160C281013B8F6EA4F98C712C91C743C5` | 风魔天四灵，同式呼令 |

P47有PATCH-GLOBAL-0134，不影响本案称名；未用单元patch_ids为空冒称整章各段皆无patch。

### 2.3 必要有效根及有限定位

按各自 `.producer.reading.json` 明示的 `source_git_commit=340d9c4e502b9ae3a60f0f9593f50b4d82941674`，以只读 `git show <commit>:<original.path>` 取原版，核对原版bytes/hash后定点阅读。共同目录为 `data/nomenclature/batches/attempts/`，下表文件名前缀均为 `M3-N2N4-20261011-`，后缀均为 `.producer.json`；同名前缀/根名的 `.producer.reading.json` 是此次明确 reader，不是另找旧树。

| 根名 | 原版 bytes | 原版 SHA-256 | 实际范围 |
|---|---:|---|---|
| PLACES.cultural-20261022 | 5476192 | `2B5F8B7C89F4FDCD027ABCC1C99642CD795CEB5C74C3AD76EB6A167C2D5DDDCD` | `/item_records/146`，NOM-001226，整项 |
| PERSONS.cultural-20261022 | 3574418 | `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E` | `/item_records/87`，NOM-001273，整项 |
| TITLES.cultural-20261022 | 4662757 | `8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D` | `/item_records/149`，NOM-001862，整项；兼本称有界定位 |
| ARTIFACTS.m5-eight-source-20261023 | 3126239 | `6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD` | 本称有界定位 |
| SPECIES.cultural-20261022 | 2448636 | `ABF978416DFB7437D24FFDD558CAC5FCDE2CCC5D5A735AEB60D9D3322F8902BA` | 本称有界定位 |
| 0079.cultural-20261022 | 2480558 | `A8FB247C0A65C171992640A70AF2271A1B2372702AF3D19B1AFFDF54E43A088B` | 本称有界定位 |
| 0080.next-locals-20261025 | 9160934 | `D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692` | 本称有界定位 |

PLACES146确认同大陆 **Xiangang Continent**；PERSONS87确认人物 **Xuanluo** 是整体名，不拆姓。两者本处使用符合既有对象与披露边界；不是重新裁整个上游包。

TITLES149/ENT-1110 的 **Perfected Tianyi** 是罗月派来客天一真人，其name_analysis明排数字“天一”，owner文字也明确不和龙皇天一并人。因此它不能证明本件 Tianyi 应获准，更不能把此龙归入该人物owner。以上五个相关根的限定词形/记录定位未给出足以直接批准本条龙/鞭完整新名的正面许可；这只是此次所读现域与记录定位的结果，不是“全史无准”。共享family、普通龙或王/皇词头、空structural use数组，均不等于本新完整称形已准或无实际使用。

## 3. 后证改变了哪一点，未改变哪一点

1781 P54给出“老夫九兵之龙皇天一”；P55说明这条原来的强大凶兽已被玄罗杀死、取魂炼身抽骨祭成兵；P56把眼前龙形收成血色龙鞭。1782 P1直接以“龙皇鞭”起句。故兽、受呼令的灵、现形之龙和炼成之鞭是本段连续叙述的同一受制对象，不应拆成四个互无关联的新实体，也不能把“龙皇”径作某龙族王朝的真实职务。

1782 P7/P12/P16依次出现“山妖天二灵／剑仙天三灵／风魔天四灵”，且都紧接“以老夫玄罗之名，命幻出”。与1781 P41合看，重复结构里的天与一、二、三、四不是仅凭字典拆出的孤立意义，而是文本已经展示的共同前项和连续数词。此证据足够要求认真保留**数序可辨性**，无需为此先审1782英文。

但它没有证明一必为实力第一、最先炼制、第一条龙、天之唯一者，或九兵全部如何排名；更没有证明某古籍、神名或宇宙发生论的作者借用。Heaven-One可表现称号内的一个编号，不等于the First、Supreme、Heaven's Only One。读到后证不要求在1781正文添“number one in the sequence”或解释后面另外三兵，故仍可无注。

## 4. 独立竞争与逐项理由

### 4.1 Tianyi 与 Heaven-One / Heavenly One

原 P正确承认 Tianyi 的代价，也没有误拆 Tian 姓 Yi 名；作为响亮个体称号，Tianyi确可连在Dragon Emperor后，并能减轻读者擅认“天之第一”的风险。这是它的真实优点，不因使用拼音便判错。

然而在本案明确无注的连续叙事里，它使英语读者看不到中文读者直接看到的一、二、三、四联系。P所说“原文没有说……九兵第一位”，至多能阻止补出排名说明，不能再成为抹去编号信号的主要理由。数词可以作为专名构件，而不承诺力量、制作或出场以外的固定等级。故我不接受现有 Tianyi 两处完整载体。

**Heaven-One** 的人为铸称/编号感在此有正面用途：两重重音可支撑呼令，连字符将其读作同一称号内的紧密单位；Heaven保留天的意象，One保留数字，而未增加“唯一”“至高”或“第一强”的形容。其潜在编号化成本应承认，但本案恰有数序支持，不能再把它当无源制造。

**Heavenly One**也能保留字面意象，英语较顺；但One在“形容词＋One”结构中容易退为“某一位/那位存在”的代称，反使编号不够清楚，并加重神圣存在的读法。故它不如Heaven-One。亦不建议Heavenly Unity、First Dragon Emperor等更强语义改写。本结论是本地文学选择，不声称整名有外部专业对应或已知文化渊源；不需要借不同owner的Perfected Tianyi替本案作决定。

### 4.2 Dragon Emperor、帝王冠与炼兵

P52刻意让独角的方形顶端远看像帝王之冠。这一具体形象使Dragon Emperor不只是普通皇字对照，而且能回响随后外观。Sovereign虽可降低王朝联想，却减弱该回声；King也通顺，但模糊皇与王的区别。故保留 **Dragon Emperor**，作为这个兽/兵的称号，并不额外断言他曾有朝廷、领土或龙族臣属。

P54先指龙、再列为九兵之一，下一段才详说如何杀而炼成兵；译文不必在P54抢添whip、corpse、slain spirit或“weapon number one”。**one of my nine weapons**保数目与所属，未把九兵强作大写体系名。末句 **was among the mightiest**在来源叙述里说它当时在那些凶兽中的地位，并非宣称现在毫无力量；P55–58会继续展示器威，故可保留。

### 4.3 灵、命令与整段叙述

P41的“灵”不能凭P54不带灵而删去。**Spirit of Dragon Emperor …**清楚指向所呼之灵，同时没有说它只是一团与龙身/骨分离且无关的灵体；P55的取魂、炼身、抽骨正支持这一受制器灵与原兽、现器的连续性。相比把“天一灵”整个当独立物种，或直接省成Dragon Emperor …，原P的Spirit of结构更忠实。

**I command you to manifest**兼有命令与显现，不宣告从故乡传送、复活成功或自愿效忠。自名式 **in my name, Xuanluo**在此由前置受呼者及后接Xuanluo's voice确定是施令者自名，保留庄严自称功能；老夫未硬添an old man，不构成此处必须返修项。

P41后半各句均已实际审读：strange power是声音所带力量；rumbling再度增强、countless swirling ripples、vortex瞬间出现、急转与远观牵扯之势均保留。**seemed about to**没有把整个星空已被吞入写实化。拆句没有把施令与漩涡因果断开。因此返修不是只看名字而略过叙述，但也没有理由为改名重写这些已合格句。

P54 **I took it from the wilds on the eastern outskirts of the Xiangang Continent**承取自及东郊蛮荒，未造地图坐标；**Countless beasts of extreme ferocity dwell there**保当地兽群强悍；**among the mightiest**保之一而非唯一最强。句末引号按中文在下一段才闭，此段不补闭引号。以上部分均可保留。

## 5. 三个完整无注载体的处分

### A. 题：建议原样通过

> The Dragon Emperor Appears; Xiangang Opens

**无注。** 原题本来没有天一，不应为解决正文称名增进标题。分号并置保出现与开启的联动，标题的概括/预告语态没有被误作众人已经到大陆的结局认证；P55所说以龙鞭抽开规则、打开缺口支持此题义。Dragon Emperor与后文帝王冠的判断一致。

### B. P41：原提案返修；以下为完整 C 反提案，不是已被原 P 签署的后继

> “Spirit of Dragon Emperor Heaven-One—in my name, Xuanluo, I command you to manifest!” A strange power filled Xuanluo's voice. At its sound, the rumbling in the starry sky grew violent once more. Amid the countless swirling ripples, an immense vortex appeared in an instant. It spun so fast that, seen from afar, it seemed about to drag the entire starry sky into itself.

**无注。** 实质变更仅该完整呼令内 Tianyi → Heaven-One。Spirit与全段叙述保留，理由见上；不省略整段到词头批准。

### C. P54：原提案返修；以下为完整 C 反提案，不是已被原 P 签署的后继

> “This dragon is Dragon Emperor Heaven-One, one of my nine weapons! I took it from the wilds on the eastern outskirts of the Xiangang Continent. Countless beasts of extreme ferocity dwell there, and this dragon was among the mightiest!

**无注。** 实质变更仅 Tianyi → Heaven-One；原段开引号至下一段闭的结构保留。反提案不添排名与制作史解释，也不批准P55英语。

## 6. 收口边界

三无注形式均可持续：编号由译名本身可见，兽→灵→炼兵由后续正文自然展开，不需附古典来源或编号体系注。本 C对原 P的题、帝王意象、灵呼告层、动作与漩涡、来源地、凶兽强度、非同owner及不扩签边界予以保留；对其无注Tianyi选择及用“当处未解释”压低Heaven-One的关键论证不予通过。原 P完整保留；若走返修，需真实 P另具完整后继并确认其字节，后续独立A明确处分有效P/C链，不由root自行把C词头替入正式译文。

本件没有安装或改写正式项目、执行Git写入、造新QA工具、读取全史入口、接触外部英译或预签1782。题可独立保留，两个正文称名载体的未决不泛化为全书、全58段或无关1780的否决。
