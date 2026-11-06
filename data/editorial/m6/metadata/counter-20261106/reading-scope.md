# TR-META M6 C 实读范围

task_id: `/root/m6_metadata_counter_astra`  
role: independent counter-reviewer  
date: 2026-11-06

## 当前范围与非范围

本次实读完整23项 metadata：`PT-000001-P0001` 至 `PT-000001-P0010` 和 `V01-H` 至 `V13-H`，对应 `META-EN-T0001` 至 `META-EN-T0023`。中文逐项来自 `data/editorial/m5/local-20261028/metadata/input-manifest.json#/source_metadata/items`；英文逐项来自锁定 `data/editorial/m6/metadata/read-20261106/job-01/metadata-candidate.json#/segments`。另完整读未改正式metadata和M5生产说明，逐项比较受审新稿，最后单独按源序顺读23个en值。

已完整读根AGENTS、translation-production、translation-style-guide、taste-profile四份现行文本；未读整个当前入口、其他角色backlog或全库历史。M6本机授权及 M5 accepted 继承边界由主任务准确派单传入；只在本包操作，不展开正文生产或M7。

本次新读中文正文邻段为0；命名有效用法条款中提及的其他章节、人物与机制，按条款全文读到并保留限制，但不是本人重新阅读全文或十三卷正文。没有新文化考据、外部网址访问、英语译本／平台目录或TP效率实验读取。

## 锁定P及旧作者

M6 P五件全部完整阅读：producer-reading、changes、metadata-candidate、input-locks、output-locks。M5 input-manifest 全文读过，用其源metadata逐项对照，其他路径列表只用于准确定位必要现存原件；不把清单内所有文件都声称已读。M5 production-notes全文读过，原作者与不变文句责任继承。

P输入清单的44个直接文件全部重新核hash；本C实际读取其中42个文件的正文／选定条款。另加完整P五件，自己的 `input-locks.json#/files` 因此有47个实读文件引用。`scripts/novel_pipeline.py` 与 metadata schema 只在P输入锁一致性检查中核hash，未读其源码／schema，不列为本C文学阅读输入，也未运行它们。

## 必要命名原件的准确阅读层

`input-locks.json#/files` 为每份实际读件列当前SHA及精确范围。当前JSON命名生产视图并非整包复审：所选项读完整 item 义界、selection、n3_rendering_design、n4_system_review；当前A则读完整对应 item_adjudications。机械hash大数组、无关项及未选旧候选不冒称已读。表中序号从0开始。

| 当前命名包 | P记录索引 | 当前A索引 | 实际用途 |
|---|---|---|---|
| ALLUSIONS cultural-20261022 | 0,1,2,3,4,5,6,7,14,16,27,30,35,47,56,88,92,107 | 同左 | 作品题、道路两词、两格言、相忘和十二卷题 |
| CULTURE cultural-20261022 | 1,2,3,5 | 同左 | 修真、修仙、修道、修心 |
| PERSONS cultural-20261022 | 0 | 0 | 作者笔名 |
| ABILITIES cultural-20261022 | 0,1 | 同左 | 仙法、神通 |
| TECHNIQUES m5-eight-source-20261023 | 0,1 | 同左 | 道法、夺基 |
| SPECIES cultural-20261022 | 0 | 0 | 古神 |
| ARTIFACTS m5-eight-source-20261023 | 42 | 42 | 修星之晶 |
| PLACES m5-three-existing-20261022 | 0，读取其原件ref后再读所指原件的上述四组字段 | 0 | 修真界 |
| WANGLIN final-m2-promotion-20261018 | 0，另含完整name_analysis | 0，含所嵌完整继承处分 | 王林在PT4本名 |

ALLUSIONS current实际用法载体第175—182、189、191、202、205、210、222、231、263、267、282行：完整读 `current_projection/payload/package_specific_actual_use_payload/A_item_decision_row` 和 `A_scope_and_use_dispositions`。后者包括所选项有效N3、完整N4、旧C意见、A理由和原责任。每条 `current_projection/payload/applicable_local_after_payloads` 已核为空。没有把全JSONL的其他行或全书用例当成本次阅读。

必要 original_record_ref 已实际解析到现存领域原件：ALLUSIONS final-20261013 producer的0/3/4/30/47项 item定义；ABILITIES rework-02 producer的1项 item定义；PLACES明示的 `M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json` 第0项 item/selection/N3/N4。三类字节分别与ref SHA相同；没有取旧build内容、全局按hash寻找或恢复旧目录。

另外实际读原文学行：BZ producer87—105（最终六项及就地续行）；BZ use-decisions357—367、379、393、411（含PT7旧working的明确后继优先）；BL producer25—33；CU producer38—48；PERSONS inherited-decisions1—11；ABILITIES counter-item-review1—8；SPECIES decisions-inherited1—11；TECHNIQUES dispositions表头及2—3整行；ARTIFACTS artifact-naming314整行；PLACES领域producer17、74、82、144、179、398、569整行。所读行若含其他术语，只保相关条件，不新增接受范围。

Wang Lin的定位表只读 items 的 NOM-000005、entities 的 ENT-0001、dossiers 的 DOS-008013及各表头，随后读指定当前P/A的准确字段；不为读取本名重新审全人物包或后期别名。

## 阅读后本人决定

23项均在 `counter-review.md` 逐项给出理由；两项新英语建议采用，21项建议保留，完整notes亦建议保留。无强制改写，无新的本包实质hold。旧made by human effort风险保留并在完整简介中复核适用条件；没有重开或改签既准上游。具体结论完全属于本C，不由hash、字段匹配或P的声明推导。

本人确认此范围是真实阅读范围；全文／选定字段／继承／仅机械核hash明确分开。输出锁定后停止改写；独立A及主任务正式收口仍待执行。
