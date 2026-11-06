**TR-V06 SU458—465：A 实际阅读范围与版本记录**

A任务 `01a1aee5-c065-7c81-861a-4548248be474`。本文件记录实际阅读，不用哈希校验、候选生成或前人自述冒充文学阅读。最终处分见adjudication.md：十改及500未变段接受；459P27返修；全片当前组合不可接受。

**版本定位方法**

本A的input-locks.json直接锁八件P/C交付，并引用P input-locks.json的现成 `/file_locks` 完整表（70项、零起算）。下列F0…F69均是该表的准确索引；表所列项目相对路径、bytes、SHA不再复制一遍。所有70项文件实际核同，必要原件依准确地址读取，无全局hash寻址。行号L按相应证据文件的文本行计；JSON指针／数组索引零起算。源段始终按paragraph_id读取，不以source_line定位物理行。

P四件全文：producer-reading.md、changes.json（含全部before/after、理由及元数据）、input-locks.json、output-locks.json；C四件全文：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。两份输入锁用于直达必要有效原件，其自述覆盖由本A实际读取与独立判断复核。八件的准确身份表在本A input-locks.json，不复制完整旧P/C意见。

**源、准确候选与接口**

| 输入 | 实读范围／用途 |
| --- | --- |
| F0 AGENTS.md | 根文件全文；与本任务供应条款同版。没有再读整执行入口、他职待办或旧历史流水。 |
| F1 translation-production；F2 style-guide；F3 taste-profile | 三份全文，按本职生产／独立反审／审裁边界、叙事和英语风格要求消费。 |
| F4 paragraphs-BFB1F7BD9B4C.jsonl | 读取SU458—465全部511条完整记录中的ID、zh_critical、源哈希与必要锚；另457P48—49、466P1—2四条完整接口记录。未阅读其余全书正文。 |
| F5 source-units-8E0A7047DCB2.jsonl | 八条SU458—465完整记录，含八题、段数、源单元哈希及元数据。 |
| F6 zh-critical-B180D6461297.txt | 核准确完整字节哈希；中文文学阅读来自F4/F5生成 critical 字段。没有声称全文读这份整书文本。 |
| F7—14 | 明确Git edb8cca217b424e02b647f79716cbddfaba9e7fc的八份目标完整JSON；与锁表准确bytes/SHA一致。读全部字段、八条unit notes、七条非空segment notes；内存按P /changes覆盖十个/segments/N/en，无磁盘整篇镜像。 |
| F15—16 | 同一Git的457、466目标字节核同；文学阅读仅457P48—49与466P1—2，不宣称整章阅读。 |
| F17 v06-642-643 volume-producer-dossier.md | L1—29、61、65、73—75、103—110、132—144，本片责任、适用条件及最终状态。非全卷复审。 |
| F18 v06-458-465 production-notes.md | 全文读至最终后继／Heaven-Defiance。初次分段显示后补足中段，未以结尾摘要代替全文。L66六级范围与L130错述464P67的用途在本A明确否定，原件不改。 |

| 单元 | 双语逐段完整读 | 随后候选英语连续顺读 | 全题／unit notes／segment notes |
| --- | --- | --- | --- |
| SU458 | P1—69，69 | P1—69，69 | 题、unit note；无非空segment note |
| SU459 | P1—58，58 | P1—58，58 | 题、unit note；无非空segment note |
| SU460 | P1—58，58 | P1—58，58 | 题、unit note；P51/P56完整注 |
| SU461 | P1—67，67 | P1—67，67 | 题、unit note；P19完整注 |
| SU462 | P1—73，73 | P1—73，73 | 题、unit note；P2完整注 |
| SU463 | P1—50，50 | P1—50，50 | 题、unit note；P25/P49完整注 |
| SU464 | P1—67，67 | P1—67，67 | 题、unit note；无非空segment note |
| SU465 | P1—69，69 | P1—69，69 | 题、unit note；P17完整注 |

总计511源段双语、511候选英文段连续顺读，八题、八条unit notes、七条完整segment notes。英文顺读在双语读后按458→465进行，未以源段核验或差分复读代替。接口四段另计，不混入511。

**四条有效局部P/C/A链**

以下每件均全文读，包括弃用前句、反审异议、后继回应、最终条件和未决；当前组合依指定后继，不把早稿字句回灌。每个实际载体亦已在全片双语与顺读中读完整段。

| 索引／局部域 | 全文原件 | 当前有效载体与后继 |
| --- | --- | --- |
| F19—22／local-issues | source-proposals.jsonl、source-proposals-p2.json、counter-review.md、adjudication.md | F19的462P2、463P25/P49；F20的465P17。四段四注。 |
| F23—28／local-issues-02 | proposals.jsonl、proposals-p2.json、proposals-p3.json、proposals-p4.json、counter-review.md、adjudication.md | F23的459P50、460P17、461P5/P12、465P6/P27；F24的460P26；F25的461P6；F26的463P31。九载体。 |
| F29—32／local-issues-03 | proposals.jsonl、proposals-p2.json、counter-review.md、adjudication.md | F30的460P51；F29的460P56、461P19。三段三注。 |
| F33—36／local-issues-04 | proposals.jsonl、proposals-p2.json、counter-review.md、adjudication.md | F33的464P16；F34的464P22。两载体。 |

18载体的完整en与选定原件逐字相等，mandatory_segment_notes存在时与候选整注逐字相等。实际语义处置在adjudication.md，不把核同当作批准。02的P4是旧C/A之后的当前字节，现行P/C和本A三真实身份独立处分；不称旧C/A已审registered的新字节。

**直接适用命名、文化与机制原件**

没有递归恢复全部历史附件；下面是实际按锁定路径读到的本职有效部分。读取文件之外的原件仅限明确reader或准确Git边，不将内嵌旧地址全变为运行依赖。没访问旧英译、平台目录或外部网站；继承证据的访问日期仍属前人的记录。

| 索引 | 实读选择 | 本片用途 |
| --- | --- | --- |
| F37 places producer | L69—74、274、298—302 | 明梅、月界、天运诸名的适用边界 |
| F38 places use-review | L401—424 | 本片相关星、宗、人物及场所实际用途 |
| F39 places use-review | L75—87 | 阁群与本片实际命名关系 |
| F40 places final index | L20、80完整行 | 上述相关最终用途处置 |
| F41 artifact-naming | L187、466完整行 | Heaven-Defiance与星盘 |
| F42 materials choices | L44完整行 | 坤木石 |
| F43 techniques dispositions；F44 selections | 各L41完整行 | 封物符有效选择及终裁 |
| F45 P-BZ-producer | L1—10、18、32、38—47、62—100（文件尾） | 境界／阶段结构及本片具体词形，不从跨层标签推定战力 |
| F46 P-BZ-use-decisions | L207—216、254—262、377、425—429 | 本片境界实际用途与局部限制 |
| F47 P-BL-producer | L61—65、138—154 | 菩提、太极及相邻必要文化边界 |
| F48 P-BL-use-decisions | L65—69、139—146 | 相关本片实际用法 |
| F49 cultural adjudication | 全文67行 | 文化包适用最终判断／限制；不以它替代局部正文阅读 |
| F50 persons current decisions | L17—21 | 继承姓名判断适用口径 |
| F51 bounded persons JSONL | L36—41六条完整对象 | 叶无忧、李丹南、张华林、白薇、赵星煞、孙云 |
| F52 species decisions；F53 species producer | L73、L33完整行 | Qiuhe与真血条件，不把星盘当真兽 |
| F54 organizations opinions；F55 producer | L32、L226完整行 | 商氏所属／商铺表达 |
| F56 titles final TSV | L102、249完整行 | registered disciple及Grand Elder |
| F57 TITLES reading JSON | 通过既有reader核原件对象等价，完整读/item_records/21及169 | 实际职衔原件；registered另读AH261必要strategy_P |
| F58 allusions item adjudication | L26、34—35 | 本片典故对应与限制 |
| F59 allusions usage adjudication | L117—124、165—180 | 怀璧、诗句、紫气等本片用途 |
| F60 allusions group adjudication | L17—22、29—34、41—46 | 共享文化判断及声源、非直接借用限制 |
| F61 measures producer | L12—31、123—128 | li／zhang／cun／tael及计时单位等适用选择 |
| F62 ABILITIES reading JSON | 既有reader核等价；/item_records的1、4、5、162，各/exact_current_projection下item、selection、name_analysis完整 | 神通、神识、普通灵力；162的后期空灵生成机制明确排除本片 |
| F63 ABILITIES adjudication JSON | /item_adjudications/1、4、5、162完整 | 上述原有效A继承范围，不声称重新命名全包 |
| F64 abilities producer | L150、391—400、618 | 相关原始根义与候选设计 |
| F65 abilities counter-item-review | L8、11—12、169 | 原C适用处分 |
| F66 abilities adjudication | 全文17行 | 原A的最终判断及适用条件 |
| F67 CULTURE reading JSON | 既有reader核等价；/item_records/51完整 | 仙力的内书义、有效最终immortal power与早期未选路线的区分 |

F57、F62、F67均调用F68的read_judgment_view，先验证现成reading JSON与它所指完整原件的等价；这属于精确读取，不是声明整份巨大文学包已重新审读。三份原件Git均为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`，路径及bytes/SHA来自各reading文件header中的original，已由该reader核验。它们的具体读取范围如上。

AH261另按P /git_edges/1直取 `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022/current-assets/M3-N2N4-20261011-TITLES.final-m2-20261015/exact-P-scope-handoffs.jsonl`，3592376 bytes，SHA `DFC8C8CCDDD4F03B77C4BD9738DF1B4BFA410D272C17568CBF325B4E9FE03FCB`。读L170对象的/effective_sources/strategy_P完整原文及必要定位，不读整handoff库。registered是名籍关系，不等于假弟子，不能据此自添教学、期限或服制。

**代码阅读及实际窄核**

F68 judgment_references.py全文178行，按既有reader读准确domain originals或明确Git字节；F69 novel_pipeline.py读L1342—1370、1548—1555、3090—3133、4061—4290，使用其中sha256_text及translation schema常量核本片契约。后续窄核不写候选文件、不更动正式状态、不调用全库QA。

实际验证：70项输入锁一致；P/C两份output-locks的前三件都匹配；8份正式范围基底与2份接口基底的准确Git字节匹配；511个源段hash、8个heading加段落的源unit hash一致；每源ID与目标ID顺序一一对应，英文均非空；候选只含所列10处en变化，所有非en字段不变；18载体与七注的有效后继匹配。该结果证明版本、覆盖和引用可靠，不能否定已独立发现的459P27意义问题。

P/C/A身份事件各读首个thread.started并核其单行bytes/SHA；本job事件仅77 bytes的固定记录用于身份，不把持续增加的stdout全文件列为冻结输入。未读取其他任务日志内容。

三项全书源疑及其mandatory notes仅继承已授权边界，未在本片任务中重读／重新裁判全书或卷末。没有全史递归、恢复build、全局hash搜索、全文镜像、同词全局替换、新协调系统或新增辅助。所有声明局限本文件明列的实际读域。

