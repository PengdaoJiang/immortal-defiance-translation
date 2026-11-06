# SU001—006 最终 A 实读范围

真实 A：`/root/m6_v01_adjudicator_astra`。日期：2026-11-06（Asia/Shanghai）。本片accepted，非全TR-V01或全M6接受；正式操作仍仅由主任务执行。

## 完整正文分母

| 单元 | 本人完整中文ID | 本人完整英语ID | 段数 | 已读并接受保留的题名 |
| --- | --- | --- | ---: | --- |
| SU-000001 | P0001—P0100 | T0001—T0100 | 100 | 离乡 / Leaving Home |
| SU-000002 | P0001—P0040 | T0001—T0040 | 40 | 仙人 / Immortals |
| SU-000003 | P0001—P0046 | T0001—T0046 | 46 | 测试 / The Tests |
| SU-000004 | P0001—P0036 | T0001—T0036 | 36 | 无情 / Heartless |
| SU-000005 | P0001—P0037 | T0001—T0037 | 37 | 回程 / The Journey Home |
| SU-000006 | P0001—P0026 | T0001—T0026 | 26 | 势利 / Snobbery |
| 合计 | 六完整单元 | 六完整单元 | 285 | 六题 |

P/T缩号以前列单元ID为前缀，范围包含两端。源段按source_unit_id筛选，再用paragraph_id与目标source_paragraph_ids相接；source_line不作JSONL行号。六source-unit完整记录和六份unit非segments属性（含status、题名及完整notes）均读。唯一段级notes为SU001-T0076，双语读及纯英语顺读均完整显示至末尾。

实际双语批次：SU001 P1—50、P51—100；SU002全40接SU003全46；SU004全36接SU005全37接SU006全26。初批SU001前50段没有候选差异；从第二批开始按source_paragraph_ids选P after，六处实际后值均显示并实读，不以before冒候选。六个after也在changes.json中全文读完。

随后实际独立纯英语顺读为SU001全100（含整条T0076注），再SU002—SU006全部185段，依章序显示。完整正文输出未截断。候选只由六份基底unit加P六后值在内存重放，没有新整章镜像。

## 连续文学范围与接缝

SU001家内生活／四叔推荐P1—44、乡邻及宗族宴席P45—90、离乡P91—100；SU002车行与族宅P1—14、来使与飞行P15—29、山门P30—40；SU003聚众测试P1—22、献盒P23—32、王林受拒与第二试P33—46；SU004攀登受伤与处置P1—21、剑灵测试P22—36；SU005归途P1—10、宴席P11—24、回返及问话P25—37；SU006护子P1—7、翻脸P8—17、财产冲突与威吓P18—26。每一范围全部段落均已对读，不是窗口抽查。

五个内部接缝两侧都在完整读域：SU001→002、002→003、003→004、004→005、005→006。六处修改的上下文、SU005P22／SU006P15议亲反转、SU006P18—24上下梁辱语实际用途都在本人的完整双语及英语顺读范围。未读取SU007小说正文或卷首metadata，不借P/C或M5作者的邻读冒本人阅读。命名条件包含SU007及更后锚时只读条件，不计小说覆盖。

## 有效链与必要领域原件

当前M6 P四件、C四件全部完整读；多文件初次合并输出的截断处已另读changes、完整input锁、P尾部十条及完整C四件补齐。根AGENTS全文；translation-production、translation-style-guide、taste-profile全文，首组合并截断的workflow/style随后全文单取。未打开续作执行入口、其他角色backlog或实验待办。

M5：volume-producer-reference-correction全文；dossier读取身份/范围、开篇及第3—5节适用条件和证据导航，显示还包含其他卷内段落说明但不计为本人读小说或新派工；截断的非本片证据表不声称完整读取。旧production-notes L1—40含SU1—4说明、八章production-notes L1—25含SU5说明均完整；SU001、SU006最终说明全文。原P身份与未变责任继承；旧SU006“二哥”说明已对照源文在本A明确纠正。

两俗语：producer-en全文、english-proposals仅有两条且两条完整、P output-locks全文、完整旧C和旧A全文，包括整个英语载荷、global_limits、actual_uses、unresolved及合法备选的全部处分。现行源与目标两段也在完整章内重新读，旧已准判断不重开。

其余必要实读：WANGLIN P前两项N3/N4与actual-use导航、A前两项全部；NEW16 A前三项全部及opening前三条完整7／4／4用途条件（同次显示另三条非本片提案只作导航，不作新准用）；SPECIES仙人与剑灵两完整行；ORGANIZATIONS恒岳派完整P段；批准源patch完整记录；entities和terms本片相关完整行。共享容器的全hash不是声明已读整表。

六份明确Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 领域单文件：ORGANIZATIONS A item0；TITLES A item8/168/169/172/174/175/176及对应handoff L9/169/170/173/175/176/177完整conditions/effective_sources（含原P整行）；PLACES A item2、handoff L3实际名字/对象/完整原P及本项A载荷；ALLUSIONS actual-use L296完整有效N3/G06/U083/U135。PLACES巨量机械镜像中间显示有截断，已读的本项完整文学字段不受该处影响，不称整行全部机械映射阅读。未检出旧树、未恢复build、未全局hash搜、未递归重读上游历史。

## 技术与身份边界

本A在冻结前实际rehash40个当前必要直接文件，与已锁P/C身份核同；6个Git pin文件由精确单文件reader读取，其全文件byte/hash沿准确锁和主任务已报的独立接收核验，不冒本人重新做全链机械审计。必要直接输入总46件，不自动把P49或旧锁的嵌套路径都列成本次运行依赖。六before、JSON pointer、目标与源ID的窄核通过；段数285、修改6、未改279、唯一段注1。根既有verifier已报的源绑定／覆盖事实沿实际技术责任继承，本A未另称全库QA。

无新外访、无既有英译或平台目录、无另起CLI/API文学任务、无helper／互投、无正式ID或收据、无源或正式译文改写、无全库QA／freeze-stage／Git写入。本人写定并确认本目录四件；准确冻结身份在output-locks.json，manifest自身hash由交接消息提供。本次接受理由由adjudication.md承担，机械记录不替文学判断。
