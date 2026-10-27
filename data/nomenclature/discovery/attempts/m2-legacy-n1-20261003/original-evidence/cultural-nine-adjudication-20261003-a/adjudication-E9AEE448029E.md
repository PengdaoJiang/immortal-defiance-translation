# 炼气士、吐纳、道则：中文 N1 第三裁定

2026-10-03；M2/N1；full-context。职责全集为本份三对象、六主张、九条来源引用、全部提案字段及 C 差分，已全部审理。

**裁定：接受三对象的有限中文 N1 结论，采用 C 的三处承接订正；唯一有效组合见末节。** 原 P 中凭“旧已审链”保证承接资格的表述不得原样消费。该问题已由本 A 独立核实，现有当地原文及本次中文外证足以支撑所需区别，无须重开凝气、天道旧全包。本裁不把旧包问题标成已修复，也不撤销旧历史状态。

P 真实任务 UUID：`01a1017c-5d26-7bf3-8a0f-83211fc88cdf`；C：`01a10196-bdd5-7b42-bed7-f6f9f5ed1a5c`，均据宿主声明。本 A 的真实身份仅由宿主本次 `thread.started` 绑定，本文不猜 UUID，不借 owner、继承环境 ID 或上游任务代签。已读 P/C，非盲审。此处“接受”是本裁对锁定文学提案的明确处置；build 交稿不自动成为正式 accepted，不产生 approved 状态，不声明整个 M2 或 M3 通过。

## 受审版本及现行规则

以下路径均相对于 `.`；同前缀指 `data/nomenclature/discovery/r1-20261003-cultivation-three.`。四件均全文读完、核对实际字节 SHA256，与派工声明一致。

| 受审输入 | SHA256 |
| --- | --- |
| `data/nomenclature/discovery/r1-20261003-cultivation-three.producer.md` | `DE63278E4ACE3E40210C5F7E90F1E696E2C51E8EA1803499D691A27A8B28E50E` |
| 同前缀 `producer-diff.json` | `266442518CE359411142D46244B423CEADD4E395C295B6AC361E10C9F66B3286` |
| 同前缀 `counter-review.md` | `6ECC46EF32A7A46123FFCACBAA0372CDB218A03F04AD872E6F391C1996BA9FDD` |
| 同前缀 `counter-review-diff.json` | `DCB1B3B5D76989A510A34AF4A01C2E69A590F2D8760A31EFB470F85B3436CC09` |
| `build/zh-critical.txt` | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| `build/corpus.sqlite3` | `844A037C7219FD74BC47D474AB8BBD82AFE2E2053303CCB4854EAEEEC67D31ED` |

当前库的 `metadata.critical_sha256` 等于上述定本锁。数据库以只读模式打开；25 段实际核读文本均逐字匹配当前 critical 的唯一完整行，段落文本哈希也相符。数据库 `source_line` 不作为修订后文本的物理行号使用。

先全文读根 `AGENTS.md`，锁为 `596530D7103A92284DD9294EE4892F3D190414EA721C022D431C6A1C7AF9ABAB`。读取现行 `docs/workflow/nomenclature-research.md` 的职责分工、M2/N0/N1、阶段 II 完成标准和研究深度；本次实际文件锁为 `069AF40E8EABD4090B1D3983402AAD80111C2054BC1EE96203AA18586F876FCB`，与 P/C 当时记录的 `72670A55EB01D3F5F8CC80348594816D1763B1E936576AEF7981FA7231B75CD1` 不同。本裁按当前明确的三任务文学审理、主任务受控装配和有限内查职责作判断，不倒写 P/C 当时规则版本，不因规则文件换版自动重跑研究。读取中回显的通用 M3 说明未用于启动英语工作。

必要合同为 `data/nomenclature/schema.md` 第1—85行，锁 `3986359D71B47A58E52297E5F009717E61EA768500C394F596AB7B24280C0AC6`；`data/governance/schema.md` 全文，锁 `1AE3ADCC9CAAC64E421AF75DF83698413B7D5CE36786CE90D886FBBEE52868C3`。既有来源表 `data/research/sources.tsv` 锁 `E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66`，本次只消费 LOCAL、MOE、DAOINFO 三行及其来源使用限制。

## 三对象与六主张的处置

下表路径均指 P 的 `producer-diff.json`。三个完整对象均接受，接受不取代下文逐主张限制。

| 对象／候选键 | 对象处置、构词与有效中文结论 | 来源路线 |
| --- | --- | --- |
| `/item_proposals/0`；`炼气士\|SU-000772-P0053\|SU-000772` | 接受。`[炼气]＋[士]`以人为中心，称具有炼养背景的一类修炼者；当地为身份分类，不是入门炼气期等级。保留白发者低评与冥海身份选项的声源，不把元力少定义成全类属性。 | 接受 `supported-upstream` 的中文论证；不宣布历史统一职业、宗派或直接借用。 |
| `/item_proposals/1`；`吐纳\|SU-000011-P0011\|SU-000011` | 接受。`[吐]＋[纳]`的出入动作组合已形成炼养调息用词；本书可在当地条件下接灵气或元力吸纳。资源、动作、姿态和修为／地点条件各保原位。 | 接受 `supported-upstream`；保传统背景，拒绝固定口鼻机制、医疗效果及术名化。 |
| `/item_proposals/2`；`道则\|SU-000995-P0067\|SU-000995` | 接受。`[道]＋[则]`以准则名词为中心，995P67独立作“畏”的宾语；最低义为与道有关的准则／约束，具体内容未展开。 | 接受有限 `local-authorial-recombination`；已有构件义域支持组合解释，不证整词典源、作者首造或无历史前例。 |

为检验接受边界，本 A 的追加内查只解决称人／阶位错并、资源及条件添删、独立名词／具体教规错解三个问题；不延伸人物史、修炼制度史或器物史。

| 主张键／P 路径 | 本 A 判断与理由 | 明确处置 |
| --- | --- | --- |
| 气士-本地；`/item_proposals/0/claims/0` | 772P52写被吞者为数个问鼎修士，P53承接作低评，足以反驳把炼气士缩成低阶炼气期。1004P14—16中冥海以身份引出两选项，句子不裁王林唯一身份，也不证明两类绝对互斥。 | 接受 `novel-sense`／`authorial-recombination` 及原主张文字、三锚；分类标签不含首创判断。 |
| 气士-外源；`/item_proposals/0/claims/1` | 外01有整词称人释义；外03、04只供炼气、导引与修行背景，不能把其内丹阶段位置移植到小说身份。源字形“鍊氣士”“煉氣”说明意义对应，不授权改本书原字或新登记自由异形。 | 接受 `established-sense`／`daoist-religious` 及三外证键；士不扩成官职、军衔或受箓资格。 |
| 吐纳-本地；`/item_proposals/1/claims/0` | 11P10—11主语是黄衣青年，盘膝及鼻间白气支持修炼动作，白龙是比况。17P12直接接天地灵气。1006P23放下结晶并退后，不是吞晶或探晶术；P33—35区分仙力恢复与元力待补，“若是在外界”“以他的修为”均不可删。 | 接受 `novel-sense`／`authorial-recombination` 及四锚。不得写成当前瓶内已获得同样元力补充，不混灵气、元力与仙力。 |
| 吐纳-外源；`/item_proposals/1/claims/1` | 外02证整词炼养义且列其他义；外03、04提供相邻方法背景。外07是曹峰对《刻意》等的解释，可反驳把全部道家养生压成单一调息技术，不承担全学界一致判断。 | 接受 `established-sense`／`daoist-philosophical` 及四外证键；正文宗教方法背景同时有效。词书的口鼻路线不成为小说操作规定。 |
| 道则-本地；`/item_proposals/2/claims/0` | 995P62—66为元力受压、雕像威压及古神之力爆发，P67没有人物引语标记，是叙述中的族性排比。它没有命名雕像专属术法、列明法条，或证明古神实际豁免所有规则。 | 接受 `novel-sense`／`authorial-recombination` 及四锚。保“不畏”的立场力度与准则内容留白。 |
| 道则-构件；`/item_proposals/2/claims/1` | 外05的名词义、外06的相关意义场可解释组合；“则”的连词义与“道”的量词义能说明跨词风险，却不能替代995句法。构件有据不使整词自动成为古典固定名词。 | 接受 `form`／`classical` 及三个外证键，严格限构件背景；不并天道为同指、别名或神灵法令。 |

六主张的 `status=proposed`、`access_date=2026-10-03` 在冻结 P 中原样保留；本文裁明其中文内容可采用，不在辅助 job 改成正式 `supported`。本地锚点完整性已经核对，外证关联均能解析。

## 全部字段及继承边界

| P 字段组 | 炼气士 | 吐纳 | 道则 | 裁定 |
| --- | --- | --- | --- | --- |
| `zh_form/kind/first_source_unit/context_anchor` | 炼气士／cultural-concept／SU-000772／P0053 | 吐纳／cultural-concept／SU-000011／P0011 | 道则／cultural-concept／SU-000995／P0067 | 全部保留；三项均非个人本名，无须制造姓名结构行。 |
| `depth/cultural_density/recurrence_scope/mistranslation_risk` | B／medium／cross-volume／high | B／medium／whole-book／high | C／medium／single／medium | 全部保留，属风险路由。道则 single 指已裁独立词例，非字面仅命中一段；频次不证明同义或完成率。 |
| `source_status/alignment_issue_ids/research_status` | clean／[]／zh-researching | clean／[]／zh-researching | clean／[]／zh-researching | 全部保留；无新增本词源疑。句中其他字面不据此顺手校改。 |
| `inherited_pointer/inherited_n0_disposition` | N0 P `/payload/candidate_proposals/21`，已裁采用 | N0 P `/payload/candidate_proposals/23`，已裁采用 | N0 C `/candidate_addition_suggestions/0`，经 N0 A 采用 | 全部保留；P/C 原始未接受标签仍是历史，不能抹除后续 N0 A 的明确采用。 |
| `related_existing_items` | NOM-000052 | NOM-000052 | NOM-000197 | 仅保词族关联；不合并概念、不生成自由别名、不担保旧包同版链有效。 |

三项 `candidate_key`、空 `item_id`、`morphology`、`novel_sense`、`origin_route_proposal`、`counterexamples_and_limits`、`confidence`、`dossier_section` 逐项保留，语义依据见前两表。修士、呼吸、调息、打坐、炼气、服气、规则／准则／法则各为不同层次的近项，不因释义接近自动登记成同一称名或功法。高置信限已核当地语义及来源背景，不扩至全部命中同用。

P 根字段 `stage/status/producer_task_id/identity_binding/formal_ids_created/current_critical_sha256/dossier/scope_note/n0_input_locks/source_references/actual_body_read_windows/literal_location_only/review_required/stop_state` 均已审。空身份和正式 ID 是原始交稿状态，保留；实际 P 身份由宿主声明绑定。`dossier=producer.md` 按本裁锁定的正式前缀文件解析。原根状态、待审说明及停工文字不冒充本次裁定后的正式状态。C 根字段、三个 `candidate_dispositions`、空 `producer_diff_json_field_changes`、全部来源键、日期、读界和停止说明同样保留为其真实审稿记录；其“建议采用”由本裁明确处置，不倒署为 C 自裁。

N0 三输入的实际锁与 P/C 相符：`data/nomenclature/discovery/r1-20261003-n0-995-1006-ten.adjudication.md` 为 `4BCF746C2037809BE6E4B0E3231608032CFFB9358C05718DB9B6826EBAC4CCC9`，同前缀 `producer.json` 为 `C82EBAB92BBDB2A90313C69F5170CC8BDB98F3AD4D7438B508F28B36E7B88E9E`，`counter-review-diff.json` 为 `45A8EB2751E76D50D4E3DF9BEC81993F243B6688D23CAD67E33656500EE4D655`。本次读上述三候选及 N0 A 相关输入、读界、道则、21／23处置与有效组合说明；检索回显的其他范围未重审。道则的593P39、963P13、1329P48跨词排除继承 N0 A 的已核结论，本 A 未重读三段。N0 接受只承担词界、首锚及最低语义，不预支本次 N1 外证。

TP 实读 `docs/research/translation-preparation/tp4-materials-v2.md` 中 TP-081、145、194、195、196 完整条目，锁 `2D6E648355D54C5C0E4A5FCBD32E350E6BFD27077868D9CB48089AED1CCF71E6`；另读 `build/translation-preparation/tp4-v2/materials-v2.json` 对应五条和必要候选／未正式接受元数据，锁 `63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805`。继承角色讲论、身份披露、图术推定和内外位置限制，未重新裁其人物、器物、异字或诗句来源。快照 `[historical staging]/data/source/zh-critical.snapshot.txt` 实测与当前 critical 同字节；这是本次版本对应事实，不是自动跟随声明。未重跑 TP，五条不替代全文 N0 或三项 N1。

## 九条来源引用与资格

本 A 以下八个证据网页及两个资格网页均于 **2026-10-03** 成功打开，消费中文正文。来源键沿 P；机构页上的英语导航、辞典随页外部小说引文不作证据。引用古籍的页面不等于本 A 已核古籍底本。

| 来源键／正式 ID | 本 A 实读定位及资格判断 | 裁定与限度 |
| --- | --- | --- |
| 本地／`SRC-LOCAL-CRITICAL` | 当前定本25段及七核心锚，锁与逐字核验见本文 | 接受为小说义与条件证据；不作文化上游证据。 |
| 外01／`SRC-MOE-REVISED` | 教育部2021词书第六版页面[〈鍊氣士〉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=64412&q=1&word=%E9%8D%8A)，词目及编者释义 | 接受机构词书的整词称人义；不取随页小说书证，不证首次出现或统一职业。 |
| 外02／同 ID | [〈吐納〉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=54428&la=0&powerMode=0)，释义1—3及所列书证名称 | 接受炼养义与一般出入、言谈多义；嵇康关联限词书入口，口鼻说明不移作本书规定。 |
| 外03／`SRC-DAOINFO-DB` | [〈炼气〉](https://zh.daoinfo.org/index.php?title=%E7%85%89%E6%B0%A3&variant=zh-hans)，开篇、由来、作用、参考资料；oldid=2401 | 接受呼吸／导引、炼养目的及方法差异的机构背景。列《存神炼气铭》《道门十规》供追溯，不声称本次核古籍、最早年代、临床效力或小说境界制度。 |
| 外04／同 ID | [〈修仙的途径〉](https://zh.daoinfo.org/index.php?title=%E4%BF%AE%E4%BB%99%E7%9A%84%E9%80%94%E5%BE%91&variant=zh-hans)，“炼气和导引”及“不忘本”末段；oldid=2350 | 接受主要／辅助方法和多法配合的背景；不把该页起源年代、服药史或道德要求输入小说机制。 |
| 外05／`SRC-MOE-REVISED` | [〈則〉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=9475&la=0&powerMode=0)，名义1—2及连义1、2、4 | 接受准则构件和连词反例；既有构件字书证不证明“道则”整词典源。 |
| 外06-道／同 ID | [〈道〉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=1976&word=%3D%E9%81%93)，名义2—4、9、11及动义1 | 接受相关义域及量词、言说区别；995不取言说、量词、行政区域或宗教组织义。 |
| 外06-天道／同 ID | [〈天道〉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=52878&la=0&powerMode=0)，第一读音下释义，另见天气／时分义 | 接受相关自然秩序义域，非道则整词外证或同指证明。本次有效 URL 为 ID=52878，不把旧 ID=52885 写成本次已核。 |
| 外07／尚无正式 ID | [曹峰《〈庄子·养生主〉的宏大生命观——从其关键词和结构说起》](https://phi.ruc.edu.cn/xsyj/sxwk/8f57b400a57842e0a12dbfc9acb03088.htm)，署名、2024-12-18日期、开篇与第二节首段及必要上下文 | 接受学者对养形／养神区别的有限反证；不证小说取材，也不扩成统一道家教义。原典引文按其论述层级使用。 |

外03、04的制作主体由[资料库关于页](https://zh.daoinfo.org/wiki/%E9%81%93%E6%95%99%E6%96%87%E5%8C%96%E4%B8%AD%E5%BF%83%E8%B3%87%E6%96%99%E5%BA%AB:%E9%97%9C%E6%96%BC)核为蓬瀛仙馆道教文化中心。接受 P/C 的机构专业参考资格，不将注册表 `scholarly` 标签当作该两页具名同行评议、大学出版物或校勘本资格。本次仅采机构背景说明，相关原典列名保留；不升级未回核古籍的支持状态。

外07作者资格另由[曹峰个人简介](https://phi.ruc.edu.cn/jszy/cf_jszy/cf_grjj/f85bc08f536a49a28b329b6f5a9902b8.htm)中的教授、中国哲学教研室及研究简介核实。P 的 `metadata_proposal` 各字段可采用为来源注册提案：`scholarly`、`scholarly-article`、作者、机构栏目、页面日期及有限 `allowed_use` 均不冒称已核期刊版、页码或同行评议。正式来源 ID 仍为空；宿主按现有来源合同分配后才能投影相应正式主张，不增文学批准层。

共享背景能支持称人、称法、称动作的联系，三者仍须分层。道家哲学、道教修持及一般养生不能简单等同。三项研究无须每词重复造典源，也不能用“虚构组合”取消已有文化负载。

## 旧包错配及 C 三处修订

本 A 定向读旧六文件的根版本字段及凝气 `/item_records/11`、`/item_reviews/11`、`/item_adjudications/11`，天道相应 `/16`。各文件字节锁与 P、C 所列及 C 差分 `/bounded_old_chain_findings` 全部相符。两份 C 的 `producer_output_sha256` 均匹配对应 P，所选 `producer_record_sha256` 也复算匹配；所列旧 A 却各自锁了另一版本。

| 旧条目 | 所选 P/C | 所列旧 A | 本裁处置 |
| --- | --- | --- | --- |
| NOM-000052；`M2-N1-0003.m2-repair-20260828.*.json` | 收据尾号0454／0455；所选 item subject `E086C5BD8083A1869DFBA8DEBE19090135081F0919967359ED195EC29A22D13C` | 引0334／0335；review output `745492C2F4072E4236715606E212F726C6CCE43BD9B0096D21FC7D3B7E1D5FBF`，不同于当前 C；item subject `144E5C0C4107948BAEC021982732BF331F53B3B4EE916541F37FEDD6CB0CD192` | 采纳 C 错配结论，拒绝同版已裁资格承接。17P11—13独立支撑境界／过程、书名与动作的有限区别，不重审晋阶全史。 |
| NOM-000197；`M2-N1-0010.m2-repair-20260828.*.json` | 收据尾号0475／0476；所选 item subject `C43A32D4817C8D9DC9B00900296F0565EF49F06D44027888B002952BEF78B952` | 引0355／0356；review output `2DDB607CF197073199F9BC230D463B2EC4C0E7FC8BC0A6E5359C828FDF59C96F`，不同于当前 C；item subject `278C7C8CB11584D210796F2173BA11E940804A0CF165175BC57F7EE619B00721` | 采纳 C 错配结论，拒绝同版已裁资格承接。当前外05、06支持有限构件背景，不承接天道价值史、所有人物理解或旧 URL 已核保证。 |

路径前缀均为 `data/nomenclature/batches/`，收据前缀均为 `RCP-20260828-`。这里只判本次承接资格，不判旧两包全部活动对象或其他退役提案。工具回显的相邻元数据不扩大受审集合。

`data/nomenclature/discovery/m2-core-chinese-upstream-v1.jsonl` 实际锁 `6C343B71CDB226AD019EE822705BFD127E613BA729DF45C333B22ABFB0323059`，仅读 M2CU-0008。其 Wiki/OCR 书证须回核的限制保留；本次不使用该线索支持三对象的直接出处，也不新建其待办。C 对旧链的发现不是 P 原生产结论；本 A 已复核后采用，不倒署 P。

| C 差分精确位置 | 本裁处置 | 理由 |
| --- | --- | --- |
| `/md_consumption_overlays/0` | 全部采用 `before→after` 原文 | 将“旧中文词族链”改为 P 实读文件，并明说旧 A 非同版；符合已核事实。 |
| `/md_consumption_overlays/1` | 全部采用 `before→after` 原文 | 明确不承接同版已裁资格，另以17P11—13和外05、06承担当前有限结论；旧状态不变。 |
| `/md_consumption_overlays/2` | 全部采用 `before→after` 原文 | 撤去“旧已审链”的担保措辞，保留本地直接证据及 C 独立核读的真实责任。 |
| `/producer_diff_json_field_changes` | 接受空数组 | 三对象字段及六主张本身没有依赖旧链接受保证的越界改义，无须修改 P JSON。 |
| `/bounded_old_chain_findings/0`、`/1` | 全部采用 | 六锁、两组 P/C 相锁及旧 A 错配均核实；仅限定承接，不宣布旧包修复完成。 |
| `/candidate_dispositions`、`/all_source_keys_reviewed`、`/source_disposition_note` | 全部采用并由本文逐项裁明 | 三对象、六主张及九条来源已全审；外07注册空缺不得隐藏，来源资格限定不可丢。 |

三处 `before` 在冻结 P 中均恰好出现一次，符合各自 `match_count_required=1`。采纳 C 全部精确叠加，不新增语义修订或另一轮批准请求。

## 实际读界、未证限制与唯一有效组合

本 A 直接读当前正文25段：`SU-000011-P0009—P0011`、`SU-000017-P0011—P0013`、`SU-000772-P0051—P0053`、`SU-000995-P0062—P0067`、`SU-001004-P0013—P0016`、`SU-001006-P0022—P0024`、`SU-001006-P0033—P0035`。均为必要局部核读，未通读对应整章。七核心段实际文本哈希如下：

| 锚 | SHA256 |
| --- | --- |
| SU-000772-P0053 | `6EA1397EB22F0DB8D5F709121DDFDA9A6B951C48BB9CCD03154E5AFF1AB570B9` |
| SU-001004-P0015 | `891D9853D104419FA646BA1670D60A5D35744EC7D64F4A4F5DFF311A43DC6CD4` |
| SU-000011-P0011 | `1357A7BB9CB74E872A5CD92B9286052B4153CB8D8C963F7B34E0A3C9BEB2A118` |
| SU-000017-P0012 | `D6C01EEF2BCD34A409A12C044D8E0D4C8B9209F5585A4CEC1A398421C56A8008` |
| SU-001006-P0023 | `F5523AB6DC609D7F83709FD0DD9FB6AA4C4DF0AD204ABDA3790B3B8A4925F6C4` |
| SU-001006-P0035 | `798649F7BD0DCC560FD606F08837FCB17EC4806725DC1E1F0D31FFE9241B6ACC` |
| SU-000995-P0067 | `AF019F66CE11062AF541609D5238A44BEBD5FB351CB97FD1812BD90582170584` |

本地访问日为 **2026-10-03**。炼气士52段／3卷、吐纳471段／13卷、道则4字面段／1独立词例的分布记录继承锁定 P/C 的复算；本 A 未另做全库计数、未逐读全部命中。道则三个跨词排除继承 N0 A；P/C 未重读的历史记录保持，不改成本 A 或 P 已全读。TP 快照字节相同且当前核读锚无文本差异，无须凭空提出迁移。

道则检索覆盖与失败记录按 P/C 的真实报告审理：P 已尝试整词、异形及构件，C 曾作 CTP／CNKI 的有限推翻尝试，未获得可采用的整词名词正文。该记录足以支撑不作首创和穷尽断言的有限路线；本 A 没有重跑这些搜索或失败访问，也没有把摘要、403、维基线索及检索空缺变成反面证明。作者直接取材、最早用词、完整宇宙法则、所有炼气士流派和具体吐纳生理机制均未证明，仍不采用；这些不是本份必须另开研究的欠账。M3 全对象／全用法适配责任未在此宣称完成。

**唯一有效消费组合**为本裁开头四件确切锁稿及以下规则的合取：

1. P `producer.md` 的内容按 C `counter-review-diff.json` 中 `/md_consumption_overlays/0`、`/1`、`/2` 的顺序作三次精确消费叠加，保留 C 的发现署属；不覆盖 P 原文件。其余 P 文字按本文的旧链承接及来源限制阅读。
2. P `producer-diff.json` 全部字段保持冻结值；使用本文的三对象、六主张、来源及字段处置解释其有效中文内容，不用原 `proposed` 或待审根状态代替本裁，也不将其改成正式接受事实。
3. C 两文件的建议与新发现，只有按本文明确采用的范围进入组合；三条文字差分及全部有限资格订正均已采用，无尚待裁的本份文学争点。未证部分照存，不折算为研究完成。
4. 复现检查：将原 P MD 字节按 UTF-8 解码，不改变原换行，以 C 三个精确替换逐次叠加，再编码 UTF-8，所得虚拟 MD 为23878字节，SHA256 `7ED84A135052D799A60FF65110DF2ED7B1CC74D09B51F94E8CD88D9CC71FBA38`。该值只验证三处叠加可复现，不是正式阶段 subject，也不包含本文逐项限制；不得单用它宣称接受。未生成或覆盖虚拟 MD 文件。

本份不另交重复差分文件，因为 C 的现有精确差分已全部裁明并锁定。宿主可据本文单写入受控归档及必要机械表示，使用本次真实 A 身份和既有三任务链／QA；不得让原 P 载荷冒充新组合，也不得把 C 补核倒署给 P。该装配不增加第四轮文学批准。若另增释义、声源、条件或范围，才对实际改变部分返回相应审理。

本 job 仅新增本文；未改基线、正式源表、收据、gate、补丁、代码、任何锁稿或宿主文件。未重读 continuation 页面历史，未使用《仙逆》既有英译、平台目录、英文候选，未派生辅助、发布或启动 M3／M4／TP5／翻译。本文核验后冻结交稿停止。
