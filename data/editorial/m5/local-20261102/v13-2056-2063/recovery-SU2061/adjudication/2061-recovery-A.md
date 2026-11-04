# SU-002061 恢复接续独立 A

role: adjudicator  
actual_task_id: /root/adjudicate_unit_2061  
date_utc: 2026-11-04  
context_policy: isolated-context；由本案指定工件起读，不继承原作者会话推理  
scope: 两完整局部联合 P0001/P0025；另核完整66段继承稿、源锚、章题、注态和新旧责任，判断完整 M5 draft 的可接收性  
disposition: ADOPT_BOTH_EXACT_JOINTS_WITH_STATED_LIMITS; COMPLETE_DRAFT_READY_FOR_FORMAL_RECEPTION  
state: 未冻结工作稿；未正式接收，不是 accepted、review、approved、全卷 DRAFT complete 或 M6/M7

## 可直接采用的结论

采用原 P1 的完整195 B英文与显式空注；采用原 P25 的完整365 B英文与完整202 B必注。两处都不要求返 P 改正文或注。采用新 C 的支持，但其所列意象损失、英文解释性选择及中文未决必须一起保留。

继承 P 所交 SU-002061.json（20805 B，SHA-256 **41021b74f8865d0a46f722ec58fbd5dbb06a0ec7f5c26e8dd119a33498e9b4f1**）确为完整66段，全部 segment 对象与原 P 的有效 working 逐项相同。唯一差分是原本缺席的顶层 notes 键被新增；没有替换任何正文、段注或源锚。原 P 的六处未冻自修已经在正确底稿中，不得回退到更早 candidates。

本 A 实际完整对读66段源英，又从这份继承 JSON 单独输出章题和完整英文连读。未发现需返 P 的新增意义、指代、披露、时序或声音问题。因此从本案文学与完整性范围看，**可作为完整 M5 draft 进入唯一正式写入者的接收流程**，不是只能接两段，也不是本 A 已完成安装或准许改成 accepted。正式置域、准确字节确认和原有 QA/接收职责仍由 root 按既有合同办理。

## 一、输入身份、核源与实际阅读

原 P 为 **/root/resume_1315_1322_drafts**；新继承 P 为 **/root/draft_unit_2072**；新 C 为 **/root/review_unit_2061**；本 A 为 **/root/adjudicate_unit_2061**。四个身份和贡献分开。任务名中的2072不改变继承 P 本件明确承担的2061范围。本 A 不是找回的旧 A，不宣称旧 C/A 原本不存在，也不把新 C 的工作转署原作者。

以下正式仓路径以 immortal-defiance-translation 为根，临时路径是本次实际读取来源，不冒称已冻结的永久依赖。详细字节锁在同目录 verification.json。

- 原完整 P：data/editorial/m5/local-20261102/v13-2056-2063/local-issues-02/producer/2061-fortress-and-surrounding-P.md，9214 B，9733f3b2ef0b37be9a41e090e42750de1a61b1ef4eb81241421d29fb87d8bf8b。全文实读，含两完整联合、比较、实际损失、源面未决及同章接口。
- 两完整 carrier：同目录2061-fortress-and-surrounding-carriers.jsonl，1780 B，81b14187a83389e57a1e31475183661b1c47f43c7246b999f6a22d370b6eac5f。两行全中文、全英文及完整注态实读，并逐字核入当前 whole。
- 原研究：data/research/m5/local-20261103/2061-fortress-P-sources.md，1577 B，762df5e97bc98e616bc2351f78bd5508ffd6fd19f8a5d60e52ede91411daedcb。全文实读，并于2026-11-04直接打开其中三个教育部网页，范围与下文所列相同。
- 原工作底稿：recovered-wip/recovery-candidates/workspace/v13-2056-2063-resumed/working/SU-002061.json，20095 B，7544d3e50f4d803f8a8ef757ce58a089eb5af73412c1f52a650092a151ed5647；同根 work-state.md 亦全文读。2061停点确指这个 whole 与六处自修。原先全章阅读、自核与创作仍归原 P，不因恢复改署。
- 新 C：review-unit-2061-recovery-C/2061-recovery-C.md，17191 B，8215543247237332ce7ea87e5f562f813bc93e17973e04cf6f80f214e77054fe。全文实读，含66段实际审读判断、英语连读、两争点、同锚名链及恢复搜索的有限边界。
- 新继承 P：[historical staging path omitted]，7492 B，b6febd748a872f53ccc1456d20f612db13aaa8515e2152256aa853d53f0ee49b；同目录 delta.json、evidence.json 全文实读。其对新 C 的实际消费及逐项回应归该新 P。
- 本次全稿：上述 [historical staging path omitted]，准确 whole 如页首。不是较早 candidates，不是另一个英文导出或仅凭摘要判断。

本 A 用正式 novel_pipeline._current_corpus_for_assembly 的只读路径从基线与现行补丁生成内存 critical。SU2061 的66个完整 paragraph 记录，与 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl 中相同单元及恢复 source-reading.json 逐一相等；不是只比较 unit 总 hash。该恢复源已用于本 A 全66段实际对读，当前相等核验保证所读没有源漂移。

单元为 V13/display2070/occ1，《你是司徒南！》，heading125758，正文125759–125824。unit critical **F93DEDD3A9B39533BFEE118ACC2F27B4205E0E420522B5781384E49F044EC7FE**；anchor **D9FDD2E6DC5E83DE4F2669C1686C9D026C78FE2F0D75882B63A67CE448BC44BB**；whole critical **B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0**。仅P4有PATCH-GLOBAL-0141，critical为“一幅地图”；P1/P25均无patch。unit.patch_ids空表不被误读成全章无补丁。

另实读SU2060 P48–54和SU2062 P1–8中文作为接口：前者南王畏惧进营与王林认出司南，后者由今生牵挂理解轮回。本 A 不代签相邻单元。AGENTS、治理章程、现行风格指南及M5生产合同均已读；本案全章核读是恢复接续和完整draft接收判断，不是启动全卷M6。

## 二、A01／P0001：采用完整原联合，接受有界意象轻化和空注

完整源段、译文及空注以原 carrier 为准，本件不另复制载荷。源P1 line125759，critical **6AB0CB3DE1E4CE00CEAE787DADA97580CC97A7F5746D2564CC4C68D973520F21**。195 B英文 SHA **a5910158b8b69dca379d409b2bfa3b91b769449b271b304d055c798bbc0acc6b**；显式空注0 B，SHA **e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855**。

本句不是军事性能判定，而是夜营给人的感觉。巡逻造成秩序，也造成防御严密的印象。现译将order和seem as impregnable as a fortress并列，保住两种感受；seem使不可攻破仍是表象，as维持比况。后面P8突然出现、P17–18守卫未见来路，正可穿破这种凡人军营的森严印象，不与前文形成译者新增的客观矛盾。

最强反案是保金属城墙和沸水护城河。该反案能保具体文化物象，并非一用便会误作帐外真实设施；本 A 不采纳那种过强排除理由。当前fortress只保设防空间，没有恢复金／汤两个实物意象。删象是实质损失，不因英语顺便宣称完美等值。

但此处成语没有在下文继续作金属、热水、城池或术法的具体展开，也没有字形游戏。其当前作用是简短建立有秩序而似不可侵的军事夜景。若在开场展开两种材料，读者会比原段更长地停驻典故画面；相比之下，单用well guarded又不足承其强度。当前原句保强度、军防场域与表象层级，损失在这个完整场景中可承。本 A 因此采用原 P 的有损轻化和新 C 的支持，并同意notes明确为空。不能据此给全书同成语发固定删象许可，更不能把缺键等同这次经过判断的空注。

本 A 外证实读限于辞书的构形与比喻解释，不证明小说直接借用某段古书。三个网页同属教育部辞书系统，不是三份独立历史见证：

- [教育部成语典：固若金汤](https://dict.idioms.moe.edu.tw/idiomView.jsp?ID=6626&la=0&webMd=1)，正文L34–38支持严密防守的比喻。
- [教育部国语辞典简编本：固若金汤](https://dict.concised.moe.edu.tw/dictView.jsp?ID=16810&la=0&powerMode=1)，L30–35同样支持该义。
- [教育部成语典：金城汤池](https://dict.idioms.moe.edu.tw/idiomView.jsp?ID=1413&la=0&webMd=1)，L29–41及典故说明支持金属城、沸水护城河的构形与防御图像。未读《汉书》《孙子》整篇，不据转引认定小说的直接典源。

## 三、A02／P0025：采用完整原英文＋完整必注，解释不等校字

源P25 line125783，critical **4F5912E550B5B43872A06EAB305349C3B8B544A10621971E3B1709697F19C9FD**。365 B英文 SHA **87b1ead0978073c77f84e9e0812f8c2117c76992355c7d2582bc08a2e9c2884f**；202 B必注 SHA **5d2eb0ea7f9cffda990083c210d238779776da6dc6621d38fab4238abdd57f97**。采用范围是这两个完整字符串的联合。

critical仍有“阵阵脚步上传来”和“包围了额无数军兵”。本 A 不判上已校为声，不判额已删，不把英文自然可读当中文修订证据。读成上方脚步可较直保方向，但会确定增加帐顶或其它垂直位置；本场虽不能逻辑排除这样的奇幻动作，实际叙述却只给帐外急动、军士聚集、将军全到、不敢进帐及严密围绕。将帐外处所强作围者、无数军兵作被围者，也不能比这些连续动作更好地解释场面。当前countless soldiers...around the tent由这些明确关系支撑，是解释性选取，不是声称每个字都被无损翻出。

footsteps came in wave after wave保存脚步的反复传来，Figures hurried to and fro承急动；短时段仍是刚才几句话，而不是P27才展开的近一整夜。All the senior generals不把所有军士升成将军。as though facing a formidable enemy保如临的认识层级，不宣称外敌实到；none dared enter without leave在这里表达不敢擅入，没有另添一条正式禁入命令。tight cordon使只能严密围绕仍有具体动作落点，没有凭空拔剑、突击或包围王林本人。

完整注确实逐一显示上／额及当前英语跟随帐外围守场景。末尾neither irregularity is resolved只可理解为中文疑点未解决，不能读成英文没有解释性选择。原 P、新 C、新继承 P 均承认主文没有保可能的上向关系及额部显形；本 A 采用这一限定。仅保该注而宣称正文无损，或仅取正文而丢弃该注，都不是本裁定许可的版本。

## 四、完整66段、题名与连续英文

以下是本 A 实际全段核读后按场景归并的判断，不是以两处局部准入代签其余64段，也不是机械计数得出的全章通过。

- **P1–13**：夜营、已熄灯帐、中心帅帐与独处老将的空间能连续建立。P5–6对南王的鄙夷是司南的感觉；P7 voice的amused and unhurried保声音从容。P11现稿明确old general's memories，不让未醒记忆挂到王林；对突然来客的镇定和P12真正平静相接。
- **P14–28**：索酒、取酒、守卫惊愕、退下与双方喝酒的动作次序清楚。P22仍是老将判断军士即便出手也无用，不新增失败战斗。P23相逢故友之乐与残魂所得、玄罗陪伴分开。P25处置如上。P26 like a flood rising to the heavens保滔天比况，seemed不将火光变化定为实际法术；P27近整夜及若无笑声恐已闯入的反事实保，P28疑惑不被译成已消警戒。
- **P29–38**：凡人难达山海、王林条件式回应、对方推测修士后点头的认识顺序仍在。P33长时间从句可读为多个黎明现象共同构成By the time的范围，未凭标点多造一夜。它稍密，本 A 同意C将其列为非必改风格成本。P34杀道古皇尊后以一命报恩，不写成王林献出自己的命；P36的if与P37–38的似／仿佛保住尚未开启记忆的半熟悉状态。
- **P39–54**：Situ先在发话和叙述出现，随后老将问是谁；P47已由名单明说Situ Nan，P49疑问，P51回答。章题You Are Situ Nan!有感叹，正文“I am Situ Nan?”有犹疑，两者不被统一。P52信服的原因是灵魂感觉、熟悉与故事；P53仙人不骗凡人仍是老将个人判断。P54信而难接受的张力保，Sinan今生身份不被前生抹去。
- **P55–60**：that service began保祖父、父亲、儿辈的追随和战死接续，避免让同一军士活过三代。五十万是当前人物原数，不用前章“近”来改本章。P56关切军士去向、门帘打开、喝退众人的动作相接；P57重生次数与一世牵挂相抵。P58道歉顺接老将自己的选择，未错接为王林选择；P60实际先喝三坛再坚定请求，现稿改英语语序没有挪动事件。
- **P61–66**：再次深夜、王林到空中、回望、老将出帐仰望分位明确。P62此生无憾与成为南王两项均保。P64等做够王爷再相聚，不新增日期或承诺立刻回归。末段Boys／Muster／damned／Damn him与反复Prince of the South保存粗豪和执念；不机械复刻每一个老子，也未现代网络化。P65–66跨段连续引语的开合成立。

单独完整英文连读中，夜谈、往事、身份冲击、今世军旅责任和豪放收束可以跟随。P40/P57/P61的complicated expression略直译，P33句法偏密，都未造成需在本次恢复中返工的实质歧义；不因个人润色偏好改动原有效工作。采用C的“无新增必改正文”结论及新P不扩写、不过度统一数字或称谓的回应。

## 五、未变命名接口与实际继承边界

本案完整有效的局部P/C链已经全文读。上游命名未变，不因本次全稿恢复重开全部M3。本人额外核读当前PERSONS98及其C/A，原persons inherited-decisions.md的Sinan完整行、item-review对应行和完整旧adjudication.md；另读0078 representation完整旧A。Sinan是今生全名，不机械分Si Nan或译为指南器，Situ复姓不拆，短称不强补Nan。当前旧记录对P49的概括不能压过实际P39称Situ和P47明说Situ Nan。本案按实际中文披露，并未提前改写尚未揭露处。

当前TITLES28/66的相关本书义、主选及C/A亦核读。Prince of the South按王爵和既有持有者使用，现有南王与欲称王的司南不是一个人；Imperial Venerable在P34为道古政治称号，不把王林自动认证为继位者。本 A 没有把当前指针中未展开的每个历史原件说成自己已逐件重读；完整不变命名依赖及外源限度继承本案原P和新C所读有效链，不产生新的命名判断。

**P33 Demon Scorpion Province的同锚旧阳性另直接核实**：M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md第527行完整相关段；同包01a11617-3144-7942-ac64-85f15ffa55a8/additional-uses.md逻辑62及counter-review.md G1–G8；M3-places-20261011-delegated-final/additional-adjudication.tsv的C_line=62与adjudication.md A01–A05、A10相关完整节。旧链确已支持这个真实表层，并保与Green Demon Province可能情境同指的未决。当前使用不是新造第二确定政区，也不是把中文绿魔／魔蝎校清。本 A 继承该旧判断，不重签旧A、不创造新词案。

Zhao／Vermilion Bird Planet／Wuxuan的国家与星体层级、Celestial Bull Province现行形、Qingshui及其余未变准根沿原P／新C的有效限制继承。当前PLACES对应C/A项仅用作当前继承状态核读，不把含original_record_ref的投影索引冒称旧全文亲读；本A没有另作外源或身份合并主张。

## 六、新旧责任、可接收范围与正式出口

1. 原P的66段正文、两联合、六处自修、源英自核与连读历史仍属原P。新继承P没有新写这些段落，也没有让原P读到2026-11-04的新C；其实际承担的是恢复稿准确继承、亲读新C、回应限制及本次whole责任。
2. 新C审的是准确20095 B working。继承whole虽然在C之后新增顶层notes，但66段对象和两联合完全不变。本A已直接审这项元信息差分及继承说明，未把C没见过的新顶层notes谎称为C的原始审查对象。这个准确相等继承不要求仅因新增生产说明而重审66段。
3. 全稿status仍为draft。两局部联合已在本A给出明确有界采用，无新增文学返修；因此可接完整66段draft。这里不产生单章accepted收据，不替代全书M5／卷包合同，不解除任何与本案无关的hold。
4. 顶层notes的“adjudication pending／unfrozen”记录的是继承P交付时状态，本A不倒写它。正式出口应在必要原件落到已有领域后核准确版本，交真实继承P消费本A并确认实际接收稿或另件收尾生产说明。若只需更新生产状态／正式地址，应把元信息差分明列并由该P确认；不能将其改写成原作者已读本A，也不能冒称正文已accepted。不因此要求重译、重走全66段或另造一套流程。
5. 本件仅为临时未冻结A。必要输入／本A等由root置于既有2061领域后再作准确字节确认，正式QA和接收仍按原管线。本A的verification.json只核source、身份、覆盖、源patch、差分与两联合字节，不冒充完整translation-qa。

本次只写adjudicate-unit-2061-recovery-A临时目录；不改正式仓、原源、旧P/C、命名表、状态台账或收据，不提交、不上传，不启动M6/M7。
