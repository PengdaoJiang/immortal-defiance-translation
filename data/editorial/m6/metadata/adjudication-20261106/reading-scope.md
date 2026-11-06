# TR-META M6 A 实际阅读范围

task_id: `/root/m6_metadata_adjudicator_astra`
scope_id: TR-META
role: independent final adjudicator
date: 2026-11-06

## 全量 metadata 与当前有效链

完整中文实读为 `data/editorial/m5/local-20261028/metadata/input-manifest.json#/source_metadata` 的23项：PT-000001-P0001—P0010、V01-H—V13-H。只取这个 source_metadata 对象，不声称全文审读该旧清单的每个其他字段或其所列全部文件。全部23项 M5 英文与完整 notes 读自 `translation/en/metadata.json`；M5 `production-notes.md` 全文已读，原作者 `/root/draft_m5_metadata` 及未变成果责任继承。

本次完整实读 P `data/editorial/m6/metadata/read-20261106/job-01/` 的 producer-reading.md、changes.json、metadata-candidate.json、input-locks.json、output-locks.json 五件，以及 C `data/editorial/m6/metadata/counter-20261106/` 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json 四件。候选所有23项已逐项双语对照，随后脱离中文按源序顺读23个 en 值，notes 也完整读过；不是只看两项 diff。

根 AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md 四件全文已读。仅承主任务派单中的现行授权、范围和停止边界，未读整份续作入口、他角色 backlog 或全库历史。没有新中文正文邻读（0段）、外部研究、英语既译本／平台目录、TP效率实验或 M7 工作。

## 必要命名原件的准确层级

所有下列路径、文件 SHA-256／bytes 和实际字段范围在 input-locks.json。所选当前 P 记录阅读完整 item 义界、selection、n3_rendering_design、n4_system_review；当前 A 阅读完整所选 item_adjudications。其他候选、聚合用例大数组、未选项目和整包历史不冒称本次读过。序号从0起。

| 命名包 | 当前 P 索引 | 当前 A 索引 | 适用 metadata |
|---|---|---|---|
| ALLUSIONS cultural-20261022 | 0,1,2,3,4,5,6,7,14,16,27,30,35,47,56,88,92,107 | 同左 | 书名、道路、格言、相忘、十二卷题 |
| CULTURE cultural-20261022 | 1,2,3,5 | 同左 | 修真／修仙／修道／修心 |
| PERSONS cultural-20261022 | 0 | 0 | 耳根署名 |
| ABILITIES cultural-20261022 | 0,1 | 同左 | 仙法、神通通类 |
| TECHNIQUES m5-eight-source-20261023 | 0,1 | 同左 | 道法、夺基 |
| SPECIES cultural-20261022 | 0 | 0 | 古神复数 |
| ARTIFACTS m5-eight-source-20261023 | 42 | 42 | 第五卷器物题 |
| PLACES m5-three-existing-20261022 | 0 的完整 original_record_ref，后读精确领域原件的四组文学字段 | 0 | 修真界 |
| WANGLIN final-m2-promotion-20261018 | 0，另读完整 name_analysis | 0，含完整嵌入旧 A 和未决 | 简介王林本名 |

ALLUSIONS 的实际用法原件 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.cultural-20261022/current-assets/M3-N2N4-20261011-ALLUSIONS.final-20261013/actual-use-current.jsonl` 第175—182、189、191、202、205、210、222、231、263、267、282行：完整读 package_specific_actual_use_payload 下 A_item_decision_row 与 A_scope_and_use_dispositions（有效 N3、完整 N4、旧 C 异议、A 理由、真实身份），并核 applicable_local_after_payloads 全空。完整条款提及的其他章节只作为既准限制消费，不声称已新读那些正文。

必要 original_record_ref 本人读到其确切现存领域原件：ALLUSIONS final-20261013 producer 的0/3/4/30/47项 item 定义；ABILITIES rework-02 producer 的1项 item；PLACES 的 `M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json` 第0项 item、selection、N3、N4。文件字节匹配所指 SHA；没有全局按 hash 搜索、恢复旧 build 树或把嵌入旧路径递归变成运行依赖。

其他准确领域原文：BZ producer 87—105（最终六项及续行）；BZ use-decisions 357—367、379、393、411（working 与最终 reality 的优先关系完整保留）；BL producer25—33；CU producer38—48；PERSONS inherited-decisions1—11；ABILITIES counter-item-review1—8；SPECIES decisions-inherited1—11；TECHNIQUES dispositions表头及2—3整行；ARTIFACTS artifact-naming314整行；PLACES 指定 producer17、74、82、144、179、398、569整行。行内他项的条件不升级为本包的新接受范围。

Wang Lin 路由索引只读 items 的 NOM-000005、entities 的 ENT-0001、dossiers 的 DOS-008013及其表头，继而读上述当前 P/A。借名义重开全人物包、后期化名或分身身份均未发生。

## 机械核验与阅读声明分开

P 的44条直接输入、C 的47条直接输入及 C 的3条输出共94个 hash/bytes 断言已重核，0不符；有重复路径，不能当94件新文学读物。另核 C output-locks 与派单匹配。schema／pipeline 两件只核 hash／bytes，未读其内容、未运行它们，不列为 A 文学输入。没有全库QA或阶段 freeze，也没有本任务另算 subject；采用准确 P 确认且主任务复算的既有 subject，候选文件字节本人独立核实。

本 A 的实际直接阅读文件为51件：C 读过的47个路径中，本人按本页独立实读其相同必要文学字段（旧 M5 input-manifest 只读完整 source_metadata），再加 C 四件完整锁链。精确范围写入 input-locks.json，未把 C 的阅读声明借作本人阅读。后续锁定前再次核本人51项输入的 SHA／bytes；冻结三件自身输出，output-locks 不自锁。

23项逐项理由、两处竞争选择、全 notes、旧风险、无新 hold 与 accepted 结论在 adjudication.md。此为实际完整 metadata 终裁，不是上游全包复审、正文跨卷接受或全 M6 完成；三处保留源不确定性及强制说明不解除。本人确认本页忠实区分实读、继承和仅机械检查，冻结后停止。
