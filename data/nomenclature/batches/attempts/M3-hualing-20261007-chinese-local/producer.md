# 化灵草中文最低义有界接续P

2026-10-07。**中文P整体交稿；以handoff-locks.json冻结，未独立C/A、未安装、不是accepted。** 本稿与precise-chinese-delta.json构成本次唯一有效提案；旧未冻稿仅作明示继承，不留下另一个可采版本。

本次真实任务 `01a11549-7386-75d2-be00-3e88ee84fb74` 来自本job首条thread.started，见identity.json。本人承担整体有效判断和中文差分，不用owner或旧作者代签。已读根AGENTS、宿主摘入现行入口、原份短任务全文、旧producer、材料A全文及材料独立C的R4、阅读责任和限度；没有重新展开工作流历史。

## 结论与唯一新中文

现行058备注混淆昨日化灵草和今日促凝药汤，把消散、妨凝写成助凝未果，又称失败原因未明。这会使被消费的药效方向与源文相反，需要局部修正。

本书义：“化灵草”是孙大柱前一日给王林服下、消散体内灵气的药草；第19章当日另服促凝药汤，昨日化灵草所生浊气化掉将凝的灵气，妨碍凝气。

构形仍为[化灵]＋[草]。义界：不泛指所有能转化灵气的草药，不把当日药汤的助凝作用归给化灵草；残留妨凝与灵根所致灵气流失须分开。

不确定性与披露：第19章已明示妨凝作用；第52章“散功时的必需品”及消散作用为孙大柱答述，后揭动机不倒写首次出场。不推定普遍剂量、持续时长或药效上限。

上述本书义、义界、不确定性分别是delta.meaning的novel_sense、counterexamples、uncertainty_confidence；delta.item_delta.new将它们与未变构形及精确证据锚组成完整notes替换值。不得再从旧摘要拼接。首次已展示的妨凝无需隐去，也不能提前加上搜魂动机。

## 阅读责任与完整有效判断

旧中文P `01a114d4-c401-78a3-8e24-bd25445db5c5` 的producer锁为 `167B14D88E4BA913CB3823A5D7521AA3D505CB603EF8BBCD73DCF74A5D25CCD8`。其stdout共53事件，按0起索引：最后完成工具事件48，事件51为消费链定位说明，事件52只启动局部subject/治理代码读取而未返回。继承其已完成阅读和有效判断，不将停机failed记为完成，也不继承为已做局部subject核验。

原材料P为 `01a11480-8322-7002-baa8-c97771439947`，材料C为 `01a114af-17bf-72f3-b6a1-9550f4447bc4`，材料A为 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。材料C实测锁与指定 `5B050C44B9213486210D6B0920C3B32F7E63B64442077A716BE08130C94F6FC5` 相符。R4只要求产生窄修文本，未批准尚未产生的本文。

第一自然批完整读旧稿，继承其80个唯一段范围；本次通过旧stdout事件25/40完整看过其中76段：19P15—24、22P1—31、24P1—25及P34—39、52P24—27。第二批从当前paragraphs完整读19P11—14，补齐本次实际阅读80段。程序另核这80段在旧已完成事件的返回原文与当前B571逐段相等；local-source.jsonl保存当前生成记录及各段原哈希。两次80是同一集合，不相加为160，不声称新读范围外正文。24末段为P39，旧请求到P40不算读过不存在的段。

这些段落支持的判断整体保留：

- 19P11—16接到次日新端来的药汤，P15是孙关于促凝的说辞；P17—21写服汤、助吸收及草药灵气正凝聚。P22浊气化掉将凝灵气，P23明确浊气来自昨日化灵草。不能把P23后半的草药灵气消散误写成化灵草本身已散尽。
- 22P19—20同时说明灵根所致流失和化灵草关键时刻妨凝；不把全部流失归草，也不把已经说明的作用重新留为未明。P26—29区分污浊气体排出、化灵草被逼出及当时可行的去除过程，支持残留妨凝；不展开对象全史。
- 24P4—5、P15显示去草后仍有消散但开始积累；P38—39再区分化灵草妨碍、一个月药汤减轻、散功去草及其它修炼条件。24与52的年数各守叙述或人物估计，不整合成药草固定作用年限。
- 52P24—27是王林追问、孙大柱答述的场景；P26消散作用与19已展示的作用相合，“散功时的必需品”保声源。P24搜魂动机不倒写19首称，不借此修订其它药物。

第三自然批完成精确delta、版本锁和局部subject核验，未再扩读。本任务未读范围为上述局部以外正文、N07其余成员的逐项本义和其它药物；不需要因此续读。没有外访、补外源、全N07负审或英语候选。

## 实际错误入口与保史覆盖

完整旧值、文件锁、行号/JSON选择器及新值见precise-chinese-delta.json。

| 位置 | 实际消费与提案 |
|---|---|
| data/nomenclature/items.tsv第59行，NOM-000058.notes | 唯一现行条目字段改文；其余列逐值保留。当前79EAC255…表与版本绑定g候选items同字节。 |
| manifest.screening_evidence所指83ACC5…文件，/dispositions/15，M2-SCREEN-NEG-FIRST-N07 | 现行实际分流；input_ids、item_ids、local_anchors索引2均属058。evidence[0]继续消费旧screening第785行。组内没有逐成员备注字段。 |
| 旧screening.md第785行 | 记录整行旧值，仅覆盖058最低义消费；旧783296…文件不改。无需额外外源不升级为穷尽排除。 |
| 旧M2-N1-0003.m2-repair-20260828.producer.json的/item_records/17 | novel_sense、counterexamples、uncertainty_confidence三字段是错义出处；逐字段给旧值及覆盖义，旧P/C/A和批次锁不改。 |
| m2-n1-final-producer-literary-ledger.jsonl第58行 | 同样三字段仅覆盖后续消费，旧署属与字节保留，不另留长期最低义权威。 |
| ac/job-01/inputs.json的/items/2/notes及/screening_groups/0 | 原材料P锁定输入确实复制上述备注和分流；保原副本，材料后继依新中文链更新解释。/origins/100为无此错义的ZHOR-006130。 |

旧两表已核：72ACE…历史正式表只有材料中心语/词界说明，没有助凝断言；A47C…候选表第59行有错义并传入当前items。两份都保历史字节，不能为了新旧齐整回改。

当前chinese-origins的ZHOR-000083、ZHOR-002516为superseded，ZHOR-006130（第6131行）为supported；三者claim_text仅证材料/药物用法与词界，原引文也保留两日层次，没有助凝断言，无需扩写或换claim。TERM-0047第48行只作身份/范围说明，没有同一中文错义，不改terms或英语。058没有forms/name-analysis行，不制造行。

本次定点读有限排除C前68行及A前30行、前段successor全文、旧N07理由。C的29项checked_input_ids没有058，其余1458项仍未逐项反审。现行版本绑定C/A没有N07逐项判断，程序核058也未列其checked_input_ids。PROJECT接受是完整分流和有界审查的承接，不是058本义重新逐段证成；这一冲突不重开全负向池。锁37份输入只证明版本，绝不冒称文学全文阅读所有文件。

## 既有表示与确切版本影响

只改items.notes不够：标准nomenclature_item_subject_sha256把notes纳入M2/M3单项subject；PROJECT的item_projection_fields却不含notes，PROJECT另外消费screening文件锁及完整组记录。因此未来现行分流必须明确覆盖错误成员解释。

本提案沿既有分组结构，仅从N07移出058的一项input、一项item及首锚，其余十项的意义、证据、rationale和limits原样保留。058转入提议单项组M2-SCREEN-LOCAL-HUALING-20261007，mode仍为no-additional-external，required_claim_ids仍空，现有in_book_interpretation承载上述新义并明示覆盖旧摘要；锁17个相关证据锚及本地原段文件。总输入集合不变，未新增对象或外查前端。

schema第127行已有identity_change涵盖非结构实质改义的要求，本单项组如实置true。这不改变058身份、kind、FORM或owner，不是新门槛。若在原11成员N07整组置true，现有PROJECT会要求全组新审；单项承接使新审范围只含058。其余十项未逐项复读的限度照旧，不替它们填新通过。后继C/A审本新中文及明确的承接表示。

原标准函数内存演算见local-subject-check.json：

- 058原M2单项subject为 `87C2A0B09A017934F168ED47B6A5807479ADBDBBACC1BEEE8563E7A43B7F92C9`，与旧N1记录一致；提案对应 `5F165DEFEAD5C2CA2A894EDD17A32ADA81E7B78A378829B7B37D90738183F24F`。
- 单项批次函数另给局部诊断值，不能当整个M2-N1-0003批次subject，也不是已分配新正式scope。DOS-006693及旧accepted收据不能冒签新义；保史，不为重签旧N1重开全批。
- 原N07 record为6016D102…，余十项提案为895F70DD…，058单项P表示为31581A8F…。这些仅是当前中文P表示的局部哈希，未来补入本锁P/C/A引用后须再算终局record，不套用本临时hash。
- 将来采用会影响现行screening、manifest.screening_evidence、PROJECT中文projection和M2快照/subject，继而影响M3输入绑定和058材料摘要。只改notes而沿用F0CA不能代表新义获得PROJECT接受。本次未算未来整包hash、未作装配或接受事务。

后继由主任务在真实独立中文C及适格A后，将本锁P/C/A加入既有evidence、用同一份新现行分流接替83ACC5，并按既有标准事务保史重绑；旧锁文件不原地改，不并留两套长期最低义。材料英语归原在途链，本次不提出或批准英语。

## 核验与停止边界

verify-local.py调用原pipeline局部subject函数，检查37输入锁、旧值、80完整原段及哈希、七处历史消费覆盖、N07精确选择器、分流集合守恒、其余十项无内容改动、ac实际输入选择器和现行M2投影；均通过。它不是文学C/A或全M2/M3验证。命令 `python -B verify-local.py` 只读项目和本job输入，不写缓存或项目文件。

baseline为0C7142…，patches为7A44AE…，定本为B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0；M2快照D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA、中文projection F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C及标准pipeline B614…不变。没有修改原job、正式表、收据、接受状态、baseline、patches、正文或标准代码。四字修订与本化灵草新义都仍为各自待审提案。

必要阅读、统一中文、精确差分、影响范围及交接均已完成。冻结后停止，止于M3，不派helper、不签C/A或accepted。
