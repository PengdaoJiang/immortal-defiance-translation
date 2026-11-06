# SU77—84 最终A实际阅读范围

任务 `01a1af2f-14c5-7be0-8bbb-bccd6aff3208`，2026-11-06（Asia/Shanghai）。本记录陈述本人实际阅读，不把 P/C 或旧作者的阅读归为本人。所有路径按项目根解析，JSON Pointer 数组为零基；普通文件行号为一基。源 JSONL 依据稳定 ID 读取 `zh_critical`，未把 `source_line` 当文件物理行。

## 当前链与规范

根 `AGENTS.md`、`docs/workflow/translation-production.md`、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md` 全文已读。规范合并显示中过长的 style/taste 后以单文件全文补齐；根规则同版不重复全文。未读整执行入口或其他角色待办。

P 的 `data/editorial/m6/v02/read-077-084-20261106/job-01/` 下 producer-reading.md、changes.json、input-locks.json、output-locks.json 四件全读。C 的 `data/editorial/m6/v02/counter-077-084-20261106/job-01/` 下 counter-review.md、reading-scope.md、input-locks.json、output-locks.json 四件全读。原 output-locks 按各自结构核三件冻结输出，均相合，无改写。

## 新读正文与两轮阅读

中文仅来自 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 和 `data/source/history/source-units-8E0A7047DCB2.jsonl`；源单位以 source_unit_id 取题、段数及 critical hash。另一个 zh-critical 历史整本只核内容身份，未作整本阅读声明。

| 单元 | 完整双语新读 | 另轮准确候选英语顺读 | 英语发生变化 |
|---|---|---|---|
| SU-000077 | P0001—P0060，60段 | T0001—T0060，60段 | T0012 |
| SU-000078 | P0001—P0058，58段 | T0001—T0058，58段 | 无 |
| SU-000079 | P0001—P0060，60段 | T0001—T0060，60段 | 无 |
| SU-000080 | P0001—P0063，63段 | T0001—T0063，63段 | T0022 |
| SU-000081 | P0001—P0050，50段 | T0001—T0050，50段 | T0010、T0048 |
| SU-000082 | P0001—P0046，46段 | T0001—T0046，46段 | 无 |
| SU-000083 | P0001—P0045，45段 | T0001—T0045，45段 | T0025、T0035 |
| SU-000084 | P0001—P0044，44段 | T0001—T0044，44段 | T0039 |
| 合计 | 426段 | 426段 | 7改、419保留 |

两轮均按77→84；双语读段包含全部源题、英题、unit notes 和完整 segment notes，英语第二轮是已组合候选的连续全文，不是差分朗读或仅七段再读。候选仅以内存叠加七个完整 en after，不写正文副本。段注78P20、81P3、81P9已全文读，并在结论形成后再对原段完整核看；未用摘要代替。

额外接口仅当前76P94—96、85P1—4，以及76/85源题、英题和 unit notes 字段。76取 P input 的当前已安装原件（30590字节、6CAB5190…），85取同锁原件（16092字节、4DB57707…）；全哈希在输入锁引用中，不采用旧 Git 76全文件锁。接口不计入426，也不接受邻章。76 notes 指向的另一范围档案、85其他段未因接口继续展开。没有其他新增邻章扩读。

## 必要旧链实读

原件地址、字节、SHA256及明确选择器完整保留在 P 的 input-locks.json（37138字节、928B2CCF1AB36F19F0BA259C0E22BBA49C84448A20410F8C24536DB89366252F）。本件引用该准确表，不重嵌75项全表或旧全链。以下分组说明本人消费了哪些实质内容；数字是该原表 /inputs 的零基下标。

- 17的卷级 dossier 指定行13—24、45—52；18的 v02-077-082 production-notes 全文；19—23的原提案、补名、P2修订、C及旧A全文；24—25的83/84领域 notes 全文。旧A为16601字节、CABD37297EB00D465DB6A178A5B7D514C74F6C2EBEA66D477AFBB7FDB854DB07。没有把旧私稿或候选状态文字读成现行暂停。
- 26—34、55—56：四质完整 P、四提案、C、A与三窍完整 P、三提案、C、A；29输入锁全文用于准确导航。四质实际用法读77P23/P24/P25/P47/P52/P53、82P39，三窍读77P51对应第36行。未据此宣称重读四质或三窍全书所有用例。
- 35—45、57—58、60—62、65—66：组织原P三行及原A全文，当前组织5/7/8完整记录与对应C/A；culture的炉鼎／神识体原P及指定用法、原A指定段、当前15/172完整文学记录与C/A；artifacts原P指定五行、原A相关段、当前153/154/242完整文学记录、C/A及有效原A对应条目。全部按 P input 的准确行或 pointer 消费；其余全书 source-key 索引不当作文学新读。
- 46—50、53、63—64：元婴 item0完整文学投影；9—11的当前 item、selection、promotion、有效链；原 P-n 第10—12行全文；F03原P第44—52行、C第38—42行；旧A第17—29行；当前0079对应四个C/A条目完整读。明确 Git 原件第10118行的完整 current_projection 通过既有 reader 读取，保实体／修为用法，不展开其他记录。
- 51—52、59：0080的219/220/233当前 item/name-analysis/rendering/来源应用/有效链等完整文学字段与三个完整C/A条目。当前 surname/given 结构与旧 item.notes 存疑分别阅读，陈研／妍限制没有抹除。结构性 actual_uses 索引不是全书实际用例全文；本次实际用途见426段。
- 54、67—74：度量P第1—75行（完整共享规则）；黄泉升窍决准确选择第228行及当前C/A第226条；人物原决定指定五行、Adai后继说明及当前A第1/2/111条；明确Git地域 handoff 第8/10/229/231—235行中的完整 full_inherited_P_line、condition_successors，及当前A第230—234条。

五个 reading view 通过已有 `scripts.editorial_delta.read_evidence_selection` 验证并读取明确的 `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 原字节：organizations、culture、artifacts、0079、0080。两个明确历史附件用同 reader 的 commit_oid=`242df26b1efe6139c420bf3d34b7f1e602ccaccb`、精确 JSONL 行及 pointer 读取。不复活旧目录，不按 hash 全局搜，不递归旧史。地域 reader 的原始行返回字符串，第一次类型调用报错后按 JSON 解析并完整显示指定字段；失败调用不算阅读。

大段显示被截断处均补读所需内容：组织5/7另取完整记录；0079的9—11另取本职所需当前字段，并读原P-n及有效用法；0080的220/233另取完整文学字段。没有把截断中未见的其他字段宣称读完。文化专业来源、姓名拼写来源的既有URL、来源ID、访问日及限度随原件阅读；本次未新增外部检索或声称重访。未接触既有英文版本或平台目录。

## 核验与边界

75项输入加5份 pinned originals 的字节和SHA256均核合。八个准确 Git 基底各自相合；源单位、段数和源ID逐一对应。内存候选对象哈希与 P/C 一致，只有七个指定 en 值改变，419个 en 与所有非 en 值保留，三个完整段注保持。P/C的冻结输出按原格式核合。未重跑同态QA、全tests或源重建。

本人新增最终判断及全部 P/C 结论处置见 adjudication.md；未变旧裁及其责任仍归原件。本A仅冻结本 job 的本人三件输出，output-locks.json锁其精确字节；不签他人、不正式安装、不写收据、无Git动作。交根即停。

