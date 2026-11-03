# SU1889 七完整局部联合 — 独立文学 C

task_id: /root/review_1889_seven_joints
role: counter-reviewer
stage: M5
scope_id: SU-001889-P4-P7-P24-P36-P42-P46-P55
producer_task_id: /root/resume_1307_1314_drafts
formal_target: data/editorial/m5/local-20261102/v12-1889-1896/local-issues/counter-review/1889-seven-joints-C.md
reviewed_at_utc: 2026-11-02T20:51:12Z
status: independent counter-review; six exact joints supported; P24 exact joint requires mandatory-note revision; A pending

## 先交结论与最小返修

**支持 P4、P7、P36 三个完整 EN + notes key absent；支持 P42、P46、P55 三个完整 EN + 各自完整 mandatory note。P24 正文可以成立，但其现有整注对旁的词义作了过强限定，因此不支持现有 P24 joint 原样通过。**

具体返修对象是 P24 的 284 B mandatory note，不是中文、不是其余六项，也不是全章。现注把 `pang de shenzi` 直接释为 `a 'body at the side'`，继而断言 `the explicit side relation`，其后 `another nearby body` 仍限定为邻近另一体。旁可表示别的、其他的；旁的身子因此还有**另一具／别的身体，不必另加 nearby**这一真正的语法竞争。现注不能把一项空间解释伪装成原文唯一明示。必须把开头和“损失”句改为未决的旁限定，明确纳入不以邻近为必要条件的 other/another 读法；仍须交代正文取同一蝎魂连续行动、该限定在正文未显化，以及未校成庞大。P 可以自行确立完整新注；本 C 不以零散补词代签一个尚不存在的新 joint，也不替 P 冻结修改稿。

该返修的状态是 **pending producer revision / denied as-is at C recommendation level**，不是工具、权限或资料访问阻塞。所需动作、目标与理由已经具体到上述一注。其余六项不因这项返修被重新搁置。所有支持仍只是 C 建议，不能替独立 A 或正式 M5 接收。

## 1. 本次实读、身份与准确范围

完整实读的两个新正式域原件：

| 原件 | bytes | SHA256 |
|---|---:|---|
| `data/editorial/m5/local-20261102/v12-1889-1896/local-issues/producer/1889-seven-joints-P.md` | 18920 | `9E98E8332450DADEBC76CCABA2DAEE2C389765ECD5B7357184E1203EDC08DA52` |
| `data/research/sources/reading-extracts/20261102-su1889-end-and-springs.md` | 3926 | `66CE1BD5F5ABBA62F1B7C7C396CE83A7952328149212A76B96BB0E21A920CBEE` |

派工里紧接文件名的数字是 bytes 与 hash 元数据，不是文件名后缀。本 C 仅消费实际 .md 原件。

由 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 实际完整读了这七段及所需中文邻段：P5–6、17–18、23、25–26、32–33、35、37、40–41、43–45、47、50–54、56。七段 critical 与 P 所录逐字相同，七段各自 patch_ids=[]。该判断来自段记录，不由 unit 级空数组推断。阅读这些中文是为检验献体对象、同魂行动、伏击与反抗的时序、分魂弱势以及退逃过程，**没有读取其余60段英文，没有冒领全67段双核或连续英文复检。**

必要现根实读范围（以下前缀均为 `data/nomenclature/batches/attempts/`）：

- `M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.reading.json` 的 document/item_records/109 全项及对应 current C/A 完整项；item 原件从精确 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 的 `M3-N2N4-20261011-ARTIFACTS.final-20261013.producer.json` 读取 `/item_records/109/exact_current_projection/item`，全文件 hash `E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8`。另读 `m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md` L284 完整行。故 Green Demon Furnace 是同一空间／珍材凝成的改造巨炉，不是随身小瓶，正文穿炉与炉外均无错置。
- `M3-N2N4-20261011-TITLES.cultural-20261022.producer.reading.json` 的 93、342 当前 item/owner/全部已准 derivatives 条件及相应 current C/A 完整项。342 缺省 item 从同一 Git pin 的 `M3-N2N4-20261011-TITLES.final-20261013.producer.json` 精确读取，hash `EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C`。另读 `M3-titles-20261011-delegated-final/item-adjudication.tsv` L162、279 及该包 A 的 AH09、AY06 适用段。93 的 Green Devil 旧摘要不覆盖已明确的 Green Demon 后继；342 不赋予教会等级、世袭制度、献自己身体或真实无元神的认证。
- `M3-N2N4-20261011-OTHER.cultural-20261022.producer.reading.json` item44 全项及相应 current C/A 完整项；`M3-other-20261007-complete/original-evidence/01a115a4-fd20-7ed3-adef-4851dc6fbba5/literary.md` L78 和 `usage.md` L91–98。当地 the scorpion soul 回称与分魂可用，不把分魂当完整本兽，不把初触、七成入体、完全夺舍混为一刻。
- `M3-N2N4-20261011-CULTURE.cultural-20261022.producer.reading.json` item25 的正文 original spirit 选择、完整适用 item、当前区别大小写／owner 条件及对应 current C/A 完整项。元神不是神识或蝎魂的无条件同义词，P42 对 P41 其散出的回指成立。

以上是所需现根和精确原件的本次实际读取，不是整套 M3 历史重裁；我不冒称阅读了未调出的旧 AY213 全原件或全包旧 A。没有用旧摘要空槽认定“无准”。本次所有同 owner 实际用法均在上述边界内，无需新建名项。

归墟另完整读了 `data/research/sources/reading-extracts/20261101-su1674-guixu.md`，并针对旧 A `data/editorial/m5/local-20261101/v11-1668-1675/local-issues/adjudication/1674-guixu-chant-A.md` 实读其首部结论／局部边界与第2–3节文化证据及竞争。**这是对旧1674许可边界的必要读取，不是重开、继承为本句许可或声称重读整套1674 P/C/A。** 那个 A 明确只准当地完整威吓唱词；ALLUSIONS150 不是归墟独立全局根。

P 的实际双核、67段自检以及其他名根已读责任属于 P，不转署本人。本 C 的真实 canonical task_id 如首部，和 P 不同；不存在虚构人名、代签 P 或自裁。

## 2. 中文外证的独立核验及限度

2026-11-02 UTC 20:48–20:50，实际通过 web 工具打开教育部《重編國語辭典修訂本》以下完整词条正文；没有读任何本书英译或平台目录，也未以搜索摘要代正文：

1. [九泉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=92095&la=0&powerMode=0)：条义是人死后鬼魂所住的地下。它支持死亡境域而不仅是一座坟，但不证明小说建成了可测绘的九泉地理，也不授权改称 Yellow Springs。
2. [歸墟](https://dict.revised.moe.edu.tw/dictView.jsp?ID=73093&la=0&powerMode=0)：同条有神话海水汇聚处与后起终结／归宿义。死亡须由本地半死、腐朽、意念支撑判断，不由“归宿”单独推出。旧《列子》摘录只供所存中文背景与限度；本次没有重新打开全篇，也不由所核段无亡魂说明推出全传统不存在这种关联。
3. [旁](https://dict.revised.moe.edu.tw/dictView.jsp?ID=752&la=0&powerMode=0)：名词侧／边之外，形容词列有别的／其他的；词条例“没旁的话”直接显示不必有空间邻近。这个普通义是 P24 现注漏收的真实竞争，不是凭形近校庞。
4. [旁的](https://dict.revised.moe.edu.tw/dictView.jsp?ID=24017&la=0&powerMode=0)：条义为其他方面、部分。它进一步阻止把旁的一概定为空间方位，但**不**单独证明本句就是另一魂体、某一身体部位或旁边的王林；词义范围与本句所指仍须分开。

这些词条只核中文义，不自动决定英语。未新查气绝，因为标题/P67不在七 joint 内；仅阅读新研究原件中相关部分，不对其标题方案作新 C 批准。新增旁证的可读要点、URL、访问日已在本 C 保留，不依赖未保存的搜索会话。

## 3. 七 joint 的准确对象与逐项处分

完整 EN 与整注均直接以已锁 P 对应节为对象，不另造一份整表镜像。下列 UTF-8 bytes/hash 是从 P 实际提取所得，不包括段末换行；P4/P7/P36 的 absent 是确切的 notes 状态，不等于空字符串。

| 段 | 完整 EN bytes / SHA256 | 注状态或完整注 bytes / SHA256 | C |
|---|---|---|---|
| P4 | 299 / `318FC26B5C565341EFD7C19D7E3EDCAC5F56EB2C1682559612E84F7AB17C88E6` | notes key absent | 支持原样 |
| P7 | 382 / `8F700C4AC35B82DCC0122D092757215F88CDFFE17E3FBF09B1CACADE2C081A71` | notes key absent | 支持原样 |
| P24 | 299 / `A023B73421957B4B416AA8D12692C2CB3285C427EDA3947627853F74C3CB9054` | 284 / `552CEE3878E1D9CA1CAFC77288E1A8EF22F2313CE9E158412454B715A8514ADD` | 正文支持；整注须修，joint 不原样通过 |
| P36 | 236 / `D52F17DCFCE7BABE2F6B97F3B2674713904F1F79455062E8587601B130DE2B1C` | notes key absent | 支持原样 |
| P42 | 188 / `99DB2CF21C3FB0ADA3FB3FED3E3313495471BCEB66218A325C7D0E8879A361E4` | 269 / `1D4605A99FACE03A4505DE39BF158A1BFC0415284BC315DDBEE8AB885C64C96B` | 支持原样 |
| P46 | 305 / `D44AA74E297A27BA3ABD97E9B2DA2594CBA1DEB0F058BD1B593B484857325FD8` | 245 / `EBAF95A0665F0BF1BF03FFC85997DF5838B1DEA1A5CD752DECDE716F620455C6` | 支持原样 |
| P55 | 313 / `369285229170DD96846C0FE28D5D82E0A49470F1BC06BFA1FB3370FDBB347796` | 231 / `52C81DBBF5ED899C653D3BC7B0B5F8437C2CC8BB310B8EB2BA14EC9BFCEAB706` | 支持原样 |

### P4 — 支持完整无注 joint，但不作“归墟等于死亡”的全书规则

两个久伴者死去却得不到一个侧目，接着腐朽气味、半死和仅余意念支撑，整段把寿命悬于一线。`would long since have met his end` 保反事实，不让老人已经死去，也没有附加不可复生或魂灭；`met his end` 是有分量的终局成句，未把旁白降成医学报告。

`returned to the abyss` 确能保去向与神话深壑的文学回声，作为临终修辞不需要真实旅行机制，因此不能被事实主义排除。但此处不同于1674群呼的宇宙末日宣传：重点是老者何以仍活着，并非展示教义的共同归处。普通终局义在此得到完整生命阈值语境支持，选较少目的地增显的主句是成立的。确实失去归返和深壑色彩，依旧的反常持续回声亦未单独落实；我接受这一局部压缩，不把依旧静校已经，也不据之补前生。无注可保腐朽旁白的急收束；这是一项有损文学选择，不是无需研究。

### P7 — 支持完整无注 joint

称职、世代、请求苏醒降临和献体都准确停在人物祈请中。`a calling my people have served for generations` 是族内代代承担职分，不承诺每个人任职、父子世袭或某种教会；`this body` 而非 `my body` 对 P17/23 所献王林之身尤其重要。`Your old servant` 与郑重请求形成谦卑施礼声口，并未写他真的掌握复活权。

一震是异常但未校的源面。`reverberated` 的回声、振动性可承回荡，并让震的音响回声留在动词，不须把它定成独立震波。`a tremor of ancient incantation` 更显震而会实体化一阵颤动；`a tremulous incantation` 会过定发声者颤抖。当前单次古咒的英文单数和渐弥漫过程没有制造额外机制。省去对异常量形的专注有代价，但在此不必用读者注打断祈请及咒语的由口而四周扩展。

### P24 — 正文成立；现整注不成立，返注

正文不是因为“注承认了损失”才成立。其身蓦然一动之前的明确主语是上空巨大蝎魂，后续化光、直奔炉、穿炉、冲向王林连续推进。把这条链译作同一魂体是最少新增参与者的叙事读法：若定为别的身体，需让未交代的另一行动者突然接管；若认作王林，则让目标本人朝本人奔来，需增更多省略解释。`its body` 有强正证；短句 `Then it moved` 把蓦然的明词压入断促节奏，损失可接受。奖励仍在复活以后，幽光未被定成黑暗物质，接近不是已夺舍。

但是**旁的不是天然等于旁边的**。辞书支持 other/another，故现注把 `side relation` 定为原文明确关系，失之过实。另一具身子即便在叙事上较弱，仍是可由实际字面引出的竞争；不能只准“另一具邻近身子”。身体一侧的读法也可以在不整齐源句下考虑，但它比“另一具身体”更需要重新安排定语结构，不能装作唯一更忠实方案。正文应承认省去了这个未定的限定，而非声称仅牺牲一个已确定的空间关系。修注要求见首节。此结论不授权把旁改庞，也不要求为保一个字而在正文凭空建立新身体。

### P36 — 支持完整无注 joint

`waited ... for the moment when` 把夺舍完成与复活仍置于等待对象；后句 `If ... could` 保愿望条件，没有提前报告成功。`smile even in the realm of the dead` 让见到所愿后的满足超越死亡，与腐朽待死者的狂热相称。`even` 是英语显化，不是新增墓中动作或来世机制。

`Nine Springs` 可以保九、泉及中国诗性，绝非不合小说就一概禁用；但本处没有识别新地点的行动功能，陌生专名会使一项死后满足习语像待解释的新地图点。`smile in his grave` 更口语自然却把境域收窄为葬处。现译保亡者境域、牺牲数目／水泉／地下方位，我认为平衡可取；realm 有地理联想，却在该条件愿望中没有据此新增设定。无注不抹去文化研究责任，也不建立九泉与已准 Yellow Springs 的别名关系。

### P42 — 支持完整 EN + 原整注，真实保留与的异议

P33 蓄待最难逃离的时点，P41 突然爆发，P43 蝎魂受惊，P44 随即反抗，支持以王林为主动突袭者的方向性叙述。`surged upon ... to devour it` 指发动吞噬而非宣告整魂已吞完；`still-forming` 保尚未完成夺舍。其散出明确接元神，不能因王林这个人名而把肉身也移走。

与的共同／伴随关系是真竞争，突袭不能排除对方同时反咬。`with ... in a violent struggle of devouring` 会更保共同关系，但把本句的镜头提前分给双方，减弱 P43–44 从震惊到反抗的递进。当前正文聚焦先手，在下一段组展开互吞，属可承受的局部语法解释；与并没有被它“翻译成向”的字面权利。原整注明说 English chooses his assault，并保 shared or reciprocal，不作排他定论，所以确实说明了选择边界。它不能证明主句正确，但此主句已由时序与声源独立站住。

### P46 — 支持完整 EN + 原整注，不准静校不如

前半真实互吞、凶险程度、分魂弱势均保，`struggle to devour one another` 不等于只有失败的尝试，也未否认过程中已被吞走的部分。`After an incense stick` 在时间段落中是燃香时长的省略表达，不变成现代分钟数；不另为此建立量根。

不入的穿透／进入读法不能因为魂已经入体就被排除：P40 的头内凝聚仍可涉及深入，吞噬也可受阻。但这里有明确相比句法，P45 的准备反差与 P46 本就虚弱、分魂，直接使劣势读法有根据；P52–54 的退意退逃是后接检验，不是把最后结果提前写成绝对输定。`slowly losing ground` 既能表达比较失势，也留逐渐的程度，不把此刻写成 no match 或已灭。原整注明说选弱势与退逃，保 inability to penetrate，并否认中文已改“was no match”，合格。其空间／穿透损失是真实代价，不因注在场而消失。

### P55 — 支持完整 EN + 原整注，不补半量

头部脱出、临出身体、再被吞一大口、天灵钻出、继而天空逃走的重复与空间张力均留住，不能为流利而合成一次无缝出体。`tore away another great mouthful` 在连续吞噬场景中可传又被猛噬一口，不据此另加刀具或物理口器。虚魂身子也没有变为另一肉身。

原文明确缩小，却把一般放在了引人疑为一半的位置。`had shrunk` 保缩小这一共同明示；`by half` 虽符合大量吞噬的结果感，却定下未经源字保证的50%。反过来 `seemed smaller` 为保比况会削弱已然与完成了的断言。当前省去一般的潜在比况／量化回声，较这两种过定更稳。原整注区分一般、一半，保比较与半量暗示未决而不校字，没有把“无定量”说成完整逐字无损。因此正文可成立，整注也如实标边界。

## 4. 停点与不扩权

本 C 不批准全 SU1889，不判标题/P67，不改其他60段英文，不改任一中文或 patch。P59 `PATCH-GLOBAL-0001` 完全在本 joint 之外，原 held 状态不变。没有 M6/M7、既有英文版本、Git 写入、正式域写入、桌面／旧助手唤醒或新助手派生。

root 可保六项准确支持意见，交 P 修 P24 全注后再锁准确 joint，交独立 A 按有效 P/C 链明断。未出现新版本前，本 C 不假装已审返修。本文是绑定所列正式域目的地的候选；root 是唯一正式写入者。无需要等待用户做编辑劳动的阻塞。
