# 文化概念206项完整文学P（工作稿）

生产任务：01a1158f-57ac-7d40-b917-5c81934d05a6，身份取本job stdout.jsonl首条thread.started。仅生产，不代签反审或裁定；未冻结、未accepted。

范围：当前items.tsv中kind=cultural-concept且research_status不为deprecated的206项，含受控forms、真实短称、省称、标题及副文本。输入锁见input-locks.json，限定条目及来源入口见scope-inputs.json。B571定本、4D6960段落、D82B M2及F0CA中文projection为本次消费版本；另案中文修订尚未安装。宿主提供的现行执行入口已读，不重新展开其历史。

继承：M2已接受中文词界、书内义、外源适用边界及实际来源；旧英语表仅为N2导航，须按真实接触层级核使用。旧M3 superseded稿不当全量N4完成证据。literal-navigation.json只是逐项字符串阅读入口，不声称真实命中数或完成数。

阅读与判断进度：已读根AGENTS、现行M3工作流、schema，以及206项清单、输入结构；尚未开始宣称任何项完成N2–N4。下一步按自然词族读取本项现行中文证据及全书用法。read_scope.py只导航原文与范围，不作文学裁定、不生成正式表或receipt。

## 当前判断

### 核心力能词族（13项在读，未完成）

已读49灵气、144阴寒之气、296怨气、401仙界之气、411天地之力、422仙气、448仙力、461妖气、536魔气、538妖力、595元气、614元力、2306仙元的当前screen/selected/local/旧N2；本组无登记forms。主query `灵气|阴寒之气|怨气|仙界之气|仙气|仙力|妖气|魔气|妖力|元气|元力|天地之力|仙元` 共3803段，已完整展示/同版复用0—392，下一393；尚未完成任何本组项。复用确已全读regex及原序号见use-decisions。

工作主选spiritual qi／chilling yin qi／resentment（具象qi of resentment）／qi of the Immortal Realm／power of heaven and earth／immortal qi／immortal power／yao qi／devil qi／yao power／original qi（精力义vitality）／primal power／immortal essence。N2 Original Breath专业对应已读Golden Elixir刘一明英译节录，不将本书意境融气硬认同传统功序；qi保小说多物态而breath只用吐口量词a breath of spiritual qi。元力primal power与元气original qi、第三步Origin词域分开，仙元具体主选仍须读融合/独有机制后确认。

0—392初步具体判断：灵气不仅外部能量，017—137体内积存/吐出祭器/外显紫龙诸例及162鼎灵转绿气均写spiritual qi，不能因items防合灵力句强改源词为power。143P38灵液气由金丹吸收迸灵力支持可区分，而其它地方不强制定律。024梦境“无灵气”是王林当时推测，025P24已见光体隐灵气，264土属性后有气是后进程，不据后句改前猜。072阴寒吸收与灵气“一样”紧接效率/冷暖不同，为可吐纳过程类比，不两项合一；080P60尸阴气与王林灵力看似相仿实异。125雾中既称阴寒之气又称阴寒灵力，译根相近而不新发明储能转换。167许立国怨气、211门众怨气、230王林积怨为resentment；230人头怨气影响四周可**a miasma of resentment**，保早期显形而不倒灌初锚。212修魔海元气大伤是collective strength severely weakened排595技术义。116天地力是孙有财据传闻误判王林；272每人悟道不同展天地力，保解释不将天地力立同名术。272P20眼似婴儿灵气为**a faint lively brightness**优先普通气质，非婴儿已修能量。253老者谈401、278雨鼎成一缕/护送是实际物态变化；不擅与422中文对象合并。

同形“道”两owner须保留既有区分，不按字面合并。修炼机制、普通动作、衣色、叙述章题、角色格言不能因kind相同而统一宗教化。英语专业来源须分整词证据、构件支持及本稿分析性译法；旧表的attested标签不自动认可。

### 已读自然批：心性与开篇概念（其余高频词仍在读）

本次实读：items数组0—5全部现行notes、所有supported中文主张及旧N2定位；首次长JSON输出曾截断，已用紧凑字段重读补全。screening中NOM-000008明确仅选ZHOR-007257；同类现行补充优先于旧泛论。程序字符串命中并不证明完成。

NOM-000020 修心：主选 **cultivation of the heart**；动作 **cultivate the heart**。这是文学性分析对应，非宣称学术词书已有这一整词固定英译。心兼情感、认知与持守；heart-mind是有用的研究释义，但高频正文不必每次用连字符复合制造学术语气。inner cultivation丢掉“心”的复现，暂不选；purifying the heart把小说开放的心性磨炼误收成纯洁化，也不选。

六测试：语义保心性而不作心脏；生态位为历程/反思，不作招式；声音以cultivation／heart的长短落差承住简介抽象层，动词式便于对白；形态可用cultivate/cultivating、his cultivation of the heart；语域温实、可让王林自己的比较保个人判断；误联想不引入禅宗顿悟、忏悔或现代心理疗法机制。

N4已完整读“修心”全部4命中及必要前后段：PT-000001-P0010为副文本，用cultivation of the heart（原引号保留）；SU-001935-P0025为王林比较自己与刘金彪的道路，用cultivating the heart，保“实际上”及两人共同性，不替旁白宣布所有道路本质；SU-001939-P0053以所悟支持骗过池水查验，用his insight into cultivating the heart，不将骗道统称修心术。SU-000366-P0041“修心之晶”是整个器物表层内构件，排除为独立修心用法，保源修状态，不改字、不给器物定名。此项词形N4有3真实命中、1构件排除；尚须随全包其他词族阅读复核可能的相关省称，不能拿这一局部完成代表206项已毕。

同批实际读到PT-000001-P0004、P0005、P0007，SU-000294-P0041、SU-001471-P0024；暂定道→Dao，修道→cultivation of the Dao，修仙→cultivation toward immortality；修真日常总称可简为cultivation，但PT追问和SU1471四路并列须显出“真”。这些只为继续N4的设计方向，未完成项不冻结。SU1471对仙/真/道/魂四路有明确角色解释，不能据开篇的并列便永久抹去差别，也不能将后文四路分类倒灌开篇。

未读位置：206项除上述局部“修心”外，全量N4尚未完成；items数组6—19长输出有局部截断，需补读6—11，不称该段全读。下一批以具体现成中文selected及词族用法继续。

### 已读自然批：散功／炉鼎／修罗

items数组6—11已补读无截断，至19的中文主张与N2入口已经实际显示读完。原文以`炉鼎|散功|修罗`从0到94完整展示，共94去重段/题；序号为read_scope.py这一固定query的零起点序号，原锚可复现。另读SU266-P20—22、P45—47、269-P35—37、578-P20—22、1412-P37—39、1545-P48—50以确定声源和语法。完整回代决定见use-decisions.md。

**NOM-000062 散功**：主选 **dissipation of cultivation**，主动动作 **dissipate one's cultivation**。否定、计划、传授可能性照句法保留，不从词表生成已发生的结果；创伤分支用 **one's cultivation is dissipating**。中文items把散功限定“必须主动”，但SU266-P21/P46/P47明确描述伤重、修为混乱及加速散功；该限制若套全书会把非自主衰散错译成主动废功。最小局部处理是保首章主动义，同时在N4承接伤重衰散义，提交独立C及根A处理这条中文限制，暂不改M2或源字。这不是新增宗教来源问题。

N2是本书动宾机制的语义仿译，未声称散功是内丹辞典里某个固定英文步骤；abandon cultivation像停止学习，discard one's powers过于瞬时、主动，均不足覆盖SU266。六测试：dissipation保渐散及耗失；生态位是修为消散过程，标题同词；三重音长词用于标题可接受，正文用动词减负；dissipate/dissipating/dissipation屈折自然；语域克制技术性；不引入游戏reset、Christian mortification或特定道教功序。SU2046只是分神痛苦的比喻，仍用like dissipating one's cultivation，不说已经散功。

**NOM-000140 炉鼎**：主选 **human crucible**，已明确人身/使用者后可短称 **crucible**；副文本标题 **Human Crucibles**（章内涉及多个承载者，复数可成立；不是改中文条目）。crucible保炼化容器之物化隐喻；cultivation vessel易读却稀释炼化，sex vessel把男性夺基、寄身与道心利用错误性化，不选。ordinary cauldron留器物实义，不在NOM140提升为活人概念。

N2构件证据见n2-sources.md Golden Elixir对炼化crucible及器具隐喻的说明；**human crucible整个组合为本稿文学新造**，绝非主张传统内丹认可小说以他人为炉鼎。六测试：语义跨血肉夺基、寄身、采补、道心/本源利用；生态位为被物化的人，容器隐喻须持续；human CRU-ci-ble可读，与炉碎意象有回声；可复数human crucibles、crucible's，不造crucible-cultivator；语域冷酷，保人物偏见而不替他们洗白；crucible也可指磨炼场，必须用human/施用搭配防止误读为本人自我锻炼。SU578婉儿和SU1545清水不是性对象；前者为王林自责的反事实，后者是王林推断，分别保would/if与as though/like及人物声源。不得把侍妾或双修“伙伴”当作中性替代，亦不把每处尚未实现的威胁翻成已遭采补。

61字面命中中SU128-P44及SU1412-P38为真实炼丹/天皇炉器物，排出NOM140人身义，后者可疑语法保源不补“内”字。其余59处含章题、人身利用、误认、讥讽、否定、设想和比喻；共性及例外均有英语规则。

**NOM-000122 修罗**：术语主选 **asura**（作为文化构件，不凭字面新增本书种族）。修罗地狱的场景比喻用 **a hell of carnage**，修罗战场用 **a battlefield of carnage**；阴风比况用 **a chill wind from a hell of carnage**。这些是语境修辞实现，不把现场宣告为六道某一实体地点。显式魂、道、具名术法的修罗成分保 **asura**，如 **an asura soul**；不是给其它kind整名接受。选择分用而非全处替成demon，因asura有战斗文化来源而此书场景多为杀境比拟。六测试：保惨烈与战斗，不添生物/佛教惩罚机制；生态位依显式术构件和场景修辞分开；asura三音节足辨，carnage在怖景重落；复数asuras仅真有多个所指时；语域随阴森威吓/叙述；不用demigod消解杀意或导入希腊神谱。N2须以84000可核条目补齐，旧表Asura→Chan泛网页和warring demigod→BDK泛词汇不作为精确整词见证。

下一未读位置：全包其余原文未读；上述三词literal query已全读，但尚须查实际短称/省称接口。未冻结。

### 已读自然批：觉悟语汇、譬喻与依恋

现行selected中文已逐项读：482/526/553/923/1073/1255/2251/3053/3055/3354/3357。原文两query完整读56与35段，重叠不重复计阅读；后者补缘起、性空、真空、妙有、襦慕短形/竞争形。具体映射见use-decisions.md；也补1600-P12—14/P33—35/P42—52/P54—56、1603-P69—72、1637-P39—48中指定邻段，以及1190-P15—17、1510-P15—17、386-P37—39、397-P61—63、709-P27—29、1622-P27—29。

|对象|主选与实际分用|N2/N3取舍及具体六测试|
|---|---|---|
|NOM-000482 孺慕|childlike devotion|M2辞书情感义足供普通英语分析对应，旧HKBU并非英语固定词见证；filial affection容易误定父子。childlike表类比，devotion保敬爱；感情生态而非身份称号；三重音自然，作mass noun；用in his gaze，不造修炼形容词；亲柔语域，不性化、不把弱冠少年写成儿童。|
|NOM-000553 濡慕|affectionate reverence|两处欧阳华望画/谈黄龙，affectionate使reverence不只畏服；不用filial指定血亲，不改濡字。普通情感分析对应，无须伪造专业词条；重音落affectionate/reverence适合叙述，mass noun，his reverence deepened；不宗教化膜拜、不将敬慕当恋情。|
|NOM-000526 菩提|bodhi；唯一构式bodhi tree|84000现见bodhi/awakening英语对照，只支持词素；五命中均树名构件。直接保音是已成英语佛教借词，不是逃避背景；awakened tree会造树已觉醒能力。两音节bodhi易读，与tree搭配可复数但本书单树；庄严而不强造专名大写；不认证植物种属、药效或助悟神通。|
|NOM-000923 涅槃|renewal；N4三支：phoenix-like rebirth／transformative renewal／nirvana-power explanation|主选renewal是本书变用中心，非佛学术语对译。84000的nirvana止息轮回义与小说再造不等；SU1074用rebirth既受凤凰比喻约束，非说传统涅槃=再生。1190毁其涅槃用destroy his renewal，保对方威胁与未明机制；1381刘金彪用renewal/reborn，保自我标榜；1510显式涅力释名需“Nie power—the power of nirvana, endlessly renewing itself”，源文自行改义，不能为合经典而删“生生不息”。renewal与nirvana按源语分支，不能无条件互换。声音轻而可动词renew，技术说明nirvana显文化根；不译resurrection成已死复活或固定新增境界。|
|NOM-001073 彼岸|the Other Shore|保岸喻，与this shore/世间有对举潜能；Heaven/paradise强加宗教乐土，拒；far shore像实景，保other较稳。作为召声自命和后文复指大写，但命名大写不证明存在。三音节短促适合诱引反复，singular可the call of the Other Shore；保“入我”、许诺语气和王林疑问。N2旧84000条的题名/链接本次显不相合，暂不采用旧精确定位；直译为本稿语义方案，待可核英语语境补证。|
|NOM-001255 红尘|the red dust of the mortal world；复指the world's red dust|DDM有red dust文化用法；纯mortal world会丢夕阳与尘的诗性复照。首次仅局部解释性复合，后处保持视觉/俗世双关，不将红尘变实体尘沙术。red/dust两重音利诗行，mass noun与world's搭配；语域诗性，可比隐居/担当，不认证某宗派立场。|
|NOM-002251 无量劫|the Boundless Ordeal；格言中boundless ordeals依复数泛指判断|专名天劫取Ordeal与境界包Void Ordeal的劫根接口；不采用Immeasurable Kalpa把灾变写时间单位。无量无界的响度由BOUND-less OR-deal承住，singular专名/泛称复数均自然；技术劫罚与铭文谶语分声源。N2传统时间kalpa为反例控制，不证明小说劫长；一量劫另按一个劫期，不能由本项译成“一个Boundless Ordeal”而抹量时用法。妖宗长老说传闻与天道齐平不升客观定律；末尾劫经仅构件接口。|
|NOM-003053 缘起性空|dependent arising and emptiness；格言式Arising through conditions, empty of inherent nature|N2用SEP §4的dependent arising/emptiness of intrinsic nature为专业构件边界；完整格言为本稿分析性句式，不声称学术标准整句。避免nihilism/vacuum，也不把王林“消失—并非结束而成空”的自释改成教科书。长短两节并列承中文双论；可名词式/分词式变形；哲思语域允许略长，不添加某宗学名。标题缘起空亦保两端；相关缘起缘灭可arising and passing through conditions，不全并成本项实体。|
|NOM-003055 真空妙有|true emptiness and wondrous existence|CTTB机构英译讲解有确切构件搭配，属其宗教解说传统，非本书来源认证。true vacuum错误物理化；miraculous being把有实体神化；wondrous existence避免单一神体。语义空/有并存不消矛盾，生态位王林醒梦自悟，节奏双平衡；两个mass noun无复数，沉静哲思语域。只全词1处，5处普通真空均排除。|
|NOM-003354 衣钵|legacy；授受构式inherit/carry on one's legacy|M2已接受师传技艺转义；robe and bowl会凭空添仪式，mantle易成职权移交。legacy保思想技艺遗产且可与memories并列；普通传承生态，短而可his legacy/heir to his legacy；庄重非礼仪专名，保传闻/条件/想收徒/似要传承而不宣告已授。|
|NOM-003357 灵台|the seat of the mind；清明语境a clear mind|M2心神领域而无器官，seat保可守/占据的空间转喻；Spirit Terrace字面奇观易误实体建筑，brain/third eye属无证医学改写。可have a clear mind/occupy the seat of his mind；五音节名组用于具象侵占、短mind用于精神清明；修炼语域可承黑气黄芒但不与识海实体无条件合并。|

新短形：SU1600章题“缘起空”，P13/34/35“缘起”，P44“性空”，P55“缘起凝聚，散落性空”均纳入3053用法；1622-P28缘起缘灭是相关两端比拟，不冒独立正式form已登记。SU709“襦慕之情”已查为NOM703 ordinary-noun、源未决，本包仅排除与482/553合并，不给703定名或修字。

跨包接口已只读真实锁P：力量原P对修罗极力为Asura Extreme Power，与本包asura构件相容；源涅力为NOM1216 other，本包不接受其整体。0079界面中空涅为Void-Nie Realm、空灵Void Spirit Realm、空劫Void Ordeal，故不把涅槃直接折成空涅境。此前宽关键词接口输出有截断，未作为整份已读；已用精确词名补读上述实际选择。仍须锁最终实际消费路径。

尚未完成：高频词族、其余对象及全书省略回代；不将这些已读局部冒成全包N4。

### 已读自然批：誓言、礼仪、法令及语言

19项现行中文selected及边界已读；首次metadata中央截断的2569/2587已补读。对应19词合并query133段全部显示并实读；另检血之誓言/心魔誓/古神语言/古神文字/太古之约/封号大典得到2段，补到血之誓言与太古之约章题。166-P82—84、594-P40—42、636-P6—8、959-P17—19、1305-P19—21、1498-P25—27、1683-P4—6及2001题下有关师恩/跪拜邻文作补读。

共享六测试用于下表普通语义组合：语义各留主语/对象/媒介而不添历史具体仪节；生态位按动作、命令、风俗、语言类别分明；短英语头词oath/rite/edict/script与修饰词重音清楚；动作可动词化、令与誓可计数，language不可误作每次一句就换新语言；礼仪庄重、发令威压、对白私情各守原语域；不引入教会圣约、现代法院合法性或角色亲缘实证。各行另列真实差异及不选路线。N2中348/511的sacrifice/rite由UNESCO祭天英文资料提供构件实践证据；其它多为本书机制/普通语言的分析对应，M2选源不等整名有专业英语先例，不虚造外源整名或源数。

|对象|主选及具体取舍|
|---|---|
|NOM-000348 祭天|sacrifice to Heaven；动词offer sacrifice to Heaven。保天的祭献对象，不写God；炼丹仿礼、联盟授晶和尸阴血祭各为小说改用；祭天香仅香名构件。|
|NOM-000351 血祭|blood sacrifice。blood rite较婉化而丢祭献，拒。六炼丹师、兽牲、册封仪礼用小写动作；炼魂峰具名末术用Blood Sacrifice并归该术名接口；古神之血祭炼为“以血”＋“祭炼”切分，不算血祭复现。|
|NOM-000511 祭祀|sacrificial rites；谓语perform sacrificial rites / make an offering / offer。不统一ancestral worship：对象有古妖、雷霆、魂剑等且并非均祖先。绿魔人物“祭祀”是职衔，全部排除本行为owner；636祭祀令牌、1103祭祀法宝、1782炼星祭祀是施献/炼器宽用，以offer或consecrate按受事，不能添现实祭司。|
|NOM-001049 师尊如父|A Master Is Like a Father。1255对白用You are like a father to me（师尊称呼可另加Master）；2001标题保一般命题形式而章内为王林/玄罗师恩，不局限李倩梅一人；不可因为首锚私情把后章题误排除。father比as a father自然有比较，绝非生父认定。|
|NOM-001567 心魔之誓|Inner-Demon Oath。心魔为内在障碍文化构件，inner demon在这里被誓仪调用；誓名和血魔炎交换关联由小说给，不许据英语名补违誓即死。Heart-Devil Oath像解剖怪物，拒；oath比vow更合向对方作信用保证。|
|NOM-001702 古神语|the tongue of the Ancient Gods。一处王林辨认散魔所说语言；名称不认证说话者古神族籍。|
|NOM-002429 古神之语|the tongue of the Ancient Gods；短the ancient tongue只在当地明确古神时使用。1702/2429保两个既有owner不正式合并。口念数个词用words in the tongue of the Ancient Gods，701-P59符文用a written sign in the tongue of the Ancient Gods，不因语字禁止该处可见书写，也不据其图样虚造字母表。|
|NOM-001820 禁斗令|edict banning combat；短the ban。禁飞并不自动纳入令，禁斗仅藤家城。peace decree像全面和平条约，拒。|
|NOM-002434 投名状|proof of allegiance。杀人入伙传统为M2背景，小说以功求生/庇护；这里没有纸状，credential像文书而pledge容易抹功绩证明。名词不可数可a tangible proof of allegiance；章题Proof of Allegiance。保王林自己对功劳保障的判断。|
|NOM-002569 太古约定|the ancient pact。古时约定而非太古星辰地域令；pact比covenant较少圣经机制，仍可bind/release/dissolve。新短题太古之约用同词，解题Dissolving the Ancient Pact。|
|NOM-002587 非我族类，其心必异|Those outside our kind must harbor different hearts。保必的偏断和心的意向隐喻；“must”属被引格言，不是译者背书。outlanders换成地域敌意而消族类，拒。只有1255P41嵌套转述，不造作者箴言。|
|NOM-002678 强者为尊|the strong hold sway；题名The Strong Hold Sway。四个实词节奏紧，strength is justice/Might Makes Right会把支配偷换正当，拒；471明确否定以实力定辈分须保there was no such rule here。其它旁白/人物总结各守原声源，不声称全书没有例外。|
|NOM-002679 血誓|blood oath；血之誓言同构式。保1275誓被毁和受创、1977含本人气息可混淆侦测，不借传统盟血证明跨世界绝对有效。|
|NOM-002717 本源誓言|Origin Oath；swear an oath on one's Origin。Origin为本源本包待全读整合词根；本次选定而非正式通过。仅提出的条件，不写已宣誓，不能把忘心果效果和誓约机制并为一个法术。|
|NOM-002939 封号之典|title-investiture ceremony。ceremony是事件、investiture非欧洲贵族制度认证；Zhuque称号继任而非一般授级，拒coronation（无加冕）。英音较长但只有一处正式邀请。|
|NOM-002983 成年挑战|coming-of-age challenge。文化分析性类比不是照某现实族群成人礼；trial会模糊挑战对手，challenge合罗尘接受。答允/事后赠礼分开，不在邀战句预写已成年。|
|NOM-003199 太古追杀令|Death Warrant of the Primordial Stars。太古此处地域而非古时候；warrant只表现追缉命令，不赋现代司法合法性，追杀明确死而非mere arrest。Primordial Stars为本稿按本书地域字面提出的接口词根，须跨包整合，不能机械改为ancient pact的年代修饰。|
|NOM-003201 古之文字|the script of the Ancients。script是书写系统，language会并掉古神口语/古三族文字差别；14/29与地图标记只是它书写内容，不造语言语法。|
|NOM-003215 封界令|Realm-Sealing Edict。封界是冒用的上位权威及统御范围，不译Seal the Realm!当新封锁动作；edict保发令口吻而授权真假靠声源，不能将王林奸细指控事实化。界/封尊接口后续与称号包整合但本稿主选明确。|

已见中文最低义需局部延展：348首段炼丹仿礼不能排除后来联盟祭天；1049不只李倩梅私情，还有2001章题；511行为/祭祀职衔必须分流。均以实际用例说明影响，不动中文表、不重开背景。

### 已读自然批：数序宇宙构件、五灵及人造经脉

本批20项中文selected已读，中央曾截断的2055/2148/2149已补足。`九宫八卦|九宫|八卦|六合|四象|三才|两仪|真阳|五行之灵|先天五灵|五行土灵体|五行全灵|先天伪五灵之体|五灵体|单一水灵根|水属性|雪经脉|血经脉|体障|冰雪寒气|无根水`完整147段；补`雪脉|血脉经|血色.{0,4}经脉|先天五灵之体|五灵|单灵根|六和`完整16段。另读207-P58—62、258-P56—60、262-P1—3、265-P39—41/P51—53、267-P20—24、953-P8—10、1290-P24—28、1292-P23—25/P41—43、1721-P7—9/P43—45。实际对应见use-decisions。

N2：SEP/Pregadio《Religious Daoism》2017固定版§4.4已读，five agents/phases、eight trigrams是英语专业对应；不据该文把小说五行全都解释成原始一气的状态。本书物质属性、可吞食的灵和攻击构件拟采用**Five Elements**这一文学对应，完整五行531段尚未读完，届时检验词根；当前相关20项已给明确方案。数序组英名为Nine Palaces、Eight Trigrams、Six Directions、Four Images、Three Powers、Two Modes，保九八六四三二数序及源文自释；不是把1292小说扩展改成《系辞》的固定生成谱。Three Powers检索到CTP《说卦》Legge式旧译段，但打开失败，只作待核线索，不用网页另有AI英译文本充学术见证。Nine Palaces已有学术检索线索但未读正文，暂列分析性文学仿译；未借上丹田九宫的另一义项认证这里的九陨石阵。

共享六测试：数名保数目和文内层序；专名仅用于具现天劫阶段，装饰/方位用小写；Nine PALaces / Eight TRIgrams / Six DIRECtions等口念节奏能承“无量”迭句，名组可与seal/wheel/light等中心词结合；抽象宇宙象征与血穴、陨石显形分层，不把数词后都加formation；法术宣告庄严、人物推測须保might/perhaps；避塔罗、星座黄道、基督三位一体和现实医学器官。体质组以constitution、灵物以spirit、经脉以channel分别标生态位；不把具象灵、人体资质和炼制管道并作元素身体。以下各行补实际取舍。

|对象|主选、分用和具体边界|
|---|---|
|NOM-000578 八卦|Eight Trigrams；装饰/城市布局the eight trigrams。SU199闲谈“八卦”用gossip，排出宇宙词义；967明确装饰而非阵法；553八卦方位不得无凭标每城具体卦位。1290—93从卦符到法轮用trigram signs / the wheel of the Eight Trigrams，不能整段只叫eight symbols而丢专业卦象；六十四、一百二十八“挂”保源字状态，译figures按形象与数目，不说标准六十四卦还有经典一百二十八卦。|
|NOM-000857 真阳|true yang。948真阳之火the fire of true yang；953红霞是白巍回顾自述，保called true yang及if calculated。real sun会实物太阳化；yang保与阴阳系统关系，不自动添精液、性修炼或修成纯阳。|
|NOM-001074 九宫八卦|the Nine Palaces and Eight Trigrams；章题Nine Palaces and Eight Trigrams。两阶段后联合起效，用and不造Nine-Palace Eight-Trigram Formation作为单一固有阵；1293概括体内整体仍保两个名字并“其余诸劫”。|
|NOM-001767 五行之灵|spirits of the Five Elements；已知五个时the five elemental spirits；先天五灵the five innate elemental spirits。五名女子相貌不等红蝶分身；258P57明说并非分身，P58从王林视觉又称分身，后处可five likenesses保所见而不取消前句。264珠内五光团是王林可能/将来联想，不宣告同一五灵；378金木等五灵为元素成分，不与红蝶个体合并；262“五灵”短称同归。|
|NOM-001790 体障|bodily absorption barrier；复指the barrier。自拟技术名保服丹后灵力自动逸散与持续性；drug tolerance仅类比、不是可自行消退的药理诊断；解障丹并未真正去障，帮助吸收不可译cure。五音节偏长只首次全称，四处复指清楚。|
|NOM-001886 雪经脉|snow channels。经脉词根在这批为人工通道的分析译法，非WHO人体经脉整名；snow meridians易暗示固定人体穴位，channels更合冰雕内可游走/碰撞的线状物。数量9/49/81/上百均照源，inactive channels保未启者，不把上百修正成九九。|
|NOM-001887 血经脉|blood channels；新短形血色经脉blood-red channels。blood vessels会错成循血管，拒。267用鲜血与生死意境改雪经脉，后301木偶可另带岁月意境，不硬锁每件只能生死；不会把王林修炼成冰雪诀。|
|NOM-002031 单一水灵根|a pure water spiritual root；当地已知water可the single-element root。pure说明仅一元素而非道德/血统纯洁，single water root容易读成只有一条根；41单灵根同指两人各自资质，不专名合并人物。七明词/一同段短称全读。灵根本项整体root保小说资质隐喻，不当植物或单个实体器官。|
|NOM-002055 水属性|water affinity；材料/丹药water-aspected，珠的类别the water aspect。affinity在人/灵根自然，water property像普通物理性质；珠水属性圆满the water aspect reaches completion，不能说已学水术或水元素用尽。197选择/判断及198炼丹需要各保原声源。|
|NOM-002148 先天伪五灵之体|an innate, incomplete Five-Spirit Constitution。false five spirits误作冒牌守灵，pseudo作为技术前缀过医学；incomplete保卜算所言未圆满，不否认她真实禀赋。仅262P4：师傅推算，渡一劫后可能转真，不写已成。|
|NOM-002149 五灵体|Five-Spirit Constitution；299先天五灵之体an innate Five-Spirit Constitution。保前者262 truly attained条件；299老头选人用简称而没带伪，不凭后出省略断言她已渡劫。constitution不把体质与外部五灵同物化；大小写仅术语，非独立种族。|
|NOM-002157 冰雪寒气|the cold qi of ice and snow。不是单纯cold air：源明说伴随天地灵气吸收并改体；不与灵气同义、不认真实温度疗法，qi是一音节承载物。其元婴化冰雪巨人须按源条件，不能所有修士吸一口就能变身。|
|NOM-002162 无根水|rootless water；必要当地复指rain。268墨智指水洼谈降雨/流通/死水，首用可rain—rootless water；不因辞典附义“不落地”而禁止水已在洼中。两个相反条件句today/another day并生死比喻，无根不写成经过净化的ritual water。|
|NOM-002772 五行土灵体|an earth-spirit form of the Five Elements。这里指大地之灵成形提升，不用Hongdie的Constitution；第三步与数万年、说不定全保，不为formation当前强度背书。|
|NOM-002776 五行全灵|all the elemental spirits。全指全套，不造All-Spirit一个超灵；只有纳多猜王林企图，他有火源而想其余四源的私语亦是未来条件，不能译成has mastered all five spirits。|
|NOM-003223 九宫|Nine Palaces；九宫之星/陨石the Nine Palace meteors。palaces保文化方位构形与阵中名位，不添加实体建筑；1290初呈planets随后解为炼化陨石，译法也保这次说明，不从第一句预露全解。九颗入血穴而末宫胸前由本书给，非内丹头脑九宫。1292P9八卦九星既有称呼，不静默改回九宫；指代由当地九陨石解释。|
|NOM-003225 六合|Six Directions；宇宙周遍the six directions / all directions。1291自释up, down, east, west, south, north照列；具象龟甲the shells of the Six Directions不是六只龟。310天地六合派属组织整名排除；1292六和为当地指同阶段的异字，不改源。|
|NOM-003227 四象|Four Images。1292随即四灵兽具现，保images可实体显形；Four Symbols可以但在上一层全是signs时更易混，选Images配兽形；不声称《系辞》四象普遍等同四兽。青龙/朱雀等整名依相邻包，不自行接受。|
|NOM-003229 三才|Three Powers。powers保天/地/人三构成而非talents天赋；1292源明定天日/地月/人星，需随句全保，第三规则王林未见且非初末，不能补成某经典规则。三才剑阵及三才剑、三才阵法只构件接口，不另获本包接受。|
|NOM-003231 两仪|Two Modes；当地解释yin and yang / life and death / cause and effect。two instruments误实体两器；dual principles会丢明确数字二与九到二序列，选Modes。1292生成四象→九宫照小说，1293太极图居中带动诸层是太极图作用，不把Two Modes当两种全新境界。|

新的具体中文接口：五行之灵源连续两段先否认分身后从观察称分身；保叙述视角差，不补源字。无根水当前selected已纠正旧“绝不能接地”限定，本文按M2实际裁限继承。其余高频五行、阴阳、灵根尚待完整阅读，不以本批替代。

### 已读自然批：小说道路、传承解释、声中传念及比喻门槛

本批21项selected中文完整读；主query61段、潮汐/隔膜等补query210段（92—117截断后已重显补齐）、传道补20段、仆魂/日月轮回补18段全部实读。各query及分流见use-decisions.md。邻文完整读269-P57—60、462-P18—20、577-P1—28和指定前后句、739-P1—67、740-P1—23、1008-P54—66、1103-P31—34、1152-P35—54、1170-P8—24、1307-P24—37、1716-P26—54、1717-P8—13、1718-P50—52、1722-P43—52、1723-P1—12/P49—51。为定位1170显形而误取1171-P1—18及1172-P1只属额外阅读，不计本批命名证据。

共享N2边界：古神、古族、仙根承已冻结族类P的实际文学选择（只读具体接口，非本包接受其它kind）；本书独创合称均用语义分析，不虚报学术先例。灵魂构件按M2一般魂义配soul，未导入单一佛道魂分类。灌顶仅比较84000 abhiṣeka的empowerment/consecration对照；妖灵授力与出门人数、等级提升仍属小说机制。共享六测试：path/Dao区分一般修炼路径与哲思根；power/body/form/bloodline分清力量、形态和传承；短核心词可承重复和所有格，复合名首次保全后局部回指；专名大写不证明客观真理；保比喻/疑问/自述、非将所有角色解释提升旁白；避免仙=神、道仙=道教性双修、血脉=现代基因、潮汐=真实引力学定律。每行补声调、取舍或机制限制。

|对象|主选及实际用法|
|---|---|
|NOM-000974 天的谎言|Heaven's Lie。标题同；对白this is Heaven's lie，后续their/your conception of Heaven须由原句自身给出。Lie尖锐短促，illusion会减弱说谎指控；Heaven不等上帝。1152王林画圈立论、卢云从复述、李倩梅心中改观三声源分开。|
|NOM-001976 边缘修士|outcast marauders；需要修士分类时outcast cultivator-marauders，复指the marauders。fringe cultivators易成偏远地理/非主流学派；outcast保共同排斥，marauders保以劫夺为生；不是弱势平民，不凭被骂就纳入这个类别。四处只有此群与其中一个败逃者，别将单人逃走推广成全群溃败。|
|NOM-002165 古神之路|the path of the Ancient Gods；古神之道同构式，his path as an Ancient God可当地复指。六规范/竞争形段与270不同主体前提全保，非另造Ancient God Scripture；求道与阶段通路均非实际道路。|
|NOM-002166 仙天之道|the Dao of the Immortal Heavens。原“仙天”仅一处，不削成普通cultivation也不擅修为先天；修内图道与古神炼体并列。Immortal Heavens为文学组合，不认证某历史天界/本书具名地域。两体大成前只能短融是邻文条件，不让词名带永久割裂。|
|NOM-002167 死灭之体|a death-tempered form。corpse body错误肉身化；form保执念历风后可成器魂，death-tempered较Body of Death and Extinction少把未存人格物化。源死灭之风可the winds of death and extinction作接口；271?此处实际273，形成是目的/可能而非所有执念已经成功。英语整名是文学新造，不引真实宗教炼魂工序。|
|NOM-002196 潮汐之相|the Tidal Phenomenon；当地短the Tide，503题The Tide。相是可观景象，不是预兆或体相，故不取tidal omen；大写辅助区别普通云浪潮汐，非新增物理理论。东海潮汐/潮汐漩涡后转指持续入口用the tidal vortex，潮汐之地/深渊是空间owner接口；982非正常开启、无原来吸力明确保留。|
|NOM-002197 妖灵灌顶|Yao-Spirit Empowerment；动作receive an empowerment / be infused with yao-spirit power。empowerment既有灌顶译例又能承本书授力；initiation误承入门，源在离开时发生；baptism外来宗教机制拒。四明词均499矮老者许益说辞，后期再迈一步/或踏破仍有或然，不能当无条件升级。东海仅源地修饰，不并雪域耗寿灌顶。|
|NOM-002222 血杀之雾|blood-red killing mist；复指killing mist。blood mist易当鲜血水汽，slaughter aura丢可量厚度雾体，选词头mist。559全11处及P16血杀之气当地同现象，按mist/aura层面而不新建第二物；银龙“恐怕”妖剑为王林推断。|
|NOM-002242 日月轮回道|the Dao of Sun-and-Moon Rebirth。reincarnation强调具体再投身，此处既九次轮回又日月虚影，用rebirth保周期；全式名不改为普通day-night cycle。1168苍松子称九次而传说轮回丹已失，1170“日月轮回”短形用the sun-and-moon cycle / manifestation of his Dao（按图形、道境受取层面），不得说他已完成九次成道。|
|NOM-002258 古之血脉|the bloodline of the Ancients。Ancients为古三族总称，不是任何古老家系；lineage单独易抹实际血融合，bloodline保双层而不gene。1021王族最多与第一代直系、1696赐血规则、1698此人获得、1699可从疯子得仙血的假设均保各自时态。古之血材料与命名传承分开。|
|NOM-002513 四圣觉醒，以玄武最先，白虎最凶，青龙最强，朱雀最难|Among the Four Sacred Awakenings: the Black Warrior first, the White Tiger fiercest, the Azure Dragon strongest, the Vermilion Bird hardest. 四并列first/fiercest/strongest/hardest保声势；hardest按觉醒最难、不是朱雀最坚硬。四兽词根为本稿实际选择，不把整句当现实宗教箴言。1008P55—66解释危机、人数、圣皇与王林例外，不能把first译为所有时间必然最早或guaranteed easiest。|
|NOM-002514 封界四大圣兽|the Four Great Sacred Beasts of the Sealed Realm。只1008贝罗称朱雀其一，不在此句补全名单；great为修饰非另立great级别。圣用sacred，与修炼人物saint分开；封界作范围，不写四兽当场共同封界。|
|NOM-002557 传天地之道|transmitting the Dao of heaven and earth；当地短transmitting the Dao。保传作为授出的动作、不专制为手掌攻击名；1103未加引号定义保散予万灵，1104规则之体、1105青霖识海/短暂授力条件不可删。transmit而非preach防误为口头布道，不能把普通师徒传道都升成青霖古法。|
|NOM-002642 鼓音传念|transmitting thought through the drumbeat。thought保念而sound transmission只传话；577亦称鼓声传念、鼓音/鼓声传道，分别carry thought / convey the Dao through the drumbeat。悲念为grief carried in the beat，听者忆自己往事不写读取王林全部私忆；墨非无共鸣的例外保留。玄副帅“或许”候选和境界松动非人人升级。|
|NOM-002658 仙人仆魂|the soul of an immortal's servant；当地the servant soul / the servant's remnant soul。immortal servant soul可误魂本身不死，故首次用所有格解关系。738王林揭破、739一个魂内两意念，不能写成两个完整独立魂塞同体；739末梦/真两问保未决，740确说奴印残魂操控仅确认这一层，不能反证前面仙人真的复生。|
|NOM-002673 太古外星辰之力|power from the outer Primordial Stars。外保空间来源，非外星人力或古时之力；词根Primordial Stars与3199配合但地名包可整合接口。1265水道子质问与1270旧主自述提取、烙魂、入道境分声源，不能称直接令达巅峰。|
|NOM-002721 第三步的隔膜|the barrier to the Third Step；章题The Barrier to the Third Step。barrier保可破与认知障碍双喻，membrane太生理，threshold弱化阻挡；1307并不自知，1356短第三步隔膜/隔膜明确回同门槛。其它人情隔膜、领域屏障、朱雀第四觉醒以及后境瓶颈全排出本项。|
|NOM-002748 七大本源|the seven great Origins。great是源修饰，不认证独立等级；1716火雷、生死真假与1717因果杀戮禁制闭合，后来水不倒灌成八。seven Origins / his seven Origins当地复指，用本源包Origin接口而非七个人格源神。|
|NOM-002750 九玄血脉|the Nine Mysteries bloodlines。保玄的未知、不补九个人/九玄族固定身份；集合有九血球支撑复数bloodlines但不声称每球必一谱。九玄血力power of the Nine Mysteries blood作功能回接；九玄变整组技法不是此血脉短称。Nine Profound bloodline误作一个九级品级，拒。|
|NOM-002780 铠甲之道|the way of armor。道为方法/修行传统，不硬名Daoism；Armor Path偏职业游戏称号，选普通way。1722玄罗称声誉，1723水将使用的血融、控制、功赏、稀有是当地说明，不能全部不同铠甲自动共享神智控制。|
|NOM-002782 道仙双修|cultivating both Daogu power and immortal arts。为明确源文省根作解析展开，非更改道古族名；Dao-and-Immortal dual cultivation误把道解释成宗教且dual cultivation有性修炼歧义，拒。玄罗赞评七本源另句，不把七源当第三个dual支。|

本批最小中文消费说明：2658旧claim称“仆人残魂”与真李元言说过于精确，实际739为仆从残魂的未决叙述、740为奴印残魂操控回忆。此差影响声源及复活真实性，英语只承实际层次；不改根表，不扩大人物史研究。974当前A已明确不只章题，覆盖本批四用法。2196及2721从短称增加真实用法，不把字面命中量当全部用法。

### 已读自然批：战号与凝句、修魂个案、朱雀响应和载体

21项selected中文已完整读；全词/控形主query96段全读，掌缘/神识之体/魂修等补12段全读，第一战/妖灵夜补74段全读；重复源段不重计。必要邻文读104-P19—53、168-P29—40、269-P43—45、510-P6—8、512-P1—12、584-P20—23、979-P41—43、991-P29—31、1013-P37—63、1246-P12—14、1406-P40—47、1471-P18—32、1500-P24—40、1502-P20—25、1515-P17—26、1539-P33—55、1740-P24—44。实际映射见use-decisions。21项并非全部都要再挂宗教源：普通英语组合遵当前中文范围；魂/仙/朱雀/气构件继承n2-sources已列的一般英语边界，小说独创短句没有外部现成译文。

共享六测试：战号用Glory to X简短重拍，旁白用the glory of X保可崩溃的观念；诗句保问势/冷峻形象而不为押韵增事实；事件、方法、参与者、载体分别用night/cultivation/cultivator/form；动名转换和计数照英语自然语法；喊杀、悼亡、私下戏谑各留语域；避免虚构祭典、医学药剂使用指南、固定性倾向判定、神识=元神以及所有朱雀之魂同一对象。以下补个别取舍。

|对象|主选与执行边界|
|---|---|
|NOM-001635 修魂|soul cultivation；动作cultivate the soul。1471是王林对谢青八百年自悟所作命名，非已有宗派通制；953专修魂魄普通动作排出此owner。1740谢青自称魂修之力用the power of his soul cultivation，作为后来实际短式，不借后揭第三魂知识污染1471自悟场面。|
|NOM-001636 修魂者|soul cultivator。与修魂方法形态相连而人/法owner分开；1471唯一全词，his soul enters his very life为源“以魂入命”的分析构式，不据魂字引入西方永恒灵魂论。天地君亲师照文为五重对象，不偷缩成三纲或一般respect。|
|NOM-001754 朱雀之变|the Vermilion Bird Upheaval。awakening仅王林内部/起因，miracle引神意，transformation易与九玄变混淆；Upheaval保九星圣像、火海与真灵同时响应的事件。1013反复狂喜称名用同词，后“朱雀惊变”当地省形可the upheaval；候选身份尚未从初异象中得知。|
|NOM-001776 杀戮妖道|the Yao Dao of Slaughter。许姓狱将自述以杀炼心、以心化妖；Yao区分妖与另属魔道，不将妖道当邪恶道士；Slaughter的硬重音合杀心，不能套王林杀戮仙诀的杀气数量规则。仅一明名段而含两复述，后the killing heart按局部回指。|
|NOM-002037 护山灵兽|a mountain-guardian spirit beast；当地the guardian beast。护山即宗门防护/威仪职能，不是灵兽属名或任意山兽。唯一明词在“我派并无”否定，千足蜈蚣的个体/其它灵兽称谓不因这句都变成新物种。|
|NOM-002164 修真之基|the foundation of cultivation。foundation同时接筑基专业英语根和可崩的灵力光圈，不写成一般学业基础或人体新器官；269金丹碎后现、再崩溃的下降过程须保，不能作首次筑基突破。|
|NOM-002329 道境入体|the Dao state entering the body；叙述his Dao state had entered his body。embodiment of the Dao可少字却抹“入”过程，拒。837两明词前次轮回/当下因果分开，Domain词用于意境成分，Dao state保源道境区别，不改为空间领域或他到某境界。|
|NOM-002407 朱雀之魂|the soul of the planet Zhuque。源owner所指整颗朱雀星，仅889两次震动可归。1406王林朱雀之魂是其魂化Vermilion Bird，译his soul in Vermilion Bird form并排出星魂owner；源字完全同形也不得合为同物。Zhuque是地名接口分析选，不给地名包正式接受。|
|NOM-002800 神识体|a form of spiritual consciousness；当地consciousness form / the form。力量锁P对神识为spiritual consciousness，非spiritual sense、soul或primordial spirit。81—82批送择身者，104无肉身的王林及裂缝中强体，168—69异生物，182—83记忆中的神识之体均保一般意识成体层，不把所有用例强制解释成尸阴宗产品。中文首锚描述若被当通用必要条件会错认王林是尸傀外事机构造物；仅拓展当地构形适用，不并人物或族类。|
|NOM-002833 帝王之魂|souls of mortal sovereigns。702当場可the 9,999 sovereign souls；706凡间明确可全称。emperor's soul固定一个帝王不合多人汇集，royal essence抹魂体，拒。9999毁灭/皇冠未损、贪狼说曾取得、王林猜与五行灵体关系分别保；不凭猜测补冠主身份。|
|NOM-002944 妖灵之夜|Night of the Yao Spirits；同场妖灵之日the day of the yao spirits。源“今夜…之日”保词面day与时间tonight并置，不改源字、不造另一个白昼祭典；英语自然可tonight is the time of the yao spirits遇无对照处，正式form仍不擅并。509—10留谷与解释、521强阵保护、524对外抵抗、561大比日期各保；511阵损后欧阳华拿不准，不误从旧“一概安全”概括取消当场危险。|
|NOM-002997 宁走兽雾界，不惹归元宗|Better brave the Beast-Mist Realm than cross the School of Return to the Source. 宁/不的对照、brave/cross双动词合警语；长宗名由冻结组织P具体945主选接入，复述可以the school但此全句不私缩为Guiyuan。兽雾界为本稿地名构件接口，非真实地理；1246叙述称此后流传，不能移成战前预警或古代通谚。|
|NOM-003021 问天下，谁能掌缘生灭|Ask all beneath heaven: who holds the bonds of life and death? 保问的威压、缘的牵系、生灭的生命消长，bonds避定命式fate又承相系；不将凝句术语化为Karmic Life-and-Death Technique。三个用法均1539，末明说王林一语未发，是无声举动透出的叙事评语，不在英文加他说。纯Who rules life and death较短却失缘，故不取；精细佛学dependent origination在此无当地教义论述，不硬灌。|
|NOM-003089 药人|drug-reared humans；此场those girls, reared on drugs。medicine people误成医者，human elixirs误成已炼丹成品，拒；reared保多年喂药养成及原人性。991浮风子引典籍称选童、埋葬、花海，花仙有一定机会，不写所有女孩必成花仙，也不替这个名证明现实药人制度。|
|NOM-003101 本命真气|life-bound true qi；所指远古元气留元神内、外裹仙力。true vital energy会混本书元力/生命气，qi保可炼养、容存；整体为文学分析对应，非将医学真气与道教祖气判同实体。584一口真元局部可one breath of true qi，以源自己的指说相接，不宣布全书所有真元都是此物。|
|NOM-003168 入界第一战|the First Battle of the Invasion；题同。控制形云海第一战the First Battle of the Sea of Clouds。保进攻方“入界”与界内地域命名视角，不能一律只写the First Battle of Yunhai；当地第一战可the first battle，后看战场this first battlefield按时态/指称。不是所有两人第一次打架，也不包括仙罡第一战或后续另役第一战。|
|NOM-003176 云海荣耀|Glory to the Sea of Clouds!；叙述the glory of the Sea of Clouds。glory较honor兼集体高呼，All hail不是源所说；1500受操控者壮烈而可悲的双重叙述不能译成水道子本人正义。1514荣耀崩溃仍可their glory had crumbled，不改为这个专名实体被打碎。|
|NOM-003177 封尊荣耀|Glory to the Sealing Sovereign!；叙述the Sealing Sovereign's glory。Sealing Sovereign为本稿具体称号接口选择，另包尚无冻结可消费输入时不等候、不声称接受。1605/1608在昆虚/朱雀星重复，不能把本战号锁死云海籍；那股声势并非发口号自动生新法术。|
|NOM-003179 葬骨无人忆|Buried Bones, Remembered by None。冷短起头与较慢尾句保存埋骨/遗忘；unsung heroes添英雄评价，rest in peace添安息祝愿，皆不取。1515题与诗句尾重现，不写成王林念的咒或已为每名亡者举行葬礼。|
|NOM-003217 化形之修|a cultivator who has assumed human form；复述a cultivator in human form。shapeshifter暗示多形随意变化，beastman像混合种族，拒；源说曾是兽皇而化人，自报与王林复思各保。大/太阿罗字形不借英语类名暗修。|
|NOM-003338 假龙假凤|playing husband and wife together。舍字面fake dragons and phoenixes为保存调侃的婚恋角色意象在英语中的可懂性，不译counterfeit lesbians，不定固定性取向，也不将“假”误成亲密是假。司徒南自辩“多看几眼/刻录”保不可靠口气、不补女子许可；dragon/phoenix文化对偶在M2为比较背景，整句没有现成专业英语，不能拿外源近形假凤虚凰替作同形。|

具体限制：2407星魂与1406王林魂分流；2800首锚机构机制不能全书泛化；修魂新增1740魂修是谢青自己的后称；3177亦属于昆虚战场喊声。以上只改本稿英语应用，不改现行中文表或另包接受状态。仍未读的高频词族不由本批宣告完成。

### 已读自然批：规则、界律、太初与空灭（13项）

13项当前selected及当地中文已读。主query212、补query40、太初/第九补85均完整源段读毕；主query66—81曾截断，已补66—84。必要邻文：1385P30—41、1662P36—46、2030P24—38、1229P38—60、1230P1—12、1940P4—29、2038P32—49、1005P1—9/P48—56、1463P45—55、1659P12—24、1740P41—53、1707P34—46；末一段不是法则发言处，另全读天地法则14段并核1707P23声源天运子。这些阅读不意味着读过有关整章。0079 representation-local A全文只在空灭/四空境接口消费：其余仍非全包accepted，三路由另返修，不能用其品阶作本包空灭已定境界依据。

共享六测试：rule / law以源规则/法则有意分根，二者都可自然搭power、understand、break，不制造完全互斥物理学体系；太初用Primordial Beginning使“初”和开端感可听，保规则/力量/本源三个名词层；境界、挑战手势、空间阻隔、灌注转换和航海信念分别有自己的生态位；词形数与属格用正常英语；角色夸言、宇宙描述、劳动号子保不同语域；不把law当国家法律、太初当《圣经》创世、空灭当新增修为等级或海灵当已经证实的神。

|对象|主选与执行边界|
|---|---|
|NOM-000205 界律法则|the laws of the realms；当地realm laws / those laws。界律为同义短式，不在长形累写realm-law laws。早期阻止司徒南越界干涉、后来2030国师不敢泄天机都能容纳；boundary laws过窄。2030明说即便认作仙罡人也不可透露，非跨界移动才触犯；这个后用法必须扩展旧首锚释义，但不改中文表。|
|NOM-000678 规则之力|the power of rules；实体化流转可rule power，特指已明规则the power of that rule。Force of the Rules的大写与冠词让普通复数看成唯一神权，拒。1005P2蝶扇之风用a wind that shattered the power of every rule，不凭句式解释成王林已永久凌驾所有规则。741等禁眼/731等另owner分别处理。|
|NOM-000919 初之规则|the Rule of Beginning；太初之力the power of the Primordial Beginning，短太初the Primordial Beginning；太初规则the Rule of the Primordial Beginning，太初本源the Origin of the Primordial Beginning，后可the Primordial Beginning Origin。1060明示界内/界外不同称呼，不能从第一次出现就抹平；611笔符十二星辰、符族双目、掌尊与王林各载体不混成同一眼器。1940杜某的历史/心动解释保引语，王林说可产生本源保当时认识，1941悟透/默灭仅小成、2037凝真身再融合各留层级。初即Beginning，不译Genesis以避强外典联想；不用最初条规则序数造成第九体系误并。|
|NOM-001040 第九道规则|the Ninth Rule。标题The Ninth Rule，当地the ninth / this rule。1229门内八种之外，门之岁月气息另成第九；1230说第九最强，不等九条已按强弱依次排序。其岁月痕迹演永恒，不直接译the Law of Eternity取消王林领悟过程。|
|NOM-001145 旋转规则|the rule of rotation。长尊会关于久转成圆/长方星尚在旋转的理论，保最深感悟之一及同心圆/方圆的小说说法，不当可验证天文学定律。旧中文claim盛典遴选规则与现行selected相反，不消费旧claim；不用Rotation Protocol。|
|NOM-001263 战印|challenge seal；古族战印the Ancients' Challenge Seal，手势可the challenge hand-seal。1662明确无攻击性，较弱者提出时强者不便拒绝，同等相差才可拒绝；seal在这里是结手印而非符纸/封印，叙述forming the seal把动作说清。Battle Seal可误成杀伤术，故取challenge。1662题与1663回述为实际长形。|
|NOM-001300 空灭|Void Annihilation。气息an aura of Void Annihilation；宝a treasure of Void Annihilation，作为天运子口中性质/称等，不签新境界。1659咒句一道空灭用one stroke of Void Annihilation，依随后巨剑攻击承“一道”动作而不凭该句认老者达境；1740玄罗认气息，王林未自报名阶。2038/2040空灭道用the Dao of Void Annihilation，保凝句道字与空灭关系，不补修成第四步事实。叛空/灭道、碎空/灭天跨词命中全排；annihilation的重音合毁灭，不与空涅的Nie或佛教寂灭强合。|
|NOM-001311 仙罡法则|the laws of Xiangang。仙罡为地域接口，此主选不代地名包accept；laws不是帝王制定政令。世界间压力、血脉限制、空间移动、化生分身、誓言见证均可承。1788不反抗时压力散、1789两脉/九兽及旁人借血条件、1791王林适应而婉儿未能、1827仿佛凌驾、1984皇血解除封天等不推广成绝对人人禁过。|
|NOM-001998 天地法则|the laws of heaven and earth。19最早为孙大柱自语，不按旧claim误署司徒南；110前人推演、254仙界碎片不同承载力、316虫兽替人均按所言。1705似/更似、1707天运子赞评、1890像法则的命令分别保比拟/声源。不是所有法则自动有善恶裁判人格；heaven小写与earth并列，与角色天道人格另判。|
|NOM-002274 化元|conversion to primal power；动词convert immortal power into primal power。753只指仙力向元力转换之段，完整形可the conversion stage，但不追加独立境界名称。元力词根本包614仍待全读确认，后续如调整须同改此接口。藤化元/腾化元人名、化元神与转化元力的跨词邻接排除，不为搜词零碎造大量修炼过程用法。|
|NOM-002295 空间壁垒|spatial barrier。空间隔层具体barrier，破坏、裂缝、最弱处照实；不同位置不是单一命名器物。1119第三步推断、1094王林认为云海最弱保认识强度；不可都译unbreakable dimensional wall。|
|NOM-002907 禁眼|the eye of a restriction；复数restriction eyes / focal points of the restriction在明确回指时。eye保源比喻和可置宝/魂的中枢，不是人的眼睛；纯nexus无须但focal point可作当地释义。9999帝王魂作眼、宝作眼、多道禁眼不强定所有阵法仅一个眼或必须活人魂。|
|NOM-003301 海灵|the Sea Spirit。1597—98水手称信/祈求/喊号子均大写角色信仰称谓；沉船/蜃景的实见不证明Sea Spirit确为造景神。Sea God增神格与性别、marine soul像兽魂，拒；不借妈祖或波塞冬关联替作者定神名。|

N2本批无新外部古代机制认定。英语组合是对已裁中文/实文的文学生产，不把专业同形当作者借用；Sea Spirit、rule/law、spatial barrier为普通构词，Void Annihilation等为小说造名。先前道/本源相关专业组件证据限度沿n2-sources，太初未借外典创世纪。旋转旧claim被当前selected替代，明确局部范围；界律后用法和第九排序为本稿最低义消费修正，均不改根输入。高频规则/法则未逐一作为本包其它命名用法宣布全读；上述实际短形和长形路由已追索，后续高频词阅读遇新回指须补本段。

### 已读自然批：悟道与誓语、传承和饮食状态（20项）

20项selected全部读（首轮输出截断491—594及2113，已按8项/2项拆开补全）。主query214段完整读；155—166被合并输出截断后另补155—168。补query74段完整读；449P1—41/450P1—16、584P1—19、575P55—64、302P62—74、487P29—37、589P11—19、835P49—57、580P15—25、668P9—16必要邻文已读。本批不是全206完成，魂/气等高频根及其它未列选择仍待完成。

共享六测试：悟的不同过程用realization/insight/coming to know，不从词形强制禅宗机制；Dao保哲理与修炼路径，lineage/legacy分传承主体与内容；箴言保持dawn/dusk节奏但不补小说省掉的可字；短语可动名转换；书生正气、威吓、欲念自述各守声口；避免终极佛教觉悟、Christian purgatory、食物禁令或自动继位等误联想。具象力量不反向抹去早期比喻。N2新增核验见n2-sources，专业对应不一律直接作主选。

|对象|主选与执行边界|
|---|---|
|NOM-000214 悟道|realization of the Dao；动词realize / gain insight into the Dao，contemplating the Dao仅尚在求悟而未达时。111全凭机缘，833王林及星球伴随/众人得益，973旁观者猜测与浮风子否认，1147兽魂丹缩程而偏颇、1230类似、1772以云均保。attain enlightenment增永久宗教成就，单meditate抹悟解结果，均不用为统一主根。明悟道理或体悟道心的跨词不能都当同一项目名。|
|NOM-000369 浩然之气|vast upright qi；人格外观an air of noble uprightness，气势/术法显形his vast upright qi。flood-like qi为可核专业选，但水属性误联想较强，不作全用主选；upright承孟子正直背景，不宣布王林一切行为正确。222/245端严、428乍看而眼藏闪烁；1525役灵印形貌、1614雕像气象不译可采资源。1587/1592—93/1599及1608后正气抵敌为小说改造；1587炼气修士可杀与1593青年畏伤保叙述/感受区别。浩然正气共根，1940初阳气象不写大儒人格住在太阳。|
|NOM-000372 顿悟|sudden insight；题Sudden Insight。全面悟解可sudden illumination；458普通听懂为sudden understanding，排修行义owner。256未看破，529对手低估、572好似、1935如同、2056隐约不改已突破。589十年顿悟题A Decade of Illumination，正文ten years in that state of illumination，与初发sudden insight分持续展开，不硬写一瞬耗十年、不删十年。|
|NOM-000420 天道开启|the opening of Heaven's Way；题Heaven's Way Opens。特殊仙门开放时日，必要时when Heaven's Way opens and the immortal gates become accessible，说明只来自当地已说四门，不每次增注。不是awakening of Heavenly Dao。253老头不知鼎数、254问日期、273/277估期、278实开分别保。天道通用根未全读，后若改须同改事件接口。|
|NOM-000441 闻道|coming to know the Dao。临终/问鼎为领悟，闻道者those who come to know the Dao；朝闻道，夕死矣用To know the Dao at dawn, to die by dusk；闻道者朝生夕死用Those who come to know the Dao: born at dawn, dead by dusk，足矣另接That is enough。479听天运子讲道/1153闻道一夜用hear the Dao taught / a night hearing the Dao，1185—86迷失者凶兽及1600听悟/吸道念用listen to the Dao；不能因首锚排后来真实听讲。1371闻道臭味为源字疑同闻到，英语smell，不静改中文、不入本项。302婷儿与后来青霜关系不在本包暗修；经典朝闻道夕死可矣的可多处省去，小说死亡风险必须保。|
|NOM-000465 天命|Heaven-ordained fate；医者/临终ordinary fate，知天命know the fate Heaven has allotted，年龄典故the age of knowing Heaven's mandate。356尽天命以施救后将结果托命数写entrust the outcome to fate，不擅改成尽人事听天命；548/985修士摆脱fate，1153天意/天命分别Heaven's will / Heaven-ordained fate。675/716寿终认识、836/1738年纪典故不叫王权受命；Mandate of Heaven非全项政治主选。|
|NOM-000491 道统|Dao lineage（师承、宗派延续）；Dao legacy（所传术法、心得、可掌握内容）。410炼魂宗恢复/不灭及旗象征为lineage；435朱雀印、1107紫霞遗留、1190战字图、1192得之、1305所授、2069—71内容为legacy；宗门毁绝、1828/1846传人用lineage，1828资格可inherit the lineage。两词为实际句法分支。专业transmission/succession of the Way真实，但逐句套传道会误成教课/皇位；保儒家外源只作词义谱系，非各宗归儒。|
|NOM-000501 问鼎之上|beyond the Tripod-Questioning Stage；题Beyond Tripod-Questioning。沿0079问鼎接口，不复活旧Ascendance。391自称达到又不能真正迈步、395传闻仙玉、425多层说明、461宽概虚实/碎涅均不命名独立新境；可above that stage已有明确指代时使用。|
|NOM-000515 朱雀传承|the Vermilion Bird succession；内容明确时succession to the Vermilion Bird title，所授印法the Vermilion Bird inheritance。449题The Vermilion Bird Succession；云雀不信无现任认可/心融合却已经历是异状反应，不写王林已受任；449P36—41誓守、拒绝、印退为必要边界。Vermilion Bird称号与planet Zhuque分开；不是四圣宗血脉觉醒或自动父子承袭。|
|NOM-000545 意境入体|the domain entering the body；题The Domain Enters the Body，意境融体the domain fusing with the body。沿冻结力量P的Domain接口，382另须全读。487仅实质化要步/不即时提修为，539/570此前已达，577圆满而道心仍缺，584才真正入体各保递进；不把旧claim可反复能力错用为主动技能。|
|NOM-000565 魔之念|the devil's conviction；个人his conviction as a devil，题A Devil's Conviction。魔devil与妖yao分用，非专名Satan/Māra；529逆天犯违坏道法不是单纯killing intent。530—32魔念后续devilish thoughts / those devilish thoughts；三个黑絮球balls of devilish thought，548未引发保否定。拓森起因、清水失控、塔珈附念、601散魔教的小术都不是529同一owner。530说无法驱除与532实际搜出驱除，不替作者抹成永远不可能。|
|NOM-000582 杀戮道|Dao of Slaughter。于森多年道路，王林杀意被旁人认作同类，不因此有同功法师承；不自动并杀戮仙诀。path of slaughter可普通释义回指，正式称形保Dao。|
|NOM-000589 言出法随|his words become law；题Words Become Law，惊呼His words become law!，名词the power to make one's words law。575借鼓与真正靠自己两层；668千葵子、700好似、701定身一字、839—40血神规则、904王林融规则、1148惊评、1149超越之评、1208如同，共构式而不独立命名术级。Speech That Commands Dharma强灌佛法，Orders Immediately Enforced丢神效，皆拒。|
|NOM-000594 问鼎之悟|the insight of Tripod-Questioning；当地that moment of insight，584P3问鼎感悟同指。晶体炼出瞬间、如虚无神游、可试取命魂（一半成功）；王林已收回故不选该步。不是Insight into Ascendance或所有问鼎后感想，不把能试取写必得。|
|NOM-002038 炼狱|a hell of torment；46魂放入a hell of torment and rebirth，842星空仿若a hell of torment保比喻。purgatory带净罪后救赎而源无，拒；两处不签同一真实地图空间，不由辞书天主教义认证中国传统地狱制度。|
|NOM-002061 元阴|primal yin essence；后可yin essence但当地明确本项才省。夺生命精华与处子/年份条件按段；126/368列表次序不同不改、948赵欣梦条件提议与其它胁取分开。不是virginity本身或医学原阴实体写实；藤化元＋阴字交界排。|
|NOM-002113 辟谷|freedom from the need to eat；动词live without food / no longer need food。235境界had reached the point where he no longer needed food，不造Fasting Realm；237仍吃、389仙气滋润类似、530吐纳足用、1157/1554尚饮食全保。grain abstention为传统词面对应却把小说全部饮食缩成谷食，fasting像主动禁食，均不作常用主选。|
|NOM-002138 仙灵之气|immortal qi。258所欲入仙门取得、1993仙族土地弥漫，不含糊成普通spiritual aura。与401/422可共享词根但保owner/条件，待彼两项全读再落实接口，不据两次合对象。|
|NOM-003222 天之极劫|Heaven's Ultimate Ordeal；短极劫the Ultimate Ordeal。1291封界主所说最高可灭生灵、王林将九至二的一与极境相联仍猜测。Ultimate比Final的时间最后更合；Ordeal沿2251构件，非书外宗教灾阶。1356/1368极劫之雷为其它力量整名构件，不收为本项灾已发动；可Ultimate-Ordeal thunder作接口。|
|NOM-003353 无情之道|Dao of Unfeelingness；叙述the unfeeling Dao / an unfeeling path。unfeelingness兼冷漠与无情感，heartlessness单指恶毒、dispassion淡化柳眉冷漠，故取前者；柳眉对天道同质说保其判断，不判王林无爱。短无情道在119修罗修炼、477/485比较、646普遍路径、835姚冰云、1109柳眉回忆保泛路径；千幻无情道整术另owner，绝情意境冻结P为Domain of Severed Feeling不能自由同义换。1044木冰眉天魂分身捷径与柳眉表象内冷不合成庄子实践。|

本批当地扩展：闻道不能只准临终悟解而排后来听讲；顿悟十年须持续状态构式；无情道泛称不独属柳眉一门。均说明意义影响，不重开M2，不消灭原selected限度。题名/比喻/一般用法与owner排除见映射。

### 已读自然批：内识空间、山星之魂与分路传承（9项）

9项selected/控形完整读；主query350、补192、补121段全读，最后121的119—120另补齐。必要邻文711P45—54、672P1—11、1820P13—20、1826P26—34、1858P40—46、1101P50—55、226P55—65、1795P35—50、1202P27—46均实读。大量重复用例只保首次实际段阅读，不把query合计当唯一已读量。主要英语是魂/识/传承构件的文学组合；沿既有魂一般义和冻结神识接口，不新增“星辰魂灵证明本书抽星术”等外论。

共享六测试：soul用于可提取、附载或保意识的魂，consciousness用于识，二者并置时不可互换；mountain/planet限定实际载体，sea保存内在空间海喻；memory/power分两路内容而inheritance保可遗留转授；English数词和属格接不同个体；短短魂名不拟成学术神学长词；不把灵魂永恒、anima mundi、山神祭祀、基督教灵魂火或佛教藏识嫁进小说。以下实质例外优先于共享式。

|对象|主选与执行边界|
|---|---|
|NOM-000216 识海|sea of consciousness，his/her sea of consciousness；紫府识海the sea of consciousness in the Purple Palace，首次源并称可the Purple Palace, his sea of consciousness。普通比喻不能吞整个精神生活；112金海灰雾/极境红电及珠子分位置，146神识章鱼与海可干枯、228修法后融全骨无识海、137吞过多魂血混乱均保条件。涂司巨大躯体内可当场进入的识海仍为其内识具象，不写外宇宙地图；180—82位置错认/真存记忆处仅神识可入按认识进程。青霖内识可变沙漠/天地，1105借王林魂为体、配心意暂给第三步力量，1106离开未晋阶；1628—29搜识海/记忆屏障并非王林身体真钻脑髓。consciousness domain误碰意境，Mind Palace抹海又误宫殿，故拒。|
|NOM-000301 古神传承|Ancient God inheritance；分路the inheritance of memory / the inheritance of power，short memory inheritance / power inheritance；动词inherit an Ancient God's memories/power。172—175题Ancient God Inheritance加原序；175保自愿弃寿/尸存十万年/有一定几率条件，不泛称所有古神死后皆传。183九十四冰晶/记忆混淆恐惧、438尚缺最后晶体不把当时取得写全知；444拓森有八星之力却当时仅发挥五星左右；925—26罗尘另给力量后成为真正古神，与1298拓森说他没有本族力传承的轻视声口并存。1300涂司复苏威吓与1468王林明说不知道须相联但不提前揭穿；1467—68主动还忆、改道古不写涂司强行夺舍。1621虚影可表继承或效忠，两种解释保。1052血脉非传来而自己修古神诀重生，inheritance不自动等遗传血缘。|
|NOM-001669 山魂|mountain soul；仙山之魂the immortal mountain's soul，天然火山the volcano's soul，人工凝成the soul he formed for the mountain。631贪狼仙山自身仙力、705残损不稳可反噬、839未抽魂连山自爆；978司徒南抽全星群山、983炼器孕魂、1087—93人工与真实火山、1366天然群山加术火山、1782炼山成妖仙都需保不同生成与载体，不把首仙山机制泛化。672凡人感到山威压是小说叙述自己的魂义类推；不能反向声称所有现实山岳气势有已证魂实体。山魂本体与抽魂/山崩术分开。|
|NOM-002028 古妖九灵|the Ancient Yao's Nine Spirits；九灵the Nine Spirits，个体one of the nine spirits。983先已知残地、987并合争名、1019风妖借姚惜雪、1048回溯被震九份依当地知识顺序，不在首称先讲完整分裂史。FORM263只指贝罗九体；封界大阵九灵、月族灭世第九灵不是本项。Nine Souls抹灵与魂的字根差，Nine Ancient Yao误成九个独立古妖，拒。|
|NOM-002428 魂道|Dao of the Soul；Zhou Tian's cultivation of the soul可释义。905辨仙魂/化身逃/肉身炼无、元神融魂、近大成均保，不把修魂谢青或天魂道并此路线。1795咒语明确只两字道与魂，译Dao—soul… soul—Dao… Dao—soul…作为词序排列，排出2428术理owner；寂魂道组织、魔魂道纹长名亦排。soul path易误死后旅程，选Dao体现修行。|
|NOM-002579 种道|sowing the Dao；动作sow the Dao，1188题Sowing the Dao。1202源“这种道的洞口”词界为这／种道的／洞口，英语the opening used to sow the Dao，不能当这种／道。叙述所明大阵吸亡者道念养七株果、早古时代养分有规则/本源区别；不写只种一株或只有道念。1197种道得道为动作修辞sow the Dao and reap the Dao，依现行中文不强收已定义机制owner但保可执行词根；种道之地/空间为地名长形接口，不另接受地名。1213所谓禁入理由与1417/1489王林推测保持所知；普通一种道/两种道术排。|
|NOM-002617 灵魂之火|soul flame；初期his soul in the form of a flickering flame，后期the flame of his soul。104魂自身微火、188父母残形、226王卓魂火可归同构形，保未必所有魂必经。2034—41王林吐青火炼仙皇魂，火来自王林魂，不写他的整个灵魂永久离体或仙皇魂就是王林火；百年只抑灰团/第二百年本来仍需/修为改进后才驱除。云魂子阴魂化攻击火、朱雀不灭魂火与业火各另owner，不能借短魂火全部归本项。|
|NOM-002648 星魂|planet soul；自然属格the planet's soul，星魂气团a mass of planet-soul energy，the souls of the cultivation planets要有修真星全形时。全部具体载体为有山海大陆的修真星，star soul在英语误成恒星；不因此代地名包修改星域主名。671散魔抽千幻、889只取三成补故土、1242第三次又准确第二次的计法保原不统一；1243空之魂明确starry space's soul另层，不译planet soul。1618星魂记忆、1643星魂消散与1655某些已碎星魂因不愿散而留各保具体，不定一碎皆亡/皆永存。1673抽部分融合新仙界/血脉接引由小说条件；1540老者仿若星魂、1683非朱雀火鸟具星魂气息均保比拟/气息不改本体。七星魂印为另一名子串排。|
|NOM-002835 道魂|Dao soul。711—787申公虎交付意境/道念的魂团，影响道心而明确不是主人一念可杀，叙述dao-soul bond可当地形容感应联系但不造源无新术名。1174迷失/铭志者可能死仅执念魂、1189凶兽被吸、1199聚道念成魂、1260兽血符所含、1471谢青将只余一缕、1820—61葫芦魂群分别Dao souls但不强并依附契约机制。1857P24“这些道魂”证明葫芦不是单纯把道当数量词，保Dao成分；其它一道魂魄/一道魂技/只知道魂一令词界皆排。1795咒语是道/魂轮排，按2428路由，不据咒语并两个概念。契约首义不应强制套全书同形魂类；这是最低义消费扩展，不代根合条。|

本批必要当地限制：山魂不限首件仙山；道魂同形分契约/魂类/咒语/数量词；灵魂之火后期可为自身魂所出之火，不能一概断定只等同整颗魂；古神记忆与血脉及道古继承不自动同指。以上有直接命名影响，仅记录本稿消费处理。

### 已读自然批：破境过程、损劫与逆修（10项）

当前selected/控形十项已读；主query426、补query102、补14完整段读毕，邻文211P71—88、1715P2—43、1865P31—55、2045P59—67实读。阶段元婴明确消费0079现存选择Primordial Infant/Primordial Infant Stage，不复活旧Nascent Soul。0079根local A对三条路由另返修，未作整个境界包已接受。

共享六测试：formation、living、ascension、undergoing、extinction是过程，不能统改为Realm；infant、mortal、immortal保小说间的对象差别；短动词适合叙述，Three Impairments的重音/复数适合编次；冠词与数词按总称/第几损区分；渡劫的艰险、散修的身份和逆修的宣言不同语域；不把化凡误成废功、认主误成所有权公证、飞升误成基督独有升天或道消一律当死亡。专业背景只沿已裁升仙/灾难构件，Three Impairments与本书分层机制为文学组合。

|对象|主选与执行边界|
|---|---|
|NOM-000209 渡劫|undergo an ordeal；已过survive/pass the ordeal，具体天劫undergo Heaven's ordeal，正在时face the ordeal。度劫同构式但不改中文。undergoing不预断成功，tribulation虽可用作一般苦难却无必要为旧分析词强留另一个根。110所指类别未明，不能补境界名；1887刀的灵劫可the blade undergoing its ordeal，与人同动作但非人修士；1597帮她渡劫是命运困厄help her through this calamity，排本项技术义；1113仿佛吉穷渡劫保as though。|
|NOM-000354 结婴|form the Primordial Infant；名词formation of the Primordial Infant，题Forming the Primordial Infant。沿元婴形态/阶段分层；break through to the Primordial Infant Stage只在确指成功晋级时，不能覆盖尝试/丹药希望。211分身虽形成、整体已达初期，本尊未真正结婴，压缩分身代婴造成使用限制，不能强写两者都成功。婉儿多次失败/临终条件、191丹与寿元/193两婴机会都保几率；Nascent Soul Formation与Infant Condensation分别添魂同一性/冷凝机制，拒。|
|NOM-000379 化凡|cultivation through mortal life；动作live as a mortal to cultivate the heart，复述his life as a mortal，234题Living as a Mortal。保磨心悟道而不说失去修为；248周武泰父子师徒路径与王林木雕不同。后来的三次化凡含梦道而非每次化神前必经，1892—93三虚本源渐成/1878再也难真正融入及断凡均有别。Transformation into a Mortal易误永久变回凡人，Mortalization生硬，均不取。梦道入凡同场enter mortal life through Dream Dao不抹梦。|
|NOM-000402 飞升|ascension；动词ascend to the Immortal Realm，当地ascend。253古时化神门槛、406洗仙池、642/1270古仙域通道、1669/1673新仙界星魂血脉接引各保。283叙述确称入残片漩涡后的“飞升”，仍用after ascending，不用首锚排除句抹此实际用词。1323—42闪雷族以飞升作收割骗局，村民以为升仙、上层实杀的声源分开，不在第一句提前译false ascension；1370如飞升仙界是relief as though ascending to the Immortal Realm。heaven泛目的地不足，transcendence可误仅精神升华，故不取。|
|NOM-000409 三损|the Three Impairments；全形the Three Impairments and Seven Ordeals；第一/二/三损the First/Second/Third Impairment。1143明确两损各两劫、第三三劫，不是三损后另七次；1143题The First Impairment: Two Ordeals，2045题The Third Impairment: The Second Ordeal。后文“三损第一劫”“三损二劫”是省第三，不能机械Three。肉身缺憾/过载使首损早至、第二损被天逆吸收、1696妖魔补前四劫、最后古祖之赐称劫却是赐予，都不一概灾罚。1994P51/2033P51把先得魂血回忆称第二损，而1696/1700/2045称第三损第一劫，现字未修，英语当地保Second并注此序称冲突；最小处理是局部核这两锚，不私改Third、不重开背景。旧中文“前三重/与七劫并列”若当全书结构会误译层次，本稿以1143实文执行，供根局部处理。|
|NOM-002053 认主|acknowledge a master；器物主动accept someone as its master，使用者make the treasure acknowledge him，名词acknowledgment of a master。refine/bind不是自动同义：794认主后还须本命炼化、1522—26弓李姓血脉、707—08珠子失败预期与真正五行齐备分别保。1789蚊兽几乎不认主可almost never acknowledge a master；愿认你为主的人物效忠用take you as my master，排器物机制owner而共享英语动作。1865题The Soul Armor Acknowledges Its Master对应末尾铠丝选王林，源凯字保留不在本包改；不得以mastermaking词硬把一切主体写成物件。|
|NOM-002072 散修|independent cultivator；语境聚类unaffiliated cultivators。hermit擅加隐居、rogue预判恶，拒。122上官墨一家有亲属、外门客卿/后来入宗、带门下者仍可能称散修，不定为绝无血亲或追随者；1847门人伪装成散修用posing as independent cultivators，非客观无宗属。当地名号身份与散落动作分开。|
|NOM-002588 道消|one's Dao is extinguished；死亡凝式his life ends and his Dao is extinguished（只有身亡并说时），单说可perish, one's Dao extinguished；1715“让道消”Let the Dao dissolve，所指被占分身悟道根基消失导致本源流失，再神散再魂逝，不能提前death。1245/1307道消之术the art of Dao Extinction为另一术的接口不并本项死亡owner；普通老道/消失、通道/消失排。1563王林说柳眉已道消保他的回答，不据此判木冰眉整人死。extinction比Dao-death能分抽象消失，dissolve在主动瓦解例保动态。|
|NOM-003094 逆修|defiant cultivator；逆修者同，修行谓语cultivate in defiance of Heaven；逆修之道the path of defiant cultivation。579真正不避天道惩罚、古妖所分三类、王林一生信念按角色说明和时地，不从191瞒天逆修反推出天道永不降劫。184逆修墨流化神术是practice the art in reverse，排身份owner。逆蚊兽/雷蛙受影响保defiance/defiant而不称新cultivator种族；反道德heretic/rebel cultivator易混组织叛徒，故不用。|
|NOM-003151 逆道|the Dao of Defiance；833鱼网选择逆道用choose the path of defiance，996/1398敢逆道用dare defy the Dao，1075逆修成道逆道成天保cultivate in defiance…defy the Dao…逐层动作。1300古神道术发语是具体术的根而非每次都呼同一技能。Defiant Dao在短叙可回指，Reverse Dao像倒序修功不取；是方向/意志，不自动道德邪恶。|

未决仅为上述损劫两锚序称冲突及跨包具体整名接口，不阻其它词族生产；无源字修改。高频根词仍按未读状态续工，不以这些过程条目冒其全量完成。

### 在读自然批：五种衣色与凡人

五衣/凡人selected已读。衣色query1923目前只读0—401，下一402；凡人主query尚未开读，不宣告此六项完成。已见恒岳rank核心在012P21、027—28：gray/yellow为记名，yellow取得仙法资格；内门purple/black/white/red实力递降，black不是所有修士共通阶。黄衣当前notes后半“尚无证据固定等级”与前半/012P21矛盾，本稿只按明说资格层解释，不创造凝气固定层对应。红衣是内门，不从丹房四人推出丹师专阶。

五衣working共同式为white/black/yellow/gray/red clothing；人物a man/woman/disciple in white/black等，已明长袍才robe；等级转喻black-clad rank / promoted to wearing black，祝贺可Congratulations on earning the black robes在服式已明时，否则earning the right to wear black。不用大写White作为人名、White Order作组织、Black Guard作职业。源一个人着两次不同色不私合别人物；颜色的雪洁/飘逸与威胁/血染按局部修辞保，不将white概念化为正义或法衣。

续读位置805/1923，已完整新增402—804。新增具体例外：832丧队白衣可white mourning clothes，846清水明确骨色用bone-white而不译snow-white；804P25同段“黑人”是黑衣龙道子省称/缺字现形，只译the man in black而不种族化，不改源；元神/幻象/塑像沿旧衣色识别不强加实物外衣。611题The Identity of the Dead Woman in White、636题In Gray保未揭身份。

续读位置1195/1923，805—1194完整新增。灰衣在958/959/1011等已作直接称名，必须保Gray Robe；具体接口只读已冻结人物ay/job-06（真实01a1154b-0673-7170-8715-0d3e1aae2915，继承01a1148f-9ada-70f2-a555-f2ba34d7971e）decisions NOM1730行与相关producer解释、handoff冻结声明，未冒全P再读。该行主选the gray-robed Tianyunzi、短Gray Robe，本稿相应替代上面的临时Tian Yunzi分写。其它普通颜色不自动变专名；黄衣分身用his yellow-clad self。976粉红是pink，不把包含红衣的字串截红；1050题The Man in Black Revealed，身份只在源自报处揭。五色全量仍未完。

### 五衣完整选择（5项；凡人仍未读完）

上述进度为实际历史；现已新读到1923/1923，无截断缺页；补query5全读，邻文002P13—22、2079P29—53实读。五项无登记forms；实际省形紫黑白红、灰衣直接短称、黄衣分身以及804“黑人”均处理。此前记录的804P25现核为**804P26**，以下定位优先。未把衣袍任意同色处全部新建制度用法：黄龙真人黄袍虽在恒岳山也不是记名黄衣；其补命中已读作衣物排除。全query含普通描述1923段并非1923制度名用法。

六测试共享：英颜色字保存可见外观与后出等级关联，in + color能从实穿自然转人物指称；制度边界与人物昵称独立；单音节颜色与中文重复可维持醒目节奏，不削掉末战白衣/黑衣对照；衣服可数不可数/具体袍按句；普通叙述、恭贺升等、直接呼名、题名分语域；white不预设善/哀，black不种族化，gray不一律低阶，red不自动婚服或恶，yellow不皇家制服。N2为普通英语构式文学生产，无专业辞书或历史服制权威的新认证；当前中文selected的有限no-additional-external不冒无源证明。

|对象|主选与执行边界|
|---|---|
|NOM-001985 白衣|white clothing；the young man in white / the disciple in white，制度明处white-clad disciples。雪喻clothes white as snow；846 bone-white明确不雪，832 white mourning clothes明确丧队，1831白衣如裹尸是clothes hanging like a shroud而非真实丧服。白衣女尸the dead woman in white，611题The Identity of the Dead Woman in White；1304题The Woman in White，1278题A Figure in White Beneath the Red Glow，不先定姓名。1917白衣天尊the Heavenly Venerable in white为称号接口不替其包接受。青霜、婉儿、李倩梅、楼兰投影、另妃、鬼帆女魂、末段背灯女子都按当地识别保留，不由同色合人。|
|NOM-001988 黑衣|black clothing；人物the man in black。恒岳升黑衣promoted to the black-clad rank / earned the right to wear black；黑衣大多非恒岳层级，婴变后期罗姓、龙道子、罗睺、周德、十三、冥道等不能都称Black Disciple。136黑衣魔君长称的衣色构件Black-Robed沿整名另owner，不新收人物。804P26“黑人”the man in black为当地省称，不指种族；1914—41/2038/2079王林雷/杀戮真身黑衣与白衣本体对照保，在纯描写不把Blackness造本源新名。|
|NOM-001989 黄衣|yellow clothing；the disciple in yellow，恒岳明制a yellow-clad probationary disciple，具体记名弟子称号由其包接口处理，此处服色不证凝气第几层。012P21明取得修法资格，不能沿notes后半否定；天门宗弟子、秘洛宗青年及黄衣天运子都排恒岳制度owner。黄衣天运子the Tianyunzi in yellow，省黄衣his yellow-clad self / the figure in yellow，不拟Gray Robe类推新专号。|
|NOM-001990 灰衣|gray clothing；the disciple/man in gray。恒岳记名服/劳作最低处依所见，不把所有gray译servant；灰衣天运子the gray-robed Tianyunzi，直接灰衣Gray Robe依冻结人物1730接口。636题In Gray，958题The Gray-Robed Tianyunzi。七彩界迷失者、古道山四灰衣、其它老人、灰衣王林幻象均非该人物；2079守护者先the man in gray / the gray-robed man，自己说留神念为灰衣天运子，不把现守护者提前命名Tianyunzi或Gray Robe。|
|NOM-002035 红衣|red clothing；the woman/disciple in red，明确锦袍可red brocade robe，紧衣保close-fitting red clothes，不能一概robes。恒岳内门最下服色但非凡人，更非丹师专阶；赤宗红服、雷殿童子/封锁、古炼气士、杀侍于非、红杉子/后红衫子、仙妃等不同群体个人。粉红衣裙pink为长词排红本项；白衣染血bloodstained white衣物仍原白，不改red服阶。|

所有其它同形按上述普通衣色构式排制度owner，实际界限和特殊题/省称已在use-decisions追索。恒岳等级不扩为宗教历史服制；本包不承认其它人物对象或纠正红杉/红衫源形。上表黑衣“1914—41”是本稿定位笔误，实际为1941，不覆盖1914至1940。

### 黄泉／乾坤／佛／道果／灵根／魔火（6项完整）

六项selected及登记魔焰已读；主query `黄泉|乾坤|(?<!仿)佛|道果|灵根|魔火|魔焰` 682已完整。首次混合网页/原文输出截断，0—51重新完整显示补齐。复用已完查询 `白衣|黑衣|黄衣|灰衣|红衣|凡人|识海|山魂|星魂|道魂|古神传承|九灵|种道|飞升|三损|结婴|化凡|渡劫|道消|认主|散修|逆修|逆道|悟道|顿悟|闻道|道统|浩然之气`，实际省展示原序号97/98/107/125/131/230/234/256/283/309/339/375/376/439/479/488/511/512/514/534/541/552/607/618/619/628，共26段，皆本任务同版已完整读段，不冒新读。補query37完整（8段同版复用）；邻文267P53—55、541—543P1—2、1771P21—42、1773P1—58及相关标题实际读，标题所需语境就地补，没有翻译整章。

|对象|主选与取舍／六测试具体落点|
|---|---|
|NOM-000112 黄泉|**the Yellow Springs**保死亡文化意象及后来的具象河；不主取netherworld以免丢黄/泉复现，不取Hades或Styx换入希腊机制。073即将步入/真的身入用on the brink of the Yellow Springs / truly enter the Yellow Springs，保濒死与真死之别。070/099/747上穷碧落下黄泉可from the azure heavens above to the Yellow Springs below，誓言寻杀不是实游两地。青宜683—689相伴、1915周佚永不弃保even in the Yellow Springs / beyond the grave；1836黄泉路上on the road to the Yellow Springs。对鬼/杀气的比拟as though risen from the Yellow Springs，不把王林前史认成真实地府越狱。592等实际河**the Yellow Springs river**，省the river；术法名黄泉指／道化黄泉及冰焰／宗派独立owner，共享根不共享本体。620天下最污秽河为小说说明，不推广成经典定义。1625恐死而生地狱黄泉说为当处旁白，2051/2063让黄泉倒流为誓愿，不能登记既成行为。|
|NOM-000309 乾坤|**heaven and earth**；合指整体/内藏世界用**the cosmos / a world within**。另有乾坤按局部选concealed a world within（真正空间）或held hidden secrets（244草帽阵法、252木雕、966陷阱封印）、held a deeper meaning（1247词义、1711话语）、held a power all its own（1933字体感受）。不用Qian and Kun将非卦的小说处都改为卦名，the Creative and the Receptive仅专业对照不入本书主选。朗朗乾坤clear sky/bright open heavens；逆转乾坤在战局用turn the tide/reverse the situation，在空间/光暗显变用overturn heaven and earth/the cosmos，并保仿若。1003乾坤本无魂**the cosmos has no soul of its own**，随后抽出的意念/意志不可用spirit预先改成原有独立灵体。形可伸缩、语域从 idiom 到咒语，反例universe in every idiom误把机谋变空间；力量修辞不自动立新乾坤之力。|
|NOM-000333 佛|**Buddha**，198P106整俗语主选**If not for the monk, then out of respect for the Buddha.** 在叙述接师父分量，保第三方情面层；有冠词the Buddha，不用an awakened one拉入悟境教程，也不把掌门/师父真封佛。267P54**no Buddha image within**，否定像与花瓣基垫不确认具体佛尊。普通仿佛与彷佛均排，形式检索(?<!仿)留下两彷佛已实读排出。六测试为俗语权威形象/空庙图像分位，二拍Buddha轻不压句，宗教词维持比喻而不新造本书佛教体系。|
|NOM-000540 道果|**fruit of the Dao / fruits of the Dao**为修道所得；印证道果**test their insights into the Dao against one another**，需保果象处**confirm the fruits of their cultivation**。479/485讲道后相互印证，487立誓修成，1151交谈，1236以较量求印证。fruit保修证所得与同形后出材料的词面回声，insights令抽象对象不误成可摘物；Dao-fruition结词过硬且像正式佛教果位，不取。1202以后可吞/摘七彩果归artifact NOM-001494，不由此抽象对象接受果实英语；解魂果的魂道/果实跨词也排。专业外证只给Dao/修证构件，旧ENPR并未证明整串fruit of the Dao已为本书义的权威标准。|
|NOM-001802 灵根|**spiritual root**；资质说明aptitude rooted in one's spiritual root，丰/缺a strong/weak spiritual root，属性water spiritual root；单一水灵根承2031 **pure water spiritual root**、单灵根single-element spiritual root。011“人人多少”是张虎解释；341未找到有者保当地识别，不修成统一绝对律。070以光点抽移、271可生后天**an acquired spiritual root**，413**a latent spiritual root**可在夺舍后匹配，不能将首锚非植物限制扩成永不可具象。408得五圆满为当处解释，040单水稀罕并非该表错误；勿以统一天赋排行榜替代场景。spiritual保灵气生态而不代解剖，root保资质基础及后出显形；不取genetic talent、Dao organ或单纯aptitude抹去可夺物象。494—526金灵根实体植物归2191，冻结材料P的Metal-Spirit Root仅为此界限接口，不由本稿替其接受。629仙根是另名未证同指，根骨为资质体质普通词不强并。|
|NOM-002010 魔火|**devil fire**；登记魔焰 **devil flames**，前暂拼devilfire最终改为空格。形容devilish flames用于明确气势/比拟，保081魔焰滔天及334/365好似，383魔神般气焰、980悲愤化魔焰不一律给实际热伤。104**a substance that could be called devil fire**，类比及不冷感不改成真实高温火；469仙力逆化紫焰、529魔气凝焰、725—728许封寒道念莲火、1048塔珈眼中火和1052—54黑火各依施术源，不强同源同色同温。1053魔火含意志且夺舍未全，花妃的操控机会保条件。devil与已有mo/yao区分接口相容；不主取demon fire混yao，也不取hellfire使阴府或惩罪成必需。实体/眼中显形/气勢比拟在英语分别有量词a wisp、mass fire、flames、如句，不把一种词形认证成一个法术。|

乾坤题名执行：541—543 **Turning the Tide (1)/(2)/(3)**，本源标题三处实际存在，旧573“两章”不覆第三处；这里只给根的文学接口不接受allusion573。1723 **The Cosmos in a Drop**按2781术名owner边界；1771 **A Turn of the Hand, the Cloud Dao Overturns the Cosmos!**，1773 **The Cosmos in a Devil's Palm: The First Trial**，两题由王林改变记忆/掌控局势理解，1773无正文同名魔掌术，不新立术名。乾坤人名134—135、组织1908、封魔乾坤阵及掌压乾坤分别其它owner。三个宇宙表达节奏不同：heaven and earth保二元对举，cosmos供合称，world within供内外空间，不强制一英文覆盖三种修辞。

N2新证：Penny编/Routledge2006中Nickerson章样页使用Yellow Springs为死亡领域英语（仅31页preview中的印13），不称全书实读、最早英文或仙逆借用；SEP Hon《Chinese Philosophy of Change》§2—3实见Qian/Kun、Creative/Receptive，其专门卦名负载正是不在普通小说乾坤处硬用的理由。Buddha复用已实读SEP Chan的词汇层，非此谚语的现成英译。灵根/魔火/道果为已裁中文义上的文学英语，专业构件对照不能包装为整名attested。黄泉/乾坤/道果/灵根每行同时保抽象与后出显形、不将所有同形机械并项；共享六测试之声音/形态/语域以句中构式落实，误联想均如行列。

接口实际阅读限度：力量ay05/af01本次仅rg返回相关黄泉/火/魂段，过长rg输出少量中部截断不冒全稿已读（关键根和边界完整显示）；材料ac01冻结声明与choices行106/2191完整读，真实P01a11480-8322-7002-baa8-c97771439947；当前items NOM001494明确果实artifact分义已读。没有等在途器物稿或代其接受。

### 十三气力项续读（未完成，止query820）

主query3803段现已读0—820；本次393—820，复用已读439/458—460/500/672/685—687/689/755—756/762—763/766/768—769/775—776/778/780—782/812，其余完整新展示。下一段821，十三项仍未冻结或称完整。

281P30阵法收游离仙界之气、转纯洁仙气，长短两称同族而局部转换实说保留；281题 **Qi of the Immortal Realm**。291化神以下未必能炼仙玉内气、389周茹仅受仙气滋养并存，不将被动滋养改成主动炼用。383/401/428未全婴变已有丝仙力，395/400/406成婴变两种替换/炼化灵力之路须保选择与进程；气力并非外在/内在绝对分界：363冰、366仙玉、400乳白可见仙力均外在，406出孔再入口循环同样。433P41仙力化白色仙气按 source 词面呈 power into streams of immortal qi，不能抹转换也不能推每处都有转换。456昆极鞭仙力反不如灵力、470P15用仙力不必是仙术，都是反对普遍强弱/术类硬套的明证。

仙力常例 **immortal power**，凝练、引动、蕴含、耗竭分别condense/channel/imbue with/exhaust，不以qi替力；能量凝形为球/手/剑仍用power + manifested as构式。仙气 **immortal qi**；眼中仙气/图像周围的仙力之感保like/seemed/a sense of，509画上人物不是现身仙人。281纯化、395—406改体、478九转金仙力各是本地机制；478/481金仙之力 **golden immortal power**，由旋转变金，不凭金仙立新realm。

483魔气为仙力逆化的虚幻之象，P36明确非真正修魔之力，主词 **devil qi**照用且保semblance，不因可操纵和杀伤就硬删虚幻；灵气逼人492人物容貌 **radiant with a lively grace** 可表现气韵，不强物理气浓度。457元气已伤是 **his vitality had been damaged**，不算595专门原气实指。510妖灵玉被外来者叫仙力结晶、王林先似后否，再确认妖力，是认识过程与方言称名，不能用终点统一改前称。妖力 **yao power**，妖气 **yao qi**；518外貌妖异 **uncanny**，回仙风道骨为immortal bearing，不能把yao气全定恶德。511以力/气交称同一大潮，**waves of yao power / surging yao qi**保本段词面；妖灵气浪按wave/surge of yao-spirit power，不将灵气字符串另归49。516甲衡量、510/521星标准分见，不改字凑统一单位。523古神能否吞妖力未知/十三失败风险必须保持。

十三项续：821—1219完整读，复用868/869/887/982/997/1083/1127/1144/1147—1149/1156/1201，下一1220。525P7新明三星一甲，先前两单位不同不等冲突；P4—7血肉存妖力异于经脉、P25炼体不能施术为十三方案条件。529魔念发作时仙力不经逆转直接变魔气，且明确与先前不同；591黑塔真正魔气又区别修士修魔之气，593老者自身不纯而分魔魂实在，622仙力逆转加散魔气息变精纯，均用 **devil qi** +源文所给限定，不预置四个独立传统本体。532融合仙力/妖力正式发生，524推断不可倒填为已成。

584P17—25元气是意境炼化的混沌之气，又被称本命真气/一口真元；故595专业 **original qi**仍为待全量核的工作主选，近义 **primal qi**供与614 **primal power**的形态比较待收口，不能拿词典Original Breath直接认证小说的问鼎结晶机制。580称道心与仙力合、583—584称意境与仙力合，保用词层而不把道心/意境条目机械并一。603仙卫无元气、608王林称无元力，当前选择 **original qi / primal power**保近邻表述差异，不自行补气转力公式。618P16仙元之力首见已读 **power of immortal essence**是初步构式，2306仍待后文确认，不以组成字就默认仙力＋元力混合。

其他关键限制：586以外界妖力而非自体仙气作化魔，并称转天地之力；此处411总称可涵妖力，非孤立第三能量。597魔甲气不可吸收与614借术流入身内并存，按当时能力与用途保，不删后来变化；594/622四滴仙液下仙力自补是特例，非从此全书不耗竭。545意境未到而仙力超额不能自动问鼎；605碎玉内力不可吸因有意念是察知/推测；623妖气被阵法转炼仙化魔封印为阵法施术，非普遍一切妖气皆侵仙。

### 凡人续读记录与完整选择

NOM-001987主query凡人730段已完整；其中294/471/472/475/504/523六段复用本任务已完整展示的五衣同版段，其余724段本query新展示。补query18完整展示/复用两段。两项具体中文消费冲突：019P7/P9原文是不到结丹期不得对凡人搜魂，否则同感，当前notes“结丹期修真者不得”反转条件，本稿按原文的below Core Formation执行，只作本项局部说明；355—357确叙失去修为成为凡人，不能一律按旧排除句排出该实指。234—243化凡是藏修为/融入凡人生活，源“彻底成为凡人”保沉浸体验，不凭字面取消其尚存修为。两条只修本项消费解释，不动中文定本或已锁M2。

|对象|主选与执行边界|
|---|---|
|NOM-001987 凡人|**mortal**，普通世人强调ordinary mortal；修士对立用mortals and cultivators；凡人界the mortal world为社会生活空间，非大写专名界。凡人王爷a prince among mortals/所明国家的mortal prince，非爵级新名。语气区区a mere mortal、凡人也敢even a mortal dares保持角色傲慢；无修辞的衣食日常可ordinary people。凡人情绪human emotions；621/1490想念好友儿子、1551抱婉儿泪流为simply a man/mortal man内在视角，不译成修为实际消失。355—357、579、822—823、1370经脉元神毁/暂隔按reduced to a mortal，封印比拟as helpless as a mortal不直接宣布永久失修。356题A Mortal。|

六测试：mortal保存普通人/仙对照，也能承受后出神/仙视角扩大；不使用non-cultivator作固定名而与582“以凡人修古神”、1120“只是凡人，只是修士”、1525—27四大仙帝相比真仙仍凡冲突。其二拍重音适合蔑称mere mortal及抒情a mortal life，普通叙述不刻意古语thou；可数person义与collective mortals自然，凡的省形mortal同根；显式比喻、假设/梦境/回忆、人的平静情感不偷换为数值等级；mortal不表示这批修士已被证明绝无长生可能，也不将仙罡凡人排出仙族血脉/古族社会。

具体后出分支：1330散灵认清所谓仙人只是**mortal cultivators**，保其认识阶段；1525—27真仙血脉对照用mortal/true immortal，不倒灌到早期普通人义；1590苏道“他们是凡我们也是凡”用**They are mortal, and so are we**，保天地有灵的条件和他的话；1673分割仙凡为divide the immortal and mortal worlds，此处准入线是化神不能改成人人皆无修为。1748—49规则棋局的凡人分身mortal double，非本尊削修；1884—88绿魔蝎庙凡身祭祀有威胁/隐秘又寿短，保持凡身及王林推论，不因危机改作cultivator。2040父母不能复活为当处叙述条件，不升为一切人物永恒宇宙规则；2058/2063青霖及2072他人转世为凡人仍可有记忆，非排除人身份的另一实体。N2采用普通英语mortal/human的可用语义与本书证据；无新古代关联需要，旧文化材料不证明本书明确借用某一宗教凡圣机制。

0—45为恒岳服制及实穿，46—401除具体异组织服装分组外皆一般衣色/人物指称，排恒岳制度owner但保上述可执行英语。特殊新增328P24白衣执事是朱雀国另一职称white-clad steward，不按恒岳白衣同阶；479红衣赤宗一脉/481黑衣剑宗各有群体特征不自动同制；488—491灰衣天运子为分身/自述第二元神的识别式the Tian Yunzi in gray，不译最低杂役；511题The Man in Black。这些跨包根的接口不代人物或称号包接受。
