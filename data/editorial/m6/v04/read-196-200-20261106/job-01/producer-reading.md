# TR-V04 SU196–200 — M6 producer 双语审读

producer_task_id: 01a1aece-5dde-7f92-bff2-add001077b7e  
role: producer（本次派定 Astra/xhigh 普通档）  
scope: SU-000196–SU-000200；488 段、5 题  
status: producer candidate；待不同真实任务身份的 C，再交独立 A  
date: 2026-11-06

## 输入与实际读域

本次身份取当前 job 宿主 stdout.jsonl 的首条 thread.started；不使用主任务、owner 或继承环境身份。沿 TR-V04 卷责任滚动。本件是本次生产阅读与候选差异的作者确认，不是新的逐章接受链，也不是 M6 接受。

已完整读同版根 AGENTS.md，读本职 translation-production 合同、style-guide、taste-profile；遵守派工摘入的现行授权与局部边界。M5 继承基线为 676cd0d2361d45efea7d6967ba5e46fd247fc569。五个当前英语 JSON 均与明确 edb8cca217b424e02b647f79716cbddfaba9e7fc 的同路径逐字节一致，其精确长度与 SHA 见 input-locks.json。

中文按 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl 的 paragraph_id 读取 zh_critical 和 patch_ids；同时读 source-units-8E0A7047DCB2.jsonl 的五条完整记录，核章题、段数、critical 与 anchor 身份。没有把 source_line 当 JSONL 行号。派工的全书 critical 身份为 B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；这不表示另读或重建全书。

| 单元 | 完整双语对照 | 差异合成后的完整英语顺读 | 章题处置 |
| --- | --- | --- | --- |
| SU196 | P1–99，99段 | T1–99 | 云天宗 / Cloudheaven School，保留 |
| SU197 | P1–47，47段 | T1–47 | 奢侈 / Extravagance，保留 |
| SU198 | P1–150，150段 | T1–150 | 故人 / An Old Acquaintance，保留 |
| SU199 | P1–91，91段 | T1–91 | 惆怅 / Melancholy，保留 |
| SU200 | P1–101，101段 | T1–101 | 罗月 / Luo Yue，经准根核对后保留 |

五个 unit notes 均指 data/editorial/m5/local-20261028/v04-196-204/production-notes.md；所有 segment 均无另设 notes 字段。已读其中本范围完整适用说明、appendices 02–05、07 的 SU198 first release、最终 r2/first-release 状态、完整 mandatory note，以及 voice-gaze-repair.md 中本范围的全部后继与作者最终确认。早期 pending 不复活。资料同收 SU202–204 并不把它们变成本次正文任务。

前缝只读 SU195P92–96 双语，使用已安装的 33340 B / CFC96E60EEACBC50BFC8590DF7D4AC3136FA22CCB3FAACC9A740CC209A31C4FB；后缝只读 SU201P1–6 双语。共11段另计，不混入488段，不把新195稿对旧整单元锁判为漂移，不接写201。五单元之间则按完整连续场景阅读，包含试炼、入门、炼丹、相见与东苑争执的接续。

卷入口 data/editorial/m5/local-20261028/v04-366-373/producer-registration.md 及其 volume-producer-dossier.md 的相关卷责任已读。五单元原作者的历史身份 /root/draft_su270_277_scenes、卷汇合作者 /root/draft_su228_230_scenes 只按原件历史责任继承，不改签成本次作者；本次七项新差异由上列真实 task_id 负责。

## 有效局部 P/C/A 的完整消费与处置

下表 A 均在 data/editorial/m5/local-20261028/v04-196-204/local-issues/adjudication/。已实际读各 A 指定的必要 P、C、后继全文及本范围实际载体；直接消费的27件原件逐件身份见 input-locks.json。此处仅记录本次处置，不重嵌原意见、整表或锁链。历史 P/C/A 的实际身份保留于原件；本次不代签、不重开已有效的 A。

| 有效 A | 本次保留的结论、实际载体与限制 |
| --- | --- |
| tiansun-pill.md（55D7AFA…） | SU196P4/P5 完整保留最终 P1/P2。Heaven-Loss 是局部名称选择，名称因果仍不明；第五品下阶、元婴期及以上、肉身溃散后恢复且不必夺舍，不扩成复活已灭元神。巨魔族的命名及四级修真国身份、秘密协议与护山阵先后保留，不把阵写成已知交易价。 |
| dragon-child-cauldron.md（47CB73E…） | SU197P27–33 保留 P1/P2 载体及 P3 的撤回处置。child cauldron / Dragon-Child Cauldron 不推定母鼎机制；雕龙的欲出仍是似态。无形推力来自黑雾，未说器名赋予此功能；最终得到令牌，未补成第七名取鼎成功者。 |
| wang-tong.md（662092A…） | SU198P130/P145 采用已有效 P4，P148 采用 P3；王彤与后来公孙彤的关系不在此改定。P148 的说话者源冲突及完整强制注与现有 he said wistfully 联合保留，详见下段；不以新顺读冒充已解决。 |
| dragonrock-zhi-remnant-land.md（0AC3731…） | SU199P72/P73 保留 P3：Dragonrock Zhi、Xianyi lands 及 Broken-Stone Range 的包含关系；一个月前获知所缺不等于连续寻了一月，紫红粗如手臂不等于特定真实物种。她谢意拒收，三日前已以替代物炼成，未接受礼物。旧 Land of Immortal Remnants 已撤回，不能另作 alias。P2 头部抄错 A hash 只沿既有附录解释，不重签；实际 additional A 为 3BA6ABEDA0319A256052A28FBC5A8FDDDE133103EF1BCD20093585580F0E41B7，对应必要 P/C/A 三条原文均读。 |
| cheng-ling-cloud-bells.md（67EADEC…） | SU200P12 为 P2，P17/P22 为 P1。held 保留童年曾抱过的说法，未加频率、额外接触或提前的表亲称谓；P17 先是三只小铃，P22 才用 Cloud Bells。药香所化灵猿、两只坐骑和铃分开；王林以禁制挡自己面前音攻，不改成他击伤女子；罗月后来腕铃不并入云铃。 |

SU198P148 的完整 mandatory source-conflict note 仍在 production-notes.md 的 “SU198P148 — mandatory source-conflict note” 小节（第321–323行），文件 SHA 为 62A40515CCC15DED106CBF19334015621ABA8CFBC1320475E8FF577576FDE525。该注已逐字读过，候选不删、不缩、不改指针。有效中文确实写周林，P141、P144–147 却持续王林／程贤关于周林的对话，并无周林入场。he 是有方向的代词处置，不是中性消歧，也不证明作者本意一定是程贤；不静改中文、不补周林到场。此项既有未决继续限制正文。

voice-gaze 后继中本范围十九处载体全部读入最终稿：196P57/68/80，197P6，198P2/22/29/95/113/129，199P52/85，200P32/34/35/40/41/64/82。其 calm、slowly、苦笑、眼神与说话人关系不再被压平。本次七处差异没有覆盖这些后继或上述五组最终 A 选定的载体。

## 本次独立新增判断与七处具体差异

完整 exact before/after、目标文件、target/source ID、field=en 和逐项理由在 changes.json。没有整章副本；候选是 input-locks.json 锁定的五单元加这七项差异，所有未列字段、标题和 notes 均原样保留。

1. SU196T47、SU198T80：Art of the Divine Way → Divine Way art。两段实际讲从本尊分出血肉分身及为本尊／分身建立退路，属于神道原式。已读 M3-techniques-20261011-delegated-final 的 G5 原 P 使用规则、两条 selections、相关 C 行和最终 A；A 明列这两个锚。当前 TECHNIQUES reader 指定的准确 Git 原件中，NOM-000215 的 Art of the Divine Way 属驻颜衍生式，NOM-002863 的 Divine Way 属原式，相关 current A 也已消费。因此这里是既定分流落实到实际用法，不是凭前缝改串，更不是新创术名。英语保留 art 作种类词；不添 Original、不添陈冲的后续信息，也不把神道认作现实神道教。

2. SU198T90、SU200T1/T72/T92：Heaven-Defying Bead → Heaven-Defiance Bead。四处都是天逆珠器物本身或明确出自该珠的灵液。已读天逆条目的原 P 命名理由、C 的选择与得失、A，以及当前 ARTIFACTS 原件 NOM-000091 与对应 current A。已接受主形为 Heaven-Defiance Bead，裸称 Heaven-Defiance；这里不新设别名，不改设定或数字。SU200T1 的无味灵液和淡甜酒仍对照，T3 的他源灵泉水仍分开；T90 的大养元丹不因改珠名而被归并。SU200T101 的 Heaven-Defying Space 则是 PLACES 中 NOM-002154 的独立有效地名，当前 P/A 选择为 the Heaven-Defying Space，故保留。前缝195新稿也与这一路线相容。

3. SU199T1：a name he had not thought of for a very long time → a name from long ago。中文“一个许久之前在他脑中存在的名字”把名字连回过去，未断言漫长时间内从未想起；SU198P3 就有他对李慕婉相貌的回忆。旧译多出的“很久没想起”与这段实际连续阅读相撞。新句保留 elder named Li / Luohe Order / Fireburn 两项信息合流、突然浮现的节奏，仍不提前报李慕婉姓名，不改为他已确信身份。随后 P2–3 的否定、疑问和自嘲因此仍成立。这是局部英译意义修订，无须源补丁或重开旧命名链。

以上均作为本次建议必修提交 C，不以机械替换本身取得文学接受。没有为增加改量而提出其余句式翻新。

## 完整阅读中保留的具体文学判断

SU196：招徒的三十年／十日、距山门千里落地步行、兄妹同路与王林避让，时间和空间关系相通。本尊与分身的修为、神识、记忆和三十年寿命界限仍分别清楚。王林先观察、不抢破禁的判断保留为他的推测；自行选择玉简与借禁制操纵物件不是同一因果。十一丹／十一简／十一牌仍按所见保留，随后第四类丹炉揭示不提前补进他的初见。入门辈分的原有表达不因英语习惯改成另一个制度。

SU197：主动压慢玉简、先令他人得火性丹、再取水性丹和揣度收徒者的动机依次可读。might、most likely、if 的层次没有改成客观认证。鼎仅露角、黑雾推人、童子迷惑、鼎退令牌出、最后六人入选均保留；不补取鼎成功或把钟鼎声想象为因名字而来的龙力。天然玉材的炫富重复支撑章题，jade/slips/stones 的换算只是设想。年轻女子的叙述年龄与外貌描写照原有尺度，未净化亦未增色情细节。

SU198：入门阶序、周林的教学与闭关去向、三颗丹的给予／试兽、王林先怀疑后有限承认善意，保持人物防心；没有把“无利益冲突前”的条件抹成绝对信任。炼丹失败、地火细控、灵力桥梁、处方不能代替临场手艺的长段论述保留，不压成现代程序化解释。七炉渐毁的数目与先后成立。程贤的窥看、浮夸、双修欲念和称呼策略仍与王林冷静拒绝形成对照；保留叙述和人物发言的距离。P148 的全部源疑按上节保留。

SU199：认声、弦断、误认／试探、克制不认、血中极境神识未反应的疑问按出场顺序推进；没有以研究知识解释当场未说的机制。P40 的并列典雅比喻有铺陈和陌生感，保留 reed shoots、congealed cream 等形象，不削成普通 pretty；P48–49 的二百年及千山万水既表达时间又表达情感距离，不改为确定地理行程。师兄的温和语调与强迫双修的内容并存，不替人物加凶相或替这项要求背书。赠物未受、拒绝未被劝服。结尾骑猿饮酒不是前一场感情已解决，只是稍缓心乱。

SU200：首段酒与前章饮酒相接；“近得香泽”的现译 draw close enough to breathe the fragrance of each one 仍保留程贤逐一亲近女子的欲念和紧邻P7的香气意象。可另用 charms 或 intimacy 表意，但那会改变这一意象的呈现；现句在全场景中并未把欲念改成单纯赏景，故作为合法原译保留，而非列必修。P12–22 的童年尿话与故意挑衅不净化，也不新增行为或接触。程贤的反击、灵猿跪拜、王林自行下猿与局部防御时序分明。

Luo Yue 不是依当前串无条件照收。已用 0080 reader 的明确 Git 原件查 NOM-000336 / REND-000811：罗（姓）|月（名），有效选择 Luo Yue；关联 A 为 M3-N2N4-0080-20261007-representation/adjudication.md（F011570C…），原件全文已读。章题、P33/34/38/41/45/47/49/52/79 等实际提及，P44 Junior Sister Yue，P51 Junior Sister Yueyue 后改叫 Senior Sister 均与场景相符，不合写 Luoyue、不译字义、不提前给无名女子补名。实际用法载体中 P51 的过亲昵称及改口已核；现句 “Might your venerable self have a little time?” 使 P52 “You're the venerable old one!” 有直接承接，保持“您老人家”的揶揄。较简的历史许可句式不是必须替换当前完整笑点的理由。

后半部由羞恼小场景转回王林不愿表露身份的自我防护，情绪没有被润成浪漫承诺。九十三次控火、十分之一和近十分之九成功率、十五层、半年内、十日十三丹、每炉两丹、两百年／数百年均按源保留，不做算术性源修复；不同条件下的成功率和总数不强行等同。三属性未全、木已七叶，以及五行齐备后灵露可能更有效的推测保留。末尾入空间后灵猿负伤来而不得见，与201开头接口相接，未预告来因或代写救援。

五题、完整 notes、所有488段在上述判断之外也已逐段对照，不因“无改”而视为未读。原文功能性重复、口气复现及适度陌生感不作为普遍润色对象。

## 未决、验证与作者确认

未新增需重开 M1–M5 的源／命名依赖或额外 hold。已有 SU198P148 源标签冲突继续未决并携完整注；既有三处源疑、上游限制及未变判断的接受边界不因本次阅读扩大或解除。此次查核旧材料只围绕实际局部依赖，没有外查、现成英译或平台目录输入。

本 job 已完成范围内窄核：五基底对指定 Git 字节一致；99/47/150/91/101 共488段及五题；七项 before 均唯一对上相应 target/source ID；候选只更动列出的 en 字段；其余481段、全部标题、notes 和源锚未动；必要原件及 reader 指定的 Git bytes 身份核对。哈希核对只证明文件身份和差异适用，不替代本人的双语判断或下一位 C/A。

本人确认 changes.json 中七项完整 before/after 是本次准确最终候选，并已经在内存合成后从196到200完整顺读其余英语，未把局部改句检查冒充全读。本件、changes.json、input-locks.json 经本人确认后，由 output-locks.json 锁定准确 bytes/SHA；候选不另存全章镜像。该 manifest 的自身身份在交付消息中报告，避免自哈希循环。

仅交主任务接收并转交不同真实身份的 C。全卷责任、最终候选合成、正式ID、安装、收据及 Git 仍由主任务负责；本 P 不构成全卷或 M6 通过。至此停在本份任务，不接 SU201。
