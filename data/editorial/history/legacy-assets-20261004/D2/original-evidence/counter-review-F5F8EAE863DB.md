# 旧资产D2独立C反审

结论：**modify；P的637组不能原样实施。逐组处置为accept 0、modify 139、reject 498。** 94处claim_text删尾句全部reject；139组notes仅限主任务真正新写、未锁的当前载荷，涉及1792个尚未入正式且在旧候选中为supported的ID，其中322行恢复P拟删除的producer引用。其余3724处notes提案不采用。当前实际精简为 **0行、0字符**，不把有条件短文本计为已清退。

本稿是独立C，等待主任务A与正式处置，不是accepted。P真实任务为`01a10436-7658-7b72-9f8c-c26ddd11941b`；本C真实身份仅由宿主本次`thread.started`绑定，未使用owner、继承环境ID或自拟UUID代签。

**受审版本与覆盖。** 已完整读取根AGENTS.md、`data/cli-construction/legacy-assets-20261004.instructions.md`及`.scope.json`；当前执行入口只使用宿主摘入文本，未重读该页或历史。受审表只取scope的冻结snapshot_root：`build/cli-construction/legacy-assets-20261004-inputs`。

| 输入／参考 | 现场核得SHA-256 |
|---|---|
| `build/cli-construction/legacy-assets-DE-screen-20261004-a/job-01/proposal.md` | `5AFADA9A5627F6A10384A0A0804513177F13D12ADC01AAFC9009DE8BDD360F16` |
| 同P目录`edits.json` | `CF167F95E48FB7402FF39FDF4F715B5DFBEABE73CA41AC6C37BCC9C14ECE0F2E` |
| snapshot内`build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv` | `A90018740A2E475041C18C6D2AC60E1844398900F3E587443DF4CF5829EA9000` |
| D1参考C：`build/cli-construction/legacy-assets-D1-counter-20261004-a/job-01/counter-review.md` | `F63467B008115C0523A65E488F7960F3EFFAA855291A7F83C4D63FCACA04F5CF` |
| 必要迁移比对依赖：snapshot内`data/nomenclature/chinese-origins.tsv` | `1C91EB38DD0B87D1913ADAC2D7B5EE3579BF0D680CCC1EF7390D361C188676A2` |

P稿与表锁均先核对一致，再开展反审。正式表依赖只用于ID、status及迁移字段对照，不重做D1文学审核；现场正式origins的字节哈希也与该冻结依赖相同。D1只提供执行依赖参考，没有替代本批表达审核。

实际表为7198行、**12列**，P正文的“11列”有误，其JSON列清单正确。ID唯一连续为ZHOR-000001—ZHOR-007198。637组分为43组claim_text（94个单元格）及594组notes（5516个单元格），两字段合计5610处、5516个不同ID；余1682行与P保留集合完全吻合。逐组old与冻结原单元格及全部匹配ID一致，无重复选中同一字段、漏入或跨组重叠。

本C读完全部拟删改表达、完整old/new及准确作用范围。重复notes阅读时按218种仅批次／claim编号参数不同的表达对照，所有参数和ID映射另逐组核对；附件仍保存637组完整字符串，并未以模板摘要代替交稿。相同表达共用判断，不计为637次独立文化研究。1682个未拟改行只核保留集合和字段完整性，未声称独立逐条重读其文学意义；也没有重证7198项claim、阅读TP、外查或考据文化事实。

**D1约束在D2的准确边界。** 不能把“旧候选不是正式表”理解为全部7198行都能改，也不能把D1的同status规则泛化成任何候选新增行都不可精简。

| 正式→冻结候选状态／身份 | 全表行数 | P拟改notes行数 | 本C处置 |
|---|---:|---:|---|
| 正式superseded→superseded | 1629 | 1626 | reject；历史及同status notes不回写 |
| 正式supported→supported | 262 | 207 | reject；同status notes不改 |
| 正式supported→候选superseded | 1871 | 1871 | 原关闭链保留；拒绝用本次清理改写关闭说明 |
| 未入正式、候选supported | 3416 | 1792 | modify；仅1792行的新写未锁当前载荷可按附件考虑短文本 |
| 未入正式、候选superseded | 20 | 20 | reject；仍是失活历史，不因未入正式而复活或清退 |
| 合计 | 7198 | 5516 | 实施0 |

正式旧ID为ZHOR-000001—ZHOR-003762；候选独有为ZHOR-003763—ZHOR-007198，共3436行。前3762行与正式冻结依赖相比，1891行完全相同，1871行只差status和notes，没有其他字段漂移。每组精确ID、正式／候选状态分区及保留成员均在附件，不按大区间推定具体执行许可。

`_validate_m2_repair_table_history`的origin段确实把除status、notes外的字段列为不可变；同status禁止改notes；只有旧非superseded转为superseded且notes非空、不同于正式旧notes，才满足该段的关闭结构条件。因此94处正文提案中的54个正式ID直接触碰不可变字段；另40个候选独有ID不受这一正式旧行限制，但仍因下述语义引用问题reject。

1871个关闭行须另判，不能误报为1871个“同status违规”。P删后238行notes为空，另120行notes回到正式旧notes，两类都会破坏上述关闭条件。例如G420的ZHOR-000748、000749被清空；G044的ZHOR-001952、G204的ZHOR-002469删去关闭尾句后退回正式旧notes。其余1513行虽仍非空且不同于正式旧notes，**结构上不因此自动违规，也不等于已获文学授权**：例如G046的ZHOR-002434删后只剩“不扩张原claim”的意义限制，已经不说明该行被successor接替。此次P未提供重写这条历史关闭链的采用理由或新当前目标；本C拒绝这项清理，保留冻结候选的完整原说明，不把候选状态恢复成正式旧状态、不重签历史。

**词界、producer引用及版本限制。** G001—G043全部reject。尾句“词界与异义排除以本次M2修复producer档案为准”明确承载当前行未必展开的约束，并非只有查档流水。当前摘要写出主魂、玄空／玄空兵界、山海树／魂／灵等一个局部义，不足以据此撤掉整组异义排除。G028与G001还是不同主魂义，不能用同字或同item关联代替对应义界。此处不判原解释真伪，不要求补读43份档案；直接保留尾句、关闭本次删减提案，不新增待办。

G297—G335的“上游裁定另见producer record”同样不能因没写具体路径就删除。772个命中行中，447个为正式旧ID、3个为候选superseded，均保原notes；剩余322个候选supported行只可在新写未锁目标中删除同组final-chain successor流水，**完整保留producer引用及中文critical证明范围**。例如G308／ZHOR-007172只给“天运之术展开中的具名喝名”和后续长式／赤色关系摘要；该摘要不是已经展开的上游裁定。G332／ZHOR-007174明确分开司徒南自述身份与后段获封关系，不能把前锚当完整爵位证明。这些例子用于判断删引用会丢掉什么，不是重新研究术法、人物或爵位。

P多数短文本保留了有用限制；其文字层判断可以在附件所列新载荷范围内继承，但不反向接受文化结论。例如：

- G256—G280仍保“旧模板和反向锚结论作废”；G281—G296仍保精确predecessor claim_id。G271对应的ZHOR-006724已superseded，不能跟随相同表达的新行一起精简。
- G417保“道古气”机械截短已rejected、全词只认“道古气息”；该行属于正式历史，仍整体保原。G425／ZHOR-007187的新载荷短文本保留终局更正及“干净successor逐字投影”的版本说明，不将旧句“本行由successor接替”解释为当前要再生成一条claim。
- G343／G345保罗睺只支持共享构件而不等同身份；G467保紫气西来不能由近形词条资格化整词、有限发现不等于绝无旧例；G485保冲冠一怒不能擅补为红颜；G601保“挡／当”表层差异不能用来改正文。
- 其余拟改notes中的来源角色、原source claim_type、支持性Wiki/OCR资格、传统义与小说改写分层、声源、条件、歧义、单位非固定换算、章题不可补句等限制均未获删除许可。正式历史行保完整old；有条件新写行保P new中的完整限制，不能据其旧supported字段升级为当前supported接受。

2054次通用“此claim只证明本书实际用法和词界，不主张整词最早出现或作者首创”命中，经逐行结构核验全部为novel-sense／SRC-LOCAL-CRITICAL／uncertain。对附件中真正可考虑的新写行，这一重复免责声明可去掉，结构化证据角色及claim本体继续保留；不是认定全部2054个历史行可回写，也不是证明无外源、作者首创或外源已穷尽。

**准确的消费位置与不实施边界。** P指认的source-registry函数在有新增来源时读取origins，但只以status和source_id构造被引用来源集合，并不执行或展示notes的批次句。当前v2 `nomenclature_markdown`输出阶段汇总，没有origin notes逐行展示；`chinese_projection["chinese_origins"]`则保完整行参与证据投影，不是可借用的去重读者视图。因此不能靠抽象“新视图”报清退，更不为删套话修改管线。

本C现场查看了已存在的`build/staging/m2-external-20261004-current-candidate/nomenclature/`，仅有items.tsv与forms.tsv，**没有chinese-origins.tsv**。附件modify的唯一允许考虑目标具体限定为该目录下主任务本来就要形成、尚未写出和冻结的`chinese-origins.tsv`；没有声称此文件或1792行已存在于当前载荷。其余正式、20260828候选、冻结snapshot及研究史全部不改。

若主任务已有真实当前消费需要，且拟写行的claim_id及12个修改前字段与本次冻结输入完全相符、没有后出已裁差分覆盖，才可在A后考虑附件的精确notes短文本；其余11字段不动。已改释义、锚、身份、receipt或来源的当前行不能仅凭notes相同套用本稿。对不匹配或不再消费的旧行直接不执行这项清理，不为凑1792行恢复旧表，不生成替代claim、补签receipt、回读全部旧链或建立清退视图。后出文学／身份裁定优先；本附件不覆盖它们。

G503等“通本归纳”、G518“绘制内部转化关系”、G633／634“研究义务”等旧历史措辞，不因本C保留历史字节而复活为当前任务；现行入口已解除无具体意义冲突的全量恢复义务。既不把这些义务标为完成，也不再增加说明段或新台账。清理能否实施不构成M2文学批次、装配或接受的新前置。

读取管线时SHA为`E2B331DC97B0E7DE24F71423D4031BFF76408B2E2EE81A61AB1A672215A07912`；交付自查发现主线并行更新，SHA变为`8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951`。已局部重读origin迁移15968—15999行、source registry 16316—16412行、v2报告9647—9659行，相关行为未变；没有把活动代码当本批冻结文学输入，也未回滚或干涉主线更新。

**交稿与自查。** 逐组裁定附件为[corrected-edits.json](corrected-edits.json)，SHA-256：

`78319F0FD8C1703C1EE8DCCCF54097994CE8384271E98275C5E407FD545DE9DD`。

每组保留P的JSON位置、准确ID、old、producer_proposed_new、C的new、逐状态分区和目标。modify组的new只针对`new_applies_only_to_claim_ids`；`retain_old_claim_ids`仍保冻结old。reject组new等于old；所有`apply_now`为false，`production_file_edits`为空。这是可审计C附件，不是新增管线契约或等待执行的台账。

本job的[review_d2.py](review_d2.py)只读输入、机械展开本C判断并核对附件；不写主线、不研究文学、不自动调用正式装配。`python -B review_d2.py verify`已通过：7198行、637组、5610个拟改单元格、所有selector／old及保留集合均匹配，P两锁、D1参考锁及两份冻结表锁保持原样，当前目标仍不存在。未运行会重建主线的装配或全阶段测试，未把附件校验当作M2接受。

写入仅以apply_patch创建／修订本job本人未交审草稿；未写宿主管理文件、他人稿、正式表、底本、patch、receipt或gate，未派辅助、未外查。现交审冻结本稿及附件；主任务仍须另作A及正式写入。受派C工作已完成，未实施项不报删减、不转为新的M2阻断任务，也不产生英语命名或翻译授权。
