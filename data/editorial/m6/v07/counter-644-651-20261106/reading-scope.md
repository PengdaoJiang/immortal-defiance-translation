# M6 TR-V07 SU644—651：独立 C 实际阅读范围

counter-reviewer_task_id：`/root/m6_v01_adjudicator_astra`；producer_task_id：`01a1aeb8-0d2e-7bc3-9473-d3d808494746`。本轮职分 C，canonical 身份由 collaboration.list_agents 的 agent_name 核实；不因历史任务名含 adjudicator 而冒最终 A。2026-11-06。

## 本轮完整新读

| 单元 | 中文／候选英文完整范围 | 段数 | 题头 |
|---|---|---:|---|
| SU-000644 | P0001—P0061／T0001—T0061 | 61 | 离去／Departure |
| SU-000645 | P0001—P0057／T0001—T0057 | 57 | 初入罗天／First Arrival in Luotian |
| SU-000646 | P0001—P0058／T0001—T0058 | 58 | 眉儿／Mei'er |
| SU-000647 | P0001—P0057／T0001—T0057 | 57 | 谋玉／A Plan for Jade |
| SU-000648 | P0001—P0058／T0001—T0058 | 58 | 孙老／Old Master Sun |
| SU-000649 | P0001—P0055／T0001—T0055 | 55 | 错过／A Missed Chance |
| SU-000650 | P0001—P0061／T0001—T0061 | 61 | 警告／A Warning |
| SU-000651 | P0001—P0055／T0001—T0055 | 55 | 女扮男装／A Woman Disguised as a Man |

合计 462 段中英、8 题。全部按章对照实际完整源／目标，再作完整英语顺读，包含五个 after 与其余 457 原段。英语 644—647 长工具窗口曾截断 645／646 中段，645、646 已分别以完整纯英语窗口补足；不以截断返回、程序计数、P 的阅读声明或无修改代替阅读。源英交替第一遍与英语独立顺读分开。

全部 8 个 unit notes 字段实读，均指 `data/editorial/m5/local-20261029/v07-644-651/production-notes.md`；该累计文件从头到末次 462 段交付完整读。仅有的 2 个非空 segment notes——645P57、651P25——已在完整中英载体中逐字读完，候选保持原字节内容。八个 source-unit JSONL record 完整读，含标题、源 hash、计数、patch 列表与外交题头的区别。

必要邻接另读 **SU-000643-P0062—P0063／T0062—T0063、SU-000652-P0001—P0002／T0001—T0002** 四个完整双语段。643 的末掌接 644 的九郡震动，652 回师徒旅途而非继续王林房内场面。邻接没有非空 segment note；不是两邻章、邻章题头、整卷衔接或 SU652 新生产的覆盖。除这四段外不借邻章未读正文作结论。

## 锁定 P 与必要历史原件

完整实读 `data/editorial/m6/v07/read-644-651-20261106/job-01/` 的 producer-reading.md、changes.json、input-locks.json、output-locks.json；长 manifest 输出曾缺开头，已单独补全头部与完整直接输入说明。P 的全部场景处置、五项修改理由、继承与未决、核验及作者确认均在 counter-review 中明确处置。

完整读 TR-V07 既有 `v07-860-867/volume-producer-dossier.md`，仅继承卷范围、真实原作者与责任及其自报读域，不冒领其他 175 章或全 231 章新读。未读他人 backlog 或整个 continuation。完整读 Beiluo 的 `v06-594-601/local-issues-01/adjudication/adjudication.md` 与四构件的 `v06-498-505/local-issues-02/adjudication/adjudication.md`，只用本片适用结论，不重新裁其旧完整载体或所有附带案。

命名输入的文件锁、完整选行／JSON 指针均在 input-locks.json：storage pouch current /2 与 AY／W／artifacts A；Cloud Immortal Couple 原 P、逐项 A 与 current /129；四项材料原行和 lesser divine pill /44；两物种原行；W 地名原行、五条 actual-use、CC additional-use30 及完整 final places A；七个姓名原记录和 current /53—59 精确引用／final 原 item／selection／A；四术法 final disposition；冉／幻组织原行；轮回、Dao-intent、阴阳 actual-use；凌天候／剑尊；First/Second Step /76—77 原 item／selection 与 current A。所有 thin 引用实际读到所列现存领域原件，不因占位字段存在而声称读了其文本。没有全局 hash 搜索、恢复 build 或递归全历史。

四份本职规则 AGENTS.md、translation-production.md、translation-style-guide.md、taste-profile.md 继承本 canonical helper 前次已完整阅读；本轮重新核原字节及 SHA 与所读版本一致。不是把本轮 hash 核验冒成再一次逐字新读。全部授权／暂停边界按最新派单与工作区规则执行；当前 M6 有授权，止于 M6，M7 与远端未授权。

## 可复核检查与不能推出的结论

本人核 P 的三个输出及四件总身份，直接读取宿主 stdout.jsonl 第一行：77 B、SHA `F4217C03CDE2E22FA9523188645DB9860ED5997FBD8EE3AC09BB921FB26850E2`，确为所报 thread.started；不锁不断增长的完整日志。41 份必要直接输入及 10 份目标／邻接文件当前 bytes／SHA 与 P 锁相合。仅用明确 edb8cca2 revision 的十个同路径单文件 Git reader 核过相同字节，没有 Git 写操作。

源 JSONL 由 stable paragraph_id 选取 zh_critical，未按 source_line 取行。462 个源 critical 字符串的 SHA 全部核同，八个源 unit hash 与目标 source_critical_sha256 一致；段映射唯一、顺序完整、英文非空，计数 61／57／58／57／58／55／61／55。五个 before 精确匹配，after 非空且与 before 有差异，目标锚不重叠；其余字段原样引用基底。中文 critical 总文件只验身份，不声称本轮通读全书。

这些是只读诊断，不是正式 pipeline 全项 QA、文学票数或全卷 subject。文学结论来自本次实际阅读；原有效 M1—M5／TP 的未变接受、原责任、文化与声源限制继续继承，未重演整条链。

## 完成边界

本 C 支持五项修改及全部未改内容，无新增必须返修。保留孙云山／孙雪山及四构件对应的明确未决、既有完整注及人物知识边界。未知不等本片新 hold，也不因“无必修”而变成已解决。

没有写正式译文、中文、旧锁、正式表、收据、状态或 Git；未全库 QA／freeze，未派生或互讯。仅本目录四件为本次输出。独立 A 和主任务既有正式接收流程尚在后续；不提前签 TR-V07、十三卷加 metadata 或 M6 通过。冻结单份后停止。
