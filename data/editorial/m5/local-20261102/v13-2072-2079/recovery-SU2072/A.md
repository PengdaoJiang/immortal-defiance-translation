# SU-002072：恢复后新建独立 A 临时报告

adjudicator_task_id: /root/adjudicate_unit_2072
producer_task_id: /root/draft_unit_2072
counter_reviewer_task_id: /root/review_unit_2076
date_utc: 2026-11-04
stage: M5 local drafting, not M6
scope: SU-002072 全52段、题名、全部 P/C/P2/C2 分歧及 P43 精确局部命名应用
disposition: SUPPORT_EXACT_P2_WITH_REQUIRED_P15_NOTE_AND_BOUNDED_P43_LOCAL_USE
formal_status: 临时报告；未改任何 accepted 状态，未正式安装或冻结

## 裁定先行

本 A 独立采用 P2 的准确整章候选 `a02f4dc5bc5b495330fb4cdec79a34ed2c1d5abb35952b9df5014af6181fb212` 作为可交 root 接收的 M5 文学后值，不要求再改正文。这个判断包含三个不能拆掉的条件：

1. P15 只采用原 199 B 英文与原 243 B 必注的完整联合。当面的空间／面对面修饰没有进入正文，这是公开承担的损失，不是当面已经无义、已校为当年或所有中文字都已等值译出的结论。删除、改写或移失该注会越出本裁定。
2. P18 采用普通构式 the might of Heaven，保 To him 与 rivaled，否定原具名 Heaven's Might 在此的应用；P20 保现行 the power of heaven and earth，否定把旧 Force 视为同时可自由选择的活跃根。
3. P43 采用 Immortal Sovereign 的本锚新局部方案，明确不是找到了一份覆盖晚期持衔者的旧批准。采用范围只有本段所称疯子已成为仙皇的称头及其完整英语段，不扩成全书仙皇替换，不并入远古仙皇人物身份，不加 Primeval，不改计都、皇尊及其它段落。

本件是派定范围内的真实独立 A 判断，不是让 root 重新作一次整章文学裁定。root 仍须履行准确载体接收、必要局部命名回流、角色确认和机械检查；这些接收条件不等于要求第四次文学审理。本报告不宣布该单元或全书 accepted，不宣布 TR-V13 DRAFT complete，不启动 M6/M7。

## 旧 A 继承检查与新责任

先在正式 `data/editorial/m5/` 相关域、当前 `recovery-incoming/`、`recovered-wip/` 的明确2072批次范围检查可用载体。找到的旧批次为 `recovered-wip/recovery-candidates/workspace/v13-2072-2079-resumed/`，只有八份 source extraction 与 reading-progress；其进度全文明确说2072中文52段已读、开始现根定位与正文制作，没有完整旧英文、旧C或旧A。进度 SHA256 为 `754c12e41c1e09551ed9ecdf3e3bac347585dd0f2f6aac4bf2d95824d526b878`。

因此没有可实际继承、能约束本次准确候选的旧2072 A。本结论只针对可访问恢复材料，不声称别处未知归档绝不存在。用户已明确允许找不回记录的部分重做。本次新 A 由上列本人承担，不补造旧完成事实，也不借其它单元 A 的存在冒称2072已裁。P、C、A三个真实 canonical task_id 互异；本 A 未生产或反审这份稿。

## 输入、版本与实读

完整亲读：

- P 候选 `[historical staging path omitted]`，SHA `25fbf1e2ffecdbe002d6a05764948e5034144e56dd0fda8c6d1763f289fb7ffa`。
- 原 P 论证同目录 `P.md`，SHA `e80162695633f6f6d287fba65bb7a226bc6a355baa91610fc45c9dd5808d5520`。
- C `recovery-incoming/SU-002072-C/counter-review.md`，SHA `a48eb7770e1541dd7b9dc6eab7508e5853814a0a6b0e632103795da0f8670b2e`。
- P2 `[historical staging path omitted]`，18848 B，SHA `a02f4dc5bc5b495330fb4cdec79a34ed2c1d5abb35952b9df5014af6181fb212`。
- P2 论证同目录 `P2.md`，SHA `123ae76a4daf44ad80935267b3a841628a4fcd03a8271fb45bcf0c2c8ac49424`；`delta.json`，SHA `f4074cf7222e1a1bb6e2c6c8659bebcc88a9a307b63803755ba5279f39ef0154`。
- C2 `recovery-incoming/SU-002072-C/counter-review-C2.md`，SHA `2039e78b8f33bf683f13d541c49207447f756782747979abdb599e5ef58556ee`。

以上 SHA 均由本轮重新计算，与派单一致。原 P/C 的当时未决意见保持原字节，不被本 A 倒写成当时已通过。P2 和 C2 是窄后继，原 P/C 的有效全章责任仍组成当前链。

本 A 直接从正式 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 完整读2072的52段中文，逐段对照原 P、六处 P2 完整新段及唯一 note；再独立连读全部 P2 英文。另读2071 P58–69、2073 P1–10完整中文承接。读取 `source-units-8E0A7047DCB2.jsonl` 的完整单元记录：显示章2081《临海》，heading126479、正文126480–126531，critical SHA `8E0C1B04E01235AFBF5C7872272D89482D1F192B35E8C5A59ABEF5AE9CB100F0`。52个原生 paragraph 的 patch_ids 分别为空，不是仅凭 unit 空表推断。

机械独立比较确认：52个非空段、52个唯一源锚、逐一同序一对一；差分只有 `/segments/8/en`、`10/en`、`17/en`、`26/en`、`34/en`、`42/en`。没有题名、source hash、ID、映射、notes值或notes键存在状态变化。P15完整对象相等。候选 status 仍 draft。这些只证明准确范围，不代文学判断或全卷流水线QA。

已读 AGENTS、完整 M5 生产合同和翻译风格指南。未访问现成英文小说、平台目录或粉丝词表；没有新增外源研究或把继承研究的访问日期改成本人访问。

## P15：明确采用有损的正文＋必注

准确联合在 P2 `/segments/14`：

- EN：199 B，SHA `e5bddb4930472fcbac8aa3a4f6cf77486eeec42f374b0685012c49f6f69ff443`。
- notes：243 B，SHA `ec6554f94bd192e9891668d509798dfe42f151b454c78b198b8eca77dc10accf`，PRESENT_REQUIRED。

我采用 C 对原 P、C2 对 P2保留的支持，但独立理由如下。原文“七彩仙尊，当面的一个门人弟子”可靠表达了门人关系，然而当面的修饰无法在本场景唯一落成空间叙述。P14是老者自述未来返乡，P15说明来历，P16又写他独自闭眼打坐；英语若写 one of the disciples before him，容易建立当前师徒面见的场景。who had stood before him 另添曾经站立和指向明确的人，former disciple 则把空间字改成时间义，并可能暗示师门关系已结束。它们都比当前最低核心多作事实选择。

当前 merely、from两层来处、Seven-Colored Immortal Venerable's disciples 保住可确定内容；disciples 合并“门人弟子”自然，不是删掉第二种关系。原注准确保留中文当面、给出 in front of／face to face 的语义方向，且明说未供应 formerly、仍未决。它虽没再用一句“the qualifier is omitted”，但已说英语只保 stated disciple relationship，读者不会被告知这是完整逐字等值。C的加长注建议不是必修；P保原注有足够理由。

这不是普遍授权省掉难字，也不是证明当面一定错字。该源疑在判断中保持开放；本次只裁在此疑点下可用于M5的准确英语联合。若未来源修实质改变该段，或该note需调整，依实际差分重接，不拿本 A 掩盖变化。原句未给老者姓名，不能借后知补名。

## P18与P20：有效普通用法，而非只调大小写

实读当前 CULTURE.cultural-20261022 producer reading 的 item45／72实质记录、对应 C与A完整项；展开读取其直接有效 `M3-cultural-20261011-complete/` 的 P-BZ-producer NOM411、NOM593全行，P-BZ-use-decisions 关于581天威的完整段，P-CU索引两行，C-DD-item-review两全行与use-review U2/U5相应完整段，以及其主 adjudication 全文。

这条链清楚限制 Heaven's Might 为581具名第二天罚；普通威势可 the might of Heaven／heavenly might，不能把所有天威都吃成同一攻击。2072P18的“在他感受”“堪比”连续于P17只能在主人允许时察觉的认识差距，后面神识一扫即过。P2的 To him／already rivaled／the might of Heaven 保住老者感受、比较与强度，既不宣王林就是天道，也不宣发生天罚。比 heavenly might 稍庄重，适合此处力量震慑；Divine Wrath另添怒意与惩罚意图，不取。正文自身充分，notes缺键恰当。

P18完整86 B EN SHA `38f5812433708f0d6ee3dffeee48ede77bde71308f0d64d1d4c63dc4af006cdb`，notes ABSENT_KEY。

P20的丹药散出世界之力，不是在命名个人攻击。CULTURE45现选择 REND-004613／TERM-0796 及其普通回指、句法限制控制该处；旧 TERM-0254 表面尚在不能推成自由双准。P2已明确纠正原 P 的“competing head”论证，我采用该纠正，不重写仍然适用的英语。闻香立刻开始压制保作用已出现而未说全愈；不得据此给三百年疗期另算减量。

P20完整202 B EN SHA `f0b2db854084a66c00067721e5a7986f5e8b4d01c8597a56551638aa0bedecdc`，notes ABSENT_KEY。上述继承不重开整个文化包或给其它同字用途新准。

## P43：本锚新局部 Immortal Sovereign 方案

### 所见旧链与不能冒称的范围

亲读原 TITLES AY producer 的晚期语境段、NOM1063／927／1252／1253完整条，原 C item-review的1063／927／1445全行，`M3-titles-20261011-delegated-final/` 的 AY08完整节和相应 item-adjudication 行；再读 current TITLES.cultural-20261022 的 item66／73／115有关现选择、对象范围、有效继承和对应 C/A 项。

NOM1063确选择 Primeval Immortal Sovereign，其受限仙皇省称 Immortal Sovereign；M2对象本身指远古仙皇，不能单凭同字把后期皇位或疯子绑成 ENT-0493。原 AY已知2072登基，却没有由那句事实说明单独授予本处 Immortal Emperor。当前项73仍继承同一旧根，未新增所需的晚期英语资格。

在现行名称表、上述准确TITLES链及本件可见输入中，我也没有找到适用于该晚期用法的直接既准 Immortal Emperor 后继。这个有限否定不等全史穷尽。原P已经撤回“现行晚期正准”的说法，P2以本人新提案承担责任；C2独立比较并支持，故现在能对真正提案作裁，不需伪造继承边。

### 独立选择与最强竞争方案

我选 P2 的 Immortal Sovereign。Emperor的优势真实：英语读者能更快识别明确帝位，较Sovereign少一些统治形制的宽度；不能说它词义错误或文化上禁用。但此处没有必须用它才能保存的行动、继位制度或语气。Sovereign足以承载已经成为仙族统治者的职位义，而且沿已有仙皇名族保持一个可辨头，不把AY刻意保留的仙皇／仙帝字头区别立即抹去。这里的论据是已见旧命名设计的区分意图及当前完整句，不声称本 A 已重新审过全书所有仙帝英语。

本段中 Immortal Sovereign 与 Imperial Venerable of Shigu 并列，显示两位朋友的政治近况，不构成Sovereign高于Venerable的普世修为级序。has become确指已成身份，不能降为 may become或预称；定冠词the指可识别的职位，不证明他始终在位。无Primeval，因为原文没有远古，且本局部称谓不许导入旧人物。也不补疯子本名、八极称号、前帝身份、转世或同体解释。

Sovereign比Emperor略庄重、含义略宽，是可承担的成本；前后的 the madman、I wonder how they are 和 murmured 把它留在王林亲近、低声的回望里，而非礼仪授号。两个主词组可顺读，不需新造长复合词；不凭词形引进唯一神或现实制度。Emperor可以是其它场景可讨论的方案，本 A 只不选它作本段新后值。

完整P43在 P2 `/segments/42`，239 B EN SHA `5f091e4e09be3c863f65eabf4b2d4e46b087935fed74d4aa5eb2ef1ed17b5015`，notes ABSENT_KEY。无注是明确采用的一部分：没有未译汉字需公开补偿，编辑命名比较不宜插为读者说明。不能援此删P15注。

### 真实局部回流范围

仅 `SU-002072-P0043` 的“仙皇”对应 Immortal Sovereign；当前含两个段首全角空格的 zh_critical 中零基Unicode字符跨度 `[35,37)`，段critical SHA `AF5E5B05A9CB4C4E01E2473BD4D483009DACB4B25B3C7297A4CD9D11FE1AF61A`。接收者须以原字符串复算，不把字节偏移和字符偏移混用。

将本新 P2→C2→A 的准确应用、竞争取舍和范围条件回流既有局部命名／实际用法载体即可。不新建全书“仙皇一律Sovereign”的规则，不给 ENT-0493 加全局别名，不将晚期持衔者与其合并，不更改其余已裁仙皇段。若现有安装结构确需表示层后继，由唯一正式出口准确承载此范围，不自行改中文owner或另开全M2。

计都及始古头的继承另行确认：已读当前 Ketu／Prince Ketu选择和旧皇尊根，并按指针读取保存在 `M3-cultural-transfer-20261022-evidence/` 的 Ketu P结论、N2、N3的1444／1445全节及责任段，C“计都、罗睺四项”完整节，A两项行与“人物声源、时点”相关完整段。其许可裸名Ketu而非每次补Prince，2052冠礼之后允许真正帝位表达；当前2072更直接说已经成为。Imperial Venerable of Shigu保皇尊政治职与始古归属，不误Daogu／Gudao，不恢复旧Jidu。外源研究沿原任务实际访问责任，不冒本A重访。

## 其它差分与完整章阅读处分

四个非强制润色我均采用P2，不倒判原案为严重误译：

- P9 many取代countless，保大量而不加不可数夸张；似规则、巨弧及自主慢转仍齐全。此处的克制选择不是禁止其它场景的修辞性countless。
- P11 unknown time避免“无人知道”的全知扩张；从哪一年到未知时间有年份粒度损失，但没有丢实际年份或事件。先前无石、老者到来、随后渐多及似神通所化仍完整，短句停顿不破因果。
- P27 blood vessels in an eye较veins of blood自然，仍是远望比拟，未给星球认证生物眼球；海白、陆瞳孔按原保留，不作解剖校源。
- P35 grasping motion给一抓可读宾语结构，right hand和toward the sky及光团随即出现均在；不增原有抓取对象，也不把施法写为假装。近二十仍近似。

P45保问句词序及尾省略号，C仅作可选问号建议；P保余韵成立，不要求新差分。全章题 At the Sea 可采用，题虽含临近而正文确抵海墙，未造临海城；不必在题中提前解释盆地。

全部52段对读后的具体处分如下，以下各段均采用准确P2现值及其notes状态，不用分组免除任何一段：

- P1–5：离去短落点与同时切到女子的时刻清楚；身份到P5才报。近观绒毛属条件，玉简出现不设实体来使。
- P6–8：气息熟悉、思梦牵绕不变成鬼魂事件；长久沉默及后来的笑不被解释成关系结局，原信内容不编入。
- P9–11：碎石初观保似然、中心老者在石内、灰气吸收方向正确；P11差分如上。
- P12–14：石像回指、助战反事实和greater peril不校源危机；P13才明石化逼出成石。恢复还需三百年，返乡停顿、似可穿石均保。
- P15：只采用上述必注联合。
- P16–19：不舍到闭眼再突来神识的顺序保；察觉依来者允许，不写老者主动看破。P18普通比较；P19不停留，丹药在消散后出现。
- P20–22：闻香压制而非痊愈；渐认熟悉、恍惚与延迟开口齐全，源只“是他”不先补姓名。
- P23–25：同一离界时刻，婴儿似欲睁而始终未睁；灵力作养分。神识玉简介于虚实，不宣实体投递或当场已读。
- P26–28：眼球地貌是远看相似，海陆分布不修；本段源明确托森，Tuosen不被之前的不确定称呼取消，也不换成Tusi。
- P29–30：平静休养渐强，力量几乎无人察觉而非绝对不可察；保护后代、防赤魂子类事不扩大到消除一切苦难。
- P31–34：东州上位、天牛下位正确；旧宗门场址与洞府入口并存。三百年承已过时日，不重新跳三百年。废墟变宗门建筑，不添弟子或新掌门。
- P35–37：留家愿言、近二十及多地投送保；清水似察觉与光入体再微笑的步骤不倒置。
- P38–39：前方老者逃，Hongshanzi追；脸色柔和不等放弃追杀，追速反更快，施受与转折清楚。
- P40–42：几乎所有与这一世仍凡人、后来慢醒三层限定齐全；保护阵不依王林必能返回。出山门与向天一步是两个动作，无舟行等补写。
- P43：三百年对凡人数生的感慨、两人已成政治身份及低声挂念保；局部称头如上。
- P44–46：李倩梅恢复记忆和不见原因仍属王林猜测／感受；鸟鱼故事只回忆，不代讲动机或给关系收束。等待后闭眼步行向古族，不写已经抵达。
- P47–48：向古道个人所作承诺、跨仙族土地、旧海成盆地及中心海墙的空间正确；未近先闻声、三百年后更狂暴不是初见。
- P49–50：九柱九色不拉进七彩体系；通天柱描述不变现成Heaven-Reaching Gate。梦幻摄神、传闻引欲望不认证传闻为真。
- P51–52：穿海墙至古侧等待神境开，不是已入神境。数百年备战后如兽醒、力量爆发不写已开战，与2073P3–6的战争条件一致。

英文另轮连读中，送别的安静、获助老者、未醒婴儿、宗门留家、旧友挂念到海墙蓄势的转接成立。重复long／silence／murmured有告别节奏功能，不为求快删尽。仍是M5初稿的局部独立审裁，不夸作全卷声音或全书节奏总校。

## 其余必要命名依赖与读责限度

逐项核当前实体行和用途边界，包括Wang Lin、Luotian、Cultivation Planet、Xi Zifeng、Shuidaozi、Qingshui、Qinglin、Zhou Ru、Red Butterfly、Zhou Yi、Chihunzi、Li Qianmei、Xiangang、Ancient／Immortal Clan、Eastern Region／Celestial Bull Province、Abode World、School of the Seven Ways、Seven-Colored Immortal Venerable和Primordial Divine Realm。未见本章实际用法的新冲突，沿有效根继承，不把所有普通词另做命名新门槛。

- Hongshanzi：亲读AY NOM1218完整行、原C对应行、旧A AY05，保红杉／红衫同音整号，非Hong姓；本段不提前替换Blood-Robed Boy。
- Tuosen：亲读PERSONS current-decisions NOM307／293及同音竞争、身份限制段，托／拓同拼，不并Tusi。这里是源文明确点名，不能套另一位置的身份疑问抹名。
- 风仙界／仙界：亲读PLACES原W NOM730／FORM427整行、原AY NOM1266整行及末段对2072具体分流、use-review末段；核原C对应items/forms行和宇宙层级限制、主A A01–05及A10相关规定。现行m5-three-existing P索引92／150为original_record_ref，已沿明确指针实际展开 `M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json` 对应对象/选择/有效链，而非把空投影当原稿；再读现行C/A这两项。P12回风之仙界，P41回新仙界许可当地省称，各自正确；C旧FORM427的Wind Immortal Realm说明字样不覆盖当前the Immortal Realm of Wind主选。
- 七道宗在P32是旧场址、P41山门为出入口；既有School的名称不会把每个山门都字译Mountain Gate。九柱海墙与盆地采用普通描述，不新增城市或门对象。

本 A 没有新读全M3、所有NAME／FORM全史、所有外源、或每一个基本姓名的原全包P/C/A。上述是此次真正读到的必要链，其余未变有效结论按原责任继承。大输出出现截断的非本域部分不计作全文新读；特别不冒称完整PLACES或完整TITLES A重新全读。

## root 接收条件与停止点

1. 保留当前准确P/P2、C/C2、必要旧依赖和本A论证。临时文件在适当M5领域落位后，请各真实责任者确认其准确对应内容；不得只保一个词头或把旧临时地址装成永久依赖。该载体确认不要求重读未改文学成果。
2. 安装译文只能取当前P2 SHA，保持draft、52映射及P15必注。没有另一个由A现场改写、未过P/C的新文本。
3. P43按本报告准确锚做有界命名／实际用法回流，保新P2/C2/A责任和与NOM1063身份隔离；这是本次真实改变，不得登记成旧准无条件继承。其它既准根不新造全局替换。
4. 正式出口核当前源绑定、直接必要证据SHA、身份独立、notes存在和实际字节，运行项目适用的覆盖／命名／台账检查。本报告的独立机械比较不冒充尚未运行的全卷／全项目QA；不得因本件可用宣称M5完成。
5. 本件没有待P再创作的文学阻断；P15源疑与P43范围限制是当前采用条件本身，而非假装已消失的疑问。若找到准确适用而冲突的旧后继，只核实际冲突范围，不能凭本报告覆盖旧有效A；目前可见链未出现这种反证。

仅写此临时报告。没有改正式仓文件、源文、命名表或状态，没有分配正式ID、上传、提交、推送或启M6/M7。
