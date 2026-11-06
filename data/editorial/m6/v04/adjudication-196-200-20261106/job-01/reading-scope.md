# TR-V04 · SU196—200 最终 A 实际读域

日期：2026-11-06（Asia/Shanghai）。本人 task_id：`01a1af2a-c44a-7b11-abda-789f875995de`，取本 job 宿主 stdout 首条 thread.started。本文记录本人实际读取，不转记任何 P/C 的阅读为本人阅读。

## 两轮完整阅读

| 单元 | 第一轮逐段 zh_critical／准确候选 en | 第二轮连续候选英语，另轮进行 | 标题 |
| --- | --- | --- | --- |
| SU-000196 | P0001—P0099，99 段 | T0001—T0099，99 段 | Cloudheaven School |
| SU-000197 | P0001—P0047，47 段 | T0001—T0047，47 段 | Extravagance |
| SU-000198 | P0001—P0150，150 段 | T0001—T0150，150 段 | An Old Acquaintance |
| SU-000199 | P0001—P0091，91 段 | T0001—T0091，91 段 | Melancholy |
| SU-000200 | P0001—P0101，101 段 | T0001—T0101，101 段 | Luo Yue |
| 合计 | 488 段，无抽样或省略 | 488 段，无抽样或省略 | 五题全部 |

第一轮按章、按段序完整呈现中文与候选英语；较长章分连续区间读取，工具输出截断处补读。第二轮在第一轮全片读完后，从 196 开始按 196→197→198→199→200 连续读英语，无中文交错；198 分 1—45、46—150，仍完整连续。独立文学结论记录于 adjudication.md，不把脚本计数当实际阅读。

候选在内存中由明确 edb8cca217b424e02b647f79716cbddfaba9e7fc 五基底、原七改及新 P101 改合成；逐条 before/source/target 匹配后只替换 en。没有保存整章镜像。488 段中的八改与 480 未变段全都在两轮内，不能把新 P/C 的 200P79—101＋201P1—6 共 29 段扩记为这两轮。

中文从两个指定领域历史文件读取：paragraphs-BFB1F7BD9B4C.jsonl 按 paragraph_id 取 zh_critical、patch_ids；source-units-8E0A7047DCB2.jsonl 读五条完整单元记录及题名。source_line 只是来源标记。输入整个文件身份已核，不表示读完全书。现有七处非空 patch_ids 按原 P 输入表继承消费；没有重新应用、猜修或重建源。

五个 unit 的全部顶层字段与所有 segment 字段均看过，均只有同一 production-notes.md 指针，段级 notes 数为零。该 notes 原件全文 L1—387 已分段完整读，包括末尾有效 r2/first release、五章适用注与 L321—323 整个 SU198P148 mandatory note。读到文件中其他单元的说明不构成其正文阅读或接受。未缩注、删注或更换指针。

## 接口与当前字节

- SU195 当前已安装版本 P92—96，五段双语；它的 whole-unit 身份由原 P input 的 /seam_inputs/0 准确限定，不使用 edb8 旧 195。
- SU201 当前版本 P1—6，六段双语，另看完整顶层 notes 指针及接口标题。未读其余正文，也未批准 SU201。
- 对 SU201 必要说明，完整实读根指定领域 original-evidence 内 production-notes-SU201.md，4421 bytes，SHA256 A26DD07F371D4608239112093DF83F3431E755AD7FE06AD4DDA366D8B80E4D15。保原身/分身、空间藏匿、称号/人名同位及修为与体内物质区别。此次消费不恢复旧地址，不擦除新 P 的真实读取失败。

接口 11 段不计入 488；它们用于检查入篇分身与出篇空间／服丹衔接，不扩派邻章。

## 有效 M6 四角色锁链

以下每域四件均全文读过，包括输入与输出锁本身，共 16 件：

1. read-196-200-20261106/job-01：producer-reading.md、changes.json、input-locks.json、output-locks.json。
2. counter-196-200-20261106/job-01：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
3. revision-SU200-P101-20261106/job-01：producer-reading.md、changes.json、input-locks.json、output-locks.json。
4. revision-SU200-P101-counter-20261106/job-01：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。

四域均位于 data/editorial/m6/v04/。原 P 用 /files，后三者用 /locked_outputs，按实际格式逐件核身份。所有四角色的结论、撤回／纠正及限制在最终裁决分别处置；不是仅消费摘要或输出状态。

## 必要旧 M5 原件

原 P input-locks.json 的 /authority_and_editorial_inputs 给出准确身份，/effective_local_chain_inputs 给出五链准确各件地址。本 A 不另建整表镜像：

- producer-registration.md 全文；volume-producer-dossier.md 实读 L5—16、37—53、69—80、160—165、202—214、234—250，限卷责任、相关原作者与源层条件。没有声称完整重审整卷 dossier 或重签历史责任。
- v04-196-204/production-notes.md 全文如上。
- 同域 voice-gaze-repair.md 实读 L1—158、215—243，含本片十九处后继、条件及最终确认；对应十九处正文均在双语轮及英文轮实际读过。
- tiansun-pill 五件、dragon-child-cauldron 五件、wang-tong 七件、dragonrock-zhi-remnant-land 六件、cheng-ling-cloud-bells 四件，共 27 件均全文实读。包括最终改稿、C 的不同意见、生产说明撤回、最终 A 及条件，不只读末张批准。实际载体均在五章内审裁。

## 名称与材料的限定原件读取

原 P input-locks.json 的 /nomenclature_readers 四个 reader 读取 kind、原件地址、明确 Git 身份等元数据并核字节；其指向的原字节只以 Git 340d9c4e502b9ae3a60f0f9593f50b4d82941674 读取，没有恢复旧工作树：

- ARTIFACTS /item_records/10 全条，以及当前 /item_adjudications/10 全条。
- TECHNIQUES /item_records/14、/item_records/374 全条，以及当前相应两条 item_adjudications。
- PLACES /item_records/267 全条，以及当前 /item_adjudications/267 全条。
- 0080 /item_records/21 中有效名称设计、当前投影、实际用法与结构限制，以及根 /final_binding_and_inheritance。未把该条嵌套的 effective_inherited_literary_chain 大型历史数组全文再展开；必要原 A 与实际使用另依下列明确原件实读。当前投影末尾曾截断，已补读。
- /luo_yue_actual_use_original 指定同一 Git 的 actual-use-current.jsonl，实读 L43、44、530、531、1015、1016 六条完整记录；不以其旧示例覆盖现在的老人家笑点。

/nomenclature_necessary_originals 所列十八件各按实际所需记录读取并核身份，未读全大包。具体读域为：artifact-naming L154、162、168、187；其 C review L21、104，literary-tradeoffs L9，A L1—22；TECHNIQUES A L76—81，use-rules L30，selections L16、376，producer L37，C L81，item-review L16、376；0080 representation A 全文 L1—27；places use-review L159、additional-uses L21、additional-adjudication L14；materials choices L29、168，usage L21，C L26、44，A L1—17。每个选择行的完整文本均实读，不只搜到词头。长行截断处补读。

这些读法共同保原式/衍生式、天逆珠/空间独立实体、Luo Yue 姓名结构、Xianyi 实际用法及 MATERIALS R2 历史处置。文件 SHA 表示身份，不宣称全文读完该文件、全部嵌套历史或全包重新批准。没有外查或导入新外部结论；原件保有的来源、访问日期与适用限度原样继承。

## 规范、窄核与停止边界

根 AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md 均完整实读，冻结前复核同版字节未变，不重复全文读。执行入口只消费本任务用户摘入的现行状态及暂停边界，未读整页或别职待办。

本人窄核五 Git 基底身份、两个 delta 的准确 before、八锚互斥、全部 488 个源/目标链接与段数、非 en 字段和五题/notes 保持；核 P101 的 zh_critical SHA 与空 patch_ids；核所消费锁及直接原件/明确 Git readers 身份。输入与版本检验没有替代文学判断；没有全库 QA、源重建、全局 hash 搜索或额外协调系统。

本份最终接受精确范围和未决详见 adjudication.md。四份自有交付均只写本 job；前三件完整回读确认后才冻结。未改宿主、输入、他人稿、正式译文或 Git。交唯一根任务后即停。
