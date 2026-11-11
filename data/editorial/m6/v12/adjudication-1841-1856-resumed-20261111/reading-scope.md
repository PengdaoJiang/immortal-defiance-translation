# SU1841–1856：本 A 的实际阅读与继承范围

adjudicator_task_id: /root/resume_m6_and_backup/adjudicate_v12_1841_1856
producer_task_id: /root/resume_m6_and_backup/produce_v12_1841_1856
counter_reviewer_task_id: /root/resume_m6_and_backup/review_v12_1841_1856

2026-11-11，M6 / TR-V12。父任务确认实际成功派发 gpt-6-astra、xhigh、fork_turns=none，无失败、重试或回退；不猜运行子版本。本职新独立 A，不继承前一片作者身份。

## 两轮全文和准确候选

固定域材料读取 6a7bde8de519ee7ac1e4193932804b12cbe240ad；正文基底 50611ebf93ee341fd4c9c792ca7cbb7f1e813370。16 份基底按 P 的 24 个完整 after 在内存中重构， before 与各段准确相符，重构字节与 P 锁逐单元相符；没有保存另一套全文。此身份核对不等文学检查。

第一轮按 1841 至 1856 每单元完整显示并亲读 critical 中文／准确候选英语，同时读16中英标题、完整16个 unit.notes、所有26个完整 segment.notes，以及其余870个明确 absent。不是仅检查24变化或由首尾样本推整体。

第二轮另按同一顺序连续读全部896英语。实际显示组为1841–1843、1844–1846、1847–1849、1850–1852、1853–1854、1855–1856，未以词命中替代段文。诗、对话、内语、战斗次序和转场全部在连续阅读之内。

各单元全段／实注／缺键及最终改／留：
-1841：54 / 4 / 50；2 / 52。
-1842：51 / 2 / 49；0 / 51。
-1843：58 / 0 / 58；0 / 58。
-1844：57 / 2 / 55；1 / 56。
-1845：63 / 1 / 62；0 / 63。
-1846：62 / 3 / 59；1 / 61。
-1847：58 / 1 / 57；0 / 58。
-1848：51 / 2 / 49；2 / 49。
-1849：48 / 1 / 47；0 / 48。
-1850：63 / 2 / 61；0 / 63。
-1851：51 / 0 / 51；0 / 51。
-1852：59 / 2 / 57；0 / 59。
-1853：53 / 2 / 51；1 / 52。
-1854：59 / 2 / 57；6 / 53。
-1855：53 / 1 / 52；4 / 49。
-1856：56 / 1 / 55；7 / 49。
合计896 / 26 / 870；24 / 872。没有空串或null段注。16个完整 unit.notes 的原生产说明指针和原责任不被改成本A署名。

实读完整段注位置：1841P10/20/35/45；1842P30/38；1844P13/53；1845P46；1846P31/44/52；1847P5；1848P10/42；1849P42；1850P3/6；1852P48/50；1853P23/27；1854P22/31；1855P43；1856P53。注是完整字符串，不仅摘要、首句或链接。1848P38无注，不能继承C小结的错位描述。

## 当前 P/C 全链

两根全文和全部六子全文：
- P：read-1841-1856-resumed-20261111/output-locks.json；changes.json；producer-reading.md；input-locks.json。
- C：counter-1841-1856-resumed-20261111/output-locks.json；counter-review.md；reading-scope.md；input-locks.json。
以上均在 data/editorial/m6/v12/。P变化完整 before／after 均读；初次大显示截断的1854P52/P54随后单独完整补读。C input-locks初次截断后用行区间完整补齐。只在字节确认后才认为当前链准确；所有八件身份列 input-locks。

P/C 读数和原外部资料访问仍属于P/C。本A896双语／另轮896英语是自身新读，不取他们的完成字段充作证明。

## 25 个必要接口

1840P41–57：17段完整双语、标题、完整unit.notes、17个notes缺键。1857P1–8：8段完整双语、标题、完整unit.notes、P3/P7两个完整注及6缺键。前者承凝海、爆丹布局和尺度，后者只核石内攻防、许氏尚存及披露次序。未签接口全章，未把25加入896。

scoped_source按单元range取回而未显示的接口邻段不冒本人实读。source_line是原生源锚，不当JSONL物理行。1852P45依critical繁衍，1854P20依critical不由得；未改中文或倒回diplomatic。

## 必要有效域原件：具体个人读域

完整载体的SHA与以下文学读取范围不同。P manifest中domain_inputs所列历史/current导航不全等于本A读域；本A只选择实际读过的行索引，范围按下列为准。

1. AGENTS.md、docs/editorial/translation-style-guide.md、docs/workflow/optimized-translation.md完整。continuation的当前入口及2026-11-11父任务恢复条完整，另显示的历史入口不当全篇通读；没有递归累积史。固定H的continuation与P基底所锁旧字节不同，另记当前身份，不把两版说成同件。scoped_source.py完整、mainline_bridge.py L1–170必要Snapshot/collect_rows实现；只为既有读契约，不跑示例流程或工程测试。

2. 当前 cultural-20261022 原件：
   - ABILITIES producer.reading.json的document/item_records/1、/4，除actual_uses全书集合及非必要projection字段外的完整显示文学字段，含effective链、item/selection/promotion/rendering_candidates；相应counter的item_reviews/1、/4和A的item_adjudications/1、/4全文。
   - MEASURES producer.json的item_records/5同上范围；当前C/A各第5条全文。
   - 0079 producer.reading.json的document/item_records/52、/71同上范围；当前C/A相应两条全文。第一次混组显示截断的52条随后单独完整补读。
   - OTHER producer.reading.json的document/item_records/93同上范围；当前C/A相应第93条全文。
   不展开全书actual_uses，不把current路径指针当原件已读。额外实际跟到ABILITIES.rework-02-20261015.producer.json第1／4条exact_current_projection的item及全部rendering_candidates，和OTHER.final-20261013.producer.json第93条的item；没有递归其它旧条。

3. M3旧有效必要文本：
   - M3-cultural-transfer-20261022-evidence/A/emptiness-family/adjudication.md全文。
   - M3-abilities-20261007-complete/adjudication.md全文；counter-item-review.md L1–22。
   - M3-measures-20261007-complete/producer.md L1–38；adjudication.md全文，承其当时rework状态，不冒旧全包已接受。
   - M3-cultural-20261011-complete/P-CU-producer.md L20–36，Origin合法构式及original spirit等接口。
   旧外证的真实访问层级、日期与作者全部继承，不重访外部网页或小说英译，不把词汇文化对应扩大为机制实证。

4. 战老鬼前片：
   - adjudication-1793-1808-continuation-20261111/adjudication.md L27–33，所有实质Zhan处分。
   - read-1793-1808-continuation-20261111/producer-reading.md L100–102，原P实际竞争。
   - read-1793-1808-followup-zhan-20261111/producer-reading.md全文。
   只承三处同指与本片继续回指，不冒前片879段、旧源窗或完整命名史新读。

5. M5 production说明实际读域：
   - v12-1841-1848/production-SU1841.md、SU1844.md、SU1847.md全文。
   - v12-1849-1856/production-SU-001852.md全文。
   - production-SU1842.md L20–55；SU1843.md L62–68。
   - production-SU-001853.md L7–27；SU-001854.md L3–33；SU-001855.md L25–65。
   这些均在data/editorial/m5/local-20261102/。其余1846／1848／1856旧production正文未另取全文，不能拿P原读范围冒本A新读。实际候选里所有unit.notes和段注仍已完整读。旧局部原P/C/A的完整责任经上述有效说明及当前P/C承接，不递归复制全史、不重开M1–M5。

6. v12/adjudication-1825-1840-resumed-20261111/output-locks.json全文及input-locks.json格式与行结构，仅作已成功canonical字段参考；未借其文学结论、阅读或作者身份给本片签字。本文无该前片文学新批准。

## 源保护、直接输入与冻结

索引../pinned-source-index-v2.json，539241B，SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。用现成scoped_source.read认证index及选定range／guard blob，源容器80836528B与1370066B的完整SHA继承索引，不新全读或全hash。source_admission字段是本manifest描述入口，不是调用Snapshot.read(source_admission=True)；本A没有这种调用，也没有Path.read_bytes全源旁路。

基底16行和candidate重构同path分开；source_inputs和interfaces独立。direct_P_C_inputs只选P实际target_bases／interface_inputs／source_inputs行，C实际producer_children里的P input-locks行；不是各角色自己的输出。两根六子以complete_locked_P_C_chain完整列明。外置index不成为普通domain row。

本人只有本目录三子及首次root四件写入。三子完成后全文个人回读，再首次冻结output-locks；无冻结后自改。未写正文、代码、旧锁、Git、远端或其它域，无prepare、QA、native、cold、工程测试和派生peer。技术guard有效结果继承，不重复验证。24改／872留最终已接受，无新增hold；仅父任务正式接收安装。M6后停止，M7不启。
