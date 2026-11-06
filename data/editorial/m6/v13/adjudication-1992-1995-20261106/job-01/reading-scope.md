# SU1992—1995 最终A实际阅读范围

阅读与裁定者：`01a1af2a-ec3d-7662-8ad7-24e26941d9f5`，2026-11-06。本件记录本人本次实际阅读，不接收别人的第一人称覆盖声明。结论见同目录 `adjudication.md`。

## 完整本地正文的两轮阅读

|源单元|本轮逐段完整中文／候选英语|另一轮完整候选英语顺读|标题／unit notes|segment notes全串／缺键|
|---|---|---|---|---|
|SU-001992|P0001—P0052，52段|P0001—P0052，52段|The Sea／全读|3／49|
|SU-001993|P0001—P0050，50段|P0001—P0050，50段|The Road／全读|1／49|
|SU-001994|P0001—P0064，64段|P0001—P0064，64段|The Daogu Delegation／全读|3／61|
|SU-001995|P0001—P0055，55段|P0001—P0055，55段|Prince Ketu／全读|4／51|
|合计|221段|221段|4题、4份完整unit notes|11整注／210缺键|

中文只从 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 按完整paragraph_id选 `zh_critical`，并读实际patch_ids及源身份；完整读 `data/source/history/source-units-8E0A7047DCB2.jsonl` 的四个对应单元记录。没有把source_line当JSONL物理行，没有读清洗log当小说，没有凭猜测修中文。三个有patch的本轮源记录为1992P21/PATCH-GLOBAL-0103、1993P31/PATCH-GLOBAL-0056、1995P7/PATCH-M1-FOR-F086；其它218段patch为空。

英语以明确Git `edb8cca217b424e02b647f79716cbddfaba9e7fc` 的四基底全部字段，加原三和新五差量在内存重构；两轮都读这个八改后的准确组合，不读浮动工作树代替它。逐章双语读完后，另以英语单独按1992→1993→1994→1995顺序读完，四题、unit notes和11整注也在英语顺读中显示并读完。未输出或保存整章读稿文件。

源／英语之外的邻章新阅读为0：SU1991=0，SU1996=0。实际处理的连续接口均在本份内，详见裁定的场景判断。未扩大到2073／2074或全书源疑正文；旧链中的历史引述、measure overlays和责任说明不计为新读相应邻章／全章。

## 完整有效四角色M6锁链

以下目录均在 `data/editorial/m6/v13/` 下，四个job各四件全部读完，包含其完整意见、范围、两锁及限制：

- `read-1992-1995-20261106/job-01/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。原P真实身份 `01a1aeda-b360-7f80-b4f3-b9f918ebf0b6`。
- `counter-1992-1995-20261106/job-01/`：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。原C真实身份 `01a1aeec-8fa7-7d10-9ecb-ddfa84f5cceb`。
- `revision-1992-1993-measures-20261106/job-01/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。新P真实身份 `01a1af02-009a-7ea1-9c18-7164f4a4d66f`。
- `revision-1992-1993-measures-counter-20261106/job-01/`：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。新C真实身份 `01a1af13-d0f0-7a31-ade8-86e5839670f3`。

四者各自宿主stdout首thread.started实际核对；本A取自己job的首事件，五者不同。宿主日志后续可增长，不锁整个日志。原P输出锁用 `outputs`，其它三者用 `frozen_outputs`；按其真实字段读取，未为兼容重写任何字节。原三after与新五after逐项全读，没有以摘要替代。

新P/C的38连续+5额外源读及其六旧联合保留声明只属于原角色；本A另作全221段。原C退五、支持三以及其它保留意见，新P五条完整理由和竞争，新C五条完整支持和限制均由本A明确处分。派工或机械输出并未替代最终阅读。

## 已实读的规范与旧责任原件

完整读根 `AGENTS.md`、`docs/workflow/translation-production.md`、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md`。本轮没有打开整个continuation执行页、其它角色待办或历史流水；只使用任务给出的现行状态和边界。规范SHA与所选直接输入一并窄核相符。

为避免重抄输入整表，以下下标都指已锁领域原件 `data/editorial/m6/v13/counter-1992-1995-20261106/job-01/input-locks.json#/files` 的零基记录，其准确bytes/SHA经本人逐件核验；它们是导航，实际阅读声明由本件给出，不借原C的read_scope代签。

- records7/9/11/13：`data/editorial/m5/local-20261102/v13-1992-1999/production-SU1992.md` 至 `production-SU1995.md`，四件全文实读。
- record14：`data/editorial/m5/local-20261102/v13-2072-2079/volume-producer-dossier.md` 仅L1—45责任及开头说明，不声称新读该卷或2072—2079正文。
- records15—19：1992 five-interfaces P、C、P24-P2、P24-C2、真正five-interfaces-A，五件全文。P24只消费P2 force，不复活旧stole。
- records20—22：1993 necessity-surface P/C/A三件全文。124 B英文与239 B注一并实际读。
- records23—28：1994 command-emperor-and-saints P/C、five-supported-A、P61-P2/P61-C2及真正P61-A六件全文。没有消费虚构或错署A2。
- records29—37：1995 names-processes-and-surfaces总P、height-skin／names-and-addresses／attunement-merging-refinement／departure-and-kneeling各组C/A，九件全文。
- records38—40：`data/research/sources/reading-extracts/20261103-su1992-clothes-and-names.md`、`20261103-su1994-shensheng.md`、`20261103-su1995-names-and-processes.md` 三份全文。原URLs、source身份与访问日照旧，不声称本A新访网站或重查全部字词来源。

旧27整段联合全部在本221候选中实际消费并核EN及适用完整notes，不重抄旧表：1992五项、1993一项、1994五项加P61、1995四组十五项。其余命名／文化／TP旧有效判断通过这些已读完整当前局部链继承；没有把链内每个旧build地址递归当作必须恢复的输入，更没有自称重读所有上游命名包。既有效原身份、竞争、限度不换本A署属。M5 PROJECT通过只供旧责任，不代本次双语判断。

## 度量必要原件的准确读取

以下路径均以 `data/nomenclature/batches/attempts/` 为根；对应全文文件哈希来自本件引用表，选择范围如下：

1. `M3-N2N4-20261011-MEASURES.final-m2-20261015/complete-package-condition-carriers.jsonl`：第7物理记录（零基6），完整package/source/disposition/no_record_association_inferred/current_effective_overlays；`current_content_utf8` 的L951—960十条完整记录，其中L951—955正是新五锚，L956—960核本章原身高及虚影尺度。没有把嵌入行号误当外层行号，没有恢复source.path旧地址。1567／1859／1969 overlays只读其精确承载记录，不新读其全章。
2. `M3-N2N4-20261011-MEASURES.final-m2-promotion-20261018.producer.reading.json`：`/document/item_records/0,2,5` 所有非actual_uses字段，含effective chain、完整exact_current_projection、N2/N3/N4和候选指向。actual_uses读资产导航、当前优先、scope_limit、shared_root_interface_rule、current_1931_numeral_return导航及各override锚、priority、consumption_rule/current_conditions/current_projection；其中1810完整未决条件实际读过。已显示1850/1859源绑定及相关记录仅作有效边界，不声明全书源读。大规模source-key数组与关联文件不是本A的全量文学阅读。
3. `M3-N2N4-20261011-MEASURES.final-m2-promotion-20261018-counter/counter-review.json`：`/item_reviews/0,2,5` 全条，含嵌入旧完整C/A与当下继承限度。
4. `M3-N2N4-20261011-MEASURES.final-m2-promotion-20261018-adjudication/adjudication.json`：`/item_adjudications/0,2,5` 全条，含完整嵌入旧A、原责任、返修历史及后继优先。其余items没有新裁。
5. `M3-N2N4-20261011-MEASURES.final-20261013.producer.json`：`/item_records/0,2,5/exact_current_projection/rendering_candidates` 三组全部候选，精确对应现行P引用；不是只读现行preferred字样。
6. `M3-PROJECT.final-revision-20261018/installation-evidence/source-delivery/two-scopes-sol-20261013-job-01/package-inventory.json`：`/8/first_item/exact_current_projection/rendering_candidates/first` 完整。它是现行item0第一候选的明确reader，未读整个PROJECT历史。
7. `M3-measures-20261007-complete/producer.md`：L54—63全文，另L16及L99—103；同目录 `counter-review.md` L49；`adjudication.md` 全文。旧rework-required及当时源疑与现行20261018后继区别消费，没有用旧阶段暂停覆盖本M6授权。

工具长输出被截断的有关部分已按上述选定字段分开补读；未将截断表或偶然输出的大表冒为全读。本A没有访问现有英文版、平台目录或新增外部研究，也未复制whole-chain镜像。现有专业来源在本件只沿锁定证据继承及引用，不对其未读网页作新的事实核验声明。

## 本轮窄核与留存

66个唯一直接文件身份均核实：复用准确53项身份表，加四件原C、四件新P、四件新C及必要package-inventory，共13项直接新增引用。16份M6文件全读且按原锁核输出；四Git基底明确读取而不checkout。八en before、JSON指针、target/source IDs与单次替换一一匹配；完整候选bytes/SHA与新P重构表4/4相符。

源锚按单元顺序221项唯一完整；8个en改变，213个en不变；所有非en字段、键集合、四unit notes均与指定基底相同。27旧联合的完整英文逐项在对应真正A原件中核字符串及SHA；11整注亦如此。11注／210缺键的状态没有清洗成空串。该核验只是身份、保留、覆盖证据，不替代上文明确阅读与文学处分。

本轮不重跑同态／全库QA，不运行源重建或freeze-stage，不触碰正式文、中文补丁、收据、Git及宿主文件。只用apply_patch在本job写允许的四件；前三件实际回读确认后再锁，整个单份就绪交根即止。
