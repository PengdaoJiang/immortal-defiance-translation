# 0078 完整有效表示的文学 P 确认

2026-10-07。本次真实 producer task_id 为 `01a114ba-c14c-7272-ba47-ec90d5b90ad0`，取本 job 首条 `thread.started.thread_id`；必要事件原文见 handoff。模型按派工为 GPT-6 Astra/xhigh。本人确认下述**确切锁稿加 precise-delta.json 覆盖后的完整有效表示**与原已裁文学选择相容，并承担本轮表示确认、来源关系澄清及明列字段调整。完整 P 提案已完成并冻结；不是 accepted，不签 C/A/receipt，也不预签后续尚不存在的装配字节。

本稿已读根 AGENTS、宿主摘入的现行入口及现行 nomenclature/governance 契约。当前 M1 源为 B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0；M2 快照为 D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA，中文 projection 为 F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C。正式通过事实按当前派工及现有正式锁继承，本轮未重跑全库 M2 gate。

以下路径均从仓库根解析。V 指 `build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01`，N 指 `build/cli-construction/m3-reviewed-representation-20261007-n/job-01`，O 指 `build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-01`，F 指 `build/cli-construction/m3-0078-final-bounded-rework-producer-20261006-ai/job-01`。缩写不改变锁文件的真实路径。

**唯一有效表示。** V/handoff 锁 3DE1E12EF40940647AF251A1FEC4287914EFE284A67C15BFBB9A19ECEE4A65AD；V/packages/0078/producer-candidate.json 锁 A502F0A7CEC66055E866903C4593B9923107E4501E1BBE53ACAEC89A621BFACB；row-diff 锁 31D4608CA0D709599E64DEB21A796F283B9824279ED5AD522E6C1E3C7B10F9E6。完整包以这份18项候选及其实际表行、N的完整用法表示为底，只由本 job 的 [precise-delta.json](precise-delta.json) 覆盖明列字段；未列的有效英语及文学限制照锁承接。不是在 V、N 或旧 P 之间任选其一。

N/handoff 锁 A2D255D45F2F9341002129892CEB4DF9039E6DEB33E341AC91D953534059D80B。N/items.json 的18项及六试全量继承；逐项 `item_id` selector 与 V/`item_records[*].locked_literary_record`完全相等。N/effective-uses.jsonl 全部1—2041行是正文表示底层（锁51DE8FE41B67AA239B52CF24F27C02B6F64E9B812444DD88725751E41FF0496E），本 delta 只覆盖其中6行的说明／当前形式绑定字段，不换英语。N/effective-exclusion-dispositions.jsonl 全部115行、chapter-title-adaptations.jsonl 全部8行、unresolved-title-references.jsonl 全部4行、context-notes.jsonl 全部14行以及 source-note-correction 全部承接；确切文件锁与 selectors 见 handoff。

实际英语由当前 `english_surface_proposal`、有效局部说明及场景组合共同决定。`predecessor_english_surface`、旧层被覆盖词句和 lineage 是历史证据，不构成第二套当前英语；较大短语的 `consumption_span` 和已裁 R5 范围优先于裸名定位。N中“中文形式待修／待绑定”的旧流程文字只记录其形成时状态：本轮按 V 的 current_m2_binding/current_forms 及 delta 明确的四条用法绑定承接当前 FORM。原 M2 中文内容不改。不能恢复 wandering、重复套用称谓／名单，或输出第61条说明性占位。

**本轮实读与责任继承。** 我完整读了 V 的18项候选、row-diff 的逐行前后字段（相同字段合读）、全部所选英语；N 的完整 item/表示说明、实际英语与条件字段、排除去向、题名、未决和场景说明；O 的393条文学内容与 F 的最新完整62条delta。重复短称和条件属格按完全相同规则合读，206条局部语法窗口逐行展示，实际例外单列；这是全部表示的核读，不是抽样。另完整读最终P、最终C、前C的有效审查主稿、最终A、来源范围和阅读范围。N的44输入与13输出全部核锁相符；本轮使用的 V 12个输出锁也相符。锁核验不冒充对所有脚本或祖先档案的文学阅读。

因表示中两处声源冲突，定点回读当前生成文本的完整 SU-000098-P0032、SU-000766-P0052，且与原段哈希相符。除此之外，没有重新通读1990旧正文上下文、115排除的全部中文原段、全书或人物史。原P64段、原C46段、前C188段、原全量读书与外访均保原署属及局限。对115行，我核的是所有既有处置及其完整承接，不宣称重新穷尽排除池，也不作零遗漏保证。

| 原责任 | 真实 task_id | 本轮继承范围 |
|---|---|---|
| e 文学P | 01a10fdb-c6af-7211-aa73-f048cea65be7 | 1990正文底层、115排除、8题及旧表提案的实际证据范围 |
| o 文学P | 01a1104f-6785-7e80-a515-e16f4ef672c5 | 393层；以最新获裁覆盖为准 |
| x 文学P | 01a1107f-7614-70b2-95b9-6831ceec1e61 | 62层原选择；由F完整62条替换，不能双加 |
| af 独立C | 01a110a3-c958-7332-9f76-d4c883b8adae | 实际188段审查、已成立R1/R2/R4/R5及有界返修要求 |
| F 最终有界P | 01a110ba-0a73-7672-8614-ef7ffcbc0194 | 18项、最新62条、七处新增绑定和1757回指；实际64段 |
| am 最终独立C | 01a110c4-d496-7b83-838c-7b7c40733173 | 上述修复及真实46段独立核读，保其继承限度 |
| 最终文学A | 01a0b8cd-4168-7bb2-a7fd-afa33b150d85 | final-rework/adjudication.md 的明示采用范围 |

最终A文件为 `data/nomenclature/batches/attempts/M3-N2N4-0078-20261006-final-rework/adjudication.md`，锁09E521B62650DB20D803D6ECED0ECB49BE0003724DD7DE95612D3C447E420495。前述旧链的成立不等于新表示的独立C/A已做。N任务01a11438-38db-7260-9a37-c2fb29691711及V任务01a1146b-f3a2-7822-9f78-30c0504d40f6只按其实际机械职责署属，本P不把它们改签成文学P。

**18项选择及精确继承。** 下表的正文数按N完整文件的 `item_id` selector计；六试直接继承N/items的同一item，不另编通用测试话术。本名均保复姓连写、姓在前、名与姓分空格，无姓名声调断言；欧阳华的专名声调明确仍未定。

| item_id | 英语 | selected REND | 正文表示行数 |
|---|---|---|---:|
| NOM-000101 | Situ Nan | REND-000259 | 1031 |
| NOM-000356 | Sima Yunnan | REND-000859 | 19 |
| NOM-000508 | Murong Yun | REND-001218 | 66 |
| NOM-000561 | Ouyang Hua | REND-001335 | 201 |
| NOM-000706 | Shengong Hu | REND-001655 | 286 |
| NOM-000970 | Sima Mo | REND-002216 | 69 |
| NOM-000981 | Ouyang Long | REND-002239 | 36 |
| NOM-001343 | Ouyang Hui | REND-003019 | 1 |
| NOM-001646 | Donglin Tai | REND-003452 | 38 |
| NOM-001836 | Shangguan Mo | REND-003453 | 46 |
| NOM-001840 | Duanmu Ji | REND-003454 | 130 |
| NOM-001893 | Sima Yun | REND-003455 | 1 |
| NOM-002171 | Ouyang Tian | REND-003456 | 8 |
| NOM-002307 | Ouyang Qun | REND-003457 | 2 |
| NOM-002367 | Nangong Han | REND-003458 | 45 |
| NOM-002606 | Shangguan Yun | REND-003459 | 6 |
| NOM-002686 | Sima Rufeng | REND-003460 | 5 |
| NOM-002966 | Murong Zhuo | REND-003461 | 50 |

18项合计2040行，另1行为NOM-001080的局部Sima称呼接口，构成文件2041行；不得把接口假计成第19个获审对象。115处置仍是114排除、1项已重分类为正向用法，后者与正文同一处不重复计。15处司马云南前缀不属于司马云；未知慕容老者与其它同姓人不凭字串并入。司马墨／司墨子的旧排除措辞只维护名称／owner接口边界，不能推翻已裁同指，也不能把说话人的否认改成叙述者裁断异人。

**五条ENPR的最终字段与来源关系。** 五条英文已经是O389—393、F choices和N六项投影纠正中的实际文学选择；本轮将缺失表行的字段明确化。沿保留ID插入，五行均为 `evidence_type=analytical-equivalent`、`source_id=SRC-M3-LEI-HU-FELLOW-DAOIST`；`verified`只表示有界对应证据，不接受译名。

| ENPR | item_id | english_form | N正文一基行号 |
|---|---|---|---|
| ENPR-001725 | NOM-000356 | Fellow Daoist Sima | 327、339 |
| ENPR-001726 | NOM-000508 | Fellow Daoist Murong | 578、580 |
| ENPR-001727 | NOM-000981 | Fellow Daoist Ouyang | 1713、1718 |
| ENPR-001728 | NOM-002171 | Fellow Daoist Ouyang | 391 |
| ENPR-001729 | NOM-002966 | Fellow Daoist Murong | 979 |

Lei/Hu的实际诗题为“Two Poems for Fellow Daoist Friends”，与《赠众道友二首》配对。直接可取的是其中 **Fellow Daoist** 词组；该诗题并不是姓氏呼告范例。将词组用作本书当面称呼、接Sima/Murong/Ouyang、保留复姓短称及称呼大小写，是已审文学构式；不把整个构式说成学术来源原句，也不补Friends以断言友谊。[Lei/Hu原出处](https://www.mdpi.com/2077-1444/16/1/39)。

`SRC-M3-WANG-DAOYOU-PEER`继承p.296的peer-address功能分析及原访问限度，不充当这五个完整英语称呼的直接见证；`SRC-M3-LOC-PINYIN`只支持依M2已定姓名结构使用拼音的拼写路线。三者分别承担词组、功能、字形对应，本书具体发话者、礼貌／讥讽、称呼指向由锁定用法决定。两个Ouyang、两个Murong仍是不同item，不能因英语同形合并。

本P于2026-10-07针对Lei/Hu这一必要来源读取了出版方索引返回的展开正文，含配对诗题及三才讨论；直接HTML/XML请求返回429，未亲见PDF页版，未声称重读整篇。故delta以唯一诗题／中文对题／三才段落作文字定位，旧p.8／Table 1仅留为未在本轮重新核实的历史定位。原source登记访问日期2026-10-06保留，新访问范围和日期进notes。其它六来源无新外访；LOC原登记2026-08-26，以及旧C的全文、索引、403/429限度原样保留。不曾查用本小说既有英译、衍生词表或平台目录。

五行的 `english_form`、`sense_scope`、`locator`、`notes` 和完整最终行一起给在delta，其余同源约束字段照旧。只适用于表列8处确切用法；尤其210P17的指向仍凭连续来访场景，不能声称该段独自明示全名。不扩为全书道友通则、稳定人物别名、现实宗教身份、客观平级、亲密友谊或新owner。

**一并落实的已有要求。** V实际表仍把Bender写成p.49；这是丢失了原已裁覆盖，不是新的学术争点。本delta把 ENPR-001724.locator 与 SRC-M3-BENDER-EIGHT-EXTREMES.notes 同时精确改为“printed p.50 / zero-based PDF page index49”，保2026-10-06原访问、原实际访问者与限度。Eight Extremes只支持标题构件，完整Demon Lord of the Eight Extremes是分析性组合，不证直接借用、八块领土、主权、武术名或Ji字义；ENPR1723/1724的证据类型不改。

FORM-000201沿当前M2首锚145P47、151P6同位证据；FORM-000552沿136P32首称号、136P37同位证据。delta只修 ENPR1722/1723.notes、REND3453/3454.false_association_review 和N正文137/140/187/215行中的旧待办／绑定；中文forms表不改。黑衣魔君P32先称号、P34首次全名、P37同位复提的顺序不变；Old Demon Shangguan仅138P4当地评价，不增FORM。

N第118行的旧warmth frame与同文件场景说明冲突，已精确换成辛海冷讽上官云的亲熟称呼。N第1167行的旧address说明改为战空烈向前辈谈及Brother Shengong，保持犹豫、恭敬、约定会合夺宝及非血亲限度。两处实际英语原样保留，修改有原C说明与本P完整原段核读支持。

**其它用法和未决限度。** 393层的147短称、206局部关系、14新增／重分类正向、1本名确认、2旧称号、9场景、8题、6ENPR投影均有去向；最新62条整层覆盖x，不能再追加11行final-diff。206局部关系中192条件属格、11既有改写及后续3关系／第一人称修复各承原限定，不把“的”自动变成Name’s。外侧的比较、共同项、时间、条件、否定、距离与境界不因长英语被吞掉。

保留幻影“claiming to be”的不确定、Senior/Fellow Daoist/Little/Senior Brother的当地关系、上下尊卑与角色；R1名单保持成员和次序、等人一次；R2保持唐言枫放弃恩怨、战空烈顾及申公虎和“I, Sima Mo”的第一人称；R4 unaffiliated保持不隶属及一人同位，不能恢复wandering。Qinglin/Qingshui/Sima Mo的感觉仍归当地声源；Qingshui、Li Qianmei、Simozi、Sect Master及Vermilion Bird仍是原范围接口，不顺带接受其它包。

东临称号41跨度维持35新绑定＋2旧称号＋4未决，不误作全包净计数。七条新增实际绑定及1757P49的 `the Xiang Family Ancestor of Donglin`照最终A：源称号不改成本名，不加Star/Clan；王林是记忆者、杀人者及曾感到气息者，1757P50仍为疑问，P51仍为女子摇头；1477的未全知和猜测不丢。三处that消费紧邻的那，1472P58外侧棺材的那不移到称号。

852P52、861P20、871P21、903P38严格保N四条记录及F33—36行：本包没有给它们分owner或新英语，不能为形式齐全补成Donglin Tai，不能把null打印成译文。现有锁稿在本包内确实保留无英语分配，不以“保留局部英语”名义新编字符串。8题原样保留，404的两个问号、2061的感叹及所有声源／未识不改；题名继承不授权M4或整章试译。

**核验与交接。** 机械核对确认O393行、F62行在N表示中均有精确path/line去向；18个文学记录相等；逐item正文数相符。2041正文＋115处置＋4未决共2160条的段落哈希和确切定位跨度匹配当前B571，无三字M1修改交叠；这证明可继承绑定，不把机器计数当文学判断。仅执行本包锁、字段、selector、格式及表示一致性核对，未跑全M3事务或全库QA。

精确覆盖包括5条保留ID的ENPR插入、7条既有表行字段更新、6条用法字段更新；无新增实际用法英语、对象或ID。ENPR1712—1730、REND3452—3461、ENT0744—0753不越界，其余既有REND/owner照V。所有before断言、最终字段、根相对路径、输入锁及本轮两个正文回读锚均在delta／handoff中。

V旧包subject `7F4D827598ABFE2D70BE530C0FB0B5107CF45D930435E03E4B4CD3CDC3CE9588`不能当本次覆盖后subject。后继机械按精确字段装配并更新派生candidate/row-diff及受影响item/package subject；真实P再确认该实际字节，另一真实独立双语C审实际英语，适格A明裁。当前表内approved/verified是候选投影状态，不替代新链或正式事务。这里交的是完整冻结P表示，余项为既有未决／接口和上述后继流程，没有新文学待补字段，也没有新的门槛。仅三份本job产物冻结，宿主文件不锁；自然完成即停，止于M3。
