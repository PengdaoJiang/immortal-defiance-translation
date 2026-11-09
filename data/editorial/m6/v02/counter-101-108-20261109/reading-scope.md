# C实际阅读与有界输入范围

真实任务：`/root/integrate_optimized_mainline/review_v02_101_108`。只负责本片独立C；没有P代理、A签字或正式安装身份。新文学判断仅限M6 V02 SU101–108，接口仅用于连贯性。各证据编号E与input-locks一一对应，编号沿P清单便于核对，但读域是C本人实际完成范围，不继承P的阅读声明。

## 1. 完整候选阅读

第一轮逐段实际显示并阅读generated critical中文、固定英语和本轮唯一五条after。八章按源序完成：
- SU101 P1–30：30段。
- SU102 P1–62：62段，其中P22、P33、P51读完整before及after。
- SU103 P1–67：67段，其中P55读完整before及after。
- SU104 P1–55：55段。
- SU105 P1–50：50段。
- SU106 P1–57：57段。
- SU107 P1–55：55段，其中P17读完整before及after。
- SU108 P1–55：55段。

合计431段，5改426留。第二轮把这同一个候选的431段英语依101→108另读一遍，显示批次为101/102、103/104、105/106、107/108；不是只重读改句、不是用第一轮对照代替英语顺读。没有第三个未锁候选，也没有在英语轮临时改词。

八题及源题头、完整unit非segments字段、全部八份unit notes都实际读了。431段notes分布为428缺键、0 null、0空串、3非空；103P41、108P9/P13三份非空整注及完整正文实际联读，不以摘要替代。标题101仍空，107的感叹号与108的复数Fiends亦原样保留。旧draft说明是历史责任，不在本轮反审中重写。

## 2. 两端接口

实际完整双语段窗：
- SU100 P27–35，共9段。核100P35 below方向、幻象及101开头的人物误判。
- SU109 P1–8，共8段。核108末游魂试阵与后继光幕、化散/黑丝及出界风险。

两接口的完整unit metadata及unit notes也已读；其余68段未作文学阅读，不声称读完100或109。接口不是C额外的新产出范围。

## 3. 准确P与版本

P：`/root/integrate_optimized_mainline/produce_v02_101_108`，目录`data/editorial/m6/v02/read-101-108-20261109/`。output-locks、producer-reading、changes和input-locks四件完整读过。大输出被截断的部分另分块补读；未用截断结果充当整件阅读。完整delta只有五条，三份P输出身份与根一致。

C固定commit：`46a33d67b2a2444e7cebed175353771aea69dccd`。
P固定commit：`8b582afe7a1ca824ecd6cb02846675824a0d5eea`。
两commit的十份target/interface文件均逐字一致，C终核时工作树也一致。P清单中所选当前原件的blob未因其他范围工作变更；历史原件继续使用其独立固定commit。这里核输入变化，不随metadata-only HEAD推进而重读全项目。

## 4. 源读取方式与计数

外部索引位于仓库父目录，名称`pinned-source-index-v2.json`，539241 bytes，SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。persistent authority是input-locks列明的两份data/source/history原件；索引是认证定位器，不是新的文学源。

每次以`Snapshot(R,固定commit,index,indexSHA)`及`scoped_source.read(snapshot,index_path,index_sha,unit_ids)`取指定单元。critical corpus为`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。source_line是原源行号，绝非拿来seek JSONL的物理行号。未读整本仙逆.txt或整份paragraphs源文件，未重建源或运行cold admission。

唯一实际直接源段文学阅读448＝431目标＋17接口。有界API以单元为最小范围返回100–109共516个唯一paragraph rows，接口多取而未读68；重复有界调用不算新源范围。一次完整十单元读取的选定字节数366496不是本次所有重复调用的累计I/O。input-locks记录十单元的准确段范围、源unit哈希、offset/bytes/rows/rangeSHA。

旧证据内引用的其他源段，包括寂灭旧八用九现和三远章源疑，属于原件内有限引文阅读，不是新的generated-source窗，也不是远章整读或重裁。

## 5. 规则、旧作者和有效局部链

以下实际读域均在input-locks逐件锁定：
- E00–05：AGENTS、style、taste、governance、schema、translation README完整文件。
- E06：scoped_source完整。E07：mainline_bridge L1–110。E08：judgment_references L1–150；本C没有调用read_judgment_view扩成全链，而是使用下列准确Git原件。
- E09：093–100安装说明完整。E10：该片A的第4、5节完整，其他见到的开头不冒全文；用于100方向和既有97等结论的限度。
- E11：M5 v02-095-108 production-notes完整。E12–15：101、104、105、106原作者说明各全文；早期源版本及draft声明按原历史理解，不把它们当本轮C/A。
- E16：proposals.jsonl的完整records2、3、4；不主张record1读完。E17：唯一P2全文。E18、E19：实际旧C、A全文。P2的one could say精确取代旧indeed，完整mandatory notes及scope未丢。
- E20：local-source-issues.json全文，只保2073/2074三处旧疑的未决界限。

旧P/C/A、作者报告里的更多路径仅作为其原始论证的一部分；没有把每个内嵌地址都重新变成当前运行依赖，更没有回放M1–M5或镜像旧包。

## 6. 命名/文化必要原件的本人读域

- E21：明确Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 的ABILITIES producer.json，/item_records/5完整，包括N2/N3/N4、竞争与当前选择；不是整个JSON全读。E22、E23：各/item_reviews/5、/item_adjudications/5完整。
- E24：abilities producer-inherited L179–200、367、398整行。E25：counter-item-review L7–14。E26：abilities adjudication全文。
- E27：BZ producer L75–76。E28：BZ uses L367。E29：BL producer L206–229及275/339整行。E30：BL uses L156–164。
- E32：CU producer L34、38。E33：cultural adjudication全文。E34：当前CULTURE A的/item_adjudications/18、19、20、114、157完整。
- E35：明确Git340d9c4e…的CULTURE producer.json，/item_records/18、19、20下n2_correspondence、n3_rendering_design、actual_uses、exact_current_projection/selection各完整字段，不冒完整item阅读。
- E36：明确Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 的CULTURE actual-use-current.jsonl，完整物理行26、27、28、232、233、234。233/234在先次输出截断后已单独完整补读。
- E37：species decisions-inherited L15–20、59、104。E38：species producer-inherited L89–93。E39：当前SPECIES A的/item_adjudications/5、7、43、83完整。
- E40：明确Git242df26b…的SPECIES actual-use-current.jsonl完整物理行756、760、793。文件身份核验不等于把46MB全文文学读完。
- E41–43：寂灭英语producer-en.md、english-proposals.jsonl、adjudication.md三件全文；旧八用九现各完整源/英语/限定在其原件内读完。不把此A外推为SU108新句已接受。
- E44：明确Git340d9c4e…的PLACES producer.json，/item_records/307下n2_correspondence、n3_rendering_design、actual_uses、exact_current_projection/selection完整字段。E45：当前PLACES A的/item_adjudications/307完整。
- E46：明确Git242df26b…的PLACES exact-P-scope-handoffs.jsonl物理行308中full_inherited_P_line、condition_successors、supplement_sources_and_exact_records三个字段完整；没有把其余字段或整行算作读完。

原P清单的E31 CU索引与E47 items表，本C没有作为独立实际阅读证据列入。其功能由已读准确原件/指定字段承担；读了P输入清单本身不等于读完清单上所有材料。E21/35/44的reading.json只提供P已锁的原件定位；C直接读所列历史Git原件，不声明实施了P所用的reading-view全文件等价扩展。

没有外访，既有外源的引用日期、证据级别与未知依原件保留；没有重新验证旧网页当前可达。未访问、使用或比对既有英译与平台目录。未以缺词头自动建立hold，也未把普通组合当自动免审。

## 7. 具体异议与剩余状态

实际异议是P说明将戾气写作煞气、褫写作叱、彤写作童，以及把特定类称吞魂记为噬魂；C核源纠正说明而不改冻结P、正文或中文。当前5改426留可交A，四处更正必须跟随结论。合法英文竞争、文化来源知识边界、三份mandatory notes、100方向/103级别/106残句与重复等均见counter-review。新阻塞hold为空不表示未知已解决。

只做本片有界机械核验：固定文件身份、源ID/TID有序映射、五条delta全部锚、所有非en字段不变、三组完整英语+注与旧P/P2逐字一致。没有全库QA、完整源build、全历史链递归或正式status更新；这些有限检查不冒正式项目验收。

## 8. 输出责任

只在`data/editorial/m6/v02/counter-101-108-20261109/`写counter-review、reading-scope、input-locks、output-locks四件。报告与范围说明由真实C完成，input-locks按实际证据裁定读域；自动身份核验不代替文学阅读。本C在首次freeze前亲自全文回读前三件，根锁另回读确认；无后续暗改。

没有派生或互投助手，没有写正式units/source/notes/status/receipt/continuation，没有Git/Drive动作，没有签A、卷或M6接受，没有开始M7。