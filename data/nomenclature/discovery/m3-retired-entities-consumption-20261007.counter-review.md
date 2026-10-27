# 六项退役实体消费返修独立反审

2026-10-07。C 已完成，**支持本次锁定的实际修后载荷提交适格第三 A；没有要求 P 改代码或表行的返修点。** 修复符合原 A 的两个有限要求：历史实体不再冒作当前主形首锚，三条退役项英语附件退出 verified 消费。P 的英语许可 false 是其隔离测试的路径绑定问题，本 C 在下文纠正证据说明，不回写 P 锁稿，不重开 M2 或旧兼容事项。

本 C 真实 task_id 为 `01a11482-2edd-7f22-9df7-ab70d41e2adc`，取自本 job `stdout.jsonl` 首条 `thread.started.thread_id`，摘录保存在 `identity-evidence.json`。返修 P 为 `01a11475-9607-7723-ad6c-1cd667499603`，已核其首事件；两者互异。本文是独立 C 意见，不签 A，不建立正式 receipt、subject 或 accepted package。根有既往 M2 责任，后继应按短任务由另一适格真实 A 审本轮锁 P/C。

受审目录为 `build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01`。以下锁均与派工一致；P 锁单中的 60 输入、6 输出在本次开端和定向验证结束时全部相符。

| 受审文件 | SHA-256 |
| --- | --- |
| handoff-locks.json | FF790364997AF0614499AF969B385AB3C509E5BE80B54084BA29AB436873C254 |
| producer.md | D2664910FB98422A2DF79F79A81C3DA04BD5FEC854D6D4D7A49FCD616D849E9C |
| candidate.patch | 94FF0ACBF9DAEAB0C4D4998B292C3B0E612578ECF39D026AB5DB4D7B40F91DAB |
| candidate-entities.tsv | 4DE21D7192E517FD3C8AEEC767EDEFE0C8EE08D23796FF699801A6C05893FC1F |
| candidate-english-precedents.tsv | 6407B0FD189303874FE8E8DEAEE17BC8A6DB5251306EB88EEF033D23E064E387 |
| targeted-validation.py | CD4DD49E8DFD9CA5F5A73D4F43B61B236ED99EC278C1C977A58BA1A20362E7B5 |
| targeted-validation.json | 964B1417682E144B1DD4DF848832BD269106E94AE5B4169CBB163CE8AC6634C8 |

已完整读根 AGENTS、`data/cli-construction/m3-retired-entities-consumption-rework-20261007.txt`、原 A `data/nomenclature/discovery/m3-retired-entities-20261007.adjudication.md`（`F0BE58BF69AA278FA3E5FBAAC7C82CD9E9C21CC4084428E3DE541313C8F901C8`）、原 P 说明、原 C 说明，以及本轮 P 的说明、五实体、三 ENPR、patch、测试脚本和结果。原链 P `01a1145d-0557-7501-8841-39fe91c70315` → C `01a11466-01c7-7df3-a1b7-388a4177071c` → A `01a1146e-d98d-7532-a388-1dd3ad294bd2` 的六项身份、历史英语和披露边界明确继承；未重新研究六项或其它 14 TERM。原三链已裁的有用内容和 `rework-required` 历史均保留。

五实体候选与原 P 字节完全相同。对根五表逐字段比较后，ENT-0237／0272／0348／0491／0501 各仅 `approved→deprecated` 与 description 变化，其余七列原样。三条 ENPR-000752／000948／001229 分别仍属 NOM-000620／000813／001082，13 列中恰只有 status 从 verified 改成 deprecated；没有重挂 item，没有改英语、意义、风险、source_id 或证据正文。ENPR-000815／001196 完整行仍为 excluded，共享 SRC-M3-LOC-PINYIN 整行保留。没有新 ENT，NOM-001729 的空 owner 和历史记录保持。

六承接目标的完整 `m3_item_promotion_projection` 均 before=after，包括 owner、alias、variant 和 relation：620→530/ENT-0206，683→682/ENT-0271，813→514/ENT-0199，1052→431/ENT-0166，1082→969/ENT-0442，1729→878/ENT-0391。六退休 item 的投影各字段为空，无 active item 指向五旧实体。七 FORM-000409／000423／000533／000535／000536／000546／000547 的完整行已显示核读，仍属原目标；forms 全表锁为 `6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D`，未变。其它四 termbase 表逐字节未变。这里确认的是载荷保持，没有再次批准目标英语，尤其不对 ENT-0391 的旧英语或首见说明再签文学判断。

代码静读和 AST 比较共同确认：只改 `validate_termbase`、`termbase_audit_markdown`、`command_doctor` 三个函数，模块级定义未变。唯一校验行为变化是在实体必填、ID／重复 ID、类别、状态和已填首单元存在性检查之后，对 `entities + deprecated` 略过当前定本主形命中。没有硬编码夜无忧、改正文、删历史、移除历史解析映射、关闭 QA 或修改 owner promotion 算法。报告仍留 1503 总记录数，另报 1498 current、5 historical；current 的计算是 `status != deprecated`，包含未获 approved 的可能状态，不能解释成英语已获新接受。doctor 展示改动已静读，未运行 doctor 全流程。

独立实测用本 job 的 `verify-review.py`，将原 B614 pipeline 原字节复制至 `isolated/scripts/novel_pipeline.py`，以 P 的原 patch 经 `git apply --check` 后应用，只覆盖隔离表中的五实体与三 ENPR。候选脚本字节锁为 `3F246EB0983FD0F6D19B76A4A1421CE757FF9C27051F367E0D24B2697AAFAFFF`。定本只经标准 baseline／patch／segment 函数在内存生成，核成正式 B571：`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`。

| 定向检查 | 独立结果与界限 |
| --- | --- |
| B614＋原表；B614＋五行；候选代码＋原表 | 三者 strict valid=false，唯一 error 均为 `entities.tsv:349: '夜无忧' does not occur in recorded first unit SU-000899`。 |
| 候选代码＋五行 | strict valid=true，foundation_valid=true，error 与 critical_anchor_errors 均为空；没有用 foundation_valid 替代严格通过。原有 26 条 unresolved 警告保留。 |
| 三种非 deprecated 状态的故意错主形 | approved／provisional／freeze-candidate 均实际产生当前 SU-000001 首锚错误；并非仅因其它错误而失败。 |
| 退役 ID、重复 ID、必填、类别、状态、schema、首单元 | 六个原必填字段逐个置空均拒；非法／重复 ID、非法类别／状态、错误表头／列数、未知 SU-999999 均拒。 |
| 历史 FK | alias 指向 ENT-0348 时完整 strict valid=true；unknown alias FK 和关系主／宾 FK 均拒。历史关系 FK 可解析，但故意错配关系证据仍报 relation names；历史 alias 的实际锚约束也未放松。 |
| 状态分支范围 | 另一退役实体的合成历史称形也可保留，证明非夜字特例；合成 deprecated TERM 错锚仍失败。本合成试验不审其它 14 TERM 的文学内容。 |

上述共 24 个故障／边界案例，完整 errors 保存在 `termbase-verification.json`。另有一个原规则对照：空 `first_source_unit` 在 B614 和候选中均是 intentionally unresolved 警告，原标准本来不将其列为这类 entity 的必填字段；本补丁没有新增或取消该规则。五个实际候选均保原非空 SU，且未知非空 SU 实测失败。因此“首单元存在仍严格”应准确理解为已记录 ID 必须解析，不能扩大成所有空首单元都会被拒。

P 测试中的旧错／新 valid、活动错锚和五个破坏案例有实际断言；历史 FK 原断言只排除 unknown-FK 错误，本 C 补成 alias 历史 FK 的完整 strict valid 断言。P 对 ENPR 的原证据是 schema loader 加字符串检索 verified 分支，没有实际运行三行语义分支；这一限度保留，不能把其绿字解释成全英语 QA。

英语许可的正确调用已核：两参应为根 `data/editorial/m2-chinese-nomenclature-snapshot.json` 和 `data/governance/task-receipts.tsv`。P 的这两个显式参数确实正确，问题发生在隔离 import 后的模块内路径：其 configure 没有重绑 `TRANSLATION_VOLUME_PLAN_PATH` 等常量，仍指向临时目录；标准 `_validate_artifact_locks` 因 projection 所属路径不符抛 `artifact_locks.local_source_structure_policy_accepted[4] has an unsupported projection for this artifact or decision`，随后被 helper 捕获而返回 false。实际对照为：根 B614 true，按 P configure 复现 false，把候选按完整根路径及定义时默认参数初始化后 true。只手改一两个全局路径仍不足，不能用它代替完整正确初始化。本测试仅执行原 helper 的正常路径／既有收据与锁检查；不改收据，不替换 validator，不把 `_chinese_only` 或 permission 强制置值。`permission-probe.json` 保存实参、错误和结果；没有重研 M2 或改旧兼容结论。

在许可 true 的正确输入基础上，本 C 还执行了有限三行的现行英语校验分支：经标准 `_load_nomenclature_table` 加载真实前后表，抽取这三行，运行原 `_unique_nomenclature_ids`；再把当前 `validate_nomenclature` 内专业计数初始化、domain 集合及整个 ENPR loop 的原 AST 原样执行，输入为真实 item／source 元数据，没有重写条件。具体代码段见 `standard-enpr-branch.py.txt`，对应候选 8857–8921 行；执行记录见 `english-branch-verification.json`。

三行 before 各产生 `verified English precedent requires completed Chinese research`，同时原分支专业来源计数各为 1；after 三行错误为零，专业来源和 attested 计数均为空。因此这次实际消费已证明三行退出 verified 英语证据计数。非法 ID／item／status／domain／evidence_type 及重新置回 verified 的六个负例均被原条件拒绝。此为标准三行分支的真实机械执行，**不是完整 `validate_nomenclature`、全量 M3 QA 或英语文学审定**；ENPR 状态退出也不取消其保史字段或共享 LOC 来源。

M2 的正式 D82 快照（`D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`）及内载中文 projection F0CA（`F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`）未动。该全局投影的既有接受沿宿主与原责任链继承，本 C 未重算全库中文投影或重新接受 M2。静读 projection 输入与算法，加上完整 patch 差分和中文表锁，确认本修复未触碰其输入或算法。实际逐项重算的是六退休项加六目标的 12 个 M2／M3 subject：12 个 M2 均不变；六目标 M3 均不变；只有 620／813／1082 的 M3 subject 因三条 ENPR 状态变化而变，完整 before/after 在 `payload-projection-verification.json`。形式投影另按七条完整 FORM 和全表锁核，不将 M3 subject 不变误当成它会消费 FORM 的证明。后继须消费本次新载荷锁，不沿用旧 M3 subject 作为修后接受。

复现过程也保留实际限度：首轮在已通过 termbase／载荷检查之后，因本 C 测试对“两处路径重绑即足够”的诊断假设断言失败；该假设已撤销，未改受审代码。`verification-run.log` 保留失败，修正本 job 未交审测试说明后，以 `--resume` 只执行剩余许可／三行分支／末次锁检查，`verification-resume.log` 为成功退出，未重复已通过的校验。最终证据不将首轮失败伪记成全程一次绿。

本 C 的文学继承、静读和实测范围如上。`runtime-read-locks.json` 的 2956 个路径主要是标准 helper／收据／gate 的传递机械读取及锁核，不能声称逐份新读其文学内容；P 原历史输入中未指定正文也仅核锁。没有调用浏览器或外源，没有使用既有英译，没有读 v 在途稿或修改其输入，没有安装候选、写根 pipeline／正式表／门禁，也没有新翻译。本份限定审查已无未读待办。本文与 `handoff-locks.json` 交付即冻结，本 C 停止；后继为适格 A 审裁本轮锁定 P/C，正式写入仍仅属主任务授权范围。
