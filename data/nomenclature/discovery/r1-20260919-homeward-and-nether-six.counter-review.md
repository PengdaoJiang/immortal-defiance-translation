# R1 归乡诗题与幽冥六项：旧 N1 独立反审

日期：2026-09-19。counter-reviewer task_id：`/root/r1_n0_530_541_counter`；context_policy：`full-context`。实际旧producer为 `/root/m2_178_200_close_read`；本次第三裁定交 `/root`，三ID互异。本任务保留其他范围历史，不声称隔离或盲审。本次仅反审NOM-000839–000844六条锁定完整文学记录及相关中文投影，不生产替代载荷。

**文学行处置：839、842、843、844 四条 ready-for-adjudication；840、841 两条 rework-required。** 另有独立的配套返工：839古典诗句claim的lineage错误；844包内旧词界说明及本书义claim未跟随已修文学行。四条文学行可送裁，不等于四个整item subject均可不加区分地装配，更不是0042/0043整包通过。下文区分内容可继承、必须新稿和旧历史不应改写的部分。

## 一、受审版本及可复算身份

已实际完整读六条final producer ledger记录、两包各自对应三条item_record，以及formal和candidate的相关items、origins、中文name-analysis与forms。名字的英文/拼音字段不用于判断。两包文学字段与相应ledger逐值一致；以下文件均逐字节重算。路径前缀为 `data/nomenclature/`：

| 文件 | bytes | SHA-256 |
| --- | ---: | --- |
| discovery/m2-n1-final-producer-literary-ledger.jsonl | 3891292 | `E64BF1F2423844B1D038F3DC4167D4D2675EEDB7DC5A0E44C4478BA118DF1E98` |
| batches/M2-N1-0042.m2-repair-20260828.producer.json | 30703 | `C4C5932B25467CFD8DEB043B9EFC96F98F07E75A06EDF12C6E59CAE897AF0ACE` |
| batches/M2-N1-0043.m2-repair-20260828.producer.json | 29937 | `B92B8845004379827CC59896D119077C064E2619851FC012A1E654F7E54CEC5A` |
| discovery/m2-repair-20260828-literary-morphology-ledger.jsonl | 849827 | `D69CBFB24F8F6B01386C9E8060CD1BBAF117BE22C294E66D25F4F873D63BE1A4` |
| discovery/m2-post-n0-accepted-forms-literary-ledger.jsonl | 125007 | `CA0C50C02B181AD8161D447144ED4508C2AD0FD5D82CC75998DE37289B32BD7E` |
| discovery/m2-high-depth-source-resolution-literary-v1.jsonl | 128597 | `AFE9D8F6786BAA8A452FC3B6AB7A53B4B57E72B1A3F8F34354FF3C1F532588C9` |

逐条完整canonical锁（现有pipeline的canonical_payload_sha256；UTF-8、sort_keys、紧凑JSON）：

| item | 完整final文学行 | 包内完整item_record |
| --- | --- | --- |
| NOM-000839 | `25EB2F32FBC5B76B90414699E83FB23380984741293E54FBFC3A9EAD58EDD58F` | `C0E22AF2D4222C0FAADA4405B02AADE3EEFB6191DD6CBCA28FFBE9DF14D71431` |
| NOM-000840 | `579303A8388447C1C360C662ECC8103207738213B7733ACEAEC994F6B02026C9` | `F2279BCC0FF918A435168854467FC00820715E1F59CA6922F1DC942EAAED5176` |
| NOM-000841 | `0DA3851C2E9B94797963D6014BC37A7D5835C25BF43BDFB5B4AD98AEE879CF41` | `185FB30CAD9914C3DDA8BE33DB9CE69A8BB58D620DEFC3EB94F6730C7316DA34` |
| NOM-000842 | `4F019DC5DCA634CC2577FAC902AE14225AE5909B207EDC1C4A92A35CC2DAE77B` | `359EC7D8A40A63B8A10802A3A579DE952DC348C4D69FB62F312CADFA5CD237DA` |
| NOM-000843 | `9527BC671C95E9DD6237C2641276BC7634B9BF4B7B7A46566E3352510E9DC688` | `F8243A97442050125821EF5FABF0BEF027713F8D8FE5FADD969B98F5CE382045` |
| NOM-000844 | `7E221404DF2C55A3EC042C5C153AA927FED633ABCCA502E02817AC78640A9C94` | `76F2D4F7C24D9E2A618D79AA3B73861815D56A5C0BBF681BA2564C179216F0A5` |

六条按ledger顺序组成的数组：`89050FB1587C75F066174CEC2A14F5A13DA8ABF7C34403003A02EDAF076797B1`。前三条确属0042，后三条0043；没有按编号推造包归属。

现包的item_subject指向 `build/staging/m2-repair-20260828-candidate/nomenclature/` 的中文投影，六项用现有M2函数全部重算相合；与formal投影均不同，这不是本轮漂移，也不能把candidate签成已正式发布：

| item | 包内subject＝本次重算candidate M2 subject |
| --- | --- |
| NOM-000839 | `B5038358272E4CF7D18BD7E4B93CAB2DA0DDEA79C4AD46EC5DD083CC294BCD04` |
| NOM-000840 | `F572B2CEF167692D1C76F3B22F975BE5A29D1089D02C36159DC30D8EE9B0904C` |
| NOM-000841 | `51C243209A42CFBC18D16E93AFA002892A29F1E3C3911970518F962CF6D1257D` |
| NOM-000842 | `9C24A913979F58DE1C9F35B444760ABE3201DBF1F4B550CD35611852233D9E41` |
| NOM-000843 | `8A1A42E8C0B86CEE89DD2C1E1B4D00AE1BC2E4C5BC543962053B1FA3BAF0B8A3` |
| NOM-000844 | `47356B422451C52455E4EE7DDEC043E34FDA60EB46C3C5DCF1B9247CAD2B039D` |

morphology ledger中839/840/842/844的原作者是 `/root/m2_novel_sense_helper`，最终文学行及包的责任仍是旧真实producer。844的旧词界修订不改署成本人生产。旧final counter的844行（canonical `D4220313704CDF431CA192935E0166B557842D18B96426842AAC375242E11973`）虽锁到了当前包行，但论述依producer复述，不能代替下面的独立源文挑战。本轮不重跑旧counter刷新器。

## 二、六项逐条反审

### NOM-000839 牧童遥指杏花村 — 文学行 ready；典源claim需有限后继

实读932全64段与章题、933P1–20、655P37–59，另325P13–29、329P38–44区分同名地。七字完整串只在932章题，正文不是童子逐字背诵此句：P59童子问是否迷路，P60王林问此地名称，P61一指前方答杏花村。P62–64按暗月星、天山、村庄核对送骨遗愿；933P2明确孙泰，P3–5落葬立碑。因此旧“章题落实为具体归乡场面”可继承，不能把章题literal首锚迁到P61，也不能把村名三字当七字诗句复现。

我重新打开已登记的合格中文上游：SRC-MOE-REVISED，[教育部《重编国语辞典修订本》「杏花村」](https://dict.revised.moe.edu.tw/dictView.jsp?ID=111074&la=0&powerMode=0)，访问2026-09-19。词条引唐杜牧《清明》相应问答，足以支持完整诗句的中文互文；它不给本小说暗月星的现实地理坐标，也不证明某个现实村址。此页只用作诗句出处，不用任何英译、平台或小说外部目录。

改写不是酒家问路的逐项复刻：这里送骨归乡，P53–54明说村景勾起朱雀童年；P56童谣、P62悲哀及933P9–14又把田园安宁翻成修道离乡、客死与凡人之愿。旧行已经抓住送骨和童年回忆，没有声称这里在找酒家或回到自己的故乡，故足以保留。童年联想的直接触发是眼前村景；不能据“典故触发”的概括虚构王林内心识别杜牧诗句。旧“状语化谓语”措辞不够精确，但[牧童]＋[遥指]＋[杏花村]的词界和主谓宾关系正确，宜理解为“遥”修饰“指”，不据它另立返工整条。325/329的周茹村落不是暗月送孙泰骨灰之村，也不是借章题批准一个新地名item。

**配套返工 R-HN6-03：** candidate ZHOR-006760（前身formal ZHOR-003218及更早949）将此allusion的lineage写为modern，而断言和实际书证指向唐诗。现代辞典的编纂年代不等于诗句源流；需要新后继明确classical层，旧历史行不可原改。本书义及完整诗句出处可继承，不能因为这个分类错误否定已核的出处，也不能把本次核页算作新造一项古典发现。N1文学行ready不包括原样接受该claim分类。

### NOM-000840 天山 — rework-required：同地首见早于932

实读49个“天山”正文包含命中并逐义排除；集中回读655P37–59、932全章、933P1–20。655P47由孙泰请求把骨灰送回“暗月星，那里有一处天山，山下……村庄”，P56叙述再写回天山下村庄；932P62–64正是按这组地点回认，933P2确认兑现孙泰遗愿。这不是无名山峰的概念先行，而是同一两字山名已在655逐字出现。

现formal与candidate的first_source_unit/context_anchor都为932/P43，违背schema的最早受控词形规则。932是实景描写和“当地人称之为”复证，不是首次称名。“天山”真正同名远处还见1810等天牛洲极西、青雪、大魂门背景；6的王天山是人名内部，195等云天山脉是长名内部，486/1828有跨词山峰，566/1510/1914有比拟，不能拼成同一暗月山。现search_scope以6、932、1810作样本而漏掉655的真实早锚，也没有体现这些区分。

**R-HN6-01最小返工：** 新完整N1须改context_anchor/anchor_excerpt及search_scope，保存655初提与932实景的时序；相关item的first_source_unit、context_anchor、recurrence_scope和notes须同步后继，不能仍写single。morphology和地理本书义可保留；morphology_rationale的高度、云雾、九霄可作为语义呼应，不能把相邻描写夸成正文明确交代的历史命名因果。uncertainty应将已实见天牛洲同名山与仍未知的命名联系分开，不继续一概写“可能出现”。

关联N0需另有新载荷：655增加840首见归属，932撤其首见归属并保留复现。旧SU655.exclusions还明确把天山当未具名地点，已被源文反证。本轮不代产任何N0修正，也不批准655/932整scope。旁查932旧N0还发现清水“搜遍望月仍找不到玄宝上人”、王林骑银角雷兽到凡人城池、山上杏花等概括不合当前932；实际P27–30玄宝元神已经被清水搜魂，P4/7徒步星空，P48杏花在山脚村周。这些列为关联N0重审警示，不把本N1有限核查冒称完整N0反审。

### NOM-000841 战星野 — rework-required：自命姓氏与传承/天赋层次漏辨

实读934、935全章，所有35个战星野命中段，并回读1190P1–43、1192P38–59、1199P15–40、1488P56–60、1489P1–20、1680P1–10。934P45“我战家”“先祖战星野”足以支持战／星野，1192P46又有本人“战某”；但1199P34明言“自命之姓”，并以P35–40不屈战意、经验和思想解释这一字的语义重量。旧姓界无需推翻，却不能以普通家族姓氏一句掩掉姓名自身的重要后揭。

旧novel_sense把令兽灵畏惧写作“衡量异常天赋的最高家族尺度”，超出局部证据。934P32、40–43明确王林此时靠古神/五星王族古神威势震慑，935P7–8另说明沉入图内与修为、资质无关；这些不能互相压成同一资质测试。烈云子以先祖罕见表现比较王林的效果是真的，比较不证明两者机制相同或先祖是古神。1190P22另说战星野天资极高，也不能倒替934的具体因果。

后见并非“能力机制全未给”：1190揭出战字帖、战老鬼隔代传承及受控遭害，1192遗志传给王林，1199解释战之意境；1489把道陨消息告知后人并交代鲁夫子旧恩。旧记录可保留首场家族荣耀的功能，不必重写全传，但必须把“尚未解释”限定在确实未知的兽灵震慑细节，不能遮蔽这些已知传承与命名证据。

**R-HN6-02最小返工：** morphology_rationale补自命姓的后揭及其与后代战家姓氏的不同层次；novel_sense撤回最高“天赋”概括，分开先祖比较、王林古神威压、战意传承与后期姓名语义；uncertainty_confidence缩准未知范围。morphology的战／星野、kind和现首锚可保留，counterexamples继续防止王林“好似化身”被当作同一人格。candidate item.notes须随真实新文学稿同步；NAME-000166中文姓界可以继承，若消费其旧“暂定”措辞须另建中文后继承接直证及自命姓披露，不复活superseded状态或任何英语字段。

1190P29两次“战空野”与同场战星野链紧邻，记录为M1源形疑点，不能擅改或新造第二先祖。本次不分配issue，也不借此否定1192自称和1199“自命之姓”的清晰证据。

### NOM-000842 幽冥引路 — ready-for-adjudication，形式只作相容核查

实读935全章及章题、1005P35–56、1006P1–24、1016P1–18，包含全部8个正文完整命中。935P41–49是上百头颅、血雾、残魂、有关杀域界的记忆集合而成通道；P46清水喊名，P48旁白明称仙术，P53交口诀给王林。它不只是章题里的普通动作，也不以“幽冥”证明目的地是冥界。旧稿的“百颗”按百余群体概述理解，不能消费为恰好100颗的必要配方；其uncertainty没有这样规定。

1005P49–54由王林以魔气为引施术，1006P1、19写路线偏离/干扰；初场残魂记忆是已见机制，不必推成每次只许一种材料。王林初施、切断通道和935传授有连续性。1006P20–22对干扰者身份尚有推测，1016P13–18叙述回接该处与青霖；旧文学行只说外力干扰，不提前把当时人物猜测变为已知。

构形、仙术属性、非普通招魂和部分机制未详均可继承。FORM-000365“仙术幽冥引路”与P48相合，前缀不是第二门术；本次仅核相容性，不重签该form整条历史状态或扩审其他幽冥词族。

### NOM-000843 孙狗子 — ready-for-adjudication，受令者不等于肉身原主

实读941全56段、942P1–32；完整称名仅941P5、P8。P5青年呼名命令，P6恭敬应命，P8旁白称“名叫孙狗子”，P20求“少爷救我”；因此不是一次临时“狗子”辱骂，也不是犬只。孙＋狗子可作姓式成分和小名/贱名语体分析，不推出具体孙氏族谱、谁取名或本名是否也如此。

P24–26元神与夺舍肉身被分开处置；P36明确另一巨魔族大汉，P45–51自爆护青年者是后者。旧行未将两位护从或巨魔族原主混成孙狗子，主体判断可继承。轻慢的樱桃发令与卑微称名构成支配关系，不因其窥涅修为而改成庄重姓名。具体命名史仍未知，旧uncertainty已保留，不需补造。

NAME-000167的nickname及孙/狗子中文成分与此相容；“整体按nickname而不按普通姓名路线”不等于结构上禁止记录成分。formal item.notes内曾写不强拆，不应消费为删除已据中文保留的姓式成分；该历史措辞与candidate完整文学notes分开。本轮不使superseded姓名行变成正式现行完成证据。

### NOM-000844 仙府令牌 — 文学行 ready；包/claim词界残留 rework-required

实读942P1–32、943P40–66、944P1–30、985P1–23，覆盖“仙府令”全部6个包含命中；六处均为完整“仙府令牌”，没有一次独立“仙府令”。因此当前final文学行[仙府]＋[令牌]、撤销伪短称的修订可信。这里的“六次”只是这组literal表层的出现数，不是说同物只被指称六次，更不排掉令牌、钥匙、玉简称形。

985P6–14明分交给司徒南的石盘和仍在王林手中的令牌；修改神识防仙府之灵攻击确有原文。965P40–43仙府钥匙/洞府钥匙、986P28与989P31–34仙府玉简，及996P59–63投钥入阵控制第四府，支持沿持有人、入府动作和第四府链核查有界形式。997P13–17凌天候自己的钥匙、998P37–40王林第四府的钥匙，不可因类别同称合成一件。

我也反查601P35–54、631P45–61、632P1–36、636全章及600–640的50个令牌/相关玉简命中段：青霖仙令的四令开府规则与后来第四府链关联远强于普通“功能类似”。601P48–53、636P10–14均牵连同一争夺目标；但636P16–17又另取进入自己洞府的水晶，说明控制物、入府物和令牌不宜只凭同功能一次性全并。旧文学行只禁止自动并项、留同源/别名待核，未断言互不相关，这个保守边界可继承。后继关系审读不能把“缺直接同一性陈述”当作停止追踪对象链的理由，也不能用“尚待核”抹去已经实际出现的连接。

**R-HN6-04最小配套返工：** 0043本item的upstream_or_no_source.rationale仍称完整表层“仙府令”；candidate ZHOR-006765及formal ZHOR-003223仍写“仙府令”并把“具名令牌被producer按后缀噪声拒绝”当小说义。该句是旧生产事故摘要，不是原文器物义。须新建以仙府令牌和具体小说功能为对象的claim后继，并更新新包该rationale；不能原改历史claim或用本文ready替它补签。正式item仍是仙府令，candidate才是已修仙府令牌，正式升迁尚未实施。

FORM490–493及旧accepted-forms文学论述本轮只作上述有限关系兼容检查，不一并批准全部形式或取消其原待裁分条件；青霖仙令相关owner不在六项整条审核范围。844旧词界劳动可继承但不重复计成一次新生产，本次新增的是实际六处检验、关联反证和配套未跟随的发现。

## 三、范围、附属投影及后继责任

文学行4/6 ready、2/6返工是本次反审建议，最终由第三任务逐项裁。当前整item输入还有839/844配套返工，因此不能把“4条文学行ready”报告成4个item正式通过。我没有写新producer、候选表、正式表、收据或gate，没有给任何修后值预签。

附属中文数组按原TSV顺序筛选item839–844；coverage只筛655/932。name-analysis只取中文字段，排除pinyin_form、recommended_strategy、status、review_receipt_id。锁如下，不镜像整表：

| 投影（formal＝data/nomenclature；candidate＝上述staging根） | 行数 | canonical SHA-256 |
| --- | ---: | --- |
| formal/items | 6 | `096B11382DC3820ECD49BC894676287A6C995F9319BD1C431DBA8D6B77D94C67` |
| formal/forms | 0 | `4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945` |
| formal/chinese-origins | 14 | `C1B0BAA780057B6251606BDA8FC8FFB67ADD1C31F5DE8EAA296C7CD804D7836E` |
| formal/name-analysis | 2 | `FBD716DADE70A5AA5935DD528CE092C203210A016E408781E800703ABCB1274F` |
| formal/n0-inventory-coverage | 2 | `780880C9A59A7DB96CC29BFCDC9A39FE20D8AD9928AF40C3739A80C42BAF211D` |
| candidate/items | 6 | `1894886B25CF14439F5EE0B5112818F21E374E7BC98A3C09067DCD980DE05643` |
| candidate/forms | 5 | `5DE1FFBFE6AA001CD6B78CD0AC8857BAB28119CE327C39CAB2949BA34E6E24AB` |
| candidate/chinese-origins | 21 | `BFA18534BB08EEA7CFDAF3452009045A5AA2757F1D0FBD14612504102EA8EBCA` |
| candidate/name-analysis | 2 | `FBD716DADE70A5AA5935DD528CE092C203210A016E408781E800703ABCB1274F` |
| candidate/n0-inventory-coverage | 2 | `6305B9F0944B5E89A15F77B806FD125A5148D4C1270233342D6AF542FEFD8DBE` |

其中formal origins为948–954及3217–3223，candidate另有6759–6765；旧行和successor不混计新研究。forms的5行是365及490–493，formal本六项无forms。两张name表所选中文投影相同、2行均为166/167。全表或历史status存在，不证明这些研究已经现行接受。

关联N0原文学行655 canonical `E5FDCA2E21CF5678DE60E4F2AEDCFB5F7F8CA8130A3EBBBC48984CDC5139993C`、932 canonical `1F2C1D064545ED40CFD7F7A67B384F944DB8B1CC4D9DCA99E3CCAB9B29FA5FD0`，出处为 `m2-n0-final-producer-literary-ledger.jsonl`，文件SHA `ACBAE9E17235ECDFDDFBE89FAE2F568567F31F76DF9FD53047C72B6E21B4FC5F`。只登记明确依赖错误，另链应承担其完整重审。

## 四、实际读源清单与源锁

本次实际阅读 **927个唯一完整critical正文段、8个标题**。不是程序抽关键词后据数量宣称文学成立。程序只在我已显示并读完的以下集合去重、核锚：

- 连续窗口：932P1–64，933P1–20，934P1–60，935P1–60，941P1–56，942P1–32，943P40–66，944P1–30；325P13–29，329P38–44，655P37–59；601P35–54，631P45–61，632P1–36，636P1–66；965P29–54，985P1–23，986P20–40，989P25–35，996P48–65，997P1–20，998P30–45；1005P35–56，1006P1–24，1016P1–18；1190P1–43，1192P38–59，1199P15–40，1488P56–60，1489P1–20，1680P1–10。
- 另全读正文literal包含命中：杏花村8、天山49、战星野35、幽冥引路8、孙狗子2、仙府令6、青霖仙令1；它们与上窗重叠只计一次。再读SU600–640中含“令牌”，或同时含“玉简”且含“青”或“仙府”的50个完整段，包含明确不能误并的青霜信息玉简；不是把50段都当令牌同物。标题读932、934、935、941、942、943、985、1006，均不计入927。
- 上述并集按manifest源顺序投影 `[{paragraph_id,critical_sha256}]` 的canonical为 `AFE7262B331B9EFF4ED13135AF07004D95A13D3815C4F47C32313E86073241E8`。未声称通读这些旁证所在全部章节，更未声称全书复审。源问题战空野及正文其他疑字保持原状。

baseline `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`；critical `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`；paragraphs `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C`；source-units `49FD153FA8C0647812DC5FE9B2306990DAD344F9F32B5DA8DAD8A2C6831455AE`；patches `D12ACAF61DE97180FD5F20DA21E71BAD45176F95C025B7D6D05B23EE68312FBE`。源读自标准pipeline已生成critical/manifest，不另造文本。

AGENTS/治理/路线/schema已完整阅读并按当前身份核验；schema `3986359D71B47A58E52297E5F009717E61EA768500C394F596AB7B24280C0AC6`，pipeline `E8DB58A7A6A036D714A3B295635593287D2155FDF92CC0D7536E487811520DFB`。SRC-MOE-REVISED中文权威辞典登记已核，source registry SHA `E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66`；网页内容只作上述有限典源证据。

本轮仅新建此counter。所有受审生产稿、历史counter、immutable中文、补丁、正式/候选表、receipt及gate不改；未使用英语译本、平台目录或英语命名候选。后继应分别锁定最小新载荷并经真实三任务链，不把发现的错误用更新哈希或改第一人称模板消除。

