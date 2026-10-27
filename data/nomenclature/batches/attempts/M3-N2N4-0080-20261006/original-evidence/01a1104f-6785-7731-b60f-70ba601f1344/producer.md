# M3-N2N4-0080 人物关系包：文学 Producer

## 状态与签署

本稿是本job的完整文学P选择，状态为 **P producer / unaccepted**。它不是正式M3接受，不含正式尾号、候选表行、subject、receipt或占位锁。

真实生产任务ID：01a1104f-6785-7731-b60f-70ba601f1344。身份依据本job stdout.jsonl中的thread.started；没有用owner_task_id或继承环境ID署名。模型：GPT-6 Luna/max。

## 范围与决定

对象总数为280项：

- 275项已锁汉式姓—名：从N3锁定的276项中排除王林NOM-000005。
- 增加5项现行称呼：NOM-000224 婉儿、NOM-000650 眉儿、NOM-001032 金彪子、NOM-001407 金大仙、NOM-001452 宋天大天尊。
- 王林本名与其余13项同owner称呼留在另一个完整关系包；本稿只保留其作为同形/借名/声源边界所需的接口。

逐项选择及英语适配见同目录item-decisions.jsonl，恰为280个不同item_id。275项普通姓名逐项复核当前分姓/名结构后均采用该N3候选拼法；这不是复制N3为权威：本稿重新选择拼写、明确排除字符直译，并记录读音限度、关系披露和全部实际用法的精确映射入口。5项额外称呼各有独立的语义、语域、声音和误联想理由。

## 输入范围、读取依据与实际用法

### 锁定的275姓名选择输入

N3完整命名稿及276行JSONL均按其handoff锁复核，含逐项当前M2姓名结构、selected claim、披露限制、候选拼法、读音残余和active forms。王林NOM-000005未进入本包。

前置用法筛读只实读六个同拼写组：378处、778条item映射；它不代表85,278条早期候选全部已读。其后两个锁定续读按候选频度把275姓名精确拆成互斥的219项与56项：g/job-01为候选使用计数不高于100的临时工作组，g/job-02为高于100的56项。门槛只是工作量分配，不是阅读配额或遗漏许可。

- g/job-01锁定use-map.jsonl共4,700条映射，其中4,498条新读、202条继承已审映射（91个锚点）；报告记录3,780个新锚点。继承范围精确限定在已有同形审读，不重做。
- g/job-02锁定use-map.jsonl有15,418条item—表层候选映射；这些数是候选映射行，不是净称名数。其报告和scope-lock分配56项全量语境阅读；正文新读、标题和继承用例按报告原分类承接。
- 两组scope-lock的item_id集合互斥，合计正好覆盖这275个普通姓名。每行逐item选定的过滤器、映射行数、candidate_id、anchor、span和source surface都在item-decisions.jsonl绑定；不以全局命中数替代逐处去向。
- g/job-01保留了原六个同形簇内精确继承映射和专门例外/短称判断。其余行继续逐项沿锁定map的direct use、self-reference、局部称谓或排除状态走。任何中文“的”都不自动触发英文所有格。
- 全书已读短称按来源语用适配。姓名缩写、关系称谓、头衔、被占据身体中的说话人、某自称和身份未明的同形都沿锚点保留；不把同义句拆成重复案卷。

### 5项active称呼

i/job-01的命名稿和use-map.tsv两项输出锁已复核。该辅助没有输入锁；按根已提供的版本承接，另核其时现行items、name-analysis、forms、来源表及三份语料索引仍是所述版本。本稿只采用根确认的锁定承接，不声称i辅助自行锁过输入或完成M3接受。

- 婉儿：supplemental-local-form-occurrences锁定NOM-000224的242条正文记录，其中241处是李慕婉称名、1处丹房少女同形排除；另3个标题。逐段保留魂/身及说话者信息。NOM-000224的owner只用于定位；同一表层不能把SU-001395-P0060的少女并入。
- 眉儿：4处正文、1个标题，均是师长对柳眉的亲昵称呼。
- 金彪子：15处正文、14个段落，保留为同一整体道号；不拆成姓加名。
- 金大仙：1处正文、1个标题，是群体崇奉场景下的称呼。
- 宋天大天尊：11处正文；SU-002036-P0011的“宋尊”作局部短称Venerable Song。

i辅助use-map的单行记录数只是附件行，不等于实际命中计数。NOM-000224另以锁定的supplemental-local-form-occurrences为主，避免把丹房少女计入李慕婉。

## 英语拼写与N2决定

### 275项汉式姓—名

这275项均按当前M2姓/名结构采用姓在前的普通话汉语拼音：姓与名之间一空格，双音节或多音节名内部连写，不标声调；需要的ü保留。所有名字都保存具体汉字形式，不逐字翻译，不凭同音或文化熟悉感添身份。未有个别专名发音见证的读音残余在逐项记录中保留为不确定；普通标准读音是本P的可复核选择，不伪称人物音读已被证实。

专业拼写依据：

- GB/T 28039—2011《中国人名汉语拼音字母拼写规则》；国家标准页面标示现行。访问日期2026-10-06。支持姓名拼写组织，不证明虚构人物个别读音。
  https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=22334869F6825C2492FC9BC913430EAD
- Library of Congress, Chinese Romanization Table (2011), pp.2–4及元音起始音节消歧规则。访问日期2026-10-06。虚构人物按人名拼写；姓/名分开、多音节名字连写，称谓与姓名分开；只管正字，不认证专名音。
  https://www.loc.gov/catdir/cpso/romanization/chinese-2011.pdf

逐项需要字音判断的只用锁定N3中对应教育部辞书条目及来源限制；适用item在JSONL列出source_refs。词典支持普通话字音或姓氏义项，不证明角色特殊读音、声调、血缘或取名用意。访问日期均为2026-10-06：

- JOB01-REF-MOE-XIE：解，ID 6981，姓义Xie；https://dict.revised.moe.edu.tw/dictView.jsp?ID=6981&la=0&powerMode=0
- JOB01-REF-MOE-QIAN：乾，ID 6488，姓义Qian；https://dict.revised.moe.edu.tw/dictView.jsp?ID=6488&word=%3D%E4%B9%BE
- JOB01-REF-MOE-ZENG：曾，ID 9824，姓义Zeng；https://dict.revised.moe.edu.tw/dictView.jsp?ID=9824&la=0&powerMode=0
- JOB01-REF-MOE-XING：行，ID 4915，候选Xing/Hang差异；https://dict.revised.moe.edu.tw/dictView.jsp?ID=4915&word=%3D%E8%A1%8C
- JOB01-REF-MOE-CHANG：长，ID 7916，候选Chang/Zhang差异；https://dict.revised.moe.edu.tw/dictView.jsp?ID=7916&la=0&powerMode=0
- JOB01-REF-MOE-CHUAN：传，ID 8646，候选Chuan/Zhuan差异；https://dict.revised.moe.edu.tw/dictView.jsp?ID=8646&la=0&powerMode=0
- JOB01-REF-MOE-YI-DIE：佚，ID 2166，候选Yi/Die差异；https://dict.revised.moe.edu.tw/dictView.jsp?ID=2166&la=0&powerMode=0
- JOB01-REF-MOE-QU：曲，ID 6661，声调有异而无调号拼法同为Qu；https://dict.revised.moe.edu.tw/dictView.jsp?ID=6661&la=0&powerMode=0
- JOB01-REF-MOE-QI：奇，ID 5319，候选Qi/Ji差异；https://dict.revised.moe.edu.tw/dictView.jsp?ID=5319&la=0&powerMode=0
- JOB01-REF-MOE-JING：景，ID 11232，候选Jing/Ying差异；https://dict.revised.moe.edu.tw/dictView.jsp?ID=11232&la=0&powerMode=0
- JOB01-REF-MOE-CONG：从/從，ID 9940，候选Cong/Zong按词典义项；https://dict.revised.moe.edu.tw/dictView.jsp?ID=9940&la=0&powerMode=0
- JOB01-REF-MOE-VARIANT-DONG：硐，教育部异体字字典C08731，候选Dong/Tong；https://dict.variants.moe.edu.tw/dictView.jsp?ID=94926&la=0
- JOB01-REF-MOE-XING-CHAR：邢，ID 7251，Xing；https://dict.revised.moe.edu.tw/dictView.jsp?ID=7251&la=0&powerMode=0
- JOB01-REF-MOE-HONG：虹，ID 5291，Hong；https://dict.revised.moe.edu.tw/dictView.jsp?ID=5291&la=0&powerMode=0
- JOB01-REF-MOE-YE：叶/葉，ID 10797，姓名姓氏义Ye；https://dict.revised.moe.edu.tw/dictView.jsp?ID=10797&la=0&powerMode=0
- JOB01-REF-MOE-DUN：沌，ID 2387，Dun；https://dict.revised.moe.edu.tw/dictView.jsp?ID=2387&la=0&powerMode=0
- JOB01-REF-MOE-XING-TONE：兴/興，ID 7246，声调异而无调号拼法同为Xing；https://dict.revised.moe.edu.tw/dictView.jsp?ID=7246&la=0&powerMode=0
- JOB01-REF-MOE-DOU：斗/鬥，IDs 1989/1999；简体字形不说明该人名字源，候选Dou；https://dict.revised.moe.edu.tw/dictView.jsp?ID=1989 和 https://dict.revised.moe.edu.tw/dictView.jsp?ID=1999&la=0&powerMode=0

### 5项额外称呼

- NOM-000224 婉儿 → Wan'er。保留亲密短称，不译婉字。句中“姐姐/妹妹/姑娘”按实际声源表达为Sister Wan'er、Little sister Wan'er、Miss Wan'er；SU-001251身份不明时不补人物名；SU-001395少女不并入。
- NOM-000650 眉儿 → Mei'er。保留师长亲昵称谓，不译成Little Eyebrow。
- NOM-001032 金彪子 → Jinbiaozi。整体道号连写，不拆成Jin Biao Zi，不译“金彪”，不与本名Liu Jinbiao或NOM-001407金大仙同形合并。
- NOM-001407 金大仙 → Great Immortal Jin。Mark Meulenbeld, “Vernacular ‘Fiction’ and Celestial Script: A Daoist Manual for the Use of Water Margin,” Religions 10(9), 518 (2019), p.19, English analytical rendering “Great Immortal of Thunderbolt” for 霹雳大仙. 该文只作大仙词族英语表达类比，不是金大仙整词先例，也不证明此角色真实仙人/道教品阶。
  https://doi.org/10.3390/rel10090518
  https://ira.lib.polyu.edu.hk/bitstream/10397/81666/1/Meulenbeld_Fiction_Celestial_Daoist.pdf
- NOM-001452 宋天大天尊 → Great Heavenly Venerable Song Tian。Journal of Chinese Studies 49 (2009), p.463 uses “Heavenly Venerable Savior from Suffering” for 救苦天尊. This supports one English title vocabulary choice only, not the novel's hierarchy or exact whole title. “宋尊” at SU-002036-P0011 is Venerable Song.
  https://www.cuhk.edu.hk/ics/journal/articles/v49p461.pdf

### 已选M2 claims的限度

这些claim只按现行选择的source与当地用法范围保留；名称仍照拼音/实际称谓，不将文化claim变成名字释义。所有来源访问日期按正式M2记录：

- ZHOR-009278，NOM-001632 李广，Shiji《李将军列传》旧版本定位，2026-10-04：善射共鸣，不等于历史李广本人。
  https://zh.wikisource.org/w/index.php?oldid=1765440&title=%E5%8F%B2%E8%A8%98/%E5%8D%B7109
- ZHOR-012788，NOM-002645 幻无相，CBETA T26.1521卷17，2026-10-04：只支持“无相”佛典义语，不证明人物信仰/身份/隐形术/借典。
  https://raw.githubusercontent.com/cbeta-org/xml-p5/master/T/T26/T26n1521.xml
- ZHOR-012820，NOM-001534 杨森，镖局辞书条，2026-10-04：只支持护送行旅/财物语境；不把杨森与另一杨森合并，也不从礼貌动作推出统一行业礼制。
  https://zdic.net/hans/%E9%95%96%E5%B1%80
- ZHOR-018287，NOM-003326 宋五德，教育部重编国语辞典“五德”条，2026-10-04：列多种旧义作多义提醒；不选命名动机或人物德性。
  https://dict.revised.moe.edu.tw/dictView.jsp?ID=159474&la=0&powerMode=0
- ZHOR-009377，NOM-001407 金大仙，教育部重编国语辞典“大仙”条，2026-10-04：只支持民间崇奉/神仙化敬称，不等正式境界或所有群体成员的真实信念。
  https://dict.revised.moe.edu.tw/dictView.jsp?ID=41394&la=0&powerMode=0
- ZHOR-014340，NOM-001452 宋天大天尊，教育部重编国语辞典“天尊”条，2026-10-04：尊称词义背景，不映射小说内大天尊、跃天尊等层级。
  https://dict.revised.moe.edu.tw/dictView.jsp?ID=53342&la=0&powerMode=0

其余项按已接受M2 disposition使用；不展开未选claims，不因为no-additional-external而声称不存在上游来源。

## 六项文学测试

| 测试 | 本包判断 |
|---|---|
| 语义覆盖 | 汉式姓名作为姓名保留，不把单字可能义项塞进姓名；五个额外称呼依当地词界和语用取舍。 |
| 人物/语用生态位 | 每个item独立；亲称、尊称、道号、职位、别名和同形人物通过锁定item及本地声源区分。 |
| 声音 | 汉名按普通话拼音、无声调字母拼写；Lü与Lu区别保留；有意义多音候选在逐项表中列为不确定，不冒称录音证据。 |
| 英语形态 | 姓与名分界清楚；短称和称谓按原文长度；不把中文“的”自动变英语所有格，不把title并进canonical name。 |
| 场景语域 | 普通本名不自带敬语；昵称亲密度、同门称谓、群体膜拜和自嘲均由具体声源、句法和场景表达。 |
| 误联想 | 拼写相同不证明同人、亲属、历史身份或宗教归属；文化资料只在其锁定claim范围内起作用。 |

## 十组拼音同形：保留分立

相同英文拼写不作为合并证据。每组不同item ID、人物与已读锚照常保留：

| 组 | item与拼写 | P边界 |
|---|---|---|
| C01 | NOM-000525 白薇 / NOM-000856 白巍 → Bai Wei | 不合并。用法稿有一处把NOM-000509误写为白伟；正式当前表明509是王林的青木alias。实际白薇/白巍是525/856。 |
| C02 | NOM-002159 陈欢 / NOM-002608 陈欢 → Chen Huan | 合欢宗始祖与水墨门少主两条人物链分开。 |
| C03 | NOM-002417 宋莹 / NOM-003061 宋英 → Song Ying | 同拼音，不据字形外的人物关系合并。 |
| C04 | NOM-000530 孙云 / NOM-000951 孙芸 → Sun Yun | 孙芸与另一个许芸按留/出阁楼的行动链分开。 |
| C05 | NOM-000106 许木 / NOM-000266 许木 → Xu Mu | 两个独立人物；王林NOM-000005的许木假名及现行alias NOM-000652另行处理。416处王林假名边界不得迁入任一名字人。 |
| C06 | NOM-001534 杨森 / NOM-001554 杨森 → Yang Sen | 镖局护送者与另一修士分开；护送claim只挂前者。 |
| C07 | NOM-001091 于非 / NOM-002415 于非 → Yu Fei | 后一项为杀域界杀侍；较早人物后被王林寄居身体的本地声源/披露按段落处理。不能把寄居者与身体原主人在英语里合并。 |
| C08 | NOM-002063 赵龙 / NOM-003280 赵龙 → Zhao Long | 早期参赛修士与后出长辈人物分开。 |
| C09 | NOM-000972 赵宇 / NOM-003317 赵玉 → Zhao Yu | 名同音，不创建拼写区分或身份推论。 |
| C10 | NOM-001553 周瑾 / NOM-001622 周瑾 → Zhou Jin | 战神与封天狼族长辈分开；NOM-001622局部正文出现“周进”时保留底本字形，不静默校正。 |

## 逐项用法的主要争点

以下决定锁定到相应item行、map candidate ID及锚；所有候选行的source spans在两个locked use-map文件中。规则共享不等于把全书同形字符串合并：

- 周游：普通“周游/游历”假命中排除；SU-000098-P0024的真人名再按item定位。徐徐飞：词组/动作假命中不当徐飞姓名；只在实际人物称名处使用NOM-000625。万幻无相道：术语/专名词界不当幻无相人物；佛教claim不能把术法或其使用者宗教化。
- 许云/许云山、姚云/姚云海：内嵌姓名前缀不另造人。启明：高启明在姓披露前译Qiming；披露后Gao Qiming，不提前补姓。陈研/陈妍、姚长空/姚长东、钱锋/钱昆以及许云山/孙云山都照正文/标题的具体源形走，不改写中文。
- NOM-002064 大师兄：仅两个玄道宗锚属于周朋的同门称呼；其余门派中同形称谓及身份不明处不移交给这个item。
- 黄龙：旧画像人物、恒岳当代人物、相似/化身说法只保留来源在当地明确表达的程度。真人、上仙、掌门等为局部title，不加进Huang Long姓名。
- NOM-001447宋致与NOM-000226李慕婉：魂/体承载的说话人、当前身份和披露点沿局部叙述处理，不合成一个人或提前揭示。
- NOM-000085柳眉的幻眉按实际改称锚适配为Huan Mei；眉儿只在教师的亲昵称呼处为Mei'er。NOM-000224婉儿的丹房少女同形排除，不能和李慕婉混用。
- NOM-001032金彪子与NOM-001407金大仙虽同owner locator、同属刘金彪相关称呼，分别用Jinbiaozi与Great Immortal Jin；后者的发话群体和信念状态不能移给前者。
- NOM-001452全称用Great Heavenly Venerable Song Tian；局部宋尊用Venerable Song。不得据英文title建立天尊阶梯。
- 局部关系词不并入姓名：王平的平儿→Ping'er，保留父子声源、温情及后期揭示顺序；胡娟的娟儿→Juan'er；周茹的茹儿/小茹儿→Ru'er。三者不是同一昵称词族或姓名。
- 许立国的许爷爷/小许子/小徐子/许大爷在82个锁定源段中是他的夸张自称/对主子的服从语气，按句子作Grandpa Xu、your Grandpa Xu、Little Xu等；不是亲属、正式名或许木。许/徐仍按本底表层记。现行许木alias属于王林包，许立国亦不并入许木两位同名人物。
- 周大哥在SU-000674/676的村落语境不能自动接到周佚；周佚明确要求这样称呼后，在其本人局部关系锚用Brother Zhou。李兄在SU-000844的五处局部语境称李元，用Brother Li；其他李姓“李兄”按各自当地点，不因词形强并。王道友在明确指王林的地址句可用Fellow cultivator Wang；这只是声源受限的称呼，不是王林新alias、不预判全书所有“王道友”。
- 赵某、汪某、吕某、于某、石某、藤某、孙某等说话人自称在英文中用第一人称，不把“某”拼进姓名；石方占郭邢佚身体时尤其保持说话人/身体界线。
- N3中的普通surname-only/given-only、称谓、短称和registered forms按item-decisions里current_forms、local_use_overrides及g/job-01 local-short-form锁定行全部绑定；没有词界证据的表层不造新form。

## 30条旧note的当前结构核对

N3/用法旧note中仍有“姓名/整体结构未定”措辞的30项，已逐项对照当前有效M2 name-analysis reviewed行；姓/名分界一致，所以不重开中文研究：NOM-002294、002436、002437、002485、002486、002505、002510、002554、002603、002605、002607、002608、002609、002610、002619、002784、002793、002801、002805、002807、002809、002814、002820、002827、002844、002848、002855、002862、002866、002867。

## 中文状态、接口与边界

本P没有提出中文修订请求。现有局部底本差异已经在当前接受状态中，P只将它们转成实际英语表层、称呼、指向和披露边界。马良NOM-000192、吕子浩NOM-000955、许木两名NOM-000106/000266及王林相关NOM-000005/NOM-000652只保留各自锁定本地证据；不以owner检索将整书同形用法串为一个人。owner列只定位，不作身份论证。

不使用既有《仙逆》英语版、平台目录、衍生词表或历史译名作来源。没有改底本、patch、正式表、旧锁、receipt或其他job文件，也没有生成正式N尾号/subject。
