# TR-V08 / SU875—882：最终 A 的实际读取范围

task_id: /root/m6_metadata_adjudicator_astra
scope_id: TR-V08
internal_scope: SU-000875—SU-000882
role: adjudicator
date: 2026-11-06

## 新读正文与准确候选

本人新读，不借原 P/C 的阅读署名：八单元全部 447 个 zh_critical 与精确候选 en、八个完整源单元记录和八源／译题、八个 unit.notes 字段及其所指 production-notes.md 全文、两份现存非空 segment.notes 全文。所有其他 segment 的注字段有无亦检查；不制造缺失注。随后另轮只按候选英语连续顺读八题、全部447段及完整 notes，顺序875→882，非只复看六改。

|单元|段数|题名|改变 en 数|
|---|---:|---|---:|
|SU875|66|回归 / Return|0|
|SU876|46|大头童子 / The Big-Headed Boy|1|
|SU877|56|仆从 / A Servant|1|
|SU878|59|回家 / Coming Home|2|
|SU879|57|谢谢你们 / Thank You, All of You|2|
|SU880|55|大王朝 / The Great Dynasty|0|
|SU881|55|怒 / Fury|0|
|SU882|53|尸阴宗 / Corpse Yin School|0|
|合计|447|八题不改|6|

精确候选只在内存中组装：edb8cca217b424e02b647f79716cbddfaba9e7fc 八份同路径 JSON 基底 + read-875-882-20261106/job-01/changes.json 顶层 /0—/4 + revision-SU879-P35-20261106/job-01/changes.json 顶层 /0。后一处不是替代原五项之一；总数六，441段不改。完整 before/after 不复制进本包，原件及其锁完整已读，六字段身份另外列在 input-locks.json。

源读取 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl，按 paragraph_id 精确筛选 zh_critical、patch_ids；标题、段数和单元 critical hash 取 source-units-8E0A7047DCB2.jsonl 的相应完整记录。source_line 不当作 JSONL 物理行。critical txt 仅核整体身份，不声称全文读其20MB。

另读 SU874P54—57、SU883P1—3 共七段完整双语及两题，单独记邻界，不计入447或给予邻单元M6批准。未以解析邻单元 JSON 冒称读完整两章。局部 P/C 的33段是本447内的子集，不加为480，也不替代本人独立英语轮。

## 完整有效 P/C 与旧源链

四套均亲读每一件全文，包括两锁的说明字段而非只取输出摘要：

- 原 P：data/editorial/m6/v08/read-875-882-20261106/job-01/ 的 producer-reading.md、changes.json、input-locks.json、output-locks.json。
- 原 C：data/editorial/m6/v08/counter-875-882-20261106/job-01/ 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
- 局部 P：data/editorial/m6/v08/revision-SU879-P35-20261106/job-01/ 的 producer-reading.md、changes.json、input-locks.json、output-locks.json。
- 局部 C：data/editorial/m6/v08/revision-SU879-P35-counter-20261106/ 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json。

原 P 输入锁 /inputs 表是58件准确身份的复用原表；本 A 逐件验身份但只按下列实际范围作阅读声明。锁表引用不替代本人的实际读取，也不把原 P 的 read_scope 原样冒作本人的。

/inputs/4 的 M5 卷 producer dossier 与 /inputs/5 的本片 production-notes 全文实读，后者包括2026-10-30完整绑定后继；不据卷 dossier 的其他章叙述主张本人读那些小说段落。/inputs/19—28 的 local-issues-01 四件与 local-issues-02 六件全文实读，含最初候选、两组 C/A、第二项有效 P2 两件；首次合并显示在 issue02 producer 处有截断，已完整单件补读，无以截断代全文。875P24、882P20 两个实际 en+完整 notes 与旧有效提案及附件再对读并逐值核相等。

三份 UUID 身份记录只读取 stdout.jsonl 第一条 LF 终止 thread.started，各77字节；在 input-locks 中锁这个明确片段，不锁增长日志。两原生 canonical 身份来自派工及所读真实角色原件，不使用继承环境 ID。

## 命名原件的确切读取范围

命名不是全包重审。以下索引均指原 P input-locks.json 的 /inputs；完整路径和内容身份继续取该锁定原表，防止复制整表形成第二维护口。原 C input-locks.json 的 /naming_readers、/resolved_original_records、/additional_named_readers 为所选指针／行的准确路由；本人依路由实际读取原件，不以 C 的结论替代。下述增读与差别明确优先。

1. /29—38：CULTURE 条目25/26/143/150/205，SPECIES18/86，TECHNIQUES23/61/66/351/352，ABILITIES4/12/75，TITLES53/58/262/263/264。CULTURE25、SPECIES86、TITLES53 各完整 producer record；其他所列项读取 exact_current_projection 下 item、selection、rendering_candidates、promotion，以及 n4_system_review、effective_inherited_literary_chain 的完整字段。对应现行 A 的每个所选 item_adjudications 完整读取，含异议、条件和继承责任。未选项不声明阅读。
2. /39—43：按原 C /resolved_original_records 的全部显式 JSON Pointer 逐个读准确领域原件，解决 selected original_record_ref。包括 CULTURE150 item/selection、25/26三个候选，SPECIES18 item/两个候选，TECHNIQUES23两个候选及61/66 item/两个候选，ABILITIES12 item/两个候选和4三个候选，TITLES53 item/两个候选及58 item/候选1。只解这些必要选择，不全局搜哈希、不还原 build、不递归历史表。
3. /44：M3-species producer-inherited 第199物理行完整；/45：相应 adjudication.md 全文。消费880P14的具体正用及后继限度，不复活被现行条款替代的旧 pending。
4. /46、/47：P-BZ-producer 第20行，P-BZ-use-decisions 第29及37行完整；/48、/49：P-BL-producer 第71行、P-BL-use-decisions 第61—75行完整，含适用10/12及11/14条，不称读完整56行表。
5. /50—52：southern-dipper-award-titles producer、astral-nine counter-review、adjudication 三篇全部实读；只应用 NOM765/TITLES53 及共享称号条件，不转署为其他八项新裁决，不新访问外部文献。
6. /53：WANGLIN /item_records/6 全部；/54：/item_adjudications/6 全部，含完整嵌入旧 A 责任。
7. /55：TECHNIQUES dispositions.tsv 表头及第25、63、68、353、354物理行完整。第63行自动文化排除不当现行禁令。/56：ABILITIES producer-inherited 第237、253、397、405行完整；/57：counter-item-review 第11、19、82行完整，旧 Shift Forms 不替代有效 Exchange Places。

以上“全文”只指所点名小原件，或明确说完整的记录／字段；不是把大 JSON 文件完整解析误当完整文学阅读。条款以本片实际447段用途对照，判断写在 adjudication.md；未变根的有效 A 保留真实旧身份，不新签一套命名包。

## 已读同字节规则的继承与窄核验

AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md 在本人此前任务已完整读；本次核四件同字节，依派工允许继承完整规则阅读，未声称本次又全文新读。四件的精确SHA/bytes在原 P /inputs/0—3。本机M6无暂停，M5 accepted；本片后停，不读全 continuation 入口、他职 backlog 或恢复旧 M5 施工。

实际机械检查限于本依赖：四套锁的12条payload边；58件原表明确输入路径的bytes/SHA；十个基底／邻读文件与明确 edb8cca Git blob 字节；447个源/译绑定、源 critical 文本 hash、目标ID和单元记录一致；六个完整 before及单字段after位置；441未改与所有非en值保留；两处整注联合载体相等。邻读七段是实际阅读，不把447项源hash核验谎称454项。上述检查不代文学接受。

未读或未做：全书其他源段、全卷新双语审读、全 M3 包、完整旧史、既有英译／平台目录、全库QA、中文重建、build树恢复、全局hash寻址、正式安装、Git写入、M7呈现或远端动作。对本包的最终接受与这些边界、保留源疑及整注同在。

