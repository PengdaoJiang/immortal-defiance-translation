# 项目里程碑

本项目依赖 M0→M1/M2→M3→M4→M5→M6→M7；M1 与 M2 是相互独立的中文前置阶段，均须分别通过后才进入 M3。M2 承接已完成 TP 的书内准备及既有条目；M4 是全面翻译的放行点。排程可以重叠，文学接受条件不能互相替代。机器完整性、可读文学判断、独立审理链与锁定证据共同决定阶段接受。

当前执行授权见[唯一入口](continuation-20260919.md#当前执行入口)：M6 已接受并按原授权停止。2026-11-14 用户另行授权本机施工主任务从已锁 M6 开始 M7，到本地主母版验收后停止。效率研究仍暂停；不重开已接受阶段，不含发布、上传或推送。

## 定义与运行状态分离

规范定义位于 `data/editorial/milestones.json`。该文件只保存稳定定义，不保存当前状态、完成标记或累计进度。运行状态由标准管线根据依赖里程碑、机器报告、Codex 裁定链、阶段标记及锁定文件确定。日常查询可只读复用准确输入身份仍有效的已存结果；不为回复状态、计数或接续重跑全量验收。输入已变时先定位实际影响，新的正式接受仍执行适用的标准验证，不能以旧报告掩盖漂移：

- `blocked`：至少一个硬依赖尚未通过；
- `not_started`：硬依赖均已通过，但尚无可计入本阶段的有效工作记录；
- `in_progress`：已有有效记录，但机器退出条件尚未满足；
- `awaiting_acceptance`：机器退出条件已经满足，但 Codex 反审、裁定或锁定证据尚未齐全；
- `accepted`：机器条件、有效三任务裁定链、阶段标记和锁定证据同时成立；
- `stale`：曾经通过，但上游哈希、语义账本或已锁定文件发生漂移。

这些是流水线计算的里程碑状态。控制工件内部使用的 `not-started`、`in-review`、`approved`、`frozen` 等词只描述该工件自身生命周期，不能当作里程碑状态。

里程碑不使用 ETA、截止日期或按字数推算的工期。可以记录证据实际生成或签核的时间，但时间不能代替验收条件。

## 机器 profile 与进度 profile

`machine_profile` 是版本化的验收规则 slug；`progress_profile` 只定义如何从事实计数，不在里程碑定义中存放计数值。2026-10-04，M2 新入口已经独立技术核验、受控启用并在正式项目复验；这不等于 M2 文学工作已通过。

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

空译文工作区的 `translation-qa.valid=true` 只表示结构上没有非法文件，不表示 M4、M5、M6 或 M7 达标。M4 必须验证试译类别覆盖；M5、M6 必须验证正文单元总数、元数据覆盖、状态分布与非空段落；M7 必须验证全书级报告和母版校验清单。

2026-10-04 迁移记录：旧 `zh-nomenclature-n0-n1-final-v1`／`nomenclature-inventory-v1` 与旧 N0 报告退出现行施工范围，新路线采用 `zh-external-screening-v2`，旧快照原字节另存。当日复验及36项针对性测试的范围见[独立技术反审](../../data/governance/incidents/m2-external-route-20261004.counter-review.md)与[采用复验记录](../../build/cli-construction/root-m2-route-adoption-20261004-a/adoption-result.json)，不作为今天的施工状态或整库通过声明。当前状态与接续以[唯一执行入口](continuation-20260919.md#当前执行入口)及当前有效验收证据为准。研究输入或证据实质改变后，先核准确差分与依赖，再在正式后继需要时执行标准验收；一般读取、统计或包装兼容排查不先重建全库。缓存展示、旧报告和单个完成标记均不能单独授予新的接受。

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
- 活跃未决问题不能被静默标为 `approved`，也不猜补缺文或重造章节边界；
- `chinese-alignment-qa` 同时满足 `valid=true` 与 `complete_for_translation=true`；
- `full_text_alignment_completed` 决定及其语义文件锁定无漂移。

M1 的计数只承认中文审查账本的当前终态，不把既往若干轮错字替换自动折算为通本覆盖。

## M2　中文书外联系与文化研究

M2 承接既有条目与已完成 TP 的书内准备，筛选需要中文书外联系的输入，复用有效证据，只对选中的问题开展研究。不重做全书 N0 或 TP。

### Entry

M0 已接受；既有条目与 TP 输入的版本、身份和证据入口已锁定。M1/M2 可并行；仍受 M1 字形或边界问题影响的形式保持 `source-question` 并互链，不能提前形成确定源流结论。

### Exit

- 每个既有条目、TP 输入及实际新增均有可辩护的首轮去向，不静默丢失独立对象、既有种子或 owner，不以别名化伪造覆盖。排除项仅作风险及有限查漏，如实记录范围和盲区；实质身份合并、改义和正面文化断言仍须适用的独立审理。
- 必要书外问题已结案或有界处理；每项拟采用结论具备证据、本书义项、翻译价值和限制，经真实生产、独立反审、第三任务裁定后挂回输入。无需引入的关联可以有理由结束，不证明绝无上游。
- 会改变中文释义、文化适用或命名的原文、词界、姓名结构、身份／同指冲突已修复或有据限界，源文问题与 M1 互链；不因无具体影响的余疑恢复 N0 或内部履历追查。
- M2 使用中文证据，接受不依赖 `english-precedents.tsv` 或 `rendering-candidates.tsv` 的内容。
- 现行版本化路径验证完整输入去向、必要外源、实际独立审理范围和有效链；`nomenclature-qa` 与中文快照对同一实际输入成立。
- `chinese_nomenclature_research_completed` 正式决定及语义文件锁有效无漂移；规则改动、机械投影或测试结果本身不能接受 M2。

后续发现会改变中文结论的漏项、错分或 owner 错误，按实际影响局部回中文层并复验受影响接受，不在 M3 静默改写。主任务沿标准受控装配单写入，旧 subject、快照和锁链按版本保留，不倒署、不回写。旧 N0 恢复义务退出当前路线，不等于研究已完成。

## M3　英译命名系统（N2–N4）

M1 与 M2 分别接受后才进入 M3。M3 使用 TP 书内准备和已接受的 M2 中文结论；具体称名冲突可局部退回相应中文阶段。保留经审理仍存在的歧义，不将其改写为确定结论。全部 active 对象和实际用法的覆盖要求见下文。

### Entry

M1 与 M2 分别通过。

### Exit

- N2 为已经厘清的中文概念研究专业英语对应、适用义项、文化假设与误读风险，不参考本书既有英译；
- N3 比较规范拼音、专业术语、语义仿译、混合形式和文学性新造，并完成语义、生态位、声音、形态、语域与误联想测试；
- N4 按词族、别名及必要同指，对每个 active item 的全书实际称名用法完成适配回代与独立审理，批准唯一 canonical rendering；同义同用可共享论证，不以早中晚抽样代替其余用法，不逐次复制案卷或提前翻译全文；
- N2–N4 可逐簇完成并交叉排程；全书接受前须解决跨簇命名冲突，并以源段落位置和剧情揭示上界约束身份关系与解释的使用；
- active item 的复核范围由可读 package／PROJECT 控制显式声明；机器只验证 active item 集合的精确覆盖、稳定 ID、输入 hash、subject、链路和 staleness，不在代码中规定固定包数、每包上限或唯一顺序；
- 深度 A 通常比较多条合格专业来源谱系，B 通常比较两条定名路线，C 留下可靠且可复核的依据；这些是充分性研究建议，不是凑数门槛。某类来源或路线确不适用时，逐项说明理由，由独立反审和裁定判断，不以低风险或来源数量替代语义依据。只有 D 可使用结构化 `not-applicable-low-risk-local`；所有 verified precedent 明记文化假设、优势与风险；
- 已确认的汉语姓—名结构默认规范拼音、姓在前；小名和非姓—名结构按已经完成的中文研究走文学命名路线；
- 获批结果晋升既有 canonical termbase 的 `entities.tsv`、`terms.tsv`、`aliases.tsv` 与 `term-variants.tsv`，`nomenclature-qa` 满足 `english_naming_complete=true`；
- 完成控制文件声明的全量文学复核后，先原子晋升正式 nomenclature／termbase／source 表及当前 package receipts，再建立独立 M3 `PROJECT` producer → counter-reviewer → adjudicator 链，最后捕获 `data/editorial/m3-english-naming-snapshot.json`；M3 machine gate 同时要求该快照有效且 `captured`；历史 batch 可保留为研究输入，但不因文件存在而自动取得现行文学权威；
- `english_naming_system_approved` 决定及其语义文件锁定无漂移。

## M4　代表性试译、风格冻结与全面翻译放行

### Entry

M3 通过；因此 M1 与 M2 也已经分别通过。

### M4／TP5 原阶段实施方式（非当前派工）

该阶段现已完成；以下保留其实施口径。必要局部后继只处理实际变化及依赖，不重开试译矩阵或 TP5 实验；当前任务以唯一执行入口为准。

沿现有 M4 工件完成三个连续环节，不另立里程碑或审批层：

1. 先核对历史七类、49段试译及旧风格材料对当前命名的实际依赖，再在现有 pilot control 中声明本轮有限代表矩阵和选择理由。旧稿可以复用、局部修订，但旧批准不冒作本轮接受，七类与49段也不是永久配额。选择覆盖明确的语义、声音、命名、结构与上下文风险；不能宣称代表样本证明了全书译文质量。
2. 并行试译、按需取证与独立反审；将 [TP5](../research/translation-preparation/milestones.md#tp5-在既有-m4-内验证实际译效) 的配对片段纳入同一矩阵。两组都使用当前已接受的 M3，比较额外取用 TP 材料的边际效果，不撤回已融入 M2／M3 的 TP 结论来伪造“完全无 TP”组。两组正常查证能力相同，使用独立上下文；先对照中文和匿名译文判断，再解释材料使用及成本。试译生产者确认准确合成稿，集合层沿现有独立 P/C/A 链接受，不把并行草稿或机械合成当成文学批准。
3. 处置具体译文问题，回读受影响完整样本，形成批准范例、反例与材料取用结论；按现有 pilot 与 style-freeze 合同分别完成所需独立链和锁定，再进行正式 M4 验收。未变且可信的上游判断直接继承，不重开 M1—M3；真正影响上游结论的阻塞保留证据并请求方向，不以试译名义暗改。

工作量以当前 control 声明的类别和 TP5 对照片段为分母，分别报告已裁／总数、未结问题和所处环节。选择与分母在看结果前写明；只有具体重要遗漏才调整并说明变化，不反复加样追求漂亮结论。沿用模型与并发配置见唯一入口，不按槽位数强行拆文学工件。TP5 结论限于实测范围，不把一次对照写成模型排名、全书收益或已证明省额。

### Exit

- 试译 control 根据原书实际文学风险声明本轮代表性矩阵；集合档案必须解释所选类别、语域、声音、命名压力与结构难点为何足以支撑放行判断，而不是服从预写死的类别或数量；
- 每个样本都绑定当前源段落 ID；整组试译由一个真实 Codex producer → 隔离 counter-reviewer → adjudicator 三任务链审理，不再为每个样本制造重复收据链；
- 试译实际验证 R0–R3 语域、句法节奏、人名称谓、文学造词及注释边界，并留下批准范例与反例；
- 试译同时验证长篇生产所需的场景上下文、可回溯的研究记忆和局部修订建议：反审独立回看中文，检查建议是否误改句义、声音、跨段承接或提前揭露剧情；局部改句后回读完整样本，不能以流畅度或术语命中替代中文核验；
- `pilot-approval.json`、`style-freeze.json`、风格指南和品味档案锁定无漂移，重开会使依赖译稿进入待复核状态；
- 用途范围仍为有效的 `local-workspace-only`；
- `pretranslation-gate` 的 `ready_for_full_translation=true`。

M4 是全面翻译的技术入口。通过 M4 表示具备 M5 本地生产的阶段条件，仍须有相应执行授权；2026-10-22已授权按当前入口并行推进M5与既有局部修订。它不扩大上传、发布、分发、印刷或商业使用权限。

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

达到 M5 表示全书已经完整进入编辑环节，不表示译文已经获批。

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

M7 的产物只是本地主母版。它不构成版权裁定，也不自动授权上传、公开连载、发布、分发、印刷流通或商业使用；任何这类请求都必须重新确认用途范围和所需授权。

## 失效传播

失效传播须区分阶段整体是否仍可接受与实际需要补审的文学范围。新的输入设计优先记录源范围、条目、来源和规则的真实依赖；只有依赖受影响的结论需要重新作文学判断，未变成果以原归属继承。已冻结的全局输入和旧 subject 仍按原合同验证：局部化须先保全历史，说明映射与影响，经新链接受并完成验证后启用，不能仅改文档就取消旧锁。跨阶段快照重新捕获也不能冒称全书重新读过。

- M0 的基线、来源政策或目标语言失效，会使全部下游里程碑失效；
- M1 的中文补丁或范围 hash 改变，会使相应 N1 锚点、N2–N4 结论、试译和正式译稿进入待复核，并阻断 M3–M7；
- M2 的中文语义或源流结论改变，会使依赖的英文定名、试译和正式译稿进入待复核；
- M3 的 canonical rendering 或姓名策略改变，会使使用该记录的 M4–M7 译文进入待复核；
- M4 的风格规则或批准样本重开，会使依赖该规则的 M5–M7 译文进入待复核；
- M5 或 M6 的源 hash、上游接受链、阶段快照或审批证据漂移会使该历史里程碑失效；M6/M7 中获准的后续目标文本编辑不会改写已经冻结的上游历史收据；
- M7 只接受当前重新达到全量 `approved`、目标问题账本无未解决高严重度问题、且与母版内容逐字一致的目标树；
- 只有重新通过受影响里程碑及其所有下游验收，才能恢复 `accepted`。

## 阶段快照与计算状态

- M2 冻结 `data/editorial/m2-chinese-nomenclature-snapshot.json` 所记录的中文专属投影。新版绑定实际既有条目与TP输入、完整初筛去向、实际独立查漏范围、拟采用外源及其完整审核、中文形态／源流／姓名依据及种子承接；不伪称未入选池逐项独立通过。排除拼音、英文候选、英文来源和文学定名字段。合法启动N2–N4不反向抹掉M2；实际中文依据或输入漂移检查失效。旧N0覆盖保留历史，不伪称完整或因无关变化重开M2。
- 既有种子清单 `data/nomenclature/m2-seed-obligations.tsv` 保留输入与 owner 承接责任，不从会被 M3 扩充的 termbase 动态重算，不另派全书召回。合法的 M3 owner／alias／variant 晋升不改变 M2 中文投影；冻结输入或中文依据的实质改变仍须复验。
- M3 冻结 `data/editorial/m3-english-naming-snapshot.json` 所记录的 M2 输入快照 hash、完整 English projection、active item／batch／rendering／promotion 计数及独立 `PROJECT` 三任务链。任一 N2–N4 状态、来源元数据、逐项 disposition、canonical owner 或 termbase promotion 漂移都会使 M3 快照失效并阻断 M4–M7。
- M4 control 声明的试译类别与文本直接作为选段快照保存在 `pilot-approval.json`。它锁定源段落 ID、源哈希、英文选段及对应三任务收据链，不把当前类别数、样本 ID、顺序或段落配额硬编码成永久合同，也不锁定随后会扩写和编辑的正式整章文件。
- M5 与 M6 分别使用 snapshot JSON 及 `data/editorial/history/` 下的完整 ZIP 归档冻结历史 target-tree 收据。接受前，归档必须逐文件等于当前译文树；接受后，流水线仍会从归档重放该阶段的 translation QA、metadata QA 与目标问题账本，而不是相信可手填的 `machine_facts`。下游获准的编辑不改写上游历史收据，但源文本、上游接受链、归档或审批漂移仍会使其失效。
- M7 的 checksum 清单必须完整覆盖 `build/master/` 的递归文件集合，并至少包含规范英文纯文本、双语对齐 JSONL 和母版 manifest；最终 QA、文学档案、独立反审与裁定另行锁定。

运行状态只能由流水线计算，合同中不得手填。状态词汇固定为 `not_started`、`in_progress`、`awaiting_acceptance`、`accepted`、`blocked`、`stale`；未启用的空锁显示为 `inactive`，不显示为已验证。
