# V13 SU2012—2027 实际A读域

实际最终A：`/root/resume_m6_and_backup/adjudicate_v13_2012_2027`。本记录区分本人阅读、身份核验与旧有效责任继承，不以索引命中、载体hash或P/C报告代替本人全量文学审读。

## 固定输入和真实完成

固定Git `61932c5d34d33ce21e105c03f67c084c7221afd8`；16正文BASE `cbf25630bdcba51e3b7f116673c69e58637aac94`。两根六子已完整实际读：P output-locks、changes、producer-reading、input-locks；C output-locks、counter-review、reading-scope、input-locks。长JSON分字段全部读，报告早次输出截断处另补完整范围；不把初次截断算全文。所有八件的原字节身份已核。

第一轮按16章顺序逐段读888个完整critical中文与精确候选英文、全部标题/完整unit.notes、59完整非空段注及所有空串/缺键。第二轮另起，从2012P1到2027P48依序完整英语连读888段，不靠十差分代读。第二轮带标题与unit.notes，段注全文已在第一轮及随后专门整组回核完成，不虚报第二轮再印全部段注。

逐章数字：

|SU|完整段|接受en改|保留en|非空段注位置|空串|
|---|---:|---:|---:|---|---|
|2012|63|0|63|8,17,30,55|无|
|2013|50|0|50|9,18,40,45|无|
|2014|63|1|62|12,14,16,20,27,43,50,53|无|
|2015|54|0|54|3,8,9,25,32,37|14,35,36,46|
|2016|59|0|59|51|无|
|2017|52|1|51|2,37|无|
|2018|60|3|57|14|无|
|2019|48|0|48|26,33|无|
|2020|55|0|55|36,39|无|
|2021|58|1|57|1,31,39,47|无|
|2022|50|1|49|10,14|无|
|2023|55|1|54|23,34,36,48,51|无|
|2024|52|0|52|14,17,22,25,48|无|
|2025|62|2|60|41,50,53|无|
|2026|59|0|59|15|无|
|2027|48|0|48|6,11,14,22,24,30,32,39,42|无|

合888/10/878。非空59，显式空4，缺825；present63不是非空63。2012—2015 unit.notes缺键；2016—2027共12个完整非空，含2025全部题注。16中文题和英语题全读，不把display章号与SU混同。

接口为2011P52—58七段、2028P1—10十段，全中文/英语及相关题、unit.notes和段注状态。2011这些段P53/P55/P56三空串，余四缺键，unit.notes缺；2028接口P7一个完整非空段注，余九缺，完整unit.notes亦读。只算17接口，未将两个邻章其余90段计作本人文学阅读或新接受。

## 源准入、候选及身份

本人使用现有 `../scoped_source.py` 与 `../mainline_bridge.py` 的Snapshot，只取认证索引所列2011—2028十八个单元记录范围。索引539241 B，SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`；读取器内部认证，无额外整索引证明遍。实际选区总读取694190 B，机械取得995段；其中888正文与17接口才是上述本人完整文学读域。

两源容器的whole bytes/SHA和whole critical B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0均继承，不重新整源散列。源blob及patch/raw guard匹配，选区critical/diplomatic与段锚由现有读取器校验。每个target base先按BASE核身份，再核固定A读点blob一致。十整en按独一before/after JSON字符串在内存重构，16候选bytes/SHA逐一符合真实P candidate_reconstruction；无全段候选副本写盘。

canonical input锁的target_bases只有16个base；同路径候选仅在独立candidate_reconstruction字段，不合并覆盖。direct_P_C_inputs只有一个component，producer_inputs从P自己的source_inputs/target_bases/interfaces选真实行；counter_inputs从C自己的reviewed_producer_children选其真实消费的P input-locks。各选行经该角色自身collect_rows匹配。P/C自己的输出不冒各自输入。P/C两根和六子仍以角色输出关系准确锁定。

## 必要原件的实际范围

下列序号均指真实P input-locks的 `/direct_domain_inputs`，其身份在A固定Snapshot核符。只声明下述实际范围；JSON/JSONL大容器的hash不声称其所有历史内容文学全文重读。

- 0 AGENTS.md全文；1 translation-style-guide.md全文；2 taste-profile.md全文；4 style-freeze.json全文。3 translation-production.md只读L1—30、88—102、130—134。
- 执行入口continuation-20260919.md读当前有效边界L3—14、69—76及最新末尾接续说明，尤其本父任务唯一正式出口、正文BASE不变、源索引继承限制、M6后停。没有声称全文读187KB历史入口。
- 5 前一SU1996—2011完整adjudication.md全文；6 installation-1996-2011-continuation-20261110.md全文。7前一base-identity-canonical-followup根只身份核，不冒新增文学全读。原读责与未变处分继承，不递归翻全部老链。
- 8 production-current-forms-2012.md全文；9 production-SU2025.md全文；10 v13-2016-2023/production-notes.md只L115—171完整SU2018有效交付段，含P52复数后继及全部该段条件。
- 11 MEASURES producer L54—63；12 counter L9—13、44—48、69—73、91—95；13 A L18—22、36—40。14现行MEASURES文档item_records[0,2]的item、选择、完整n2/n3/n4与exact_current_projection.selection；不展开其它actual_uses。15 complete-package-condition-carriers.jsonl第7物理记录元信息及current_content_utf8 L976—999，明确L990魂主误称不采。
- 16 ORGANIZATIONS producer L54—83；17 counter L53—57、67—77；18 A L19—23、31—35；19 producer-inherited L335 NOM918完整行。22现行ORGANIZATIONS item_records[38,62]同上述完整选定字段。20/21 use-review历史整载体未新展开，不能冒读。
- 23 PERSONS item_records[94] NOM1444；24 TITLES[115] NOM1445；25 PLACES[172] NOM1390，均亲读item、选择、完整n2_correspondence/n3_rendering_design/n4_system_review与exact_current_projection.selection。其selected字段里指向旧original_record_ref仍是继承，不自动算那个历史容器新全文。
- 26 ketu-rahu文化producer.md全文；27 astral-nine counter-review.md全文；28 astral-nine adjudication.md全文。29 heavenly-nirvana-trials producer.md、30对应counter-review.md、31对应adjudication.md均全文。只在这些完整原件范围消费本批相关名形和限制，不虚报重读它们全部旧源窗、全外文论文或整actual-use镜像。
- 单component机器字段参照V12 adjudication-1809-1824-resumed-20261111的output-locks及input-locks结构。只作canonical形态，不移植其判断。既有helper代码只读Snapshot/collect_rows及选区读取所需部分，无新管线或正式检查。

## 完成边界

实际完整文学结果见adjudication.md：十改/878留，所有源疑注与其真实损失、政治/身体/普通clan层次、仙皇魂声源、所有披露上界均有独立处分。P“亿万万里/祖母”及旧载体宋致魂说明按实际源英排除，旧报告不覆盖。未用英文他译、小说平台或粉丝术语表；没有新外访。

身份核不算新文学读；一度交互显示了identity核返回的较大字节表示，截断显示不计实际全文阅读，也未写为镜像。有效判断只依上述真实读域。机械不替文学、继承不改署作者。

本人仅生成本域adjudication.md、reading-scope.md、input-locks.json及最后output-locks.json。三子件在最终根首冻前各完整回读；无正式正文、源、旧锁、别域、Git、远端写，无prepare、QA、native/cold、全源重hash、全测试、派生peer或全链重建。真正冻结时点及三子字节由output-locks给出。尚未安装，V13/M6未整包接受，M7未开始。
