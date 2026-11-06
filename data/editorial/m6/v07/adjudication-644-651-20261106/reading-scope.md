# SU644—651 最终 A：实际阅读范围

task_id: /root/m6_metadata_adjudicator_astra
scope_id: TR-V07
role: adjudicator
date: 2026-11-06

## 新读而非继承的文学范围

本人完整新读八单元全部源段与完整对应英文，包含长对话、描写、题头和注释，不是五差分抽样；随后另外按644至651完整顺读候选英语。

| 单元 | 完整双语段与顺读段 | 题头 |
| --- | ---: | --- |
| SU-000644 | 61 | 离去 / Departure |
| SU-000645 | 57 | 初入罗天 / First Arrival in Luotian |
| SU-000646 | 58 | 眉儿 / Mei'er |
| SU-000647 | 57 | 谋玉 / A Plan for Jade |
| SU-000648 | 58 | 孙老 / Old Master Sun |
| SU-000649 | 55 | 错过 / A Missed Chance |
| SU-000650 | 61 | 警告 / A Warning |
| SU-000651 | 55 | 女扮男装 / A Woman Disguised as a Man |
| 合计 | 462 | 八题 |

源取 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 中按 source_unit_id／paragraph_id 选定的全部 zh_critical；并完整读 `source-units-8E0A7047DCB2.jsonl` 的八个对应 record（题、声明章次、段数、hash及patch）。source_line 只是出处元数据，不当 JSONL 物理行定位。整部 zh-critical 文本只核总身份，不冒全书新读。

正式 unit 的八个 notes 字段均已读，共同指向的 `data/editorial/m5/local-20261029/v07-644-651/production-notes.md` 全文已读。645P57 与651P25两个 segment note 的每一句均完整读到；前者不得拆成只保姓名而丢解释，后者不得拆成只保四构件而丢未定对应及责任限制。全片没有第三个非空 segment note。标题按 critical 版本，不以外交本旧形回退。

四个额外完整双语接口：643P62—63（追者所不知与凌天候开门），652P1—2（罗天北域师徒及故乡／罗天石话语）。四段单列、不计462；没有读完643或652，没有据此接受邻章或下一片。完整英语顺读是八单元全部462段，不把中文提取计作英语阅读。

## 锁链与准用原件的实际读域

P四件和C四件全部实读。完整可读 reasoning 保存在各自域，不由本件复制。两组 input/output locks 亦完整读，候选 before/after 按锚验证。P宿主首条 thread.started原字节另读；stdout其余增长日志不锁、不作本 A 私有会话的替代。

本件 input-locks.json 的49个 direct_inputs逐项列出精确必要原件的SHA、bytes及read_scope，另有10个target_inputs；这些选择器表达的是本人的实读范围，非照抄原P声称的范围。所选文学载体中：

- M5本片累计说明、卷级producer-dossier，两个V06局部完整A和places最终完整A均全文实读。卷级别处的章节只继承其真实责任，不计本人新读。
- ARTIFACTS /2 完整当前record/A，AY489、496—498，W344、465—466及原artifacts A指定完整相关段；Cloud Immortal Couple原251、item-A290、当前/129的item/selection/A及明确所指final producer原item均实读。
- 姓名原JSONL第53—58与277行完整记录及0080当前/53—59的引用、明确final producer内完整item/selection、当前完整A均实读。曾有组合窗口截断之处另分窗补完，未将截断尾部算已读。
- Places producer384/404/406/408、use549—551/553/555、CC additional-use30及完整final A均实读；原件缺少的字段未凭摘要补造。
- 材料原38/50/51/53与当前/44、species34—35、techniques表头及40/45/56/249、组织268—269、BZ producer62/83及use208/262、persons21/36、0079当前与明确原item76—77及当前完整A均实读。准确文件地址和字段界限在输入锁，不把某项适用扩大成该文件全表重读。

继承未变已准A的裁定责任，不等于重新给全命名族投票。当前薄引用的必要原文已读到明确现存领域原件；没有只读ref便声称读了正文，也没有沿无关历史链递归恢复旧build地址。

## 已读同字节规则与继承边界

AGENTS.md、translation-production.md、translation-style-guide.md、taste-profile.md此前由本人完整读过；本次四文件hash与该版本一致，故按派单允许继承完整规则阅读，不宣称此次重新全文显示。当前角色是最终A，原角色名不作身份混用；真实canonical路径不取CODEX_THREAD_ID。适用M6本机继续、M5已accepted及M6后停边界，未读整个continuation entry或他人backlog。

本次没有外部搜索、既有英译／平台目录、全书新读或全族全史复审。旧中文层、研究层、命名层的真实P/C/A及M5责任继续由其原件承担。三项全书源疑和所有强制注的限制没有新关闭；孙云山／孙雪山同指、四构件内在对应仍未决。最终裁决的新理由见adjudication.md。

## 候选和只读核验

八基底均本次直接与明确 `edb8cca217b424e02b647f79716cbddfaba9e7fc:path` 原字节比较；两个邻接unit也作同样明确单文件读取，全部与锁相符，不checkout旧树。候选只在内存用锁定P五个after覆盖指定en，457其余段和非en字段全保。

本次核了41领域输入、P/C八件（含两锁各自三输出）、10个target/neighbor raw锁、10个明确Git单文件读取、462 critical段hash及462对应映射、八个unit source hash／段数、五个唯一before锚。核验与文学接受分开；没有正式pipeline QA、全库QA、阶段freeze、收据／表／正式译文／源／Git写入。四份新A原件是唯一输出域。

本人确认裁决接受准确五差分组合、无新增必修，并保全部未变条件；确认这份范围记录无越界新读声明。output-locks只锁三件原输出，不自锁，不产生全卷subject或分段receipt。

