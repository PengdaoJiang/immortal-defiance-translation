# 炼气士、吐纳、道则：中文 N1 独立反审

2026-10-03；M2/N1；full-context。已读生产稿、附件及必要上游，称独立反审，不称盲审。生产任务 P 为宿主声明的 `01a1017c-5d26-7bf3-8a0f-83211fc88cdf`；本次 C 的真实 UUID 仅由宿主本次 `thread.started` 绑定，本文不填推测身份，不借 owner、环境 ID 或上游任务代签。

**结论：三项中文释义、构词及限定均建议采用；旧包承接表述须按本反审订正。** 三项共六条拟用主张、全部建议字段及全部来源引用已审，没有抽样。没有发现必须扩查人物、境界或器物全史的争点。凝气、天道所列旧 P/C 与旧 A 不是同版链，因而不能用“旧已审链”担保本次承接；当前原文和本次核实的中文外源足以独立支撑这里实际需要的限定区别。精确消费差分见 [counter-review-diff.json](counter-review-diff.json)。本结论是 C 的采用建议，留第三真实任务裁定锁定 P→C 有效组合；不签 `accepted` 或 `approved`，不声明 M2/M3 完成。

## 受审版本与必要输入

以下相对路径从 `.` 解析。两份受审稿全部读完并核对字节锁。

| 输入 | SHA256 | 实际消费范围 |
| --- | --- | --- |
| `data/nomenclature/discovery/r1-20261003-cultivation-three.producer.md` | `DE63278E4ACE3E40210C5F7E90F1E696E2C51E8EA1803499D691A27A8B28E50E` | 全文，包括输入、旧包、TP、检索接触及交稿限制 |
| 同前缀 `producer-diff.json` | `266442518CE359411142D46244B423CEADD4E395C295B6AC361E10C9F66B3286` | 根字段、三项全字段、六主张、九来源记录（本地及八个外证页面）、读窗及定位计数 |
| `build/zh-critical.txt` | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` | 当前定本字节锁；核七核心锚的实际正文，不通读全书 |
| `build/corpus.sqlite3` | `844A037C7219FD74BC47D474AB8BBD82AFE2E2053303CCB4854EAEEEC67D31ED` | 只读锚点、下列局部窗口、字面定位；metadata 的 critical 锁与上行相同 |
| `AGENTS.md` | `596530D7103A92284DD9294EE4892F3D190414EA721C022D431C6A1C7AF9ABAB` | 根规则全部 |
| `docs/workflow/nomenclature-research.md` | `72670A55EB01D3F5F8CC80348594816D1763B1E936576AEF7981FA7231B75CD1` | 第1—77行 M2/N0/N1、完成标准；第121—133行深度与风险 |
| `data/nomenclature/schema.md` | `3986359D71B47A58E52297E5F009717E61EA768500C394F596AB7B24280C0AC6` | 第1—85行必要字形、字段、来源及 N1 路线合同 |
| `data/governance/schema.md` | `1AE3ADCC9CAAC64E421AF75DF83698413B7D5CE36786CE90D886FBBEE52868C3` | 全部身份、版本及三任务合同；未写收据 |
| `data/research/sources.tsv` | `E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66` | 三条既有来源注册行：LOCAL、MOE、DAOINFO；未改注册表 |

继承 N0 的确切三输入锁均与 P 所列相同：`r1-20261003-n0-995-1006-ten.adjudication.md` 为 `4BCF746C2037809BE6E4B0E3231608032CFFB9358C05718DB9B6826EBAC4CCC9`；同前缀 `producer.json` 为 `C82EBAB92BBDB2A90313C69F5170CC8BDB98F3AD4D7438B508F28B36E7B88E9E`，只消费 `/payload/candidate_proposals/21`、`/23`；`counter-review-diff.json` 为 `45A8EB2751E76D50D4E3DF9BEC81993F243B6688D23CAD67E33656500EE4D655`，只消费 `/candidate_addition_suggestions/0`。N0 A 读取输入／读界说明、道则段及21、23项处置，其他检索回显未拿来重审十范围。道则是 C 提出并经该 A 明确采用的 N0 候选；原 P/C 的历史未接受标签没有覆盖 A 的有效采用，也没有从 N0 推成 N1 接受。

TP 精确版本：`tp4-materials-v2.md` 为 `2D6E648355D54C5C0E4A5FCBD32E350E6BFD27077868D9CB48089AED1CCF71E6`；`materials-v2.json` 为 `63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805`。完整读两形态的 TP-081、145、194、195、196及必要元数据；保留角色讲论、身份披露、图术推定与内外位置的限制，不重跑实验，也不将候选升为正式接受。`[historical staging]/data/source/zh-critical.snapshot.txt` 实测字节锁等于当前 critical；这里是同字节事实，不说固定快照会自动跟随修订。

## 逐主张反审与可直接使用结论

内查的具体影响只在三点：称人会否错译成入门阶位；调息会否添写资源、机制或删条件；准则概念会否错成具体教规、术法或全规则豁免。为此读取局部原文，范围见末节。

| P 主张键／附件位置 | 挑战与证据判断 | 建议处置 |
| --- | --- | --- |
| 气士-本地，`/item_proposals/0/claims/0` | 772P52先写数个问鼎修士被吞，P53白发者随后低评“如今的炼气士”；称词包括这些修士，不能限成低阶炼气期。“元力少”是该人物的比较评价。1004P14—16的冥海话语直接以身份引出古神／炼气士选项，足证分类用途，不证王林唯一身份，也不证两类恒定互斥。 | 保留。局部称人义与角色声源高置信；不用后见姓名或完整修炼制度扩写。 |
| 气士-外源，`/item_proposals/0/claims/1` | 外01整词释义明确称人；外03、04是相关炼养方法背景。即使机构页给炼气以某种内丹阶段位置，也不能把其制度移给小说“炼气士”。`[炼气]＋[士]`的称人中心有据，士不因此成为官职、军衔或受箓资格。 | 保留 `supported-upstream` 提案；源字形并列保存，不新增自由异形／别名。承接旧凝气链的担保表述另订正。 |
| 吐纳-本地，`/item_proposals/1/claims/0` | 11P10—11承接黄衣青年发话及盘膝、鼻间白气，是修炼动作；白龙为比况。17P12直接带“天地灵气”宾语。1006P23先把结晶放旁并退后，不能解释成吞晶或探晶功法。P33—35分开仙力、伤患恢复与元力待补；P35的“若是在外界”“以他的修为”共同限定取天地元力，不能写成瓶内已经完成同样补充。 | 保留。灵气与元力按当地原词分别保留，姿态、资源、修为和地点条件不并成固定机制。 |
| 吐纳-外源，`/item_proposals/1/claims/1` | 外02确有整词炼养义及一般出入、言谈多义；它的口吐鼻纳说明是该词书的传统术法释义，不是本书动作的规定。外03、04可证与服气／导引的文化关联。外07是曹峰对《庄子》有关养形／养神的解释，足以作“不可将传统全部归成一种技术”的反证；不成为每个道家流派的统一定论。 | 保留 `supported-upstream` 提案及 `daoist-philosophical` 路由；正文同时区分相关道教方法背景。不给鼻口路线、生理过程或医疗效力下结论。 |
| 道则-本地，`/item_proposals/2/claims/0` | 995P62—66写元力受压、雕像威压及古神之力爆发；P67无引语标记，以族性排比让“道则”作“畏”的宾语。不能切成言说动词“道”与连词“则”；也没有给雕像专属术法或具体法条命名。叙述强调不畏，并不论证现实效果上的豁免。 | 保留“与道有关的准则／约束”，留具体内容与作用未展开；叙述声源不替换成某人物经典宣言。 |
| 道则-构件，`/item_proposals/2/claims/1` | 外05准则／法度名词义与外06道、天道义域支持组合释义；两个字各有既存义不等于整词已证典源。外05连词与外06量词义可说明跨词风险，三个本书跨词排除继承 N0 A，不伪称本 C 重读。 | 保留 `form`、`classical` 构件路由及有限 `local-authorial-recombination`；后者只管本书的组合用法，不证首创或无历史前例。天道不自动成同指、别名。 |

可直接取用的三句中文结论如下，均受上表限制：

1. **炼气士**：具有炼养文化背景的一类修炼者称词；当前核读用例承担身份分类，不是入门炼气期等级。角色对元力的低评不能变成这类人的恒定定义。
2. **吐纳**：具有传统炼养背景的调息修炼动作；本书可在具体语境中将它与天地灵气或元力吸纳相接。动作、资源、姿态及地点／修为条件分别保留，不添固定口鼻路线或医疗机制。
3. **道则**：995P67独立名词，最低义为与道有关的准则／约束；族性排比强调古神不畏，准则具体内容未展开。中文构件有文化依据，整词古典定名、作者首创和与天道完全同义均未证明。

## 外源逐页处置

本节各页实际访问日均为 **2026-10-03**。七外源键包含八个证据页面，外06两页分别核实。只消费中文正文／编者释义；辞典随页外部小说引文不作见证。行内定位指本次成功打开正文，不把搜索摘要代作正文。

| 键／来源 | 实读定位、主体核查 | 支持范围与处置 |
| --- | --- | --- |
| 外01／`SRC-MOE-REVISED`，[鍊氣士](https://dict.revised.moe.edu.tw/dictView.jsp?ID=64412&q=1&word=%E9%8D%8A) | 教育部词书2021，第六版页面；词目与释义栏。 | 整词称人通行义核实，保留。没有采用所附小说书证，不证首次用词、历史统一职业或本书境界。 |
| 外02／同 ID，[吐納](https://dict.revised.moe.edu.tw/dictView.jsp?ID=54428&la=0&powerMode=0) | 释义1—3及所列典籍名。 | 炼养、一般出入、言谈三义核实，保留；嵇康关联仅是词书书证入口，未核《文选》原典底本。口鼻路径不移成本书规定。 |
| 外03／`SRC-DAOINFO-DB`，[炼气](https://zh.daoinfo.org/index.php?title=%E7%85%89%E6%B0%A3&variant=zh-hans) | 开篇、由来、作用、参考资料；显示 oldid=2401。 | 炼气与呼吸／导引及炼养目的、各派方法差异的机构背景核实，保留。内丹筑基叙述只是页面所述传统；古籍引文、年代及医疗效力未由此独立核真，不进入本书机制。 |
| 外04／同 ID，[修仙的途径](https://zh.daoinfo.org/index.php?title=%E4%BF%AE%E4%BB%99%E7%9A%84%E9%80%94%E5%BE%91&variant=zh-hans) | 炼气和导引节、不忘本末段；显示 oldid=2350。 | 服气／炼气的主要或辅助位置、多种方法与共修关系核实，保留。未将内丹起源年代、服药史或宗教道德要求转成小说制度。 |
| 外05／`SRC-MOE-REVISED`，[則](https://dict.revised.moe.edu.tw/dictView.jsp?ID=9475&la=0&powerMode=0) | 名义1—2、连义1、2、4；另见量词义但没有选作995本义。 | 准则／法度构件及连词反例核实，保留。不是“道则”整词外证；不以构件字的典籍例自动证明组合典源。 |
| 外06-道／同 ID，[道](https://dict.revised.moe.edu.tw/dictView.jsp?ID=1976&word=%3D%E9%81%93) | 中文释义的名义2—4、9、11及动义1。当前回显有英文界面标签，正文仍是中文释义；英语导航不消费。另加 la=0 的同条入口失败。 | 方法／道理、真理、思想／学说、宗教义理及量词／言说区别核实，保留。失败的界面切换不否定已读中文正文，不将言说义或量词义套入995。 |
| 外06-天道／同 ID，[天道](https://dict.revised.moe.edu.tw/dictView.jsp?ID=52878&la=0&powerMode=0) | 第一读音下释义，另看两读音区别。 | 天理与自然法则的相关义域核实，保留。天气／时分义不选为本次背景；不以这个词条证明“道则”整式、同指或完整宇宙法条。 |
| 外07／尚无正式 ID，[曹峰文章](https://phi.ruc.edu.cn/xsyj/sxwk/8f57b400a57842e0a12dbfc9acb03088.htm) | 页面署名与2024-12-18日期、摘要／开篇及第二节首段对《刻意》的讨论；必要上下文。 | 保留为署名学术论述的有限反证。其解释区分养形、养神及更广生命观，不能把呼吸导引当全部道家养生。不是本书取材证据，也不是全学界一致结论。 |

外03、04的资格另核[资料库关于页](https://zh.daoinfo.org/wiki/%E9%81%93%E6%95%99%E6%96%87%E5%8C%96%E4%B8%AD%E5%BF%83%E8%B3%87%E6%96%99%E5%BA%AB:%E9%97%9C%E6%96%BC)：制作主体是蓬瀛仙馆道教文化中心；可作机构专业参考，不冒称大学出版物、具名同行评议文章或古籍校勘本。注册表的 `scholarly` 标签不能单独证明逐页学术作者身份；本次采用的是其机构参考资格和限定内容，P 的降限处理成立。页面列原典只能作为引文出处入口，本文没有直接采用未经回核的古籍字句、最早年代或临床功效。

外07另核[曹峰个人简介](https://phi.ruc.edu.cn/jszy/cf_jszy/cf_grjj/f85bc08f536a49a28b329b6f5a9902b8.htm)的职称、中国哲学教研室及简介，署名学者与大学页面主体可核。附件 `metadata_proposal` 的 `scholarly`／`scholarly-article`／作者／页面日期／发布栏目及有限 allowed_use 均可作为后继注册提案；未核期刊版、页码或同行评议状态，P 没有冒称这些。正式来源 ID 仍须由宿主按既有合同分配；本 C 不新建来源表或审批层。

对道则另作有限推翻尝试：限定 CTP 的“道則”整串检索、限定 CNKI 的“道则”检索，得到若干跨词形态线索，未得到本次可采用的整词名词正文证据。CTP `text.pl?if=gb&node=593214` 打开为403，未拿检索摘要证明其正文、词界或典源；CNKI 未有可用正文进入证据。该检索仅检查是否出现足以推翻有限组合路线的可用外证，不是穷尽检索；没有以失败／未获得证据证明历史上不存在整词。P 保留的“不证首创、不作无上游结案”足以容纳未来合格前例，无须为此追加无限检索。

## 旧包同版性：限定订正，不重开全包

P 所列六个旧文件的字节锁都与现存文件相同；问题不是它抄错文件 SHA，而是所列旧 A 不锁所列旧 C。

| 实际取用条目 | 旧 P/C 核验 | 所列旧 A 的冲突 |
| --- | --- | --- |
| NOM-000052；M2-N1-0003，P `/item_records/11`、C `/item_reviews/11`、A `/item_adjudications/11` | P `A6799E96B819EA25B711719C50B972B44852D802582DF2600D0B44F8DFCB7FFA`；C `6D73137E47858B2740CACAAA9F9B9C0714AC3C818AFEF13235DD006027D812A4`。C 的 producer_output 锁匹配该 P，producer_record 锁也匹配当前条目。P/C receipt 为0454/0455，item subject 为 `E086C5BD8083A1869DFBA8DEBE19090135081F0919967359ED195EC29A22D13C`。 | A 文件 `64249D7318AF79A4B9523A313EB03AED26D497D2BD7F35C446BE51FC50B5577F` 引的是0334/0335，review_output 为 `745492C2F4072E4236715606E212F726C6CCE43BD9B0096D21FC7D3B7E1D5FBF`，不是该 C；item subject 为 `144E5C0C4107948BAEC021982732BF331F53B3B4EE916541F37FEDD6CB0CD192`，也不同。 |
| NOM-000197；M2-N1-0010，P `/item_records/16`、C `/item_reviews/16`、A `/item_adjudications/16` | P `061A88C0F50AB255CF276EE62807ECB95753C57921766ABC59EBC4A78F390073`；C `AB858064D37143EC74EDF3D79E9AC31972A7EA5441CD0BF1DCE39BB92C7EB5C9`。C 的 producer_output 及该条记录锁匹配。P/C receipt 为0475/0476，item subject 为 `C43A32D4817C8D9DC9B00900296F0565EF49F06D44027888B002952BEF78B952`。 | A 文件 `9ED109E3284D1A64881CFB281096966F1DB1DD10C7A59F3D20D182332FF381E5` 引的是0355/0356，review_output 为 `2DDB607CF197073199F9BC230D463B2EC4C0E7FC8BC0A6E5359C828FDF59C96F`；item subject 为 `278C7C8CB11584D210796F2173BA11E940804A0CF165175BC57F7EE619B00721`，不锁当前 P/C。 |

两组路径均为 `data/nomenclature/batches/M2-N1-0003.m2-repair-20260828.*.json`／`M2-N1-0010.m2-repair-20260828.*.json`。表中省略的 receipt 前缀均为 `RCP-20260828-`。这里只报告本次实际承接处，不据此裁整个旧包、改旧接受状态或新建全包返工任务。

本次有效承接限度：凝气的基础境界／过程与书名子串区别，与17P11—13直接定义一致，本 C 已为避免误并炼气士而核实；不承接完整层数、晋阶规则或旧上游原典的正式支持状态。天道只提供相关道理／秩序意义场和“不能统一教义”的保守边界，当前外05、06另有独立中文依据；不承接其全书价值史、所有角色理解或那份旧链的接受保证。旧天道 P 提到的 ID=52885 引用未在本 C 采用；当前使用的是已打开核实的 ID=52878，不能默认为回核了旧 URL。

`m2-core-chinese-upstream-v1.jsonl` 字节锁 `6C343B71CDB226AD019EE822705BFD127E613BA729DF45C333B22ABFB0323059`，只读 M2CU-0008。其中 CTP Wiki/OCR 书证仍是待回核线索；这份反审没有用它证明三对象的直接出处，也未为它另开研究。P 关于上述旧链不承担正式治理有效性的限定应保留，并明确增加“本次不承接同版已裁资格”。三个精确文字叠加见附件；受审 P 原文件保持冻结。

## 附件全部字段处置

三项 `candidate_key`、继承 pointer、N0 有效采用与相应首锚相互吻合；null 的正式 item_id、producer_task_id 与空 formal_ids_created 是未正式写入的事实，真实 P 由宿主绑定，不在这里伪造 ID。`dossier=producer.md` 是 P 交稿时的本地名称，宿主归档名是本次锁定前缀的 producer.md；本文按确切路径和双哈希绑定，不将其当不存在的研究正文。

| 建议字段组 | 炼气士 | 吐纳 | 道则 | 处置 |
| --- | --- | --- | --- | --- |
| zh_form／kind／first_source_unit／context_anchor | 炼气士；cultural-concept；772／P53 | 吐纳；cultural-concept；11／P11 | 道则；cultural-concept；995／P67 | 继承已裁 N0，不改为人名、realm、专门 technique 或教规名称。 |
| depth／cultural_density／recurrence_scope／mistranslation_risk | B／medium／cross-volume／high | B／medium／whole-book／high | C／medium／single／medium | 枚举相符，路由合理；single 指一个已裁独立词例，不指只有一个字面命中。等级及计数不替代文学判断。 |
| source_status／alignment_issue_ids／research_status | clean／[]／zh-researching | clean／[]／zh-researching | clean／[]／zh-researching | 对本词首锚没有新增源疑；引用句中的其他现行字面不授权顺手校改。未提前标 zh-reviewed 或 approved。 |

全部 morphology、novel_sense、origin_route_proposal、六条 claim 的 type／lineage／proposed 状态／text／来源键／anchors／访问日，及 counterexamples_and_limits、related_existing_items、confidence、dossier_section 均逐项审理。建议保留三项字段及六主张，没有未说明的字段删除。NOM-000052、NOM-000197只作词族关联，不登记自由别名或概念合并。`authorial-recombination`的本地 claim 分类与道则的有限终端路线均由正文限制解释，不形成“作者首造”主张；吐纳的哲学路由也没有取消宗教方法背景。来源键全部能在本附件解析，外06两键不混作一个整词证据；外07的正式 ID 为空已明说，不冒充可直接入 supported 表行。

根 status、scope_note、review_required、stop_state 及实际读窗没有阶段越权。六主张数量只描述受审集合，不是文学通过率。三項 origin_route 是提案，C 建议采用也不自动使 claims 变成 supported。身份、来源 ID、subject 和收据的正式写入仅宿主在既有链与 QA 中处理，不为研究提案增加审批层。

## 实际读界、复算与停止

本 C 直接读当前正文25段：11P9—11、17P11—13、772P51—53、995P62—67、1004P13—16、1006P22—24、P33—35。没有读整章或十范围，没有读全部52／471命中。三个道则跨词反例593P39、963P13、1329P48只继承指定 N0 A 的已核结论，没有伪称本 C 重读。

七核心段与当前库记录及 critical 正文逐字相符，SHA256分别为：772P53 `6EA1397EB22F0DB8D5F709121DDFDA9A6B951C48BB9CCD03154E5AFF1AB570B9`；1004P15 `891D9853D104419FA646BA1670D60A5D35744EC7D64F4A4F5DFF311A43DC6CD4`；11P11 `1357A7BB9CB74E872A5CD92B9286052B4153CB8D8C963F7B34E0A3C9BEB2A118`；17P12 `D6C01EEF2BCD34A409A12C044D8E0D4C8B9209F5585A4CEC1A398421C56A8008`；1006P23 `F5523AB6DC609D7F83709FD0DD9FB6AA4C4DF0AD204ABDA3790B3B8A4925F6C4`；1006P35 `798649F7BD0DCC560FD606F08837FCB17EC4806725DC1E1F0D31FFE9241B6ACC`；995P67 `AF019F66CE11062AF541609D5238A44BEBD5FB351CB97FD1812BD90582170584`。没有需要文本迁移的差异。

只读字面复算与 P 相符：炼气士52段／3卷，首末772P53／1206P22；吐纳471段／13卷，首末11P11／2072P13；道则4字面段，独立词例1由已裁词界与本次995局部核读承担。复算并非全用法适配，也不排除未知漏形。M3的全对象／全用法审理仍须在 M1/M2分别通过后承担，本文不提前完成它。

本次本地来源 `SRC-LOCAL-CRITICAL` 访问日为2026-10-03；TP及旧材料的历史日期、字节锁和署名原样保留。网页失败只记录失败，不升级摘要；检索回显的 CTP 英文界面／功能提示未作 M2 证据或英语命名依据。没有使用《仙逆》英译、平台目录或外部小说见证。未重读宿主已摘入的续行页及历史，未派生辅助或另设服务，未写 P、正式源表、收据、gate、代码或补丁。本 job 的两件产物核验后冻结交稿停止。
