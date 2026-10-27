# 六问 M1 机械投影与受控合并准备

2026-10-03。**交付完成：一个隔离候选，四条精确补丁、六项问题终态建议及六条 issue-scope 链接；标准 build 退出 0，全文差分核对通过。此交付未形成正式接受，未改变正式范围状态。**

入口沿宿主摘文；已读根 AGENTS.md，未重读 continuation 或历史。文学责任沿宿主声明的真实 P `01a10160-6fc7-7db3-a970-36daeb05affb`、C `01a10176-c17a-7722-8112-5735c22c6416`、A `01a10187-442e-7c81-8e98-7db776d020b2`。当前任务仅承担机械投影，身份由宿主 `thread.started` 绑定；不以 owner、环境 ID 或上述三任务代签，不改冻结 A 中原来的 null 身份字段。

可消费入口是 [merge-proposal.json](merge-proposal.json)。其中提供正式前值锁、共享候选前值锁、四条正式合同格式 patch、六条 issue、六条 issue-scopes、六个 A 理由指针、精确原新整行与 SHA、实际范围／批次、孙善后继进度文字和全部 25 个标准 build 输出 hash。细部机械证据在 [mechanical-verification.json](mechanical-verification.json)；标准生成日志在 [pipeline-build.stdout.log](pipeline-build.stdout.log) 和 [pipeline-build.stderr.log](pipeline-build.stderr.log)。

源根为 `.`。六问 A MD 锁为 `D0EB43D861C9E4CFBACAF6C8B37DB9BA9913AB9B646427E656A1649A2AACB74E`；A 差分锁为 `C8D5B887422FEAE5C1B591C9A62BD77759F10CC82F7F65CBBDF8F8B3986B678B`。两份全读；P/C 被引组件及四份文件 hash 均核对。共享 `build/staging/m1-source-merge-20261003-a` 的 candidate-inputs 和 source-projection-check 先核后用，未运行其非幂等 prepare_inputs.py。受修 pipeline 实核并继承 `95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27`，没有改 pipeline。

| 问 | baseline 行／锚 | 候选处置与 ID |
| --- | --- | --- |
| 1 | 62704／SU-000997-P0013 | 空虚子→虚空子；PATCH-M1-R1-SIX-L62704；ISSUE-M1-R1-SIX-Q01 |
| 2 | 62780／SU-000998-P0027 | 采用 C 的赵姓紫袍男子→孙姓紫袍男子；PATCH-M1-R1-SIX-L62780；ISSUE-M1-R1-SIX-Q02 |
| 3 | 63312／SU-001006-P0037 | 火中取粟→火中取栗；PATCH-M1-R1-SIX-L63312；ISSUE-M1-R1-SIX-Q03 |
| 4 | 63275／SU-001006#heading | 第1020章 青霜？全保，无 patch；ISSUE-M1-R1-SIX-Q04 |
| 5 | 63397／SU-001008-P0006 | 此界功效不祥全保，无 patch；ISSUE-M1-R1-SIX-Q05 |
| 6 | 63550／SU-001009-P0038 | 从气馁→从其内；PATCH-M1-R1-SIX-L63550；ISSUE-M1-R1-SIX-Q06 |

ID 已与正式及继承候选核对，无冲突。四条均为 source_line 限定的 replace_text、expected_occurrences=1；断言不变 baseline SHA、完整原行 SHA 和精确新行 SHA，无相交既有锚补丁，无任何既有全局 expected 在原行／新行命中。按正式合同，baseline 锁位于 patch ledger 根，完整行锁位于 proposal 的 decisions，不把合同不允许的字段塞入 patch 记录。

候选位于 [candidate](candidate)。原 370 条 patch 记录与继承 25 条逐字段全保，共 399 条，其中标准生成可应用 387 条。issues 和 issue-scopes 保持共享文件的完整字节前缀，仅追加六行；前 13 条候选 issue 及全部既有行保持。四条候选 patch／四条修复 issue 的 approved 是隔离候选的应用／处置标志；两条留疑 issue 用 accepted 和 unresolved-source-condition 表达已裁保留，不伪作新研究待办。zh-review、registry、gate 及所有复制的其他输入均未改。

必须保留的 A 限定随理由与消费文字投影：第2项驳回的是 P 当前留疑结论，冻结 P 的旧赵字、current_evidence、subject 及旧分歧照存；C 的997光柱定位补正由 A 承担。第3项保王林自取元力，147P17栗字来自 PATCH-GLOBAL-0052 的 critical，不作为底本栗字见证，周边“极为苦难”不改。第4项不认证题头正确或作者意图，不添青霜化身／青霖异名。第5项“不详”为较强拟校方向，杀夺只是取得经过传闻，不证功效有害；推测、典籍、传闻各守声源，不释成确定未知。第6项承认“器内”语法可能而具体回指支持较弱，保瓶／火山比拟，不造真实火山或全局替换合法气馁。

全文核对使用标准生成的 manifest 和 critical，未旁路生成小说文字。相对共享 25 修复版，仅以上四段改变，120,693 段全字段相同；相对正式现行版共 29 段改变，120,668 段全字段相同。所有 120,697 段的 ID、顺序、source_line、diplomatic 原文和锚 SHA 均保持；两项留疑没有源字变化。2,079 SU 的题头、边界、卷归属、源锚与段数均保持；13 卷题、10 卷前段以及 metadata-source 逐字节保持。结构、拓扑签名不变，搜索索引有效，182 批分区也与正式／共享版一致。

候选 critical SHA：`35F024FBF4BE06768A0AB8982E62BD2B9B78265DDE7B99D95F74680E78EB4B99`。

| 候选输入 | SHA256 |
| --- | --- |
| patches.json | 6F5A9CF3A831212BEE590684309E9520D91F63397A1C73B7B7A58A03A329A197 |
| issues.tsv | 1EF643D44DB29D2C8A85AEDA15424F3983C367CA5664D2BF31EBB2FA578549E9 |
| issue-scopes.tsv | 524F13D318EFDB588BCAB0AE10D151E8F9585A3DE544D00B7CCE075159CC0A4F |

六问直接作用五个 scope：997、998、1006、1008、1009；正文修复作用四个 scope，1008没有源字变化。直接问题、源变更以及相邻输入均落在 **M1-V08-11、M1-V08-12**。连同原25修复，29段实际涉及22个 SU、11个批次，全集在 proposal 的 impact 中列出。上述局部影响不豁免现合同：三份全局锁台账变化使全部182包的输入 manifest 改变，后续依赖／收据迁移由主任务另做。本份不绑定实际收据，不裁完整 SU 或整批，不做恢复器分支。

**标准生成成功不等于阶段 QA 通过。** 报告仍为 M0 stale、M1 stale，M2及后继 blocked。历史术语表仍报夜无忧在 SU-000899 无现行首见；这是继承25修复已有问题。M0链报告 producer subject 不匹配，属任务声明的独立兼容核查，本份未处理。新增保留问题使未改的旧 zh-review 中 SU-001006、SU-001008 approved 与 active unresolved issue 冲突，两条明确错误已实见；proposal 只建议其未来按 unresolvable 路由，另外三个修复 scope 按 repaired 路由，不能直接覆盖完整范围终审。本份保留全部报告，未调 gate 或锁稿使之通过。

孙善进度已核对五N1冻结 A 的 R-FIVE-02 和 producer 的原 notes／四条 wording_limits。正式 patch、对应链与正式 critical 尚未落实，**当前新后继的 notes 和措辞适用段都应表达**：

> 六问M1第三裁已采纳本锚赵→孙，待受控补丁落实，现行原字仍赵。隔离候选已生成并通过四段精确差分核对；正式补丁及相应链尚未落实，正式定本仍为赵字。

保留原 notes 的姓名结构、读音、首锚、非长老团成员限制；原四条 wording_limits 逐字保持，再写以上实际进度限制，旧 R-FIVE-02 原句留在冻结历史，不回写。**正式受控补丁及相应链落实、正式 critical 重建后**，两处进度表达才使用 A 给定的后文：

> SU-000998-P0027底本赵字已依六问M1独立审裁局部校为孙；仅此锚有效称形接孙善，原形及旧留疑照存，其他同形用例未由此裁定。

没有写正式 M2，也没有因为候选生成便置正式 clean；原赵形不登记为稳定别名或新人物。proposal 中保留原 notes 与四条限制的前值 hash，并分别给出实施前、实施后文字。

复现工具是 [project_six_questions.py](project_six_questions.py)，通过 apply_patch 新增。在本 job 的一个全新子目录运行 `python -B project_six_questions.py --output-dir <fresh-subdir>`；脚本拒绝已有候选和已有交付文件。它只复制一个输入根，不复制共享 build 输出或多个历史构建根；不变源和 manifest 可复现，报告／latest／sqlite 含生成时间与输入位置，其 hash 锁定本次实际输出。合并者应先核 proposal 前值锁，再将四 patch／六 issue／六 scope 行追加到承接25修复的受控输入，保留所有前序记录，按现合同另办依赖迁移及正式链；不能将本候选三表直接整表覆盖正式表。

本次所有写入均在当前 job；正式前值锁、共享全输入 hash、冻结 P/C/A、formal build 及所有候选非变更输入在完成时复核不变。交付冻结后停止，无派生、无外部小说／英译、无新文学裁定、无正式合并，不进入 M3/M4/TP5 或翻译。
