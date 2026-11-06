# TR-V13 SU1992—1995 C 实读范围与必要直接边

counter_reviewer_task_id: 01a1aeec-8fa7-7d10-9ecb-ddfa84f5cceb
producer_task_id: 01a1aeda-b360-7f80-b4f3-b9f918ebf0b6
date: 2026-11-06（Asia/Shanghai）
scope: 本片完整独立 C；不含邻章生产、全卷审裁或 M6 接受。

## 身份、权限与输入版本

本 job stdout.jsonl 的首条 thread.started.thread_id 为上述 C 身份；该宿主日志只读，未以 owner、根任务或环境 ID 代签，也未把可增长日志全文件锁成输入。本 C 与锁稿 P 是两个不同真实任务；后续 A 尚不由本件指定或代行。

完整读 AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md。没有默认读取整 continuation entry、他职待办、历史流水或全库 QA。派工明确的现行无暂停及所有局部 hold/未决继续适用，M5 accepted 676cd0d2361d45efea7d6967ba5e46fd247fc569 为继承基线。

P 目录 data/editorial/m6/v13/read-1992-1995-20261106/job-01/ 的 producer-reading.md、changes.json、input-locks.json、output-locks.json 四件完整读，分别核给定 bytes/SHA。P 的 input-locks 大输出曾截断，随后单件补读；未以截断输出充全文。原件锁定，不在本 job 重嵌另一份 P 稿。

准确候选只从 edb8cca217b424e02b647f79716cbddfaba9e7fc 四份同路径 Git bytes 读取，不 checkout 整树。在内存验证三项完整 before、target_segment_id、source_paragraph_ids 和 pointer 后唯一替换 JSON 字符串编码；未持久化四章副本。三个 after 全部进入双语读及第二次英语顺读，四候选身份均与 P 锁相符。input-locks.json 给出四个 base 的 Git reader、四个 candidate 身份及53条必要直接文件边；版本元数据不代表超出 read_scope 的文学实读。

## 源与全文覆盖

只读 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl 指定221条记录的实际 zh_critical、锚、哈希及 patch_ids，并完整读 source-units-8E0A7047DCB2.jsonl 对应四个 unit 记录。物理文件全体哈希用于绑定版本，未把整份80MB文件算作全书文学阅读。source_line 不是 JSONL 物理行号。指定 corpus critical 身份继承，不冒称本次重新生成或校正中文。

| 单元及题 | 双语范围 | 独立英语顺读范围 | 整段 segment.notes | 缺 notes 键 |
| --- | --- | --- | --- | --- |
| SU-001992 海 / The Sea | P0001—P0052，52/52 | T0001—T0052，52/52 | P1/P38/P42，3条 | 49 |
| SU-001993 路 / The Road | P0001—P0050，50/50 | T0001—T0050，50/50 | P43，1条 | 49 |
| SU-001994 道古使团 / The Daogu Delegation | P0001—P0064，64/64 | T0001—T0064，64/64 | P12/P14/P49，3条 | 61 |
| SU-001995 计都皇子 / Prince Ketu | P0001—P0055，55/55 | T0001—T0055，55/55 | P5/P22/P39/P54，4条 | 51 |

四题、四条 unit.notes 也在双语读与独立英语读中完整读取。总计221段、十一条 segment.notes、210个缺键；不是仅对三处差分抽查，不把双语时读过英文同时算作另一次英语读。第二次按1992、1993、1994、1995完整源序输出候选英文，标题、unit.notes与各 segment.notes 均全读；没有把单段修改前版本混入顺读。

实际非空段补丁仅为1992 P21 PATCH-GLOBAL-0103、1993 P31 PATCH-GLOBAL-0056、1995 P7 PATCH-M1-FOR-F086，其余指定段实际空数组；不是沿用 unit 层空数组代替段检查。四个 unit critical 绑定与保留源记录一致。

## 完整有效旧链

统一前缀：data/editorial/m5/local-20261102/v13-1992-1999/。

完整读 production-SU1992.md、production-SU1993.md、production-SU1994.md、production-SU1995.md。另读 data/editorial/m5/local-20261102/v13-2072-2079/volume-producer-dossier.md 第1—45行，仅责任继承和开头来源说明；未全文读此卷 dossier，更未据其“2072—2079”路径接读那些章的实际源英。

下列 local-issues/ 原件均完整读，处置与新增独立理由在 counter-review.md；这里列真输入，不复印其全文、整表或旧身份链：

- 1992：producer/1992-five-interfaces-P.md；counter-review/1992-five-interfaces-C.md；producer-successor/1992-P24-P2.md；counter-review/1992-P24-C2.md；adjudication/1992-five-interfaces-A.md。
- 1993：producer/1993-necessity-surface-P.md；counter-review/1993-necessity-surface-C.md；adjudication/1993-necessity-surface-A.md。
- 1994：producer/1994-command-emperor-and-saints-P.md；counter-review/1994-command-emperor-and-saints-C.md；adjudication/1994-five-supported-A.md；producer-successor/1994-P61-P2.md；counter-review/1994-P61-C2.md；adjudication/1994-P61-A.md。末件就是有效 A，不存在本次另找的 A2。
- 1995：producer/1995-names-processes-and-surfaces-P.md；counter-review/1995-group1-height-skin-C.md、1995-group2-names-and-addresses-C.md、1995-group3-attunement-merging-refinement-C.md、1995-group4-departure-and-kneeling-C.md；adjudication/ 中同四组的 -A.md。

实际联合覆盖为1992五个、1993一个、1994五个加P61一个、1995十五个，共27。1995分组实属1/9/4/1，P24属于group3；程序初次误列到group2的核等失败后按实际A更正定位，未把失败当通过。最终27条完整英文逐字见于正确的有效A，十一整注全文匹配；缺键与锁候选一致。保留1992 P24旧 stole 拒史、1994 P61旧255B拒史与现254B、所有 source surface 分歧及各自责任，不把后继版本覆盖成旧链全体都曾同意。

三份研究原件也各全文读：
data/research/sources/reading-extracts/20261103-su1992-clothes-and-names.md；
data/research/sources/reading-extracts/20261103-su1994-shensheng.md；
data/research/sources/reading-extracts/20261103-su1995-names-and-processes.md。
本次仅读保存的研究材料，未访问其外部网址。原访问日期、失败和证据限度属原研究者；神聖宽转述受后C/A限缩。没有既有英文译本或平台来源。

## 度量直接根与局部追加实读

以下路径统一前缀 data/nomenclature/batches/attempts/。这是从 P 准确 reader 直达的领域原件，不是整个 M3 复审。

1. M3-N2N4-20261011-MEASURES.final-m2-promotion-20261018.producer.reading.json：完整 item5（/document/item_records/5）的文学字段、actual_uses对象所列局部后继与限度；没有把对象所链接的全书实际用法长表算作读完。为核具体新增冲突，另完整读 item0/2 的非 actual_uses 字段，并按 actual_uses 的明确 asset/priority 指向读下述载体。本次没有读完 item0/2 的全书 actual_uses 长索引，rendering_candidates 中只为引用对象的条目不冒称读其被引远端或另包全文。
2. 同 stem 的 -counter/counter-review.json：/item_reviews/0、/2、/5 完整，包括其内完整继承C/A。-adjudication/adjudication.json：/item_adjudications/0、/2、/5 完整，包括内嵌继承 A 和现处置。旧包 rework 与当前 item 接受分开，不把旧状态直接变成全包现行 hold。
3. M3-N2N4-20261011-MEASURES.final-20261013.producer.json：/item_records/5/exact_current_projection/rendering_candidates 完整。其他 item 的候选全文未借索引宣称已读。
4. M3-measures-20261007-complete/producer.md：第16、54—62、99—103行；counter-review.md 第49行；adjudication.md 全文。消费时间关系、香时造词及空间轴/非计量边界；不递归所有实验或别包。
5. M3-N2N4-20261011-MEASURES.final-m2-20261015/complete-package-condition-carriers.jsonl：第7条物理记录（零基6）的 source、disposition、no_record_association_inferred、current_effective_overlays；/current_content_utf8 内第951—960行的十个本片度量记录全部读。第951—955行对应本次五处返修；第956—960行核1995的身高、总体尺度及复指。优先规则只让后继管其准确范围，列出三个异锚覆盖不涉及这五处。旧投影的物种英文不越权覆盖现行名称 owner。

取载体元数据时一次输出意外带出 content_utf8_exact 大字段并截断，未将未展示/未读部分计作文学阅读；随后只取明确元数据和本片十行完成必要读域。未在本 job 保存该全表，也未复制成新全链镜像。曾按 reader 指定地址探查 actual-use-current.jsonl，不存在即未恢复；current-effective-representations.jsonl 只作目标锚定位和优先规则导航，无本片匹配结果，不用其不完整首条输出作文学依据。真正决定本次返修的是上述可读且整文件锁定的领域载体及精确嵌入行，不是缺失地址、全局按hash搜回的文件或未经读的索引。

1810的“多”附着未决及1166/1850各自条件只在现行直接根中按其限度消费；本 C 未接管这些源段的新修复。本次两处半香时无该结构，不用它们关闭别锚未知。

## 接口、机械绑定和输出范围

本片内1992→1993、1993→1994、1994→1995三道接口随连续读核过。片外1991/1996的实际源/英段阅读数为0：没有宣称 P 曾新读邻章，也没有本 C 邻章批准。当前五锚和三改的问题均能在本片及直接根闭合定位，无需接写邻章。2073/2074三项源疑仅继承既定边界，不当作本次读过或已解决。

局部只核准确文件身份、三before与唯一替换、四候选身份、221源序锚无漏重、三项en外所有字段/缺键不变、27联合及十一整注匹配。没有跑全库QA或 novel_pipeline freeze-stage；只读的内存候选用于审读和身份核验，不绕过主任务正式安装验证。文学判断为 counter-review.md 中本人独立理由，不能由哈希通过代替。

本 job 四件为唯一写出：counter-review.md、reading-scope.md、input-locks.json、output-locks.json，均经 apply_patch。前三件由本人确认后首次冻结于 output-locks.json；没有改他人稿、输入、已锁稿、宿主文件、正式译文、源、表或收据。output-locks 不自含自身SHA，其准确字节与SHA在交付报告列明，避免自引用。交根后停止，由唯一主任务组织五锚原P修复及不同身份的后继C/A；完成本辅助运行本身不构成接受。

