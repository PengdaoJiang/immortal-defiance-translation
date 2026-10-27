# M3-N2N4-0080：普通单姓—名结构簇 N2/N3 提案

**真实生产 task_id：** `01a10fcf-7643-7061-b3a4-5d6d54fcb17c`（取自本job的 `stdout.jsonl` 首条 `thread.started.thread_id`）。  
**日期：** 2026-10-06。  
**状态：** 内部生产提案，未接受；不是正式 M3 rendering、receipt 或 gate。

## 范围与输入处置

范围严格为 active item（`research_status != deprecated`）连接一条当前非 superseded `name-analysis.tsv` 且 `structure_type=han-surname-given`，按不同 `item_id` 计 **276/276**。276项姓字段均为单字；本稿没有纳入18项复姓、境界以及昵称、称号、意义名、道号。全M3当前active分母仍为3318，本包不改变它。

每项均带原item、当前姓名结构字段、全部当前 forms、唯一M2 disposition、该 disposition 实际选择的 required claims（若有）、原上下文锚与正文锚、以及候选拼法。M2 disposition 是 **272项 no-additional-external、4项 reuse**；前者不声称“无来源”，也不授权读取混池内未选择的claims。4项所选证据按M2给定的用途及边界承接：

| Item | 当前选择 | 仅承接的中文背景与边界 |
|---|---|---|
| NOM-001534 杨森 | `ZHOR-012820` / `SRC-M2-L499B-041` | 仅保镖局受托护送行旅/财物背景；不定杨森为绿林人物，也不把抱拳等礼貌动作概括为统一行业礼制。 | https://zdic.net/hans/%E9%95%96%E5%B1%80（访问 2026-10-04） |
| NOM-001632 李广 | `ZHOR-009278` / `SRC-M2-M391-023` | 保留李广善射的可识别文化共鸣；不认证历史李广本人、家族、遗物、转世或取材意图。 | https://zh.wikisource.org/w/index.php?oldid=1765440&title=%E5%8F%B2%E8%A8%98/%E5%8D%B7109（访问 2026-10-04） |
| NOM-002645 幻无相 | `ZHOR-012788` / `SRC-M2-L499B-087` | “无相”仅作名字构件的佛典义语背景；不推断人物佛教身份、信仰、隐形术或确证得名；卷17。 | https://raw.githubusercontent.com/cbeta-org/xml-p5/master/T/T26/T26n1521.xml（访问 2026-10-04） |
| NOM-003326 宋五德 | `ZHOR-018287` / `SRC-M2-L115-110` | 五德列有多种文化用法但不择其一解释名字；不推断人物德性、资质、血统或命名动机。 | https://dict.revised.moe.edu.tw/dictView.jsp?ID=159474&la=0&powerMode=0（访问 2026-10-04） |

正文引用只来自当前 `build/manifests/paragraphs.jsonl` 的 `zh_critical`。逐项记录276个正文锚，覆盖266个不同paragraph ID；序言锚 `PT-000001-P0004` 不作正文引文，`NOM-000005` 改以正文 `SU-000001-P0002` 作为本次实际读到的王林锚。16个 heading 锚改取同一source unit内出现全名的正文段。其他读过范围仅为JSONL中逐项列出的锚文及其片段；本稿没有做全书用法阅读。片段和稳定ID均在逐项JSONL中，可由root/package P复核。

## N2 共同拼写依据

- 汉族人名按普通话拼写；姓在前，姓与名分写。本簇以“姓词 名词”呈现。
- 多音节给名内部连写，不插空格或连字符；头衔、尊号、道友/师兄等称呼、亲属词与姓名分开。
- 最终英语正文候选不用声调符号。吕的韵母保留 `ü`，如 `Lü Yanfei`；它不是声调符号，也不与 `Lu`（卢）并写。
- 规则约束书写和普通话音节，不证明虚构人物的专名读音、身份、族谱或姓名寓意。没有人物专属音注的条目都标为暂拟字音，不写成已证实专名音。程序拼音输出不作为发音证据。
- 不为透明汉式人名制造意译竞争者；按中文字符和M2已锁定的边界保留姓名，不把字面释义当姓名英译。

- **JOB03-REF-GB28039** — [GB/T 28039—2011 中国人名汉语拼音字母拼写规则](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=22334869F6825C2492FC9BC913430EAD); [全文PDF](https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/13/20150113091249368.pdf)；访问 2026-10-06；现行官方标准登记；全文§§3.1–3.2、4.1、5.1.1。支持：汉族姓名按普通话拼写；姓在前、姓与名分写；单姓/复姓和姓名组成的书写界定。 限制：拼写规范，不证明虚构人物的特定专名读音、族谱或身份。
- **SRC-M3-LOC-PINYIN** — [Library of Congress, Chinese Romanization Table (2011), ALA-LC](https://www.loc.gov/catdir/cpso/romanization/chinese-2011.pdf)；访问 2026-10-06；pp. 2–3, Connection of syllables 1 and 1C; title/terms of address rule p. 2。支持：多音节给名连写，不加空格或连字符；姓与名分开；虚构人物同样按人名法；称呼与头衔分离；书目拼写不标声调。 限制：只规范罗马化书写，不证明具体专名音、人物身份或文化来源。
- **JOB03-REF-LOC-ROMCOVER** — [Library of Congress, New Chinese Romanization Guidelines](https://www.loc.gov/catdir/pinyin/romcover.html)；访问 2026-10-06；Introduction, standard pronunciation and tone-mark guidance。支持：正文无调号罗马化及遇多音字时依可靠读音辞书查核的编辑原则。 限制：不选择任何小说人物的专名读法。

## N3 六项测试的共同结论

以下共同结论按 `N3-HAN-SURNAME-GIVEN-SIX-001` 应用于全部276项；逐项差异只记录真正相关的残余风险，不重复空洞六栏。

1. **语义覆盖、边界与文化方向：** 保留M2本名及局部排除；不把单字普通义、人物称号、功法、宗门或身份联想翻译进人名。被选的4条文化背景只按上节边界保留。
2. **文学生态与角色：** 姓名在自报、叙述和对话中保持稳定；别名、尊号、亲属称呼、职位与称呼语按中文各自边界处理。
3. **语音、可读性、节奏和姓名族区分：** 采用无调号拼音；标出实际可能改变英语拼法的字音和仅声调差异；同拼法人物靠中文形体、item ID与本地语境区分，不能靠改名或合并人物。
4. **形态：** 当前字段给出单字姓和给名，姓名候选写成两词，双字/多字给名内部连写。对item notes仍说“姓氏结构未证”或保留全称的不确定项，候选是按当前name-analysis split给出的条件提案，不能静默覆盖中文说明。
5. **语域：** 统一普通话拼音个人名，不插音标、调号或修真称号进姓名。
6. **误联想：** 不因同音拼法、同名字符串或熟悉历史文化名字推断同一人物、亲族、来源或人物寓意；逐项保留M2限用证据及披露顺序。

## 实际音读与无调号拼法

下表仅列本簇中有实际相关多音来源的字符。dictionary的字音选择不能代替虚构人物专名音证据；候选是标准常读的工作提案。

| 字 | 涉及对象 | 当前候选 / 可能读法 | 对英语拼法的判断与来源 |
|---|---|---|---|
| 行 | `NOM-002068` 宋行 → `Song Xing`；`NOM-002390` 周行道 → `Zhou Xingdao`；`NOM-002437` 周行天 → `Zhou Xingtian` | xíng / háng（辞书亦列其他音）；候选 Xing；可能异拼 Hang | 无调号拼写会变，暂按常见标准读音提出且不称专名音已证；`JOB01-REF-MOE-XING` |
| 长 | `NOM-000771` 姚长东 → `Yao Changdong` | cháng / zhǎng / zhàng；候选 Chang；可能异拼 Zhang | 无调号拼写会变，暂按常见标准读音提出且不称专名音已证；`JOB01-REF-MOE-CHANG` |
| 传 | `NOM-001838` 赵传良 → `Zhao Chuanliang`；`NOM-002012` 赵传文 → `Zhao Chuanwen` | chuán / zhuàn；候选 Chuan；可能异拼 Zhuan | 无调号拼写会变，暂按常见标准读音提出且不称专名音已证；`JOB01-REF-MOE-CHUAN` |
| 佚 | `NOM-000436` 周佚 → `Zhou Yi`；`NOM-002187` 郭邢佚 → `Guo Xingyi` | yì / dié；候选 Yi；可能异拼 Die | 无调号拼写会变，暂按常见标准读音提出且不称专名音已证；`JOB01-REF-MOE-YI-DIE` |
| 奇 | `NOM-001549` 李奇庆 → `Li Qiqing` | qí / jī；候选 Qi；可能异拼 Ji | 无调号拼写会变，暂按常见标准读音提出且不称专名音已证；`JOB01-REF-MOE-QI` |
| 景 | `NOM-002862` 张景云 → `Zhang Jingyun` | jǐng / yǐng；候选 Jing；可能异拼 Ying | 无调号拼写会变，暂按常见标准读音提出且不称专名音已证；`JOB01-REF-MOE-JING` |
| 硐 | `NOM-002855` 陈硐风 → `Chen Dongfeng` | dòng / tóng；候选 Dong；可能异拼 Tong | 无调号拼写会变，暂按常见标准读音提出且不称专名音已证；`JOB01-REF-MOE-VARIANT-DONG` |
| 从 | `NOM-000954` 卢云从 → `Lu Yuncong`；`NOM-002846` 罗从刚 → `Luo Conggang` | cóng / zòng / cōng / zōng（按辞书义项）；候选 Cong；可能异拼 Zong | 字音/义项条件仍未由本名锚锁定，拼写可变；`JOB01-REF-MOE-CONG` |
| 曲 | `NOM-000606` 周曲 → `Zhou Qu` | qū / qǔ；候选 Qu | 仅声调提示：无调号拼写不变；`JOB01-REF-MOE-QU` |
| 兴 | `NOM-000380` 吕兴 → `Lü Xing` | xīng / xìng；候选 Xing | 仅声调提示：无调号拼写不变；`JOB01-REF-MOE-XING-TONE` |
| 斗 | `NOM-000498` 曹一斗 → `Cao Yidou` | dǒu / dòu（简体斗兼并传统斗/鬥）；候选 Dou | 仅声调提示：无调号拼写不变；`JOB01-REF-MOE-DOU` |

其余有针对性核对且采用单一相关读法的字：  
- `解` → `Xie`：姓氏义项支持 Xie。 适用项：`NOM-002820`。来源 `JOB01-REF-MOE-XIE`；不证明专名音。
- `乾` → `Qian`：姓氏义项支持 Qian。 适用项：`NOM-002924`。来源 `JOB01-REF-MOE-QIAN`；不证明专名音。
- `曾` → `Zeng`：姓氏义项支持 Zeng。 适用项：`NOM-002136`, `NOM-002768`。来源 `JOB01-REF-MOE-ZENG`；不证明专名音。
- `叶` → `Ye`：叶/葉姓按 yè；shè 是地名义。 适用项：`NOM-000514`, `NOM-002352`。来源 `JOB01-REF-MOE-YE`；不证明专名音。
- `邢` → `Xing`：辞书仅列 xíng。 适用项：`NOM-002187`。来源 `JOB01-REF-MOE-XING-CHAR`；不证明专名音。
- `虹` → `Hong`：字条列 hóng。 适用项：`NOM-000199`, `NOM-002485`, `NOM-002657`。来源 `JOB01-REF-MOE-HONG`；不证明专名音。
- `沌` → `Dun`：字条列 dùn。 适用项：`NOM-001778`。来源 `JOB01-REF-MOE-DUN`；不证明专名音。

姓氏音读的独立核对：解姓用 Xie、乾姓用 Qian、曾姓用 Zeng。辞书分别列其它普通话字音，但姓氏义项支持当前拼法；它们没有证明具体虚构人物的特殊音。邢在 `郭邢佚` 中按字条 xíng 提案，叶/葉的 shè 是地名读音而非此处姓名义。证据与限制列于下列逐字来源表。

- **JOB01-REF-MOE-XIE** — [教育部《重编国语辞典修订本》2021：解](https://dict.revised.moe.edu.tw/dictView.jsp?ID=6981&la=0&powerMode=0)；访问 2026-10-06；条目ID 6981；解姓读音义项。支持：解可读 jiě/jiè/xiè；姓氏义项读 Xiè，故本簇姓解提案写 Xie。 限制：不证明某虚构人物的个别特殊读音或身份。
- **JOB01-REF-MOE-QIAN** — [教育部《重编国语辞典修订本》2021：乾](https://dict.revised.moe.edu.tw/dictView.jsp?ID=6488&word=%3D%E4%B9%BE)；访问 2026-10-06；条目ID 6488；乾姓义项读 qián。支持：乾存在 qián/gān 等读音，姓氏义项支持 Qian。 限制：不证明某虚构人物的个别特殊读音或身份。
- **JOB01-REF-MOE-ZENG** — [教育部《重编国语辞典修订本》2021：曾](https://dict.revised.moe.edu.tw/dictView.jsp?ID=9824&la=0&powerMode=0)；访问 2026-10-06；条目ID 9824；曾姓义项读 zēng，另有 céng。支持：姓曾采用 Zeng，不选普通词读音 Ceng。 限制：不证明某虚构人物的个别特殊读音或身份。
- **JOB01-REF-MOE-XING** — [教育部《重编国语辞典修订本》2021：行](https://dict.revised.moe.edu.tw/dictView.jsp?ID=4915&word=%3D%E8%A1%8C)；访问 2026-10-06；条目ID 4915；行字条所列 xíng/xìng/háng/hàng。支持：行存在会导致无调号 XING/HANG 不同的普通话读音。 限制：条目列字音，不决定宋行、周行道、周行天的专名读音。
- **JOB01-REF-MOE-CHANG** — [教育部《重编国语辞典修订本》2021：长](https://dict.revised.moe.edu.tw/dictView.jsp?ID=7916&la=0&powerMode=0)；访问 2026-10-06；条目ID 7916；长字条 cháng/zhǎng/zhàng。支持：姚长东的首字存在会改变无调号拼法的 Chang/Zhang 读音路径。 限制：不决定姚长东专名读法。
- **JOB01-REF-MOE-CHUAN** — [教育部《重编国语辞典修订本》2021：传](https://dict.revised.moe.edu.tw/dictView.jsp?ID=8646&la=0&powerMode=0)；访问 2026-10-06；条目ID 8646；传字条 chuán/zhuàn。支持：赵传文、赵传良存在 Chuan/Zhuan 这一无调号拼写差异。 限制：不决定人物专名采用哪一个读音。
- **JOB01-REF-MOE-YI-DIE** — [教育部《重编国语辞典修订本》2021：佚](https://dict.revised.moe.edu.tw/dictView.jsp?ID=2166&la=0&powerMode=0)；访问 2026-10-06；条目ID 2166；佚读 yì/dié，分别有义项。支持：周佚、郭邢佚存在 Yi/Die 无调号拼写差异。 限制：不决定虚构姓名里使用哪一读音。
- **JOB01-REF-MOE-QU** — [教育部《重编国语辞典修订本》2021：曲](https://dict.revised.moe.edu.tw/dictView.jsp?ID=6661&la=0&powerMode=0)；访问 2026-10-06；条目ID 6661；曲 qū/qǔ。支持：周曲可有不同声调提示。 限制：两读无调号均为 Qu；辞书不决定该专名声调。
- **JOB01-REF-MOE-QI** — [教育部《重编国语辞典修订本》2021：奇](https://dict.revised.moe.edu.tw/dictView.jsp?ID=5319&la=0&powerMode=0)；访问 2026-10-06；条目ID 5319；奇 qí/jī，分别列普通义项。支持：李奇庆中的奇有 Qi/Ji 这种拼写可能。 限制：不证明人物采用哪一读音或取名意图；候选不译奇庆字义。
- **JOB01-REF-MOE-JING** — [教育部《重编国语辞典修订本》2021：景](https://dict.revised.moe.edu.tw/dictView.jsp?ID=11232&la=0&powerMode=0)；访问 2026-10-06；条目ID 11232；景 jǐng/yǐng，后者释为影。支持：张景云的景可有 Jing/Ying 无调号差异。 限制：不决定姓名读音；本地祥瑞“景云”回声只支持一般词义阅读，不证明专名音。
- **JOB01-REF-MOE-CONG** — [教育部《重编国语辞典修订本》2021：从／繁体條目從](https://dict.revised.moe.edu.tw/dictView.jsp?ID=9940&la=0&powerMode=0)；访问 2026-10-06；条目ID 9940；cóng/zòng/cōng/zōng，依义项分列。支持：卢云从、罗从刚中从存在 Cong/Zong 拼写差异；常用候选按 Cóng 提出。 限制：辞书义项不等于专名读音；本地现有说明排除了普通词义，不因此排定音读。
- **JOB01-REF-MOE-VARIANT-DONG** — [教育部《异体字字典》正式七版2024：硐](https://dict.variants.moe.edu.tw/dictView.jsp?ID=94926&la=0)；访问 2026-10-06；条目 C08731，硐：tóng/dòng。支持：陈硐风的硐存在 Dong/Tong 两种普通话音读。 限制：不决定人物专名音；洞府语境与字义相合不是音注或作者取名证据。
- **JOB01-REF-MOE-XING-CHAR** — [教育部《重编国语辞典修订本》2021：邢](https://dict.revised.moe.edu.tw/dictView.jsp?ID=7251&la=0&powerMode=0)；访问 2026-10-06；条目ID 7251；邢读 xíng，收国名与姓氏。支持：郭邢佚中邢的标准字音为 Xing。 限制：非该虚构人物的专名音注。
- **JOB01-REF-MOE-HONG** — [教育部《重编国语辞典修订本》2021：虹](https://dict.revised.moe.edu.tw/dictView.jsp?ID=5291&la=0&powerMode=0)；访问 2026-10-06；条目ID 5291；虹读 hóng。支持：本簇虹候选按 Hong。 限制：不证明姓名个别音读或名字寓意。
- **JOB01-REF-MOE-YE** — [教育部《重编国语辞典修订本》2021：叶／繁体条目葉](https://dict.revised.moe.edu.tw/dictView.jsp?ID=10797&la=0&powerMode=0)；访问 2026-10-06；条目ID 10797；yè 为植物/姓氏义项，shè 为地名义项。支持：叶姓叶无忧按 Ye；李叶中的叶也按常用字音 Ye。 限制：shè 是所列地名读音，不据此制造人物名候选；不证明个人特殊音。
- **JOB01-REF-MOE-DUN** — [教育部《重编国语辞典修订本》2021：沌](https://dict.revised.moe.edu.tw/dictView.jsp?ID=2387&la=0&powerMode=0)；访问 2026-10-06；条目ID 2387；沌 dùn，见混沌条。支持：古云沌中沌的标准候选为 Dun；该条未列其他拼法。 限制：未对人物专名作音注。
- **JOB01-REF-MOE-XING-TONE** — [教育部《重编国语辞典修订本》2021：兴／繁体條目興](https://dict.revised.moe.edu.tw/dictView.jsp?ID=7246&la=0&powerMode=0)；访问 2026-10-06；条目ID 7246；xīng/xìng。支持：吕兴有不同声调提示。 限制：无调号均写 Xing；不决定该名的声调。
- **JOB01-REF-MOE-DOU** — [教育部《重编国语辞典修订本》2021：斗与鬥](https://dict.revised.moe.edu.tw/dictView.jsp?ID=1989); [对应条目](https://dict.revised.moe.edu.tw/dictView.jsp?ID=1999&la=0&powerMode=0)；访问 2026-10-06；传统分字条目 斗 dǒu (ID 1989), 鬥 dòu (ID 1999); simplified 斗 merges the graphs。支持：曹一斗只据无调号拼法 Dou；不同构形/语义可能改变声调而不改变拼法。 限制：当前简体人物名没有字源标注，不选择其语义或声调。

本表未形成“所有专名音已证”的结论；新旧项目字形与角色所产生的声调或读音提示仍按原文披露。候选在后续N4真实用法回代中保持同一无调号拼写，只在有新的本地音读证据时才调整。

## 同拼法碰撞：保留对象分立

共计10组候选拼法与多个item相同。拼写不作区别化，也不合并中文对象、owners或叙事链：

| 拼法 | 当前对象（逐项ID与owner） |
|---|---|
| `Bai Wei` | `NOM-000525` 白薇 (ENT-0204)<br>`NOM-000856` 白巍 (ENT-0378) |
| `Chen Huan` | `NOM-002159` 陈欢 (owner 空)<br>`NOM-002608` 陈欢 (owner 空) |
| `Song Ying` | `NOM-002417` 宋莹 (owner 空)<br>`NOM-003061` 宋英 (owner 空) |
| `Sun Yun` | `NOM-000530` 孙云 (ENT-0206)<br>`NOM-000951` 孙芸 (ENT-0432) |
| `Xu Mu` | `NOM-000106` 许木 (ENT-0037)<br>`NOM-000266` 许木 (ENT-0086) |
| `Yang Sen` | `NOM-001534` 杨森 (owner 空)<br>`NOM-001554` 杨森 (owner 空) |
| `Yu Fei` | `NOM-001091` 于非 (ENT-0504)<br>`NOM-002415` 于非 (owner 空) |
| `Zhao Long` | `NOM-002063` 赵龙 (owner 空)<br>`NOM-003280` 赵龙 (owner 空) |
| `Zhao Yu` | `NOM-000972` 赵宇 (ENT-0444)<br>`NOM-003317` 赵玉 (owner 空) |
| `Zhou Jin` | `NOM-001553` 周瑾 (owner 空)<br>`NOM-001622` 周瑾 (owner 空) |

JSONL中每项记录collision group ID、当前owner值、原文形体及语境锚。空owner仍保持空，不据此推断同一性。典型控制包括白薇/白巍、孙云/孙芸、赵玉/赵宇的同音异形，以及许木、杨森、于非、赵龙、周瑾、陈欢等同形记录；均不因拼音相同合并。

## 当前中文结构与N4披露接口

当前筛选字段均是 `han-surname-given`，但 **30项** 的现行item notes构形句仍保留“整体人物称名／姓氏结构未证”等原话；其中一些同一条notes后文又列有支持拆分的叙事理由。此处保留这份输入内部张力：JSONL每项原样附当前item notes、name-analysis的姓/名字段、结构原句及不确定性原句。候选按活动结构字段排出，但标记为条件提案；不得由旧英文拼写或常见姓氏结构将其静默裁成已证。清单：

- `NOM-002294` 白凡 → 当前字段 `白|凡`，候选 `Bai Fan`；JSONL 保留构形原句和不确定性原句。
- `NOM-002436` 罗洪 → 当前字段 `罗|洪`，候选 `Luo Hong`；JSONL 保留构形原句和不确定性原句。
- `NOM-002437` 周行天 → 当前字段 `周|行天`，候选 `Zhou Xingtian`；JSONL 保留构形原句和不确定性原句。
- `NOM-002485` 孙虹 → 当前字段 `孙|虹`，候选 `Sun Hong`；JSONL 保留构形原句和不确定性原句。
- `NOM-002486` 卢海 → 当前字段 `卢|海`，候选 `Lu Hai`；JSONL 保留构形原句和不确定性原句。
- `NOM-002505` 周秀 → 当前字段 `周|秀`，候选 `Zhou Xiu`；JSONL 保留构形原句和不确定性原句。
- `NOM-002510` 赵雪 → 当前字段 `赵|雪`，候选 `Zhao Xue`；JSONL 保留构形原句和不确定性原句。
- `NOM-002554` 吕云道 → 当前字段 `吕|云道`，候选 `Lü Yundao`；JSONL 保留构形原句和不确定性原句。
- `NOM-002603` 周游 → 当前字段 `周|游`，候选 `Zhou You`；JSONL 保留构形原句和不确定性原句。
- `NOM-002605` 辛海 → 当前字段 `辛|海`，候选 `Xin Hai`；JSONL 保留构形原句和不确定性原句。
- `NOM-002607` 王颖 → 当前字段 `王|颖`，候选 `Wang Ying`；JSONL 保留构形原句和不确定性原句。
- `NOM-002608` 陈欢 → 当前字段 `陈|欢`，候选 `Chen Huan`；JSONL 保留构形原句和不确定性原句。
- `NOM-002609` 陈妍 → 当前字段 `陈|妍`，候选 `Chen Yan`；JSONL 保留构形原句和不确定性原句。
- `NOM-002610` 王鹏 → 当前字段 `王|鹏`，候选 `Wang Peng`；JSONL 保留构形原句和不确定性原句。
- `NOM-002619` 于森 → 当前字段 `于|森`，候选 `Yu Sen`；JSONL 保留构形原句和不确定性原句。
- `NOM-002784` 赵富贵 → 当前字段 `赵|富贵`，候选 `Zhao Fugui`；JSONL 保留构形原句和不确定性原句。
- `NOM-002793` 孙浩 → 当前字段 `孙|浩`，候选 `Sun Hao`；JSONL 保留构形原句和不确定性原句。
- `NOM-002801` 林奕 → 当前字段 `林|奕`，候选 `Lin Yi`；JSONL 保留构形原句和不确定性原句。
- `NOM-002805` 杜尘 → 当前字段 `杜|尘`，候选 `Du Chen`；JSONL 保留构形原句和不确定性原句。
- `NOM-002807` 启明 → 当前字段 `高|启明`，候选 `Gao Qiming`；JSONL 保留构形原句和不确定性原句。
- `NOM-002809` 王涛 → 当前字段 `王|涛`，候选 `Wang Tao`；JSONL 保留构形原句和不确定性原句。
- `NOM-002814` 周权 → 当前字段 `周|权`，候选 `Zhou Quan`；JSONL 保留构形原句和不确定性原句。
- `NOM-002820` 解东来 → 当前字段 `解|东来`，候选 `Xie Donglai`；JSONL 保留构形原句和不确定性原句。
- `NOM-002827` 邹斌 → 当前字段 `邹|斌`，候选 `Zou Bin`；JSONL 保留构形原句和不确定性原句。
- `NOM-002844` 祝允明 → 当前字段 `祝|允明`，候选 `Zhu Yunming`；JSONL 保留构形原句和不确定性原句。
- `NOM-002848` 周晨 → 当前字段 `周|晨`，候选 `Zhou Chen`；JSONL 保留构形原句和不确定性原句。
- `NOM-002855` 陈硐风 → 当前字段 `陈|硐风`，候选 `Chen Dongfeng`；JSONL 保留构形原句和不确定性原句。
- `NOM-002862` 张景云 → 当前字段 `张|景云`，候选 `Zhang Jingyun`；JSONL 保留构形原句和不确定性原句。
- `NOM-002866` 宫墨 → 当前字段 `宫|墨`，候选 `Gong Mo`；JSONL 保留构形原句和不确定性原句。
- `NOM-002867` 陈冲 → 当前字段 `陈|冲`，候选 `Chen Chong`；JSONL 保留构形原句和不确定性原句。

`NOM-002807` 另有表层差异：对象现行 `item_surface_zh=启明`，当前姓名分析给 `高|启明`，后来登记的 `FORM-000544 高启明` 才补出全名。全名候选为条件性的 `Gao Qiming`；只称“启明/启明道友”的局部用法回代为 `Qiming`，道友在名外，不能把后来的姓氏披露倒写到首见处。

可复用的逐项文学边界还包括：`欧志`中的姓是欧，不扩成欧阳；`西子凤/西子墨`当前拆为西|子凤、西|子墨；`黄龙`是人名而非“Yellow Dragon”标题；`藤甲/藤乙`作为原文成对人名保留，不改造为英语A/B；王平明确的“平平安安”命名说明、钟大洪/王石的字面说明仍留在周边叙述，不塞入人名。刘金彪与“金彪子”等称号、封芷曼的后续自称披露按各自当前forms及item notes分开。具体锚与关系文字在各自JSONL对象内。

N4全书实际用法由另一生产输入负责，本稿没有查看其未冻结草稿，也没有等待该输入。逐项JSONL列出33条当前forms的form ID、关系类型、锚、原备注和需要回代的词界；无登记form也不等于全书没有其它称名用法。N4对每一处真实用法检查全名、简称、称谓组合、同形对象与披露时点，不从本地首锚冒充全书用法完成。

## 旧M3提案如何承接

逐项候选表在当前 `rendering-candidates.tsv` 中有115条旧M3 shortlist行；逐项 `dossiers.tsv` 中相应115条M3记录及其指向的53个package文件均为 superseded。这里只用对应item的旧拼法作为可争辩提案，未打开53个旧package正文、未读无关旧包，也不继承旧链接受或理由。每条旧候选的rendering ID、batch与dossier指针都在JSONL及handoff锁中。

| 处置 | 数量 | 具体内容 |
|---|---:|---|
| 原拼法和排印未变 | 113 | 继续列为当前M3提案，旧候选仍是superseded历史输入，不是接受。 |
| 仅排印修正 | 2 | `NOM-000607 藤云`: `Tengyun` → `Teng Yun`；`NOM-001298 云逸封`: `Yunyifeng` → `Yun Yifeng`。 |
| 无旧M3 rendering候选 | 161 | 按当前结构与共同N2拼写规范形成新N3提案。 |

## 交接限制

本稿含276项N3候选、逐项中文上下文、当前M2所选证据、碰撞/音读/结构风险、33个注册forms和旧提案差分。候选仍需真正包P与独立双语C及根A；这里不输出正式approved行、receipt、gate或任何接受声明。所有写入仅限当前job目录。

