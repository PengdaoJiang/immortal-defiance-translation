# SU-002079 独立 C 复核

C：`/root/review_unit_2075`。P：`/root/draft_unit_2075`。2026-11-04 UTC。

本件为独立反审意见，不是 A 裁决，不授予 accepted。只写本临时目录；未改正式仓、中文、译文、命名、状态，未提交或上传，未启动 M6/M7。

## 结论先行

完整逐段源英对照及独立英文连读后，提出两项正文修改：P63 去掉无源的 stood；P84 去掉无源的 standing。P 的补丁说明还漏列 P44，须补齐，但其 source-verification.json 本来已正确列出，正文亦已消费正确读法。

P6 的 his 有本章明确关系证据，两注都坦承其解释层，不冒充正式校源。P29 的 asked 是可辩护的语境解释，但不是无竞争读法：闻讯本义仍可通，需 A 明确处置此选择，不能因已有注释便视为已解决。P46 根源的因果方向、P48 条件及后续例外、终段不指名的身份范围均予保留。

## 锁定输入和实际工作

- P 包：`recovery-incoming/SU-002079-P/`，读取完整 SU-002079.json、producer.md、english.txt、source-verification.json；正文 SHA256 `8f34b6766f60f95d800c19d80eca07fdff2083565358cb80586338cb947e1486`，与派工值相同。
- SU2079/display2088/蓦然回首；88 个正文段，源行126896–126983。源 critical SHA256 `51E22B5A6089BDD9D1F00CED036E56D4898C36ED3D25590786D05ECF95FAD06A`。
- 中文使用正式保留生成源 `data/source/history/source-units-8E0A7047DCB2.jsonl` 与 `paragraphs-BFB1F7BD9B4C.jsonl` 的 zh_critical。未以互联网版或凭记忆校源。
- 已读 AGENTS、现行 M5 production 合同与 style guide；实际逐一读全88段中文及其译段/两注，再另读完整英文，另读 SU2078 全60段中文。检查补丁原条及三个受影响段的 diplomatic/critical 元数据。机械覆盖不代替本报告的文学判断。
- 已读相关命名实际用法及下述有效链。普通沿用名称没有逐一重新穿透所有原始 P/C/A；不把本报告或 P 所读 locator 当作全书依赖闭合证明。

## 必须处置的正文及证据说明

### C01：P63 无源姿态，建议修改

源：李慕婉在其身后，温柔的看着他。译：Li Muwan stood behind him, watching him tenderly.

在其身后只给位置，不给站姿。P80 此后才明确起身站在王林身旁，译作 rose to stand beside Wang Lin。这里先写 stood 额外固定了此前姿态，也与后面的起身形成不必要摩擦。

建议精确改为：Li Muwan was behind him, watching him tenderly.

不能反向补为 sitting，源也未在P63明确她坐。P1 stood 不同：P3明说他们站在那里，故不一概删全章站姿。

### C02：P84 无源姿态，建议修改

源给此刻、山下不远处黑石城、角落、白衣女子、背对万家灯火、抬头望去、流泪；未写 standing。译首句额外写 woman in white standing just then。

建议：They did not see the woman in white who was just then in a corner of Blackstone City, not far below the mountain.

也可由 P 选等义顺畅结构，但须不固定站姿。后面 back to the lights / raised her head / Tears flowed 可留。不要为去 standing 改成坐、倚或跪。

### C03：P 的补丁清单不全，补论证、不改中文

producer.md 的 Inheritance 声称本章段级补丁为 P67/P84；实际有三段：

- P44，行126939：PATCH-GLOBAL-0001，一摸一样 → 一模一样；critical SHA `8354F6ED8A1B635BAAC1E99877D59ACE1E6772A3E7324C55974191E577D1046C`。
- P67，行126962：同一补丁；critical 他的样子，与王林一模一样！ SHA `D9036EA31927BFB703995C5FE1AE3EE72B0BCE2BBF5C3B105AF1EDE340274847`。
- P84，行126979：PATCH-GLOBAL-0012，眼角留下了泪水 → 眼角流下了泪水；critical SHA `958FA42F3D16DB124551B23DC97B43D1F50D0FE955EFC01462141E1BCCEA802B`。

实际读取 `data/editorial/patches.json`：0001 为 approved replace_global，expected_occurrences 290；0012 为 approved replace_global，expected_occurrences 2。P44/P67 的 exactly alike/like 和 P84 的 Tears flowed 消费现行 critical，无须再造补丁。P 的 source-verification.json 已列齐三段，故这里是叙述性审计说明遗漏，不是其机器表漏项，也不是正文仍译旧字。

## 指定疑点的独立处置

### P6 她的妻子 → his wife，与第一条注

源确为她，不应称已获批准的中文错字修订。上下文为王林向李慕婉讲平儿；本章P79明确王平和他的妻子，前章P47称平儿为这孩子。译名与配偶关系无须另造女性人物。his 指 Ping'er 可成立，且 notes 明示 feminine pronoun 与后文关系证据，未藏掉推断。

支持正文/注维持；正式中文不动。注的 later dialogue 可具体化为P79以方便追溯，但这不是必须的读者注增补。Qingyi 是整名，不释青衣颜色、不拆新姓。

### P29 闻讯 → had asked nothing，与第二条注：保留竞争供 A

源：同样看到了那身影，但却没有闻讯的李慕婉。译：who had also seen the figure but had asked nothing。上一段是王林回答古道问题、古道离开，李慕婉只见其影，没有跟着询问，这一场景连接支持 P 的解释。

但闻讯本义是闻知消息，不是询问。李慕婉才醒、不了解古道，读作未闻其事/未得消息仍有语义可能，不是绝对不通。P 注准确披露实际词形，明确不是把中文校为问讯，值得保留；注本身不消灭解释的风险。P 论证若把本义路线概括为必然无源新增消息史，宜缓和：两路都需要语境消歧。

建议 A 明确二择：接受 had asked nothing 加现注；或更贴闻讯词面的 who had also seen the figure but had heard nothing about him（此替句也含 about him 的宾语补足，并非无解释成本）。C 倾向现有 asked 场景衔接较顺，但不把它登记为中文已校定或唯一正确答案。不存在可援引的该字正式补丁。

### P46 根源与经文

源把一个个仿造的天逆珠设为杀戮分身猜测/一次次尝试的根源，译 basis for 保持方向。不能因直觉以为实验制造了珠子就改成 result of。缺少的一个仍为 what the missing one was，没有填空解释。

the scripture recited by the oath-bound / the scripture of tribulation 消费该段已核定局部说法，不升级为新正式书名，不与更长另一经名靠劫字合并。weren't they all the experiences of your life 是人物追问，不升为叙述者全知定论。

### P48 条件、P49例外及身份

If I was the first ... then you are the second 保留 如果；不应改无条件 I was the first。was 对过去达境时间自然，不表示他现在失去境界。其后显式排除杀戮分身，不得把两人的次序说法总结为全世界绝对只有两人。

P44 所说寄在器灵上的神念与相同面孔仍属说者的自陈及王林感受。P48 I have no name 保持；不能据早期天运子/灰衣天运子外貌给终局守护者补常名。P35–36 Lingtianhou 的识认和 Yes, and no 仍让位于相似/身份悬置，后一句是坐者说，不是仆人说。

### P85–88 回首与灯火、末段未明身份

鱼鸟比喻是白衣女子之语，不按自然科学替作者解释。P86 是未具名的温柔声音，P87 是微笑身影；不补王林、杀戮分身、戮默、冬梅或李倩梅。looked back all at once / where the lamplight faded 保留身体转身与稀疏灯火，同时呼应章题；不硬贴现实词人姓名、不解释重聚必然成真。P88 (The End) 有源且计入88段，不属于译者额外结语。

## 全章其余逐段处置与英文连读

以下覆盖全部段，不以抽样代替全文：

- P1–5：人物、相视与七彩雪的情绪转变完整。旧祖庙景象只是比较，雪没有消失；spirit-splitting 不是分心。
- P6–12：除上述代词释读外保留亲昵称呼与妻子的知觉。P9 together we'll tread Heaven 是同行邀请，不证明她独立达同等修为。P10 never find her again 比又找不到了略强，可选 soften 为 lose her again，但不列强制改文。
- P13–23：半罗盘、指针、珠依次独立；完整化有不同层次和似乎限定，不自行补机械理论。P15 begin turning 可懂，begin to function 更不固定转动动作，交 P 自选；P16本已另有指针旋转。P23 保外观相同，不追加从来就是同一物的物理同一性。
- P24–30：古道获返程，不追加他证踏天；P29见上，其余进出位置与情侣行动连贯。
- P31–40：桃园为 peach orchard 类比，不加桃花源典故。两椅先一占一空，再空椅一化二，座位数正确。似仆人的观察层与后文叙述分层可读；人物话轮清楚。
- P41–44：黑白棋子/棋盘不引入国际象棋王后将军等规则；同貌而感受不同均在。补丁清单见C03，神念不硬命名。
- P45–52：缺一之问、经文问句、真我解释、条件、分身例外、第四至第六步及谁封印诸问均保未解性，无跨书人名补全。
- P53–61：白珠化白子，黑白相融后仍为黑白两子，没有压成一子；悟到什么仍不明说，棋局的开放性不被评述填满。
- P62–65：返回场景与先数日后又三天不误总计三天；P63改姿态，其余声音及空间自然。
- P66–74：相同面孔补丁正确；分身可不来、剪黑发变白、王林手中白发另现再消、分身自主抹去神智再融合，不合并成未经明说的动作因果。Lumo 按P74源首次明说处给名，不提前倒灌。
- P75–83：五百年与无数轮回对比保留，妻子未看见所见不替她扩知；平儿一家只是未来普通生活邀请。P80起身支持C01；修心而不修道不是取消修炼的旁白宣告；最后提问不补回答。
- P84–88：C02及末段处置如上，灯火/泪水/声源连贯，无解释性终章收束。

英文连读：短对话与较长揭示段节奏有区分，温柔而不另造煽情独白；棋局段仍可跟踪谁说谁问。主要实际问题为两处不必要姿态。没有发现需整段重译或另拟章题的证据。

## 实际命名证据链与边界

以下路径均相对正式仓 `data/nomenclature/batches/attempts/`。这些是有界读取记录，不宣称重新验完每个普通名的完整文化证据。

1. 典故/经文/回首：原 P `M3-allusions-20261007-local-issues/original-evidence/01a115a4-fd1f-7822-9ec7-bed4fe7859a0/usage-decisions.md` NOM991、999、1456 实际用法已读；原 P literary-production 与 NOM581/1456 对应使用在本人此前2077工作已读，沿用未改证据。原 C `M3-allusions-20261011-delegated-final/original-evidence/01a115fc-be35-7ab1-b0e9-11b6d1fc6264/usage-review.md` U045/U047 本次细读，U024/U069此前已读。A `M3-allusions-20261011-delegated-final/usage-adjudication.md` U045/U047/U024/U069及 `group-adjudication.md` G11/G15实际核读，整体 adjudication.md 本人此前读全。P task01a115a4-fd1f-7822-9ec7-bed4fe7859a0 → C01a115fc-be35-7ab1-b0e9-11b6d1fc6264 → A01a12964-d54c-73f1-9418-96b9658e0e83，三者分立。此链支持 common tail “In devotion, walk the path of truth”，终章才允许 true self within rebirth；不把 devotion 读作已证明的宗教词源。也支持局部经文指称及回首/灯火，不推出每次回首都是重聚。
2. 人名：`M3-persons-20261007-complete/inherited-decisions.md` Qingyi；`current-decisions.md` NOM447/NOM1730；`item-review.md` NOM447/684/1730；完整 `adjudication.md` 已读。继承 P01a1148f-9ada-70f2-a555-f2ba34d7971e，现组合P01a1154b-0673-7170-8715-0d3e1aae2915，C01a1157b-60bf-79d1-879b-1b2c591e74ea，A01a0b8cd-4168-7bb2-a7fd-afa33b150d85。Qingyi整名，侯/候同拼Lingtianhou而不册封Marquis，终局守护者无名，均与本稿相容。A 的别项保留不被本报告扩大或关闭。
3. 杀戮分身：`M3-wanglin-20261007-complete/counter-review.md` 末期自主性与2079融合层已读；本人此前读原 `original-evidence/01a113fa-c1e8-7de3-81bd-f60acaaa6aa7/use-review.md` NOM1431相关段。足以支持本地不提前补名、不混空之分身的检查，但本次没有声称把该整包P/C/A全部重读。
4. Seven-Hued Realm：`M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` NOM990相关论证及后期颜色变化边界已读，名称不随当地暂时颜色重命名。本次未遍历该条所有有效C/A承接，不能凭这一原P段独自认证整条正式依赖闭合。
5. Wang Lin、Li Muwan、Gudao、Primordial Divine Realm、Xiangang Continent、Heaven-Treading、Realm-Setting Compass、Heaven-Defiance、Nichen Realm、Blackstone City等沿用接口，本地读法没有发现新冲突；无全根逐字重读之主张。若本批 A 要求完整依赖链闭合，应实际补读对应有效原链，不得把这一限制改写为“C已完整验证所有名称”。

## 给 P / A 的明确待办与未决

- P：处置C01/C02正文修改并重新冻结新正文哈希；补C03的producer.md清单。若不采纳须给具体源证，不靠“英语更自然”添加站姿。
- A：读取原P、本C和修改后的P闭环；明确裁P29语境释读及注释，P6注保留范围；不能让两注构成私自改中文的凭据。C倾向支持P6和有注的P29，但保留P29本义竞争。
- A：必要正式命名依赖未完整消费部分依合同补齐。本C只对实际所读范围负责，不把全局accepted或机器通过作文学背书。
- 无外部系统阻断、无拒绝动作、无执行结果不明。未决属于上述文学裁决与依赖读取范围，不移交用户作编辑。
