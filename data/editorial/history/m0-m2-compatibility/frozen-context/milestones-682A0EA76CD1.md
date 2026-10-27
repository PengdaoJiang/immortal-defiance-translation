# 项目里程碑

本项目采用八个证据驱动的里程碑。全书验收的唯一规范依赖图为：

```text
M0 ──┬──> M1 ──┐
     │          ├──> M3 ──> M4 ──> M5 ──> M6 ──> M7
     └──> M2 ──┘
```

M1“中文全文对齐与校勘”和 M2“中文名词全量盘点与溯源”是两道独立的中文前置闸门。它们都从 M0 出发，可以并行组织工作，但必须分别完整验收；任何一方都不能替另一方补齐。只有二者均通过，才可进入 M3 的英语语境。M4 是正式全面翻译的放行点：M4 通过前只能制作其定义内的代表性试译，不得启动 M5 的全书生产。

工作排程可以重叠，验收条件不能互相替代。M1 与 M2 可共用完整中文阅读与检索材料，分别保存校勘和名物判断；M3 按人物关系、词族或概念系统逐簇完成 N2 → N3 → N4；M4 通过后，一个已冻结的完整卷稿可在其他卷仍起草时进入 M6 双语反审。M6 的全书接受仍以 M5 全书通过为硬依赖，提前进行的卷级工作不使 M6 提前通过，也不绕过现行状态验证。

文学工作单元按场景与语义关系组织，稳定范围与 item 集负责精确覆盖。风险只调节研究、反证及回读深度，不减少全文覆盖、逐项判断或独立反审。阶段进度须分别说明有效文学成果、反审／裁定闭合与机械装配，不能用生成包数或更新哈希宣称文学复核完成。

2026-10-03 用户恢复施工至 M3 完成，按[当前执行入口](continuation-20260919.md#当前执行入口)继承已完成 TP3/TP4，逐条保义交接；不重跑八案、不将用途演练充作全文覆盖，也不默认增加第二遍全书筛选。M1/M2 各自收口后才能进入 M3；本次授权不包括 M4/TP5。

机器完整性验证、Codex 三任务责任链与文件锁定缺一不可。机器报告只证明覆盖、格式、哈希和关系约束；producer 的论证档案、counter-reviewer 的独立反审与 adjudicator 的裁定共同承载语义、文学性和责任；artifact lock 证明这些证据没有在接受后漂移。单纯创建文件、写入布尔值或获得一个没有内容覆盖的 `valid` 结果，都不构成里程碑通过。

## 定义与运行状态分离

规范定义位于 `data/editorial/milestones.json`。该文件只保存稳定定义，不保存当前状态、完成标记或累计进度。运行状态必须从依赖里程碑、机器报告、Codex 裁定链、阶段标记及其锁定文件实时计算：

- `blocked`：至少一个硬依赖尚未通过；
- `not_started`：硬依赖均已通过，但尚无可计入本阶段的有效工作记录；
- `in_progress`：已有有效记录，但机器退出条件尚未满足；
- `awaiting_acceptance`：机器退出条件已经满足，但 Codex 反审、裁定或锁定证据尚未齐全；
- `accepted`：机器条件、有效三任务裁定链、阶段标记和锁定证据同时成立；
- `stale`：曾经通过，但上游哈希、语义账本或已锁定文件发生漂移。

这些是流水线计算的里程碑状态。控制工件内部使用的 `not-started`、`in-review`、`approved`、`frozen` 等词只描述该工件自身生命周期，不能当作里程碑状态。

里程碑不使用 ETA、截止日期或按字数推算的工期。可以记录证据实际生成或签核的时间，但时间不能代替验收条件。

## 机器 profile 与进度 profile

`machine_profile` 是固定的验收规则 slug；`progress_profile` 只定义如何从事实计数，不在里程碑定义中存放计数值。

| Milestone | machine_profile | 机器验收核心 | progress_profile | 事实计数口径 |
| --- | --- | --- | --- | --- |
| M0 | `foundation-integrity-v1` | 基线身份、结构、构建、检索、termbase 与基础账本有效 | `foundation-checks-v1` | 已通过的基础机器检查／全部基础检查 |
| M1 | `zh-alignment-final-v1` | 中文对齐报告有效且 2,093 个范围全部终态 | `alignment-scopes-v1` | `final_scope_count / scope_total` |
| M2 | `zh-nomenclature-n0-n1-final-v1` | N0 覆盖、中文账本结构与每项 M2 论证／反审／裁定链齐全 | `nomenclature-inventory-v1` | 已完成终态盘点的全文范围／2,093；active items 与最低召回义务另列为完整性事实 |
| M3 | `en-naming-n2-n4-final-v1` | 每个 active item 的研究记录、canonical rendering 与 M3 裁定链完成 | `naming-renderings-v1` | 获批 canonical renderings／全部 active items |
| M4 | `pretranslation-release-v1` | 代表样本矩阵、译文对齐、独立反审、试译裁定、风格冻结及总闸门全部有效 | `pilot-matrix-v1` | 已完成裁定的必需样本类别／全部必需类别 |
| M5 | `en-full-draft-final-v1` | 2,079 个正文单元和 23 个元数据项形成完整、非空、可交编辑的初稿 | `draft-source-units-v1` | 状态为 `draft`、`review` 或 `approved` 且覆盖完整的正文单元／2,079；元数据另列 23/23 |
| M6 | `en-bilingual-approval-final-v1` | 全部正文与元数据完成独立 Codex 双语反审和裁定 | `approved-source-units-v1` | `approved` 正文单元／2,079；元数据批准另列 |
| M7 | `local-master-freeze-v1` | 全书总校、最终 QA、可复建母版与校验清单全部通过 | `master-checklist-v1` | 通过的母版冻结检查／全部母版冻结检查 |

空译文工作区的 `translation-qa.valid=true` 只表示结构上没有非法文件，不表示 M4、M5、M6 或 M7 达标。M4 必须验证试译类别覆盖；M5、M6 必须验证正文单元总数、元数据覆盖、状态分布与非空段落；M7 必须验证全书级报告和母版校验清单。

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

## M2　中文名词全量盘点与溯源（N0–N1）

2026-10-03 起，N1 的默认主线是书外中文来源查证：继承适用的已核 TP 与旧中文结论，只在具体问题会改变中文释义、文化判断或后续命名时局部内查，不再设置常态化书内排疑阶段。完整人物／器物史、剧情机制与动机等无此影响的余疑从前序欠账及完成条件退出，保留历史而不标为已解决；不新建清退流程。M1 原文责任、N0 全文盘点及全部应研究对象的独立审理不缩减，可信旧成果直接继承，TP 的 427 条不充当名物全集。

### Entry

M0 通过。M2 与 M1 是独立闸门，可以并行工作；若表层形式仍受 M1 的字形或边界问题影响，只能保持 `source-question` 并互链，不能提前形成确定源流结论。

### Exit

- N0 对全部 2,093 范围完成名物全量盘点、必要词义／同指消歧、原文锚定及独立审理，涵盖人名、小名、别名、称号、地名、组织、境界、功法、神通、法宝、材料、制度、度量、典故和文化／诗性名词；可信旧成果继承，真实缺口补读，不以代表章或关键词命中代替范围核读，不要求人物、器物或剧情全履历；
- N1 以供英译定名参考的中文上游与文化意义为中心，结合必要本书用法、构词和姓名结构形成可读论证；A–D 只是风险路由，虚构或透明不自动免查文化背景，也不强求每词最早出处或作者直接借用史；有据的有限结案仍由既有独立审裁判断；
- 全部已知最低召回义务得到覆盖，且不以别名、表层变体或 `deprecated` 行伪造独立对象覆盖；
- 疑似错字和结构问题与 M1 互链，不以英文候选掩盖中文问题；
- 本阶段的验收不依赖 `english-precedents.tsv` 或 `rendering-candidates.tsv`；
- `nomenclature-qa` 满足 `valid=true`、`inventory_frozen=true`、`chinese_research_complete=true`；
- `chinese_nomenclature_research_completed` 决定及其语义文件锁定无漂移。

若后续中文全文审计证明已捕获投影存在漏项、错分或 owner 归属错误，M2 必须重开，不能在 M3 英文层静默补齐。`m2-repair-assemble` 只接受完整中文候选、append-only 来源表和完整 receipt registry 投影：旧链仅能整链转为同一 `stale`／`superseded` 生命周期状态，所有 provenance 字段与历史档案保持不变；旧 claim／name／dossier 行只作受控 supersede，替代内容使用新稳定 ID 和新的三项收据。事务先按 hash 归档旧 M2 快照，再把中文表、来源表、N0 覆盖、registry、当前 M2 `PROJECT` 快照与 gate 锁一起替换；机器复验通过后 M2 才重新接受。

## M3　英译命名系统（N2–N4）

M2 的职责收敛见[名词考据工作流](nomenclature-research.md)：只为内部故事完整而遗留的追查，不作为 M3 的前置欠账，也不迁成 M3 必做任务。N4 遇到具体称名冲突才将受影响的中文问题局部退回，不因一般性内部余疑重启关系调查；原作歧义和经审理仍不能唯一解决的源疑可以明确继承。必要的中文词义、文化来源、姓名结构及真实源疑仍按 M1／M2 原有规则处理。本次不改变机器 profile、覆盖范围或阶段依赖，不以范围清退宣告 M2 通过。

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

### Exit

- 试译 control 根据原书实际文学风险声明本轮代表性矩阵；集合档案必须解释所选类别、语域、声音、命名压力与结构难点为何足以支撑放行判断，而不是服从预写死的类别或数量；
- 每个样本都绑定当前源段落 ID；整组试译由一个真实 Codex producer → 隔离 counter-reviewer → adjudicator 三任务链审理，不再为每个样本制造重复收据链；
- 试译实际验证 R0–R3 语域、句法节奏、人名称谓、文学造词及注释边界，并留下批准范例与反例；
- 试译同时验证长篇生产所需的场景上下文、可回溯的研究记忆和局部修订建议：反审独立回看中文，检查建议是否误改句义、声音、跨段承接或提前揭露剧情；局部改句后回读完整样本，不能以流畅度或术语命中替代中文核验；
- `pilot-approval.json`、`style-freeze.json`、风格指南和品味档案锁定无漂移，重开会使依赖译稿进入待复核状态；
- 用途范围仍为有效的 `local-workspace-only`；
- `pretranslation-gate` 的 `ready_for_full_translation=true`。

M4 是全面翻译的正式入口。通过 M4 只放行 M5 的本地翻译生产，不扩大上传、发布、分发、印刷或商业使用权限。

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

- M2 冻结 `data/editorial/m2-chinese-nomenclature-snapshot.json` 所记录的中文专属投影。投影覆盖 N0 盘点、中文形态、源流证据、姓名中文结构及种子义务，但明确排除拼音、英文候选、英文来源和文学定名字段。因此，合法启动 N2–N4 不会反向抹掉 M2；任何中文语义字段、中文来源或 N0 覆盖变化仍会使 M2 失效。
- M2 的最低召回清单另冻结为 `data/nomenclature/m2-seed-obligations.tsv`，不再从会被 M3 扩充的 termbase 动态重算。合法的 M3 owner／alias／variant 晋升不会改变 M2 投影；修改冻结清单、中文项或 N0 账本仍会使 M2 失效。
- M3 冻结 `data/editorial/m3-english-naming-snapshot.json` 所记录的 M2 输入快照 hash、完整 English projection、active item／batch／rendering／promotion 计数及独立 `PROJECT` 三任务链。任一 N2–N4 状态、来源元数据、逐项 disposition、canonical owner 或 termbase promotion 漂移都会使 M3 快照失效并阻断 M4–M7。
- M4 control 声明的试译类别与文本直接作为选段快照保存在 `pilot-approval.json`。它锁定源段落 ID、源哈希、英文选段及对应三任务收据链，不把当前类别数、样本 ID、顺序或段落配额硬编码成永久合同，也不锁定随后会扩写和编辑的正式整章文件。
- M5 与 M6 分别使用 snapshot JSON 及 `build/stage-snapshots/` 下的完整 ZIP 归档冻结历史 target-tree 收据。接受前，归档必须逐文件等于当前译文树；接受后，流水线仍会从归档重放该阶段的 translation QA、metadata QA 与目标问题账本，而不是相信可手填的 `machine_facts`。下游获准的编辑不改写上游历史收据，但源文本、上游接受链、归档或审批漂移仍会使其失效。
- M7 的 checksum 清单必须完整覆盖 `build/master/` 的递归文件集合，并至少包含规范英文纯文本、双语对齐 JSONL 和母版 manifest；最终 QA、文学档案、独立反审与裁定另行锁定。

运行状态只能由流水线计算，合同中不得手填。状态词汇固定为 `not_started`、`in_progress`、`awaiting_acceptance`、`accepted`、`blocked`、`stale`；未启用的空锁显示为 `inactive`，不显示为已验证。
