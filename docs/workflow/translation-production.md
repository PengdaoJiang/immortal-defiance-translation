# 正式翻译生产与卷级交付

本页记录初版从 M4 试译到 M7 验收的覆盖、责任和交付合同。这里的卷级状态、Codex 任务和收据属于初版生产；今天提出勘误或改译按[贡献指南](../../CONTRIBUTING.md)核读实际改动。

当前译文的全文、对照和清单位于 `translation/en/master/`，阅读入口见[首页](../../README.md)，输入与更新命令见[维护入口](continuation-20260919.md#当前执行入口)。

## 文学范围与独立责任

`data/editorial/translation-volume-plan.tsv` 定义十三卷 `TR-V01`—`TR-V13` 的连续稳定 `SU-*` 集合；metadata／paratext 使用 `TR-META`，工作包登记在 `data/editorial/translation-work-packages.json`。单元 JSON 保存译文、源锚、源哈希和段落覆盖，卷包承载连续文学责任。

初版由 Codex 承担生产、双语反审和裁定，三种角色使用不同任务身份。卷内工作沿连续场景、人物声音和叙事弧组织，可以跨章共读。全体源段落进入翻译及独立双语反审；高风险内容展开反证和译法比较，低风险内容保留简明而完整的判断。

M5 每个卷包及 `TR-META` 有 producer 收据与实质 dossier，全书 M5 由独立 PROJECT P→C→A 验收。M6 每个包及全书 PROJECT 各有完整独立链。收据使用 `RCP-YYYYMMDD-NNNN`，在 `data/governance/task-receipts.tsv` 绑定真实任务；dossier 保存具体语义、声音、连续性、异议和处置。内部场景包组织工作，正式覆盖与交付由卷包确认。

## M4：代表性试译与风格冻结

阶段前提为 M1 中文对齐、M2 中文研究分别 accepted，以及 M3 对全部 active 命名对象和实际称名用法完成 N2–N4、独立双语审裁与 QA。M4 完成规定类别的试译、稳定源段对齐、独立反审、裁定和风格实测，冻结有效指南及相关控制后接受。

试译使用 `pilot-draft`；正式全面翻译以 M4 accepted 和用户执行授权为起点。全阶段验收与局部准入各按其实际依赖判断：局部后继暂扣真正受源文、含义、命名或用法变化影响的内容，未变有效成果继承。

M4 同时验证长篇生产需要的上下文与记忆方式。场景摘要、人物声音札记和名物记忆均可回到中文源位置，说明原段落的披露程度。独立反审对照中文检验材料和修订建议，记录具体改善、驳回理由，并在改后回读完整样本及必要邻接语境。

## 上下文与局部修订

生产输入包括当前场景、必要承接、有效命名与风格依据、有来源的相关记忆和未结问题。研究者可知全书，译文依原文保持身份、化身、道号、术法和动机的揭示顺序。记忆与原文有冲突时回查中文，区分事实、人物认知和推测。

修订说明具体源段、问题及拟改文字。独立反审对照中文检查意义、遗漏、声音和上下文，裁定作出明确处置；改后回读受影响场景及必要跨章用例。补审范围由实际文字和依赖变化决定，未改内容保留原责任与判断。

接续携带准确有效稿、完整相关用法及条件、必要证据指针。TP 条目读至下一同级标题，保留其声源、条件和确定程度。接收者核版本与责任链接；反审／终裁阅读职责内的完整有效链及实际差异。ID、格式和继承准备复用现成工具，作者确认自己的准确输出。新稿及必要附件在冻结交审前归入领域位置，已有锁稿按原字节继承；最终独立核验面向准确交付。

## 卷级状态与覆盖

每卷依次达到 DRAFT、REVIEW、APPROVED。覆盖分母是卷计划的完整 `SU-*` 集合及稳定源段落 ID，状态成立须满足该阶段全部条件。

### DRAFT complete

- 全部计划单元有正式译文文件和匹配台账，实际范围与卷计划一致。
- 全部单元达到 `draft`、`review` 或 `approved`，源版本有效。
- 每个源段落至少由一个非空英文 segment 覆盖，映射 ID 准确、顺序有效、覆盖完整。
- 每个文件绑定当前 `source_critical_sha256`，有适用的英文题名及必要说明；对应 M5 producer 收据锁定完整卷包。
- 新发现的名称、术语或源文疑点已进入负责台账，影响本卷的阻断项已处置。

单个 `draft` 可为局部草稿；DRAFT complete 表示全卷条件均成立。

### REVIEW complete

在 DRAFT 条件持续成立的基础上：

- 全部计划单元达到 `review` 或 `approved`，与当前源文及有效命名、风格依据相容。
- 独立 Codex 双语反审覆盖整卷全部单元、跨章衔接和卷首卷尾。
- 核对语义、人物声音、视角、语域、姓名术语、空间动作、诗性／近文言段落及连续阅读。
- 高严重度问题清零，其他问题有明确处置、责任和可追溯记录。
- 文件结构、段落覆盖、状态、标题、非空英文、对齐顺序及受控命名 QA 通过。

REVIEW complete 记录独立双语审读；最终处置由裁定承担。

### APPROVED

在 REVIEW 条件持续成立的基础上：

- 全部计划单元为 `approved`。
- 对应 `TR-V*` 有真实独立 P→C→A、实质卷级档案及通过的 QA；阻断项清零，其余有界保留有理由和裁定。
- 英文卷题 metadata 已批准，命名、词族、称谓、语域及受控变体使用一致。
- 卷首与前卷卷尾的连续性已复核。

源文、命名或风格发生真实依赖变化时，受影响范围进入后继复核，卷级状态按对应合同更新。

## 覆盖、负载与进度

`expected_units` 和 `expected_paragraphs` 为离散覆盖分母。卷级 rollup 的 `expected_paragraphs` 来自已核卷计划，`covered_paragraphs` 计入当前有效英文 segment 覆盖的唯一源段落。两者相等且映射均有效，段落覆盖成立。

`zh_characters_reference`、英文词数用于负载配置、产能估算和异常诊断；完成百分比展示剩余范围。正式验收逐项核对覆盖、版本、责任与文学条件。

## M5：全书完整英文初稿

M5 以 M4 accepted 为阶段前提，十三卷 DRAFT complete 后按以下全书条件验收：

- 2,079 个正文 source unit 均有完整非空译文，绑定当前源版本，状态为 `draft`、`review` 或 `approved`。
- 120,697 个源段落有完整稳定映射，合并／拆分保留显式对齐。
- 前置文本与十三卷题构成的 23 个 metadata source items 完整，达到上述有效状态。
- 译文文件与台账逐一匹配，十三卷和 `TR-META` 有有效 M5 producer，命名使用已批准记录。
- 全书 PROJECT 独立验收、证据及其准确输入已经记录。

M5 确认全书完整初稿；其后的双语反审与裁定由 M6 的实际链证明。

## M6：全书双语反审与裁定

M6 全书验收以 M5 accepted 为前提。已完成卷稿冻结准确文本、M5 producer 及源文／命名／风格输入后，交独立任务反审。修改以实际差异和新版本链接续；原任务可续作原职责，链内三身份保持独立，M5 历史稿保留原字节。

M6 接受条件：

- 十三卷 APPROVED，2,079 个正文单元及全部 metadata 为 `approved`。
- 各卷反审匹配实际版本和上游依据，全书跨卷连续性完成核验。
- 十三卷及 `TR-META` 各有完整生产、双语反审、裁定链和实质 dossier；源段精确覆盖，适用英文章题已批准。
- 全书术语、姓名、语域、人物声音、跨章及跨卷连续性完成有记录的独立审裁。
- 高严重度问题清零，`data/editorial/translation-issues.tsv` 记录实际处置和真实 canonical `owner_task_id`。
- 全书 PROJECT 接受、QA、收据和论证档案有效，输入输出与所审版本一致。

M6 交付经独立双语审裁的全书译文，M7 继续完成总校和母版验收。

## M7：全书总校与母版

M7 以 M6 accepted 为阶段前提，完成以下交付：

- 全书人物声音、意象回环、早中晚期语义发展、术语、标点排版和叙事连续性总校。
- 当前中文来源、名词研究及译文 QA 通过，目标单元均获准，高严重度问题在问题账本清零。
- 源文本、卷结构、命名、风格、卷级批准和最终 QA 的实际输入与对应版本一致。
- 最终 QA 和文学总校各保留真实独立 P→C→A 及实质论证，母版接受已记录。

收尾时的三种交付文件沿用以下路径：

- `translation/en/master/immortal-defiance.en.txt`
- `translation/en/master/immortal-defiance.bilingual.jsonl`
- `translation/en/master/manifest.json`

[初版校验清单](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/fb82d6346e3c1e7a070d033dc5c0457c670b2907/data/editorial/local-master-checksums.json)记录当时三项成品的字节身份及整树值；其中的 `build/master/` 是当时的路径。以后改译时，更新 `translation/en/master/` 下的成品，不回写历史校验值。

M7 验收事实见[当时的安装记录](../../data/editorial/m7/master/reception/installed-master.json)。作品的授权范围见[首页许可说明](../../README.md#许可--license)。

## 历史交付与版本继承

M5、M6 各自冻结当时的全书事实，记录状态、工作包、问题账本、metadata、全部单元及源文／上游证据。M5 证明完整初稿形成，M6 证明全书完成独立双语反审与裁定，M7 记录总校后的最终母版。各阶段历史稿、真实责任和锁保持原样。

历史快照由 `python -X utf8 scripts/novel_pipeline.py freeze-stage M5`／`freeze-stage M6` 形成确定性归档，阶段 QA 可据此复核。当前日常维护读取领域成品及其必要证据；真实变更按实际影响处理新版本，完整未变判断和原有责任继承。

原生产合同与当时状态可从 [Git 历史](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/ca3890f28d993b638c575f5b15c904951667c596/docs/workflow/translation-production.md) 准确读取。以下日期明确的实测记录保留原文。

## 实际源准备的等价优化（2026-11-06）

从 [Drive 项目适配来源]([private-drive-link]) 的 `676cd0d2 → 8650f916` 补丁中，仅吸收汉字计数和 `apply_patches` 的无持久缓存优化：稀疏原始行锚、保持顺序的全局计数，以及经过真实匹配数核实的命中行定位。定位不确定时回到原逐行处理，保留原错误、补丁日志与全部来源标记；新的 helper 纳入既有搜索代码指纹。没有接入研究包的依赖图、RAM 会话、指针发布器或另一套存储。Drive 文件只是来源，不是运行依赖。

本机以 Git `12bd476be88a87269bfaceef6e89ccd03d453c68` 的两个原函数对照当前实现，完整原始字节、文本、行、统计、记录、补丁日志及 Corpus 直接相等：429 条补丁、126984 条记录、2079 单元、120697 段。一轮顺序实测源准备为 13.296 → 4.363 秒；不是稳定性能分布，也不等于文学审读吞吐提升三倍。18 项算法差分测试（含 1050 组固定种子案例、Unicode 全码点及回退）通过。复现窄测试用 `python -X utf8 -B -m unittest tests.test_apply_patches_equivalence tests.test_source_statistics_equivalence`；可选真实输入分版本对照用 `python -X utf8 -B tests/benchmark_apply_patches.py`，仅在临时目录准备输入、不改变正式数据。M5/M6 原有接受、冻结与独立审裁合同不变。
