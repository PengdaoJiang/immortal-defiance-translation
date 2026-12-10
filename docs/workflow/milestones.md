# 项目里程碑

本项目依赖 M0→M1/M2→M3→M4→M5→M6→M7。M1 与 M2 分别接受后进入 M3；M2 承接 TP 的书内准备及既有条目，M4 为全面翻译提供阶段条件。排程可重叠，各阶段按自身的机器完整性、可读文学判断、独立审理链与锁定证据接受。

M7 已接受，项目处于完工维护。当前授权与成品入口见[维护入口](continuation-20260919.md#当前执行入口)；本页保存阶段合同，原派工与阶段停点见[历史版本](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/78c613ee6c228f747430b4dc8ca287118528a78b/docs/workflow/milestones.md)。

## 定义与运行状态分离

`data/editorial/milestones.json` 保存稳定定义；标准管线根据依赖里程碑、机器报告、Codex 裁定链、阶段标记及锁定文件计算运行状态。日常查询复用输入身份仍有效的已存结果；输入改变时先定位影响，再对正式后继执行适用验证：

- `blocked`：至少一个硬依赖尚未通过；
- `not_started`：硬依赖均已通过，但尚无可计入本阶段的有效工作记录；
- `in_progress`：已有有效记录，但机器退出条件尚未满足；
- `awaiting_acceptance`：机器退出条件已经满足，但 Codex 反审、裁定或锁定证据尚未齐全；
- `accepted`：机器条件、有效三任务裁定链、阶段标记和锁定证据同时成立；
- `stale`：曾经通过，但上游哈希、语义账本或已锁定文件发生漂移。

这些状态描述里程碑。控制工件中的 `not-started`、`in-review`、`approved`、`frozen` 则描述各工件的生命周期。

里程碑按验收条件完成；证据生成和签核时间用于追溯，字数及耗时用于工作量分析。

## 机器 profile 与进度 profile

`machine_profile` 标识版本化验收规则，`progress_profile` 定义事实计数方法；实际计数和接受状态由有效输入与责任链计算。M2 入口启用的历史技术记录见下文。

| Milestone | machine_profile | 机器验收核心 | progress_profile | 事实计数口径 |
| --- | --- | --- | --- | --- |
| M0 | `foundation-integrity-v1` | 基线身份、结构、构建、检索、termbase 与基础账本有效 | `foundation-checks-v1` | 已通过的基础机器检查／全部基础检查 |
| M1 | `zh-alignment-final-v1` | 中文对齐报告有效且 2,093 个范围全部终态 | `alignment-scopes-v1` | `final_scope_count / scope_total` |
| M2 | `zh-nomenclature-external-screening-final-v2` | 全池初筛及去向齐备；未入选池风险查漏；拟采用外源全审并挂接 | `nomenclature-input-dispositions-v2` | 初筛覆盖／全部输入；入选问题结案、拟采用关联审核及正式挂接分别计；不称外源召回率 |
| M3 | `en-naming-n2-n4-final-v1` | 每个 active item 的研究记录、canonical rendering 与 M3 裁定链完成 | `naming-renderings-v1` | 获批 canonical renderings／全部 active items |
| M4 | `pretranslation-release-v1` | 代表样本矩阵、译文对齐、独立反审、试译裁定、风格冻结及总闸门全部有效 | `pilot-matrix-v1` | 已完成裁定的必需样本类别／全部必需类别 |
| M5 | `en-full-draft-final-v1` | 2,079 个正文单元和 23 个元数据项形成完整、非空、可交编辑的初稿 | `draft-source-units-v1` | 状态为 `draft`、`review` 或 `approved` 且覆盖完整的正文单元／2,079；元数据另列 23/23 |
| M6 | `en-bilingual-approval-final-v1` | 全部正文与元数据完成独立 Codex 双语反审和裁定 | `approved-source-units-v1` | `approved` 正文单元／2,079；元数据批准另列 |
| M7 | `local-master-freeze-v1` | 全书总校、最终 QA、可复建母版与校验清单全部通过 | `master-checklist-v1` | 通过的母版冻结检查／全部母版冻结检查 |

`translation-qa.valid` 描述文件结构有效性。阶段接受还核对各自范围：M4 的试译类别覆盖，M5/M6 的正文总数、元数据、状态与非空段落，以及 M7 的全书级报告和母版清单。

2026-10-04 迁移记录见[独立技术反审](../../data/governance/incidents/m2-external-route-20261004.counter-review.md)及[本文准确历史版本](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/78c613ee6c228f747430b4dc8ca287118528a78b/docs/workflow/milestones.md)。旧 profile、N0 报告、复验范围及当时采用记录按其历史身份保留；当前接受依据为现行输入及有效文学责任链。

## M0　基线、治理与工作区基础

### Entry

项目建立并收到用户认可的本地中文基线。

### Exit

- `仙逆.txt` 与其字节级身份一致，构建不会修改原件；
- critical text、13 卷、2,079 个物理单元、稳定段落 ID、检索库和审计报告可从受控输入重建；
- 本地来源结构政策、英语目标语言和 `local-workspace-only` 用途范围已经过 M0 Codex 生产、独立反审与裁定并锁定；
- 既有英文版和外部平台目录仍从所有证据路径中排除。

机器证据来自 `foundation-integrity-v1`；M0 的有效三任务收据链与锁定组共同约束 `local_source_structure_policy_accepted`、`target_language_confirmed`、`intended_use_confirmed`。

## M1　中文全文对齐与校勘

### Entry

M0 通过。

### Exit

- `PT-000001`、13 个卷题和 2,079 个 `SU-*`，共 2,093 个范围，全部绑定当前 critical hash；
- 每个范围终态为 `approved` 或 `unresolvable`，且 producer、counter-reviewer 与 adjudicator 是三个真实、不同的 Codex 任务；
- 所有修复均通过补丁账本重建，所有无法唯一裁定的事项保留来源形态、问题 ID 和理由；
- 活跃未决问题按 `unresolvable` 保留原文和现有章节边界，具备唯一修复证据的问题进入补丁；
- `chinese-alignment-qa` 同时满足 `valid=true` 与 `complete_for_translation=true`；
- `full_text_alignment_completed` 决定及其语义文件锁定无漂移。

M1 的覆盖计数取自中文审查账本的当前终态。

## M2　中文书外联系与文化研究

M2 承接既有条目与已完成 TP 的书内准备，筛选中文书外联系需求，复用有效证据，对选中的问题开展研究。

### Entry

M0 已接受，既有条目与 TP 输入的版本、身份和证据入口已锁定。M1/M2 可并行；受 M1 字形或边界问题影响的形式保持 `source-question` 并互链，结论明确继承相应不确定性。

### Exit

- 每个既有条目、TP 输入及实际新增均有可辩护的首轮去向，独立对象、种子和 owner 可追索。排除项按风险有限查漏，记录范围和盲区；实质身份合并、改义和正面文化断言经过适用的独立审理。
- 必要书外问题已结案或有界处理；每项拟采用结论具备证据、本书义项、翻译价值和限制，经真实生产、独立反审、第三任务裁定后挂回输入。无需引入的关联记录结束理由和检索范围。
- 影响中文释义、文化适用或命名的原文、词界、姓名结构、身份／同指冲突已修复或有据限界，源文问题与 M1 互链。
- M2 的接受依据为中文证据和中文专属投影；英文研究及候选属于 M3。
- 现行版本化路径验证完整输入去向、必要外源、实际独立审理范围和有效链；`nomenclature-qa` 与中文快照对同一实际输入成立。
- `chinese_nomenclature_research_completed` 正式决定及语义文件锁有效无漂移。

后续发现改变中文结论的漏项、错分或 owner 错误，按影响范围回中文层修订并复验。主任务经标准装配单写入，旧 subject、快照与锁链按版本保留；旧 N0 作为历史证据。

## M3　英译命名系统（N2–N4）

M3 使用 TP 书内准备和已接受的 M2 中文结论；具体称名冲突局部返回相应中文阶段，经审理仍存在的歧义随结论保留。覆盖范围为全部 active 对象及其实际用法。

### Entry

M1 与 M2 分别通过。

### Exit

- N2 为已经厘清的中文概念研究专业英语对应、适用义项、文化假设与误读风险，不参考本书既有英译；
- N3 比较规范拼音、专业术语、语义仿译、混合形式和文学性新造，并完成语义、生态位、声音、形态、语域与误联想测试；
- N4 按词族、别名及必要同指，对每个 active item 的全书实际称名用法完成适配回代与独立审理，批准唯一 canonical rendering；同义同用共享论证，语义变化和例外分别处置；
- N2–N4 可逐簇完成并交叉排程；全书接受前须解决跨簇命名冲突，并以源段落位置和剧情揭示上界约束身份关系与解释的使用；
- active item 的复核范围由可读 package／PROJECT 控制声明；机器验证集合覆盖、稳定 ID、输入 hash、subject、链路和 staleness，包的划分与顺序由文学关系决定；
- 深度 A 通常比较多条合格专业来源谱系，B 通常比较两条定名路线，C 留下可靠可复核的依据。研究充分性由实际语义证据及独立审裁判断，不适用的来源或路线逐项说明理由。结构化 `not-applicable-low-risk-local` 的适用级别为 D；所有 verified precedent 明记文化假设、优势与风险；
- 已确认的汉语姓—名结构默认规范拼音、姓在前；小名和非姓—名结构按已经完成的中文研究走文学命名路线；
- 获批结果晋升既有 canonical termbase 的 `entities.tsv`、`terms.tsv`、`aliases.tsv` 与 `term-variants.tsv`，`nomenclature-qa` 满足 `english_naming_complete=true`；
- 完成控制文件声明的全量文学复核后，原子晋升正式 nomenclature／termbase／source 表及当前 package receipts，建立独立 M3 `PROJECT` 三任务链，最后捕获 `data/editorial/m3-english-naming-snapshot.json`；M3 machine gate 要求该快照有效且 `captured`。历史 batch 按其有效范围作为研究输入；
- `english_naming_system_approved` 决定及其语义文件锁定无漂移。

## M4　代表性试译、风格冻结与全面翻译放行

### Entry

M3 通过；因此 M1 与 M2 也已经分别通过。

### M4／TP5 实施合同

1. 在 pilot control 中预先声明代表矩阵、选择理由及工作量分母，覆盖实际语义、声音、命名、结构与上下文风险；复用稿核对当前依赖。重要遗漏以明确理由调整范围。
2. 将 [TP5](../research/translation-preparation/milestones.md#tp5-在既有-m4-内验证实际译效) 配对片段纳入同一矩阵。两组均使用当前已接受的 M3 和相同查证能力，在独立上下文中比较额外 TP 材料的边际效果；先对照中文和匿名译文判断，再解释材料使用与成本。生产者确认准确合成稿，集合按独立 P/C/A 链接受。
3. 处置问题后回读受影响完整样本，形成批准范例、反例及材料取用结论；pilot 与 style-freeze 各自完成合同要求的责任链和锁定。上游新问题保留证据并进入其局部后继，未变判断直接继承。

工作量按已裁／总数、未结问题和所处环节报告。代表性试译和 TP5 结论按实际样本范围解释；全书质量由 M6/M7 的全文审理支持。原阶段样本数量、派工和停点见[历史版本](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/78c613ee6c228f747430b4dc8ca287118528a78b/docs/workflow/milestones.md)。

### Exit

- 试译 control 根据原书实际文学风险声明代表性矩阵，集合档案说明所选类别、语域、声音、命名压力与结构难点如何支撑放行判断；
- 每个样本绑定当前源段落 ID；整组试译由真实 Codex producer → 隔离 counter-reviewer → adjudicator 三任务链审理；
- 试译实际验证 R0–R3 语域、句法节奏、人名称谓、文学造词及注释边界，并留下批准范例与反例；
- 试译验证长篇生产的场景上下文、可回溯研究记忆和局部修订建议；反审独立对照中文核句义、声音、跨段承接和披露范围，改句后回读完整样本；
- `pilot-approval.json`、`style-freeze.json`、风格指南和品味档案锁定无漂移，重开会使依赖译稿进入待复核状态；
- 用途范围仍为有效的 `local-workspace-only`；
- `pretranslation-gate` 的 `ready_for_full_translation=true`。

M4 接受提供 M5 全面翻译的阶段条件，实际执行及对外使用分别按现行授权开展。

## M5　全书完整英文初稿

### Entry

M4 通过。

### Exit

- 2,079 个正文单元均完整、非空、绑定当前 source-unit hash，状态为 `draft`、`review` 或 `approved`；
- 10 个前置文本段落和 13 个卷题构成的 23 个 metadata source items 全部完整，状态为 `draft`、`review` 或 `approved`；
- 每个译文文件都有匹配的状态账本行，没有 `pilot-draft` 或 `stale` 单元；
- 所有源段落均有稳定目标映射，任何有意合并或拆分都保留显式对齐；
- 由当前范围清单派生的全部卷包与一个 metadata 包均完成 M5 producer 文学工件收据；
- 译名与术语只采用已经批准的 canonical 记录；
- `full_draft_accepted` 决定及其证据锁定无漂移。

M5 表示全书初稿完整，可进入 M6 双语编辑。

## M6　全书双语编辑批准

### Entry

全书验收入口为 M5 通过。工作入口可以提前：M4 已通过，且某卷完整初稿及其源文、命名、风格依据已经冻结后，该卷可在其他卷的 M5 生产期进入独立双语反审。卷级审查绑定确切冻结版本，接受前须验证其当前依赖；M6 的全书状态与验收仍受 M5 硬依赖约束。

### Exit

- 2,079 个正文单元和完整 metadata translation 全部为 `approved`；
- 当前范围清单派生的全部卷包与一个 metadata 包分别记录生产、反审与裁定链；单元保留完整源段落覆盖并在需要时提供获批英文章题；
- 不存在 `pilot-draft`、`draft`、`review` 或 `stale` 单元；
- 目标文本问题账本有效，且不存在未解决的 `high` 或 `critical` 问题；
- 全书术语、姓名、语域和跨章叙事连续性完成有记录的 Codex 双语反审与裁定；
- `bilingual_edit_approved` 决定及其证据锁定无漂移。

## M7　全书总校与本地主母版冻结

**2026-11-15 完工存储收尾：**2026-11-14 的接受事实与原冻结字节不变。以下 `build/master/` 描述接受时的生成位置；当前永久交付改在 `translation/en/master/`，三个同名成品以原冻结身份核对，不修改原控制或重新授予接受。日常读取与 `scripts/restore_master.py --check` 使用当前成品位置，缺件恢复也只写该位置。原生成／安装代码及旧路径留作历史验收依据，不作为要求重建施工目录的维护入口。必要证据归位、当前读取验证后，`build/` 必须清空，完成交接不遗留施工缓存或在途副本。

### Entry

M6 通过。

### Exit

- 完成全书尺度的人物声音、意象回环、早中晚期语义发展、术语、标点排版和叙事连续性总校；
- 中文来源、名词研究与译文 QA 全部通过，不存在 stale／未批准目标单元或未关闭的高严重度目标文本 blocker；
- `build/master/immortal-defiance.en.txt`、`build/master/immortal-defiance.bilingual.jsonl` 与 `build/master/manifest.json` 必须由当前获批目标树确定性生成，checksum manifest 必须精确覆盖 `build/master/` 的完整递归文件集合；
- 最终文学与编辑验收已记录，`local_master_accepted` 决定及其证据锁定无漂移。

M7 接受本地主母版；远端交换、公开发布及其他用途分别按用户授权与适用权利范围办理。

## 失效传播

失效传播区分阶段状态与实际补审范围。记录源范围、条目、来源和规则的真实依赖，受影响结论补审，未变成果按原归属继承。全局输入和旧 subject 按原合同验证；依赖局部化先保全历史、说明映射与影响，再经新链接受和验证。快照捕获记录版本，文学阅读范围由实际档案证明。

- M0 的基线、来源政策或目标语言失效，会使全部下游里程碑失效；
- M1 的中文补丁或范围 hash 改变，会使相应 N1 锚点、N2–N4 结论、试译和正式译稿进入待复核，并阻断 M3–M7；
- M2 的中文语义或源流结论改变，会使依赖的英文定名、试译和正式译稿进入待复核；
- M3 的 canonical rendering 或姓名策略改变，会使使用该记录的 M4–M7 译文进入待复核；
- M4 的风格规则或批准样本重开，会使依赖该规则的 M5–M7 译文进入待复核；
- M5 或 M6 的源 hash、上游接受链、阶段快照或审批证据漂移会使该历史里程碑失效；M6/M7 中获准的后续目标文本编辑不会改写已经冻结的上游历史收据；
- M7 只接受当前重新达到全量 `approved`、目标问题账本无未解决高严重度问题、且与母版内容逐字一致的目标树；
- 只有重新通过受影响里程碑及其所有下游验收，才能恢复 `accepted`。

## 阶段快照与计算状态

- M2 冻结 `data/editorial/m2-chinese-nomenclature-snapshot.json` 的中文专属投影：既有条目与 TP 输入、完整初筛去向、实际独立查漏范围、拟采用外源及完整审核、中文形态／源流／姓名依据和种子承接。英文研究与定名保存在 M3；M2 的失效依据为实际中文依据或输入变化，旧 N0 覆盖保留历史身份。
- `data/nomenclature/m2-seed-obligations.tsv` 固定既有输入与 owner 承接责任。M3 owner／alias／variant 晋升与 M2 中文投影分别计量；冻结输入或中文依据实质改变时复验。
- M3 冻结 `data/editorial/m3-english-naming-snapshot.json` 所记录的 M2 输入快照 hash、完整 English projection、active item／batch／rendering／promotion 计数及独立 `PROJECT` 三任务链。任一 N2–N4 状态、来源元数据、逐项 disposition、canonical owner 或 termbase promotion 漂移都会使 M3 快照失效并阻断 M4–M7。
- M4 在 `pilot-approval.json` 保存 control 声明的类别与选段，锁定源段落 ID、源哈希、英文选段及三任务收据链。矩阵按阶段实际范围声明，正式整章文件另有其版本与接受链。
- M5 与 M6 分别使用 snapshot JSON 及 `data/editorial/history/` 下的完整 ZIP 归档冻结历史 target-tree 收据。接受前归档逐文件等于当前译文树，阶段核验从归档计算 translation QA、metadata QA 与目标问题账本。获准下游编辑保留上游历史收据；源文本、上游接受链、归档或审批漂移按合同触发失效。
- M7 的 checksum 清单必须完整覆盖 `build/master/` 的递归文件集合，并至少包含规范英文纯文本、双语对齐 JSONL 和母版 manifest；最终 QA、文学档案、独立反审与裁定另行锁定。

运行状态由流水线计算，词汇为 `not_started`、`in_progress`、`awaiting_acceptance`、`accepted`、`blocked`、`stale`；未启用的空锁显示为 `inactive`。
