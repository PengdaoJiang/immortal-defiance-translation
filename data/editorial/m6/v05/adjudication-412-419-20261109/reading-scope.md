# SU412—419 最终 A：实际阅读与边界

实际阅读者 /root/integrate_optimized_mainline/adjudicate_v05_412_419，2026-11-09。以下是本人读域，不借原P/C读域充数。

## 两轮完整候选与接口

第一轮在显式Snapshot(2dc14fd65a4ffaef07b53bbef02ccd6a115ec058)基底上组合原六delta＋新一delta，依412—419逐段读完整zh_critical和候选en、source unit题头／metadata与target其余metadata。范围依次P1—64、P1—64、P1—66、P1—59、P1—68、P1—65、P1—65、P1—69，共520段。一段一source，完整读每段，不以命中词或变更段代替。第一组显示曾截断，412P59—64及413metadata/P1—4已独立补读。
第二轮在必要输入阅读后，独立仅看候选英语，按412—413、414—415、416—417、418—419四次连续输出完整520段及八题／unit notes，全部读完，非对照稿的计数复用。连续叙述、对话声气、指代及篇章节奏由本人判断。另查全部520个segment均无notes键。

两份unit notes目标全文读完：原P输入表PL/inputs/4、/5。初次合并显示中间截断，407—414说明第100行至末及415—422说明第1—55行已补读，余文完整；历史index和ward记录按有效后继理解，没有误当当前正文。
接口第一轮另读411P44—60（17）和420P1—8（8）的完整中英、patch及notes缺键；合25，不计入520，也不签邻章。

源使用scripts/optimized_translation/scoped_source.read与明确Snapshot，认证索引SHA 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca，539241 bytes。持久source路径/hash、单位与段选域写入input-locks；绝对本地索引只是可再生助手，不作提交依赖。source_line是元数据不是JSONL行号。读取粒度为整个已索引unit；411/420技术加载到的其他段没有计为文学实读。未新扫80MB全源，未cold admission、重建源或全库QA。本次没有外访既有英译、平台目录或专业外站。

## 有效角色原件全部全文

PL为data/editorial/m6/v05/read-412-419-20261106/job-01/input-locks.json（53214 B，09894028C7A5B115ABE142C16D2363365BD6E86FC48D12BE63987FCE3DE7ABB3）。四组各四件全部全文，含其JSON全部字段而非只读摘要：
- 原P：producer-reading.md、changes.json、input-locks.json、output-locks.json。
- 原C：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
- 新P：producer-revision.md、changes.json、input-locks.json、output-locks.json。
- 新C：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
路径分别为adjudication正文所列四目录。原P大input表按顶层各键、inputs0—52、nomenclature_readers0—11拆分完整读；截断显示的缺口已补读。再次全文回看原C全部主张后逐项处分。16件逐一bytes/SHA与四根所锁12输出核合；当前2dc内的原8件另核blob，新8件仅按域内冻结工作树消费。

读过当前AGENTS.md全文，以及PL/inputs/1—3的production/style/taste全文。旧P AGENTS17784字节不是当前21510字节，不把旧行冒充当前直接边。检查有关.agents/skills路径未发现可用仓库技能，未虚称读取不存在文件。未读整页continuation、他线backlog或受禁会话目录。

## 必要上游原件的真实范围

PL是准确原件索引，不是下列阅读的替代。全文和选段分列，不声称亲读PL全部53文件、原P十二族45条或全历史。

- PL/inputs/6—9：407—414局部P、P2、C、A四件全文；P proposals首条初显截断后另读完整。
- PL/inputs/10—17：415—422原P／carrier、P2／carrier、finger／carrier、C、A共八件全文，包括417P58完整source_note、limits及作者解释。
- PL/inputs/18—21：Yunque-tiger两P、C、A四件全文。实际旧锚376/377与本片414/415区分。
- PL/inputs/22：stones-illusions-fiend第1—53、136—147行；/23 P3全文；/24 C第1—23、66—83、110—117、126—134行；/25 A第1—16、94—101、128—140、156—162行。读的是完整魔童议题及其四完整载体/处分，不声称其他石名议题全文审裁；首次长显示截断的C/A部分已补读。
- PL/inputs/26、27：天雷星／魔童P及其作者确认全文。
- PL/inputs/28—31：树镜v2 P、原C、v2 C、A四件全文。未重新读/32的87个全部聚合载体，未将C的37carrier读域冒为本人；其未变责任和边界继承，412/415/417实际用法已在全片独立读。
- PL/inputs/33—35：六人名文化P/C/A三件全文；本片实际消费1932 Meiji，不重签其他五名用例。
- PL/inputs/36第233—243行完整M节；/37第1—15行（含总限和Qin行）；/38 TSV表头及C_line9完整行。Qin新增的实际P/C/A可达，不并大秦。
- PL/inputs/39第25—30行与/40第1—34行：域外战场原P/A所需论证；/41全文（最后73—77另补），其历史R1/R2不重新开启，当前词根以后继表记录消费。
- PL/inputs/49第27—30行、/50第47—67行及仙遗族原P实际用途相关完整行143、145、147，限定现称和树系关系。其余grep结果是定位，不计全文件阅读。PL/inputs/52第23—27行曾导航到修心而非restriction，不拿它作为本次禁制的论据。

## 命名原件选域

依PL/nomenclature_readers所给read_evidence_selection(path,sha256,judgment_view,pointer)读取真实原件选域，验证view所承原字节身份；没有读取缺失旧Git树或还原全包。每项对应当前C的item_reviews和A的item_adjudications完整记录均读。未列的actual_uses、共享历史链不默认为全文已读。

- PERSONS族index13 NOM-000463：完整exact_current_projection（包括全部selection conditional_constructions／limits、rendering_candidates和name_analysis）、n2/n3/n4及存在的current_cultural_literary_chain。
- PLACES族index228 NOM-001810：完整exact_current_projection、n2/n3/n4及存在的current_cultural_literary_chain；另读上述原P/A段，不称整item_record全部键已读。
- 0079族index9 NOM-000095、index31 NOM-000435：item／selection、n2/n3/n4、effective_inherited_literary_chain及相应完整C/A；不称全部rendering_candidates/actual_uses新读。
- SPECIES族index18 NOM-000457：完整exact_current_projection、n2/n3/n4及存在的current_cultural_literary_chain；此项是本A新增必要选域，不冒原P45条清单已有。其余grep出的18/19/28/55/56/90导航不是各项完整新审。
- TITLES族index10 NOM-000092与index17 NOM-000161：完整exact_current_projection、n2/n3/n4及存在的current_cultural_literary_chain；另读该族原producer49—58行、原A AH01第29—32行及item-adjudication.tsv表头和第2/5/7行（准确路径在局部P的context_inputs5—7）。
- TECHNIQUES族index6 NOM-000074：完整exact_current_projection、n2/n3/n4及存在的current_cultural_literary_chain、相应完整C/A。419P50/52/55实际restrictions在全片重读；导航误取的另一producer不替本项证据。

源/名字的合法竞争、未证、原访问层级及完整旧责任未因有限新选域缩小。以上字段阅读不声称重新研究全书用例、源修或外部出处。

## 窄核验和本人冻结

机械核八当前base与旧锁／2dc一致、两接口当前字节、16角色原件及四根的12输出、七个before／source／target／pointer准确且互不重叠；其余513个en及所有其余字段不变，八题和unit notes原样。520正文及25已读接口的critical/diplomatic哈希核合；全源文件身份继承索引/current blob，不报成本轮全文件重hash。候选阅读流身份另记input-locks，不是正式unit byte hash。

技术组合contract及两个example全文仅用于合法双来源接口；占位不是证据或预填签字。文学判断先完成，再写本A三件并逐件全文回读，最后首次生成输出锁、全文读回并确认四件最终bytes/SHA。仅这四件为本任务写入域；不编辑旧锁、正式unit、receipt、status、continuation，不Git写入或上传。技术边检查不声称独立文学质量由程序证明。
