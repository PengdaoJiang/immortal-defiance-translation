# E组消费精简独立反审C

**结论：建议主裁采用所附修正版；未合并、未正式accepted。** P提出的六表原字节保留、v2停止旧N0全量validator、撤去“历史义务完成”表述，方向与实际差分均成立。C修正两点：seed统计中的“15种kind”应为“15种字段组合、14种原子kind”；报告保留既有“历史 N0”识别文字，同时明确义务退役、未记完成、不重验。完整可合并四处old/new见[corrected-edits.json](corrected-edits.json)，不回写P锁稿。

本次C真实任务身份只由宿主本次`thread.started`绑定；不填owner或继承环境ID。P真实任务为`01a10436-765f-7fe3-baae-50b84bc870c8`，另从其已完成stdout的首条`thread.started`核对一致。该身份不是本C身份。主任务仍须以第三个不同真实任务身份读取锁定P/C并明确裁定。

**受审版本与边界。** 已完整读取仓库`AGENTS.md`、固定说明及scope，并完整读取指定P的`proposal.md`、`edits.json`。现行入口采用宿主摘文，没有重新读取continuation页及历史。

| 文件 | 受审SHA-256 |
|---|---|
| P `build/cli-construction/legacy-assets-DE-screen-20261004-a/job-02/proposal.md` | `558A2CC8D0B239942289DD623EE7692F4D4BED495BD916580E8EE38251396530` |
| 同job `edits.json` | `911761CA6D014EBAA2D3666BBA51D43B89BB45CB634DE4BA3E00F4C2F4B53991` |
| `scripts/novel_pipeline.py` | `3DB91D5A904DC1CF00655EF8EC4A12D74A75C9B1FDF2D529A1626EB6DC8B0E71` |
| `data/cli-construction/legacy-assets-20261004.instructions.md` | `D0560FFA23ED2B5532AEA0A94A528431B9996464983C0F9D70982019DAB8EBDB` |
| 同目录`legacy-assets-20261004.scope.json` | `32D3E138B7D3A62F6B4E610C6F57B26C7EF7D34341C5724794252F14866B26B0` |

六表输入全部来自scope声明的`build/cli-construction/legacy-assets-20261004-inputs`（07:17:48冻结快照）。必要代码依赖只按上述主线SHA审查；没有读取`resume-m2-inherited-chain-decouple-20261004-c`活稿，不为它的现行或未来内容签字。

**全池声明核查。** 独立重算六路径的字节数、SHA、表头/字段解析、行数、主键唯一性、状态/阶段分布、不同notes数及P使用的注记类目；两份seed同SHA。结果共17,413行出现次数、五份不同内容、整文件去重后17,278行。六表均无拟删改行，原有证据定位、声源、条件、歧义及身份关系注记不受改变。

| 快照内路径 | 行数 | 核查结果与处置 |
|---|---:|---|
| `data/nomenclature/dossiers.tsv` | 4,949 | M2/M3为3,423/1,526；accepted/superseded为1,970/2,979；632种notes。P六类行数全部重算相符。原字节保留。 |
| `data/nomenclature/n0-inventory-coverage.tsv` | 2,093 | 2,093唯一scope；inventoried/no-new-items为1,016/1,077；1,046种notes；类目875/1,218相符。原字节保留为历史。 |
| `data/nomenclature/m2-seed-obligations.tsv` | 135 | 135唯一ID、115表层、100空owner、深度A–D；kind统计见下述纠正。原字节保留。 |
| `build/staging/m2-repair-20260828-candidate/nomenclature/dossiers.tsv` | 8,008 | M2/M3为6,482/1,526；accepted/superseded为3,298/4,710；2,387种notes。P八类行数全部重算相符。原字节保留。 |
| 同候选目录`n0-inventory-coverage.tsv` | 2,093 | 2,093唯一scope；inventoried/no-new-items为1,337/756；2,093种notes；两类1,337/756相符。原字节保留为另一历史版本。 |
| 同候选目录`m2-seed-obligations.tsv` | 135 | 与正式seed同字节，复用同一判断；不计第二份独立文学判断。 |

P完成日志`stdout.jsonl`中第12、32、34、36行对应的已完成命令/输出，确有全表解析、频数、notes模式归类及例项/未分类项输出；第49行记录其交稿前输入与old片段核对。C没有执行日志中的命令文本，而是另写只读重算逻辑。**这些记录支持“全池机械粗筛并统一保留”的真实范围，不证明P逐条理解了每个不同notes的文学内容；本C也没有对17,413行做逐条文学重审。** 本案没有删除、合并或重写不同文学注记，故无需把这种保留处置扩大成文学重审配额。历史行中的accepted字样仍只是该历史版本的状态，不构成当前接受。

seed唯一统计差异：`allowed_kinds`整字段有15种不同组合；按分号拆开只有14种原子类别。P统计程序计的是前者，提案却称15种kind。C纠正采用说明，保留135/115/100等其余数字，不改两张seed表，不生成补owner义务。14种类别及完整各表统计保存在[corrected-edits.json](corrected-edits.json)和[C-corrected-checks.json](C-corrected-checks.json)。

**四处消费差分逐项判断。** P的两个逻辑diff共四处替换，其old片段在3DB91基线各唯一匹配；已逐一审读全部old/new。修正版仅改变P最后一处报告字符串，其余三处代码原样采用。

| old定位（3DB91基线） | 判断及采用效果 |
|---|---|
| `validate_nomenclature` 8683–8691 | 采用P分支。只有`_m2_external_route`为真（schema 2且确切profile）时跳过`validate_n0_inventory_coverage`，返回`valid=None`、`complete=None`、`not_revalidated=True`。空errors/warnings不等于历史验证通过；显式null和未重验标志避免伪造通过。v1在else中保留相同调用参数和错误/警告汇入。 |
| 返回值构造9031 | 采用P `historical_n0={"status":"retained-not-revalidated"}`。不再把旧全量批次诊断作为v2报告中的恢复清单；不写历史表或历史状态。 |
| `nomenclature_markdown` 9097 | 采用P删除不再使用的`history`局部变量。仅位于v2分支。 |
| 同函数9104 | 采用C字符串：“历史 N0 台账保留，本报告不重验；旧2093范围N0复审/恢复义务已退役且未记为完成。” 保留P语义并兼容现有测试对“历史 N0”标识的断言。 |

`inventory_coverage`的后续访问已局部追踪：8773与8832的旧完成条件只作用于v1；v2的snapshot构造/校验使用当前输入数、筛选锁和固定零N0 scope_count；阶段进度、PROJECT预检与捕获路径选择external_screening。v2 Markdown不访问被删除的历史valid/complete字段。v1 Markdown仍得到原完整coverage结构。此次检查未发现当前其他Python消费方依赖v2的旧历史字段。

**实际解除的负担与保留责任。**

1. 旧N0 validator不只数行，还遍历全scope及批次、核历史receipt/产物。v2原来虽不汇入它的errors/warnings，却仍运行并在历史诊断里暴露它们。候选真正撤去该调用，因此不再从这条v2路径产生旧2,093范围重验/恢复诊断；没有把旧义务完成化。历史validator及显式旧N0装配工具仍保留原行为，属于历史/v1工具，不能因此重新派为v2前置工作。默认build仍会生成旧N0空模板；这不是历史行验证、任务派发或v2完成条件，本稿没有把旧工具整体移除说成已完成。
2. 7919处默认seed加载已有`not external_route`，8978附近v2投影移除seed及N0摘要字段；无需再改。显式`required_seed_forms`测试参数的旧行为保留，正式v2调用未用它重新引入135条义务。投影构造仍可能读取N0原字节后移除摘要，不能表述成v2从此完全不读N0文件；这不触发文学重验或补档。
3. M2修复事务7454、M3装配16698附近保留N0字节相等保护。两份冻结历史N0表本来不同，继续分别保留；此保护要求新装配候选不改变当前正式历史账簿，不要求把两份历史表重新文学统一。事务也不允许追加旧N0新批准receipt。
4. M1全文责任独立保留。M2事务7469–7474仍核`validate_chinese_alignment`的valid、complete_for_translation和M0/M1 gate锁，且禁止改写M1收据生命周期。M1阶段行12270附近仍从`chinese_alignment`取得全部scope完成情况，与N0的同为2,093范围无关。此次候选不触碰M1函数或条件，不能用N0退役代替M1通过。
5. 当前完整输入范围和必要正向证据仍必需。`validate_m2_external_screening`保持固定输入锁、实际新增、每输入唯一去向、当前锚及适用关系检查；必需外证仍须supported且挂到正确item、合格来源和有效独立N1链。完整性仍用`external_screening.complete`与`required_external_complete`，不是历史N0返回值。PROJECT仍绑定实际全输入生产、全部正向/身份审核及真实有限负向检查；来源漂移、漏输入、无独立N1、同任务冒充三角色继续阻断。
6. 三任务身份与锁链合同未变：`scripts/pipeline_governance.py`的`validate_receipt_chain`仍检查三种角色、三个不同task_id、review-of及哈希关系；v2 PROJECT仍核锁定P/C/A输出和当前subject。技术通过只证明检查行为，不赋予文学结论接受状态。

**dossier问题不冒报结案。** P明确不改7758起的旧dossier全遍历、7810起的批次链检查。该基线中无关旧active dossier仍可能阻断v2接收，因而不能声称本稿已让全部历史档案退出恢复负担。六张表的统一保留处置可以采用；实际代码可独立合并的范围仅为本稿列明的旧N0调用和报告修正。另案兼容P未在本C范围内，仍须按其确切锁稿独立审裁；本C不复制其实现、不建立新台账、不把其未完成工作记为完成。

**验证及限度。** 只在本job运行[check_candidate.py](check_candidate.py)。它验证输入锁并在内存替换两个候选函数，其他195个顶层函数的AST不变；复用现有测试的夹具和13项针对性测试，加3项候选检查。所有合成文件限于本job，关闭pycache，并以运行时写入检查拒绝job外写入；未编辑或执行主线正式合并。

- P原候选16项中15通过、1失败，仅为新文案不含“历史 N0”的旧断言，记录保留在[P-original-tests.txt](P-original-tests.txt)。
- C修正版16/16通过，0错误、0失败，见[C-corrected-tests.txt](C-corrected-tests.txt)。覆盖v2旧N0/seed调用一经发生即抛错的检测、损坏历史N0不影响当前v2投影、v1完整报告及Markdown与3DB91原函数相等、v2除两项历史诊断字段外报告及snapshot文档一致，以及当前输入/来源/链失败分支、装配与预检、合成事务M1收据保护。
- M1事务测试中的对齐结果是合成mock；它和未变AST证明M1检查未被本差分削弱，不是重新验收真实全书M1。本次没有跑真实仓库重建或正式装配，不声称M2已接受，也不重审TP、原著或文化来源。

复用测试文件SHA为`5255C1CA7DE7EA82F8AD53FC6BE910859E465617D2FDBC44E2C68B892376B377`；所用治理模块SHA为`29B559D8D9FB5022A5B62986FAEA0AF25A8AB0039FE5F4D097386F96D09D14AC`；合成事务中使用的`m2_recovery_successor.py`版本SHA为`3D7CDFCCB8725CE4AB3C9D24EAE6BAC7D4B679BD6513005C2B963B596C1CC136`。这些是技术依赖版本绑定，不是对其全部内容另行签字。

**交审处置。** 建议A对四处修正版代码及统计更正作明确采用裁定；六表一律零行、零字节修改。本C不是正式writer，未改底本、正式表、patch、receipt、gate、P或他人稿。主任务若合并另案导致主线SHA变化，应基于实际交集整合，不能沿用本C冒签未读未来版本。交稿经自查后冻结；本job的`freeze.sha256`锁定审稿、差分及检查记录，此后不改写这些已交审产物。
