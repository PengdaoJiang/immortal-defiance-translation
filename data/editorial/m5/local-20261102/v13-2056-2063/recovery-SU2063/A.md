# SU-002063 恢复后独立 A：心亡，则忘

adjudicator_task_id: /root/adjudicate_unit_2063
producer_task_id: /root/draft_unit_2075
counter_reviewer_task_id: /root/review_unit_2075
date: 2026-11-04 UTC
scope: SU-002063 标题及全部 68 段；尤其 P33/P41/P43–51/P61/P62
status: 临时独立文学裁定，支持下述准确 P2 组合进入主任务 M5 接收；不是正式 accepted 状态

## 结论与接收对象

支持 P2 全章原样进入 M5 draft 接收，无必须再改的英文段、无必须回流的文学阻断。P33 的旧雨声回返和 P62 的年龄界点修订采用；P41 保留现有最小语法补足；P43–51 连同 P50 **229 B 新整注**作为新的本地语用组合支持，不冒用 SU2051 旧 A 的许可。P61 的 Shuang 是本件明确裁定的有限姓名表层，不把梦中女儿、今生女儿与 Qingshuang 合成同一身体或同一转世者。

所支持的唯一完整正文为 `recovery-incoming/SU-002063-P2/SU-002063.json`，SHA-256 `a3cace182cc36bce449a5ca8ba4e9ec2935b00ddf9d27ea5848dba372858210f`。标题、全部段对象、唯一 notes 字段和 status=draft 均在此组合内。不是只准七句旧引文，亦不是许可主任务自行删注、润色或给源文补字。本报告未改正式仓、源文、名表、状态账、收据或 Git；未上传，未进入 M6/M7。

本文件是待领域放置的临时 A 成果。所列内容 hash 用于精确交接，不把临时路径另冻成永久运行依赖。正式接收条件在文末。

## 一、恢复与真实责任

依父任务传达的缺失重做授权，仅补未能找回的 A。不把我署成旧 A，也不因整个批目录带 2063 就称旧章已经完成。

实际做过的有界查找：查看 `recovered-wip` 中 2063 名文件与 `v13-2056-2063-resumed/work-state.md` 现存记录；后者止于 2061 制作、下一 2062 源读，另有较早工作状态副本。找到的 `SU-002063-needed-tail.json` 与 TP 窗口属于中文/上下文。核正式仓 2063 相关跟踪文件与 `git log --all -- '*2063*'`，命中批内既有 2056–2062 工作及 SU2062 新恢复件，未找到本章完整旧 A。检查明确给定的新 P/C/P2，而非全盘按 hash 搜索旧树。这个范围未找回足以实施获准补缺，不证明历史上从未存在过相关工作。

三当前责任互异，P/C 的完整读责和旧 SU2051 作者责任均各归原人。旧稿与旧锁未被覆盖。没有技术拒绝、等待审批或执行结果不明的动作。

## 二、准确输入、源文和实际阅读

工作区相对路径及 SHA-256：

- P 正文：`recovery-incoming/SU-002063-P/SU-002063.json`，`2968dfde251c745191fc4b86d146ce458d63d061d82ca8eec5bb5a064158ad65`。
- P 全文说明：同目录 `producer.md`，`968eec85d3c1c06a6a7f4bc3ba35c3973ee4d0380550a600321690b1d24fe080`。
- C 全文：`review-unit-2063-recovery-C/review.md`，`c3bd30790a47da23c61e2cde1f062b7f82aba26c6daf189b72e43e5068456696`。
- P2 全文回应：`recovery-incoming/SU-002063-P2/response-to-C.md`，`569d8c949dfe8df1fc2f176b805135fca2bb27e69f6016259b1f19c5a0f7cc50`。
- P2 差分：同目录 `delta.json`，`0da29fdb28b94412374b770331bcf8e05d8c095b2dbbb90718254ce5e6eddffc`；P2 正文 hash 见上。

P/C/P2 的全部有效说明已读，P 的双语稿以两个窗口完整读到 P68，P2 英文另作连续阅读。P2 只改变 P33/P62，两处新句已对正式源单独审读；其余 66 个段对象及标题、元数据、注态不变。不是以机械相等代替整章阅读。

正式源路径均相对仓根：`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 和 `data/source/history/source-units-8E0A7047DCB2.jsonl`。完整实读 SU2063 的 68 条 zh_critical；V13、显示 2072、题「心亡，则忘」，heading 125889，正文 125890–125957；critical `5C9B7051992ED152A32326BF011448B5AAA0CD0F37A03E5BE843B470D39CC5D9`，anchor `F4916D3156FB0D536211C52E03FF95C07A5DB490A4DF86D0F6C460ADADF78B82`。68 个 patch_ids 逐条核为空，双语稿中文全等于这些正式 critical 字节，目标映射 68/68 一对一顺序正确。不能由 unit 的空 patch 表代替段级检查。

必要连续语境实际读：SU2062 P53–59、SU2064 P1–6、SU268 P40–46、SU2051 P26–44，均从上述保留源读取。SU268 正式英文 P40–46另读；SU2051 正式英文的七个相同句对读。没有冒称本轮读完 2062/2064 全章或全部上游研究，也没有看外部既有小说英译。

已读 AGENTS、`docs/workflow/translation-production.md` 的 M5 合同及风格指南有关命名、心亡和注释条。部分早期合并输出发生截断，已对本章全双语、C全文、旧2051 P/C及A全部相关论证和载体另行完整显示；地名等旧全包只按下文明确必要项/章节读取，不把截断全包误记为新全读。

## 三、C01：旧七句正文与新 P50 注必须重新合读

必要旧链在 `data/editorial/m5/local-20261102/v13-2048-2055/local-issues/`：

- `producer/2051-lament-and-two-surfaces-P.md`，P `/root/resume_1307_1314_drafts`，SHA `9e5c9ff921aab36c695a1c83aa20dd17e9bd69463865ddfbb271b6f3fbb13716`。
- `counter-review/2051-lament-and-two-surfaces-C.md`，C `/root/adjudicate_1902_local_joints`，SHA `3ffa28fcf805a1ae201cfd9d38eb1569e37b18e844c9a94fe3e3dffe17d17a8b`。
- `adjudication/2051-lament-and-two-surfaces-A.md`，A `/root/adjudicate_1913_1914_joints`，SHA `eca212fc4f49e21152cbc8ec14bbcadcefc6a1ada4339529a9983098dfef0f9b`。

P/C完整已读；A全部论证、A01–A10及本次重复的所有载体已读，非本案两源面只读以免混同许可，不重裁。另完整读 `data/research/sources/reading-extracts/20261103-su2051-thought-and-sky.md`。其中 MOE 無著的无念并列例只支持可能宗教回声，不是无念独立定义；未读坛经原篇与 CBETA 空壳的限度保留。本 A 无新外访，不把旧作者的访问日期或读页改署为自己。

机械和文学两个层面分别成立：2063 P44–50 与 2051 P34–40 中文相同、英文相同；但 2051 A 只许旧 P33–39 在旧 P40 **272 B 完整注**在位时缺 notes 键，明说不是未来脱注摘引通行证。故旧正文可以继承其原责任，而新声源和新注必须由本件新裁。2063 P43 只有「天地」直呼，不能贴入旧2051 P33的抬头、山上身影与咆哮叙句。

本次独立支持理由：

1. **P43–46 的重复反问。** Heaven and earth 作直呼，三个 What use 构成对至高成就、众生礼敬、经法的连续质问。summit 留住高点/最高成就的两面，未添站姿；homage 名词化压缩「皆拜」身体动作，却仍有礼敬服从而非仅称赞，不把全体当场到来作事实。
2. **P47–49 的施事选择。** destroy them 与 let them dissolve 比「天地自行毁灭／众生自行消散」更有潜在施事性，仍是有效反案。紧接 P50「我要以我的方式／让」给当前愤怒宣愿以足够连续正证；英语保持 why not 而不写已毁、已散。end its transmission 的对象是经法流传，不窄成烧一册、杀绝传人，也不换成教义错误。
3. **P50 的五层图像。** 青天闭眼、大地沉睡、黄泉倒流、轮回停止、苍穹无念依次齐全。blue heavens/firmament 是修辞变称，不能造两位神或新天层。without thought 避免 mindless 的愚笨贬义，比 free from thought 少强加解脱喜悦；悲怒中的拟人仍可能有宗教余响，不能反过来认证证悟。
4. **P41–42 与 P51 的声源。** P41 已回指祖庙试炼中所见身影，P42 是其话语似再回旋；P51 明说当前王林在复述，声音由低到高。新注正确把当前复述者与原未识别者分开，不说王林已认出那身影是谁。旧「speaker remain unidentified here」不能原样搬来遮掉王林的明确现声。2051 尸体未识别的说明也不必在本次无尸体出现的引文旁再添。
5. **发生的效应与未证的宏愿。** P51 的天地震动、天幕翻滚、大地轰响是已叙述效应；似只须保在全陆风暴一层。P50 新注限制轮回停止之事实认证，不否认这些叙述效应。英文没有宣布五个宇宙逆转全部已实现。

支持的完整新注是：

Wang Lin is repeating the unidentified figure's declared intentions. 'Without thought' preserves the personification of the firmament; it does not identify a Buddhist attainment or establish that the cycle of rebirth has stopped.

该注 UTF-8 229 B，SHA-256 `a193b320d7954e1a1d857237ee53c9d78a4fe349b2206c846a542667adeae9d7`。P43–49 的七处 notes 键缺席只随本次 P50 整注在位的连续组合支持；不是七个空字符串，不授权未来独立无注引用。本件整章只有 P50 有 notes，其他 67 段缺键保持。

对 C01：采纳其新联合要求与支持，采纳 P2 保留现组合的决定。没有另加一版未由 P 制作的注。

## 四、C02：P41 不完整谓语的最小补足

源「王林在那大笑中，他忽然对于……曾看到的那个……身影」没有完成「对于」之后的述谓。P2 的 `there came to him the figure he had seen` 是英文补足，不是中文明确存在 remembered，也不是源校订。

我支持保留现文：P42 的 words/seemed/echo once more 紧接，P51 又说明耳边回声，由此最少承担的是过去图像进入意识，而非实体走到他身旁，更非忽然理解其身份。`his thoughts suddenly returned to the figure` 更明白地指定思想，是合理竞争，但也更显化「思想返回」；在现成的回想关系和 he had seen 限定中，没有必须以第二方案替换的错义。`He suddenly understood the figure` 则把认识/理解填入残句，不能支持。

当前没有更具体身份断言、来源说明或机制需要读者脚注才能避免实质误读，因此支持本锚 notes 缺键；这是这段与 P42/P51 联读后的判断，不是「所有残句可无注」规则。源字原样保留。前半「绝不会／永远不会」用 will never 与两次 Never 保决绝重复，不把笑与泪改为理性论证。

对 C02：采纳有限补足的判断，明确不采用其可选替句；同意 P2 的保留决定。

## 五、C03/C04：年龄和早期雨句

**P62：采用 P2 的 even after turning eight。** P55 当前八岁并不排除满八岁之后仍在八岁期间；该说法保「后」的越过界点，同时不推九岁、某个生日或恐惧原因。原 even at eight 丢了这个时间轮廓，P旧说明不能把P55当证据证明后一定是误字。新句与醒梦、似渴望、低头看妻女、笑中忘梦的整段关系相容，不要求再注。

**P33：采用 P2 的 sky / upon the earth / The passage between。** SU268 P46 的正式英文正有这两句，本章中文「生于天／死于地／中间的过程」与旧「出生于天／死于大地／中间的过程」高度同义而非逐字相同。保同一句法是有意文学回声，不是声称两处中文同字；the passage 表过程，sky 保具体雨天，不增加宗教天堂。当前省略号仍留。原 heaven 并非必错，只是新句的连续性和图像更稳。

标题、P30/P34 的心亡句继续用 `When the heart perishes, there is forgetting`。思想链保留，汉字组成的效果丢失须承认；依据风格指南既有局部取舍，本处没有必要为了说明研究加字形注。旧 SU268 中文/英文都已实际读取，未声称本轮重新裁其整章全链。

声源不能压成一名说话者：青虹回忆有人对王林说过心亡句，王林听后认出墨智、记起旧雨夜中的雨句和心亡句。P33/P34 是这个回想中的旧话，不是墨智此刻站到现场，也不是全知叙述者下宗教定义。

对 C03/C04：采纳两项建议及 P2 的准确实作；P旧理由按历史保留，不回写。

## 六、必要名链与本地表层

本节列本次实际读取的必要范围，继承有效旧文学选择不等我重新审过全部上游。所有前缀相对仓根；未新增外源判断。

### 人物、亲称与迟延揭名

`data/nomenclature/batches/attempts/M3-persons-20261007-complete/` 的 current/inherited-decisions 中 NOM404、406、571、617、1488 完整行，item-review对应完整行、use-review 红蝶段、current-producer 的结尾时序段，以及完整 counter-review/adjudication 均实际读。当前 `M3-N2N4-20261011-PERSONS.cultural-20261022` 的上述五项 C/A 又核读，明确是未变继承而非新审冒名。

原人物 P 为 `01a1154b-0673-7170-8715-0d3e1aae2915`，继承 P `01a1148f-9ada-70f2-a555-f2ba34d7971e`；C `01a1157b-60bf-79d1-879b-1b2c591e74ea`，A `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。后出 Red Butterfly 覆盖旧 Hongdie；Qinghong 不随红蝶全局换名。Mozhi 连写，不因短呼墨兄而伪造 Mo 姓；Qinglin 连写，不合并 Qingshui，不将青解释为姓。

本章 P4/5/15/24–26/67 的 Red Butterfly 与当场青虹分用合源；P25 普通昆虫 red butterfly 小写，不宣布它就是女婴的魂或真实前史。P65 才揭铁匠为 Qinglin，P52–64 没提前补本名。

**P61 的 Shuang：新本地处分。** 源只给「似叫做霜……与他现在的女儿，一样的名字」，既有 Qingshuang 根不能授权把这里加长。支持 Shuang 的单字音写和 seemed 的认识界点，既不写 Frost 为人格/冰系解释，也不写 Qingshuang。梦中女儿的名字似如此，当前女儿同名，这不是两身体同一魂的结论；下一章 Qingshuang 与 Zhou Yi 的生活不在此提前填入。P/C已把完整本地用法交来，本 A 正面裁定这一短名及相同名字的叙述关系；正式接收保这份本地命名记录即可，不需重开人物全包，更不得由技术装配自行新并 owner。

### 白发跃天尊

实际读 `M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json` item11 的有效文学项目、当前 C/A 的完整 NOM1417 项（含旧项全文），及 `M3-N2N4-20261011-WANGLIN.final-20261013/additional-current-use-projections.jsonl` 的 SU2063 P12 精确绑定。subject `85ECD9E4AA7E9AEF9CD0D2BA6C0A300EAC902F25A1A05C5DF0D1F4734B2B19BD`，REND005259，owner ENT0001。

又读 `M3-titles-20261007-local-issues/original-evidence/01a115ea-4430-7811-9d81-0e1e74a8775f/producer.md` 的完整 C01、precise-delta operations28–38；同包 `01a11607-50b7-7f92-8895-d5b36e00b858/counter-review.md` 的完整 C01；`M3-titles-20261011-delegated-final/adjudication.md` 的称类段、D01及来源限度。实际9条 title-use-rules 在 WANGLIN exact-P-scope-handoffs 的 NOM1417 condition_successors 完整读出。原较长混合输出被截断，未将它冒作全包读取；后来是按字段补完整规则。

White-Haired Ascendant Heavenly Venerable 是当前长称，非旧 Exalt、Leaping Celestial Venerable。Ascendant 不等 Ascended，不证明已经飞升/大天尊；P12 是青虹用第三人称称号说「连……都相信」，不是独立呼语，the 合句法。这里不靠称号推断王林认知、基础修为或政治受封。

### 地点、梦道与三分神

地名必要原 P 在 `M3-places-20261007-local-issues/original-evidence/`：W `01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md` 朱雀星整项及同词族限制；AY `01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` 的 Xiangang、Abode World、Immortals' Continent、上位Region/下位Province、Shigu Imperial City、Ancestral Temple、Linhua完整相关段。BS覆盖后的直接C为 `01a11617-3144-7942-ac64-85f15ffa55a8`：counter-review G1–G8、相应review-index与additional-uses60/61已读。`M3-places-20261011-delegated-final/adjudication.md` A01–A04/A10及相关附表读到；A为 `01a12964-d550-7660-88e7-66f7479b1ea4`。当前 PLACES.cultural-20261022 C/A六个主项另核未变继承；祖庙/林化沿原明确新增用法，不假造新主项。

因此 P52 的西南在 Linhua Province 内，Eastern Region 是其上位，Immortals' Continent 是仙族辖域而非整个 Xiangang 的同义词/第二星体。P41 temple/city 分层，Shigu 不变 Daogu；普通 P32 雨夜 temple 与 P41 专称 Ancestral Temple 不并址。P5/24/32 的 Vermilion Bird Planet 为行星，不变恒星或凤凰；Abode World 非新宗教洞天体系。

三分神实际读 0079.cultural 当前 item60及C/A、`M3-N2N4-0079-20261011-remaining/P-n-item-choices.jsonl` NOM1283完整项、C-BF 对应完整意见和完整 adjudication。主名 Ancient Dao’s Threefold Spirit-Splitting 保三轮分裂/融合，不变一次劈成三魂；正文直撇号属于同一所有格的字形，不重命名。旧 Loss 说明的词族后继不得复活，本句未输出那些旧词。

Dreaming the Dao 实际读 TECHNIQUES.m5-eight-source 当前108必要项及C/A、`M3-techniques-20261011-delegated-final` 原P selections110、原C item-review110、dispositions110及FORM551、A G9。P24保正文梦道短形，不偷补题名的 Planting an Inner Devil，不把梦中事件证成客观历史。

无量劫经、黄泉、轮回在 P46/49/50 的相同源英继承上节实读的2051完整相关链及其精确根条件：Scripture of Immeasurable Kalpas，the Yellow Springs，cycle of rebirth。长劫非灾难诅咒，经名不证明现实同名经典，黄泉逆流不是新地府地图；未冒称本轮再逐页读全部原始宗教来源。普通对话中的 rebirth 也不因此强塞 cycle 或固定实体轮盘。

## 七、其余完整段的独立处分

- **P1–6 支持。** 雨声和轻声相融、蝶在掌心及人如蝶为似，不加现实变形；陌生人是她此刻看见的白衣人。玫瑰留作比喻，非绰号。If you wish 保选择权，不变强令恢复记忆。
- **P7–16 支持。** 第三步为当事人回顾的修炼阶段；问信、迟疑、点头、我信的节奏完整。喜欢颜色与蝴蝶的前因推想属青虹对白。P15疑问与P16似/前世中的一世仍保，未替她证明多层轮回。
- **P17–23 支持。** 王林惊愕、看不透和困惑可见；今生前世可共存但恢复即多牵挂，是青虹自己的理解。P18如今才得答案与P22当时怎么答的张力照留，未擅修时间线。P23的痛和迷茫不能改作客观宗教判词。
- **P24–29 支持。** 源叙述转称Red Butterfly仍照源，不整体强换Qinghong；只记起一些而非恢复全部。命名时两字不硬译成two English words的语言学断言。另一个人先留悬念，王林继续走入雨幕，非原地中断。
- **P30–38 支持，P33用P2。** 心亡重击、无意识松伞、后来才明白旧目光的痛悯、拒想答案俱在。煽动着翅膀按昆虫动作beat其翼，未改源字。雨散才放蝶、或许永不忘是青虹的想法，非保证永不遗忘。
- **P39–42 支持，P41限于上节。** 从沉默到对自身轮回发问，不写已查明身世。P40明确「泪水流下」，Tears ran有源证，不能将别章「留下」的处理规则机械套来禁用。P42似与再次仍在。
- **P43–51 支持准确整组及必注，详C01裁定。** 重复与声音升高不压缩；无补未来身影身份或已完成停止轮回。
- **P52–59 支持。** 城巨大如兽、偏角小铺、生意尚好、认真铁工与多年口碑保全。三十多、裸上身与打铁声仍在。capable聚焦贤惠的家居能力，少了传统德性评价的直接词面，P57妻子爱他及整个家庭照拂场景保温暖；不为追补一个德性形容词重写妻子。八岁女儿帮擦汗、父亲开心、努力为家人与女儿未来、与成家旧友喝酒忆少年的完整弧线未删。
- **P60–64 支持，P61短名与P62如上。** commanding figure压缩叱咤风云的掌控声势，未伪造真风云法术；seemingly an Immortal Emperor保梦中似。热血作fervor而非现场血液。梦不真实是此处贴近凡人生活的叙述，不能扩大成整本世界论；似渴望/微笑忘梦并存。P63是如果让他选，不造王林实际问他选择的场景。
- **P65–68 支持。** 到P65才明名与旧身份；王林感受到幸福、羡慕、看许久而离开。末尾两种选择都正确是王林喃喃，未变旁白否决此前角色牵挂。遗忘/珍惜的反复保留，不宣布朋友的轮回已经永远终止。

完整英文连续读感由雨中对话到旧声回返，再转王林的悲愤宏愿，最后落到铁匠家庭的朴素满足，明暗与强弱对照成立。个别长句仍有源叙述的回环，但无须以风格偏好重写已有效场面。此结论来自完整阅读，不以源段数量/校验成功替代。

## 八、主任务精确接收条件与停止线

1. 主任务保留 P、C、P2及本A必要可读证据至现有M5领域位置，例如本批 `data/editorial/m5/local-20261102/v13-2056-2063/` 内的本章恢复范围；不要把全旧任务树复制成新的镜像。原锁稿字节原样保留，永久引用选择确切领域原件，不修旧稿内历史地址。
2. 正式正文只接收上述 `a3cace...8210f` P2，68段、标题、source critical hash、status=draft 与唯一 P50 229 B注均保持。主任务正常管线 QA 和状态行匹配仍须通过；本地 verification 不是替代流水线或阶段签收。
3. P43–51 必须整体保同一声源关系和P50整注；P43–49缺键不是独立免注许可。不得把新注删到内部档案或原样挪旧272 B注来取代。
4. 在本章过程证据中保留P61 Shuang的本地命名/认识边界、P41残句补足成本、P62明确保后、P33同义回声而非中文逐字引用的说明。没有新M1补字或全人物owner合并要求。
5. 领域放置后由实际P确认其准确产物，C/A按实际输入及必要直接引用确认接收字节；这仅关闭临时储存依赖，不重读未变全章、不重签旧2051结论。如变了英语、注态、source或命名实质，则仅真实差分回原P/C及本A，不能以当前支持覆盖未知未来稿。
6. 当前无文学回流阻断、无未解决的访问失败。本A不宣布单元review/approved、整卷DRAFT complete或M5 accepted，不启动M6/M7；主任务仍是唯一正式出口。

机械核对另见同目录 `verification.json`。该文件只记录来源相等、68段覆盖、P2两处差分及七句继承、唯一注字节，不裁语义或文学质量。
