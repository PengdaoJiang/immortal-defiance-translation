task_id: /root/m6_metadata_adjudicator_astra
scope_id: TR-V03
review_scope: SU-000126—SU-000131
date: 2026-11-06

# 实际阅读与冻结对象

本件记录本 A 的实际阅读，不代认 P/C 私有会话，不把 hash 检查当文学阅读。准确源是 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl 的 zh_critical，按 source_unit_id / source_paragraph_id 选择；source_line 不是 JSONL 行号。源总锁 BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD。题头／单元身份用 data/source/history/source-units-8E0A7047DCB2.jsonl，总锁 8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。

## 当前正文：两种完整阅读

| 单元 | 中文 critical + 准确候选英文逐段对读 | 独立英语顺读 | 题名／全部 unit.notes |
|---|---|---|---|
| SU-000126 | P0001—P0087，87段 | 全87段 | 完整 |
| SU-000127 | P0001—P0052，52段 | 全52段 | 完整 |
| SU-000128 | P0001—P0046，46段 | 全46段 | 完整 |
| SU-000129 | P0001—P0095，95段 | 全95段 | 完整 |
| SU-000130 | P0001—P0100，100段 | 全100段 | 完整 |
| SU-000131 | P0001—P0048，48段 | 全48段 | 完整 |
| 合计 | 428完整段 | 428完整段 | 六题／六notes |

六份基底文件来自 translation/en/units/SU-000126.json 至 SU-000131.json，逐文件 SHA/bytes 与 P 锁及 M5 manifest 指定六记录一致；它们仍是基底，不是已写入本 A 差分的新正式文件。内存候选只叠加两件冻结 changes.json 的准确五 en 替换；每个 before、target_segment_id、source_paragraph_ids 已核同，无重叠。六份文档及各段字段清单均检查，没有其他段注字段；notes 原字串完整，所指累计说明全文读完。

生成单元记录125—132的字段已读，六个本片题头、critical_sha256、paragraph_count与原生成题头补丁核对；125／132完整单元记录的身份读取不算其正文全读。正文额外邻读只有125P103—106和132P1—6，共10个中英完整段，不纳入428或这六章的接受。前者连接入海／避险与工具性合作，后者检查卫三的假说／求生谎言。

128P35语义比较另在全读基础上回扣P5—8、P34—40共11段；并看129P55的髓最珍贵与130P81—82实际祭炼，以区分枚举、珍贵、神奇程度和能力条件。这不使局部新 P/C 的11段责任膨胀为他们重审全片。

## 完整有效 M6 P/C

以下四域各四件共16件，均本人全文读取，不以派工摘要或机器验证替代：

- data/editorial/m6/v03/read-126-131-20261106/job-01/：producer-reading.md、changes.json、input-locks.json、output-locks.json。
- data/editorial/m6/v03/counter-126-131-20261106/job-01/：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
- data/editorial/m6/v03/revision-SU128-P35-20261106/：producer-revision.md、changes.json、input-locks.json、output-locks.json。
- data/editorial/m6/v03/revision-SU128-P35-counter-20261106/：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。

原四改各自 P/C 理由与备选、新P35的实际生产确认、新C对原排序诊断的收窄、完整C的未改段处分与旧notes排除均已处分于 adjudication.md。输入清单的对象式说明与 files 集合按其实际字段读，不改旧锁以适配新结构。

## 上游实际阅读，不递归整旧链

- AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md 全文。本轮又完整读到相同字节；不读全续作entry、他人backlog，不运行源准备优化或全库QA。
- data/editorial/m5/local-20261028/v03-180-184/producer-registration.md、volume-producer-dossier.md 全文；同域 volume-input-manifest-root-successor.json 的 scope、summary、subject identity/method、责任、边界与limits，以及六份126—131 files记录。其他卷内单元文件未因manifest列名而读。
- data/editorial/m5/local-20261028/v03-126-134/production-notes.md 全文，包括累积后章说明。第43行吞丹／吐还与第47行灰色眼睛分别对实际129全文排除；不据说明宣称实际读过133／134。
- local-issues-01/producer/producer.md、producer/proposals.jsonl、counter-review/counter-review.md、adjudication/adjudication.md 全文；五记录选择、理由、替选、限制及27个原完整载体都读到。当前片25个全文与当前源译逐字核同；134P7/P11两个原载体只作为原记录所含备用路线条件，不是134全文或新接受。
- local-issues-02/producer/producer.md 全文；producer/proposals.jsonl 中 V03-P06—P09全部字段、证据及10个完整中英载体；counter-review/counter-review.md 第1—88、127—末行；adjudication/adjudication.md 第1—66、95—110、142—末行。其余后章条目仅在覆盖表／结论中见列名，不称已读其全部新名正文。两包35个本片完整载体全部与内存当前候选相同；完整段已经再次进入428对读与英语顺读。

两包旧 A 保其本人实际文化查证的责任／限制，本 A 未新访问外部辞典或古籍，也未替它们制造“已证唯一来源”。不从旧文内全部历史路径衍生新运行依赖。

## 必要命名原件的准确选读

以下均为实际原件，不是只抄词头；条款用于本片实际uses，未重开全包：

- data/termbase/terms.tsv：表头及TERM-0163、0165、0172、0175、0177、0947、1315、1415、1763、2003、2004、2005完整行。
- data/editorial/m3-english-naming-snapshot.json 与 data/nomenclature/manifest.json 全文身份／状态接口；旧build指针只作历史，不恢复地址。
- data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023.producer.reading.json：/document/item_records/18 完整 Earth-Passage Art 当前记录，包括 actual_uses、责任指针、当前项义与受限短式。没有追全包未选历史候选。
- data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv：表头；NOM-000231、000233、000247、000276、001758、001811；FORM-000060、000061、000164、000178；surface 土遁完整行。核真／伪土遁、死咒误认、三阶段顺逆、三窍九层三丹及夺基限制。
- data/nomenclature/batches/attempts/M3-materials-20261007-complete/producer-choices.md 第17、76、196完整行；producer-usage.md第47行。核天离丹半成／次品／替料／失败与腾藤未并。
- data/nomenclature/batches/attempts/m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md 第274、285、351行；resumed-natural-producers/artifact-naming.md 第315、489行。核普通炉／反应炉／魂旗及jiao构件对象／storage pouch。

以上35载体的原准责任与其他未变有效M1—M4／TP条件为继承；本 A 新责任是全片当前实际用途与五处新差分的终裁，不声称由此重新读取全部旧命名P/C/A、整个TP或全书。

## 确认与限度

51个直接必要文件逐一核SHA/bytes，四个M6角色的12个被锁输出与四个锁文件均与有效交付身份相符。35个旧载体逐字核同是机制检查；本人的完整文学阅读和处分另在正文，不由一致性推出接受。

本人只写本域adjudication.md、reading-scope.md、input-locks.json、output-locks.json四件。没有全文镜像、源修改、正式译文写入、收据／控制表／Git动作、外部英译或平台访问、对子代理派工或互投。完成后停止本片；未变metadata A原四件不动。锁只确认本次领域交付，不代卷级或全M6验收。
