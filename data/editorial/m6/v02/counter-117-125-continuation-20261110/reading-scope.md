# M6 TR-V02 SU117—125：C 实际阅读范围

真实 C 为 `/root/continue_m6_translation/review_v02_volume_tail`；P 为 `/root/continue_m6_translation/produce_v02_volume_tail`。本记录只说本人实际读过的内容，不转署 P、旧 C/A 或原译者的工作。

## 直接文学阅读

- SU117 P1—49：49段。
- SU118 P1—47：47段。
- SU119 P1—94：94段。
- SU120 P1—53：53段。
- SU121 P1—45：45段。
- SU122 P1—47：47段。
- SU123 P1—47：47段。
- SU124 P1—96：96段。
- SU125 P1—106：106段。

共9单元584段。本人先完整逐段读有效中文与当前英文，包括每段完整内容而非术语命中窗；读所有9个中英标题、全部9项 unit notes，以及584段 notes 键的存在状态和两项非空 notes 的全文。随后另从117至125按故事次序完整顺读584段候选英文，123P14与P38使用 P 的完整 after，不是仅重读两句差分。输出一度截断的122P47双语段与候选英文119P1—2均另外完整补读，未把截断内容算作已见。

只读接口：SU116P35—45共11段；SU126P1—5共5段。两侧16段均完整中英读，相关单位metadata亦检查。直接源读总数600段。scoped_source取得整单位范围不等于本C读了其余接口段；不声称通读SU116或SU126，更不新增其批准覆盖。

SU115P24另在 Hong'er 原完整提案内读了中英文及限制，作用仅为夺舍干预／称名的前事；没有本轮重新提取115源单位，不计入600段直接源读。前片A及两份更正只作实际相关边界，不拿旧错误摘要替换源。

## 准确P与必要原件

完整读受审P的 producer-reading.md、changes.json、input-locks.json、output-locks.json。两项 before／after均按整段读，不只看变词；锁定身份见本C input-locks.json /producer_files。

本C完整读 AGENTS.md、M6生产合同 translation-production.md、当前 translation-style-guide.md、taste-profile.md。完整读119—125原生产说明v1—v8，以及117、118、124原译者说明。卷级 dossier只读当前尾部、责任与源限度相关段（1—25、73—104、152至末），不沿其摘要冒称全卷阅读。前片109—116最终A只读相关范围（1—13、58—71、92至末），两份 source-location／scene-summary更正和安装记录完整读；没有复审21旧delta或全旧史。

完整读当前片必要的：
- 119P72原P、反审C及A，含完整 mandatory_segment_notes。
- 121P10／125P26、P31、P32原v2、P3及真实C/A，含未定目的地整注。
- 119P45、P46、P49三处形貌的完整P/C/A；文化竞争、文学代价及外证边界继承，未冒为本轮新外访。
- 始祖五载体原提案与累计生产说明后继；原提案自身不是独立接受，不以NOM2902为当前用法许可。
- Hong'er英文P论证、三用完整提案和最终A；本片两段三称面精确保留，115仅前事。
- 丹宝构件最终A，以及actual-use-proposals.jsonl第6—11行六个完整载体；未说读了该JSONL前五载体。
- 完整PILOT-002对象，包括五个英文、source映射与整段notes；pilot-adjudication.md完整读，但没有借此冒称本人新读其它44源段。

123P38所需 OTHER 原链实际阅读：
- producer.reading wrapper及完整 /document/item_records/1。
- wrapper指向的准确Git原 producer.json完整 /item_records/1，身份与包装声明一致；没有checkout旧树。
- 当前 adjudication.json完整 /item_adjudications/1。
- M3-other-20261007-complete/adjudication.md完整。
- 原P literary.md L180—194（含189金丹完整行），usage.md L73—81、117、133。
- 原C item-review.md完整L8—9，usage-review.md L39—43。
- 当前terms.tsv表头及TERM-0104／TERM-1312完整行，items.tsv NOM-000139完整行。
以上不是裸表取代原作者与实际用途，也不是全OTHER重开。专业文献的历次访问按旧作者保留；本C本轮没有新远端访问或既有英译／平台目录阅读。

逐项路径、字节、SHA和准确read_scope在本C input-locks.json /selected_dependencies 与 /historical_exact_originals。未读旧format文件和124旧input锁不列为本人文学输入。不是把P整个依赖树复制为本C阅读声明。

## 源认证与最小机械核对

P基为 `453c9365f13b6cec85a25e1eccb10f7f89a9834b`；完整critical认证值 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。使用父目录 `pinned-source-index-v2.json`，539241 B，SHA `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`，经 Snapshot／scoped_source 的认证索引范围读取。source_line为底本原行锚，不是 JSONL行号；源整件身份沿认证admission，不冒称重新读／hash完整80MB源。

每次Python启动前只读运行现有 reject_legacy_pyc.sh 检查scripts下非__pycache__目录的pyc；每次选择并确认全新不存在的外部 pycache_prefix，以 -B -X pycache_prefix启动。没有删除cache、改变globalsetting或运行源重建。完整scoped_source和Snapshot/helper前缀实际读过；不执行bridge其它治理流程。

最终只做所选输入身份及精确字段核对：9目标、2接口、必要依赖与P锁相同；当前source admission blobs未变；11段域的canonical source-record摘要相符；584个顺序P/T绑定正确；在内存应用两项 after后仅2个en字段变化；582缺席段注键仍缺席，两整注和其它字段保留。21项旧完整载体（20个不同段，124P35同时属于丹宝与pilot）逐项对原件及现稿相同，两条必注全文相同。此为防审错内容，不代替文学判断、不另跑QA。

HEAD因无关工作前进只核实际选中内容，未触发同态全文重读或QA。没有cold/full QA、构建、共享、远端、M7、清理或效率实验。

## 本人输出与冻结

本C仅写 counter-review.md、reading-scope.md、input-locks.json、output-locks.json。前3件本人从磁盘全文读回后，单次创建输出锁；输出锁再读回核定。counter-review对2改／582留的意见及125P101摘要澄清为本次独立判断。无正文必修、无新增阻断hold不意味着原源疑被解决；也不等于安装、最终A、整卷或整体M6通过。
