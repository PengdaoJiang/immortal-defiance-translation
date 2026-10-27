# 定向QA：退役术语14项有界返修

## 结果与范围

候选行、当前结构及生命周期分支的定向检查通过；此结果不构成独立C/A接受、正式合并或全M3验收。M2当前输入绑定为 snapshot `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`、定本 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`、中文projection `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`。

## 实际核验

- 原14行TERM候选与锁定原P文件逐字节相同，SHA-256 `7CCA4E3D7BD2B484B726FD0A204C765C1D52E60B8962F108E8ED04AD83A6F9DB`；对当前`terms.tsv`逐字段比较，14行唯一变化均为`status`。候选沿用既有表头和11列，不增加行或字段。
- ENPR候选SHA-256 `FEA3236499F26FD4E855EE9762367D1D312B617A651658CF4B60AFD7CEC611BA`，3行表头与当前schema相同、每行列数一致、状态`deprecated`属于现行枚举。与当前ENPR-000358/359/360逐字段比对，每行仅`status`由`verified`改为`deprecated`；其item_id仍是NOM-000289，来源与 locator、英文、风险、证据和notes原样保留。
- 使用当前`gate.json`、M2 snapshot和`task-receipts.tsv`调用未修改的`novel_pipeline._m2_external_english_permission`，结果为`true`。按当前`items.tsv`的deprecated状态，原三行都命中pipeline中“verified precedent requires completed Chinese research”条件；候选三行均不再命中。该检查只验证此三行分支与英语权限，不运行完整`validate_nomenclature`英语QA。
- 当前14个退役item的`canonical_owner_id`均为空且`research_status=deprecated`；11个既有承接目标均仍存在且未退役：NOM-001758、NOM-000235、NOM-000215、NOM-000233、NOM-002868、NOM-000188、NOM-001062、NOM-000952、NOM-001005、NOM-001051、NOM-001289。
- 不产生FORM候选；`forms.tsv`仍为原锁SHA `6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D`。FORM-000064、活动FORM-000245/246、FORM-000416及其他本案继承表单均仍在当前表中；所有活动forms字节保持不变。
- 三个共享源在NOM-000289以外仍分别有11、11、2条verified使用。`rendering-candidates.tsv`、`dossiers.tsv`、`sources.tsv`与items/forms当前输入锁一致；没有候选改动这些表、13条excluded ENPR、29条REND或47条DOS。
- 用标准`nomenclature_item_subject_sha256`对当前及候选分支计算NOM-000289：M2 item subject为`B38938E7678CD9EEBB0ACE1DD847B6D8DFBB55E34623389DFBD5EFF29C6D855D`，前后相同。M3 item subject当前值为`030649344B021D599F0FC15FAFE63D207D6A7A12310A70746D4C48D3417BCC23`；合并本案TERM生命周期候选及三行ENPR生命周期候选后的候选分支值为`1AE6B5871A43BCF28CD15A9F4C22DE7E23649E73D2D0745CCCAA77F61ED78264`。这是定向QA计算值，供审裁比较，不是新建的正式subject或receipt。
- 根pipeline仍为`B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`。共同夜无忧首锚问题按锁定A/C记载：`data/termbase/entities.tsv:349` 的“夜无忧”未命中首单元`SU-000899`；它属于既有实体／技术依赖，不是本14项新问题。本任务未复制或重做z的技术修复。

## 边界

没有修改根输入、正式表、pipeline或M2 snapshot；没有运行整库M3装配，也没有声称全英语QA通过。C/A仍须独立审阅本次实际producer与两份候选；正式写入仍只由主任务执行。
