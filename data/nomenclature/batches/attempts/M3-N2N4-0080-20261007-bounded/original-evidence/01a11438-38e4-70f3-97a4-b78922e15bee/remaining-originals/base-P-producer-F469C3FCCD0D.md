# M3-N2N4-0080 有界返修文学P

2026-10-06。真正P：**01a110b8-21ad-7fe1-92ef-641ea76943dd**，GPT-6 Astra/xhigh，身份来自本job首条`thread.started`。本稿是待独立双语C的冻结生产候选，**未accepted**，不代签C/A，不生成正式subject、尾号或receipt。

本P完整读根A、原P说明及280项选择、独立C说明/来源稿/280项意见及24个案例，按A处理27项局部返修。280个基本英文选择全部保留；其余253项没有本轮新增文学修改，不因换模型重新研究。M1/M2中文、旧P/C锁稿、正式表及pipeline均未改动。

## 使用本稿

- `item-decisions.jsonl`：完整280项，275本名加224、650、1032、1407、1452五称呼；王林本名不在本包。每项保留原P路径、hash和真实归属，当前P只认领本次明确采用/返修。253项除生产归属、状态及继承说明外，实质字段与旧P相同。
- `use-delta.jsonl`：487条**互不交叠的实际局部选择**，有中文原span、锚点、段落hash、英语、声源/关系与去向。它不是487个新词条或净用例。
- `coverage-map.jsonl`：553条确切表层/较长短语观察到上述选择的去向，含嵌套记录、排除和未决。每条恰有一个selected_delta_id；较长短语消费其内已有姓名，不能再重复输出姓名。R06另逐条保52个原candidate_id。
- `reading-scope.json`：本次实际读段、各家族确切范围及继承量。`source-notes.md`给来源定位与限制。`build/prepare_rework.py`只把本P逐锚手选的英语与关系投影到已读锁段；没有搜索全书称呼、按owner/时间裁身份或运行正式装配。`build/validation.json`仅为范围/锚点/无重复核验。

差分优先于原P、g1/g2/i的同一局部绑定；未命中的有效内容继续继承。`local_use_overrides`中的英语是实际选择，不能把祖先“自然保title”当成并行有效方案。完整span一旦被选择，内部原姓名map只指向它一次。这里交的是称名关系短语，**不是逐字字符串替换器，也不是整段翻译**。人称格、词序和冠词的明确组合见下文；不得把一个英语整句塞回两个字的姓名span。

## R01：称谓与相邻组合

| 对象/局部 | 本P选择与实际边界 |
|---|---|
| 199周紫虹 | 111P27、115P49为Senior Sister Zhou；115P47完整“周紫薇？你说的是周紫虹，周师姐吧？”为“Zhou Ziwei? You mean Zhou Zihong—Senior Sister Zhou?”。保错名和改口，不把早先其它周姓短称都归199。 |
| 2042柳风、2064周鹏、同段85柳眉 | 柳师兄为Senior Brother Liu，柳风师兄为Senior Brother Liu Feng。48P30真实“柳师兄的水幕”为“Senior Brother Liu's water screen”。44P14内语的“大师兄”为the Eldest Senior Brother；56P23“大师兄的修为”为“the Eldest Senior Brother's cultivation”。同段“柳眉师姐”明确Senior Sister Liu Mei，三处比较依原句次序组合，不吞并成名单或省去其一。现行2064是周鹏。 |
| 2159陈欢 | 266P37“水墨门少门主”为young master of the Ink-Wash Order；P40亲称为Huan'er。门是组织，少门主是当地身份称谓，不改艺术流派。 |
| 3072罗云海 | FORM-000486十条映射/八段全绑定。独立第九先祖为the Ninth Ancestor；与罗云海紧连者合成Ninth Ancestor Luo Yunhai一个span。祖系序位不是第九次召唤。 |
| 451吕非 | 318P24“我与吕师弟二人”完整为Junior Brother Lü and I；319P11为Junior Brother Lü。不是给姓名加所有格。现行451是吕非；旧P误字不继承。 |
| 336罗月 | 200P51先Junior Sister Yueyue，继而“Senior Sister, might you spare a moment?”。用拘谨的请求承改口后的过度恭敬，“您老人家”不硬添身体年龄。保前一个称呼，二者并非任选译法。 |
| 554黄龙 | 509P54 Exalted Immortal Huang Long；509P63及1563P58 Huang Long the Perfected；887P24 Sect Leader Huang Long。1564P21/P22/P27只Huang Long，不添头衔。不合并86道号条目或提前公布分身身份。 |

黄龙与水墨门词根只有本关系必要提案效力；来源、中文限度和其它包未接受的边界见`source-notes.md`。其它既有短称/名单按原P及g1/g2的有效局部处理继承；不新增全人名尊称普查。

## R02：人称、语气与共享英语构式

同义同用采用下面已决定的英语词干/构式，应用范围就是差分列出的**确切span**；不会让机械后继替未读语境选人称。

| 已选择英语 | 组合方式与范围 |
|---|---|
| I / me / my | I是说话者自称作主语，me为受事或介词宾语，my为第一人称领属。中文亲称不因此改登记本名。I配第一人称谓语；my紧接中心名词，不再叠加姓名's或的。倩梅、平儿、茹儿、婉儿的各出现逐次列格，**不是**遇这些字即替I。 |
| Brother Li / you / your | 面对李元时，独立呼语Brother Li与正文you/your分开；祈使句的you可隐含。仅758P1是谈不在场者Brother Li。740P23选“Your mastery of restrictions is remarkable, Brother Li”；844P51“以李兄的资质”为“With your talent, Brother Li”。保真实第二人称领属，不统一变成Brother Li's。 |
| Brother Zhou | 周佚被称、要求被称及1106P48不在场的第三人称均可用此词干。1096P35自责选“Your Brother Zhou is powerless. I can't help you.”；1915P57完整“Zhou Yi—Brother Zhou—forget me”，保重复呼名。 |
| I, your Grandpa Xu / me, your Grandpa Xu | 许立国逞强自称时，主语、宾语有别；同位语后闭合逗号，再接谓语/其余句子，例如“let me, your Grandpa Xu, swallow you”。原“许爷爷我”消费我一次，无你家时不擅添your；他家内语转I/me, Grandpa Xu，保其自指而不制造听者。不是实际祖孙。 |
| I, Little Xu / me, Little Xu / my | 向主子卖乖的自称。忠心/敬仰等名词关系用my loyalty/my admiration构式；如“Little Xu对您的忠心”对应“my loyalty to you”，不把对您错作所有者。1556P36他人叫Little Xu；1956P32是刘金彪内语里的第三人称和想象呼告，两处均不误作许立国自述。948P23源“小徐子”原字不修，英语仍Little Xu。 |
| Grandpa Xu | 1319P8/P28/P29是随从对他的膜拜/威吓，主语仍第三人称。1380P17刘金彪前一处是Grandpa Xu呼语，后一处求对方为you, Grandpa Xu。1380P18“你家许爷爷手里”为your Grandpa Xu's hands，是真领属，不因反对滥加's而删掉。 |
| I, your Lord Xu | 948P26内语“你家许大爷”的粗俗自高称呼；同段“许爷爷我的神通”另以my修饰，不把它错作I主语。Lord是本处狂言语气，不是新客观爵位。 |
| I, Jinbiaozi | 金彪子自夸；“我金彪子”一次消费我。前三段自报刘金彪及道号，完整短句用I am Liu Jinbiao…my/with the cultivation name Jinbiaozi，表达修士取号而不认定现实道教传承。1253P9 Senior Jinbiaozi；1381P8 your words, Fellow Cultivator Jinbiaozi，保许立国称对方的敬意。 |

表中的同位语关闭标点属构式组合，不能把中文旁边已有“我”再译一次；源的/之作领属标记时已经由my/your/'s体现，不保留第二个所有格。I/my的语法适配不是对全段其余词语的英文批准。1154P36“倩梅所在的破天宗”中倩梅仍是她本人，采用第一人称关系从句**to which I belong**置于宗名之后；宗名另由其对象方案承担。本包未选择该宗的英语名字，也不以空括号冒充已定整个宗名。

许立国82段、100个基础表层均有去向。内语另标，包括591P34、795P32、921P49、948的相应内语、1180P46、1318P35/P45、1974P12/P13/P31；718P44是喃喃自语，不擅判完全无声，1992P33是神念传话。没有将内语译成公开宣布。

平儿40段44次中，39段43次仍按当地父子称名/自称处理，另一个未决见R04；675P25平儿她娘为Ping'er's mother，保中文“她”，不校源。周茹51段59次中，自称I/me/my与他人叫Ru'er/little Ru'er分开；389P34两次“I'm a monster”、P36/P43“I'm scared”，不把哭喊写成第三人称童话旁白。390P48完整“Uncle, am I nothing more to you than a body for Sister Wan'er to awaken in?”保被借身体者的质问；345P28“Miss Wan… Miss Ru'er”保叫名改口；1579P23“I'm Zhou Ru… your little Ru'er…”是身份辨认，不能再把系词后的名字也替成I。

144P26婉儿五次自述、393P45三次自述均按第一人称；144末次领属以“the finest formation I have ever made”完成。393P45是李慕婉借周茹身体发声，不因为身体换了就变成周茹的I。其它241条相关婉儿正文、异主排除及标题仍按既有精确记录继承，不能将继承245条记录说成245个正向正文用例。

## R03：补全已证实家族，不重搜全人名

以下均有每次确切span到英语的去向；共享英语不等于略去映射。

| 家族 | 确切范围与决定 |
|---|---|
| 李兄 | 43次/40段；212P29、212P32、880P40三段异主排除725，余40次/37段入李元。排除项保表层读法但不为另一人物作新身份结论。 |
| 倩梅 | 68次/46段。自述逐次I/me/my，熟人呼告Qianmei；1155P61“You have no right to call me Qianmei”是对杨玉的不悦与拒绝亲称，不抹成普通称呼规范。1155P57/P59/P61杨道友均Fellow Cultivator Yang，保疏离。 |
| 宋尊 | 14次/12段均Venerable Song；2045P49后人为a descendant of Venerable Song。其它宋家/祖先关系仍是原话/叙述，不凭尊字归新姓或去掉家族领属。全称Great Heavenly Venerable Song Tian不在短称处添回。 |
| 金彪大仙 | 11次/7段，Great Immortal Jinbiao；1932P55、1933P9是I, your Great Immortal Jinbiao自夸，其余膜拜、口号、引用依各段。不同于金大仙Great Immortal Jin。 |
| 小彪子、小彪 | 小彪子7次/7段选Little Biao；1960P65“Stop calling me Little Biao!”保抗拒。1380P17小彪的求饶选择“I was wrong, truly wrong”，卑屈由语境与反复承载，不冒称又出现正式姓名。 |
| 金彪、金彪小宝贝 | 1992P20两次、P21一次裸金彪为Jinbiao；同段刘金彪不拆。1380P18选my little darling Jinbiao，是许立国猥亵式戏弄而非叙述者温柔。 |
| 金彪子 | 原确切15次/14段继承并适配；1992P20/P21裸金彪从1032“金彪子精确出现”撤出，挂1026称名接口。不能把错误16锚计数继续带下去。 |
| 钟大洪构件笑话 | 1318P6、1349P12完整“Zhong as in Little Zhong, Hong as in Little Hong”。故意无帮助的自我解释仍可笑；不捏造钟/洪的英文词源或改成姓名字义。 |
| 宋叔 | 1128P49、1130P23、1131P18均Uncle Song；前两呼语，后一其宋叔组成his Uncle Song。是熟称，不认证血缘。 |
| 许哥哥/虎立国 | 六段Brother Xu；自夸选择I, your Brother Xu时第一人称一致，569P39完整“Your Grandpa Xu… ahem, your Brother Xu is here!”保爷爷改口。571P55内语，584P52是“若他在”设想的叫喊，不能去条件而变事实。591P34“If you manage it, I'll give up the surname Xu, take Hu, and call myself Hu Liguo!”保条件、改姓和名音；不注册虎立国为已用化名。 |

## R04—R06：有限身份修正

**R04**：1594P35原“平儿”仍写Ping'er工作表层，明确撤出676普通正向绑定。王林父亲向大福说此句的返乡语境与王平昵称指向不协调，留一个局部未决接口给王林包；没有把源改成林儿/铁柱，没有新造王林别名。其余39段不因这一处重开。该未决不是全包中文校勘门槛，也不伪写已解决。

**R05**：1251P1/P3叙述已经具名**Mu Bingmei**；P4由她叫little sister Wan'er；P5“**I am Liu Mei, Wang Ping's mother**”是她后续自我申明。原WANER-111/112及224、226、915、85、676相关“此时木冰眉仍未披露”说明被本段明确替代；不用给P4引语硬添说话者姓名，也不把P5的申明倒灌P4。

**R06**：955的52条g1映射/48段全保原candidate_id并重判去向：1132P27一条为原主历史；1236P19一条兼历史记载与眼前来人的身份归因；其余50条交956/王林的当地借名、称呼、引述、猜测、题名、死讯或假设接口，**不是50条原主活动**。类别由实际段义逐一指定，没有按时间/owner程序划线。1237P8明确“I don't know his name, but I suspect he is Lü Zihao”；1275P33“Who do you think you are, Lü Zihao?”保当面第二人称；1499P41只在原文明说吕子浩/王林同指之处保该关系，不前移。接口保Lü Zihao拼写，955/956不合并，不新增alias，不在本包接受王林完整人物关系。

1144P29的“师叔祖吕子浩”还给出完整名词短语**Lü Zihao, my master's martial uncle**，按吕烟菲的声源展开亲属式师承称谓；其在1132P27追述的是师尊的师叔。这里是她对当下来人的身份归因，不是P确认原主现身，也不把师承关系变成血缘。后接“你们应该有所听闻”时，该名词短语作heard of的宾语，姓名只输出一次。

## 继承、实读与交接限度

原P/C锁及其声明链共127项哈希核验均相符，详`build/input-verification.json`。本P新责任包括对锁稿中280选择和24案例的阅读及上述文学决定；不是第四研究者重读原两万候选。正文实际核读**456个去重段**：所用14份C packet含450个去重正文段，另为既有第九先祖十条映射补读六个不同正文段（八个指明段中两段与packet重复）。本次没有新读独立标题；packet中的无正文标题提示不计为标题阅读。继承的题名结论保原出处，不假称本次复读。

g1的4700候选映射、g2的15418映射及婉儿245条补充记录仍是原任务阅读/映射证据；它们含排除、重复、标题，不能相加声称净用例或本P新读。C的740正文段、6标题及20,363审计行保持C的真实归属。本包i辅助只有产物锁、无输入锁；根曾确认的版本桥继续继承，本P不补造其输入锁。N3的读音残余、十组同拼写人物、现存中文异字、早期短名、寄身声源及披露边界皆沿原有效范围保留。

有界R01—R06生产已交确切英语和去向；1594P35不确定及956/其它词根接口按A留待相应包协调，不宣称已解决或全项目接受。机械核验只证明集合、既定span、指向与继承一致，不代替后继真正独立双语C。最终版本由本job `handoff-locks.json`锁定；冻结后本任务停止。
