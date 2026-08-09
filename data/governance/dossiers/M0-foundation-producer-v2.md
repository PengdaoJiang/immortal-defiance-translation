# M0 基础与 Codex-only 治理生产档案（v2）

## 任务身份

dossier_id: DOS-M0-FOUNDATION-PRODUCER-V2-20260809
artifact_class: foundation-production
role: producer
task_id: /root/codex_governance
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
producer_status: completed
produced_at: 2026-08-09T10:01:38Z
supersedes_as_production: none

subject_sha256: ECC10E039F1D3603C97DB156AB67415D35C4A39C35052347F74350F3732307D9

本文件是一次全新的 M0 producer 输出。它不改写、不继承也不冒充 `M0-foundation-migration.md`：后者仍是历史迁移观察，不是生产收据。本任务实际读取当前受控输入、新治理契约、当前流水线与完整构建证据，形成可供另一个真实 Codex 任务反审的独立成果。

本文件自身仍不是完整验收链。producer 收据必须在本文件落盘后按其实际字节哈希登记；counter-reviewer 必须审查这份新输出，而不能把旧迁移反审事后接到新 producer 上；最终 adjudicator 还必须由第三个不同 task ID 承担。

## 判断范围

本次 M0 生产判断覆盖：

1. 不可变中文 diplomatic 基线的身份与来源边界；
2. 补丁层到 critical text 的可重建关系；
3. 卷、物理正文单元、正文段落、前置文本段落与稳定结构 signature；
4. SQLite 检索库的可重建性及其“派生索引、非文学真值”定位；
5. 源语言、英语目标语言、本地工作区用途以及既有英译／外部平台目录的排除；
6. Codex-only 责任边界、三任务收据链与 M0 subject 载荷绑定；
7. M0 当前机器条件、尚未完成的治理条件及其阻断效果。

本判断不宣称 M1 中文全文对齐、M2 中文名词盘点与溯源、英文定名、试译、正式翻译或母版已经完成，也不扩大任何发布、上传、分发、印刷或商业使用权限。

## 生产结论

M0 的确定性基础已经建立：底本身份、补丁重建、结构、检索、目标语言、用途边界与来源排除均有当前受控证据；Codex-only 治理规则和 subject binding 也已经进入流水线验证。旧反审所指出的“旧布尔值能够自行把 M0 判为 accepted”已经被消除：当前 M0 必须另有一条有效的 `M0`／`PROJECT` producer → counter-reviewer → adjudicator 收据链，空链会形成明确 blocker。

本 producer 因此提交的判断是：**基础载荷可进入独立反审，但 M0 尚不能接受。** 在本档案的真实 producer 收据、全新 counter-review 收据和全新 adjudication 收据形成并通过当前构建验证之前，任何旧布尔决定、旧 artifact lock、迁移观察或机器计数都不能替代 Codex 文学治理验收。

## 机器事实与证据

### 1. 底本、补丁与 critical text

- `仙逆.txt` 当前为 20,375,366 bytes，SHA-256 为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，与 `project.json` 及 `data/source/baseline.json` 的受控身份一致。
- 基线是唯一正文权威；`source-cleaning-log.md` 仅作来源链证据，桌面同源文件仍为只读 provenance，均不得自动回填正文。
- `data/editorial/patches.json` 当前含 200 条受控补丁记录；完整构建所得 critical SHA-256 为 `7B406755CFFC0900A98660E637EE212B0749C7D23CA9F752CC7F6D072580BD14`。
- 中文修订只允许经精确锚点和预期计数进入补丁层，构建不改写 `仙逆.txt`。无法由本地内部证据唯一裁定的内容必须保留来源形态并进入问题／校勘档案，不能猜补缺文或章节边界。

### 2. 结构与稳定身份

- 当前完整构建得到 13 卷、2,079 个物理正文单元、120,697 个正文段落和 10 个前置文本段落。
- 结构 signature 为 `AC7A68BCCC599EF330950E7AF3533C5B70D6F39E1FDF1CA20172876E0C0396CA`。
- 物理单元 `SU-*` 和段落 `SU-*-P*` 是稳定身份；显示章号不是主键。两个本地范围标题与六组重号保持为本地来源事实，不以数字推测拆分、补写或重编号。
- `doctor` 对 baseline manifest、实际 baseline、200 条补丁、termbase、中文对齐账本、名词账本、里程碑控制、目标问题账本、SQLite FTS5 和 Python 运行时均报告 `[OK]`。这证明结构完整性，不替代文学验收。

### 3. 新构建证据

旧 counter-review 观察的是 `2026-08-08` 生成、输入指纹已经漂移的构建。本轮治理实现和测试冻结后，已用新流水线执行 producer 登记前的完整重建，并复核下列机器行为：

- producer pre-receipt build generated_at：`2026-08-09T10:01:12.842883+00:00`；
- producer pre-receipt input fingerprint：`962D227D36010B33CC0AB1B9BD8BDFC325A58EB565042DEBB387787FC2D2961C`；
- producer pre-receipt source audit SHA-256：`DFF3EC342AC37CDFCA1BF2820321A338CB23C5CD53BA6EE19F7D8102B22C7ED8`；
- source、critical、结构和检索计数与本档案前述事实一致；
- receipt registry 结构校验为 valid；在尚无登记收据时，receipt count 为 0，`M0/PROJECT` accepted chain 为 false；
- 构建重算的 M0 subject digest 与本档案独立声明的 digest 一致。

`build/` 是派生层，时间戳与报告文件哈希不是永久事实。上列坐标明确属于 producer 登记前的验证构建；producer 收据进入登记簿会改变受控输入指纹，因此该收据以及后续反审／裁定每次写入后都必须重新构建。验收只承认裁定链登记后的 `build_is_fresh=true` 且 subject digest 仍匹配。本段证明已针对旧反审 F2 执行新构建，不把自引用的“最终 fingerprint”嵌进受该 fingerprint 覆盖的 dossier，也不授权沿用已漂移报告。

### 4. SQLite 仅为派生检索索引

以只读方式检查新构建的 `build/corpus.sqlite3`：

- `volumes`：13 行；
- `source_units`：2,079 行；
- `paragraphs`：120,697 行；
- `search_documents`：122,799 行；
- `search_fts`：122,799 行；
- metadata 同时记录 current source hash、critical hash、输入指纹、生成时间与上述计数。

SQLite 的职责是为 Codex 提供精确定位、全文召回、上下文窗、卷章过滤、频次与共现查询。它位于 `build/`，可由受控输入删除后重建；它不承载唯一的校勘裁定、名词源流、文学解释、译名决定或验收状态，也不得反向覆盖 critical text 或可读 dossier。频次与检索命中只能构成研究线索，不能自动改字、定名或翻译。

### 5. 语言、用途与来源排除

- `project.json` 确认 `source_language = zh-Hans`、`target_language = en`；书名英文仍待中文溯源及英文定名阶段处理。
- `data/editorial/use-scope.json` 确认 `local-workspace-only`，并明确未授权外部分发、发布或商业使用。
- `docs/editorial/source-policy.md`、`AGENTS.md` 与项目决策账本共同排除既有英文版及外部平台目录：不得将其用于正文、元数据、章目结构、名词先例、翻译记忆或权利证据。
- 当前中文校勘默认只使用本地底本的全文内部证据；只有用户明确提供新的本地中文见证本时，才扩展中文见证范围。

## M0 subject 载荷绑定

流水线现在从实际 M0 基础载荷确定性生成本档案上方声明的 subject digest。其规范投影包括：

- source SHA-256 与 critical SHA-256；
- 卷数、正文单元数、正文段落数、前置段落数和结构 signature；
- 源语言与目标语言；
- `data/editorial/use-scope.json` 的完整语义内容；
- `docs/editorial/source-policy.md`、`docs/editorial/codex-governance.md`、`data/governance/schema.md`、`data/editorial/milestones.json` 和 `data/editorial/translation-volume-plan.tsv` 的当前字节哈希。

receipt ID、dossier path 与生命周期时间戳不进入该投影，以避免循环哈希；真正的 producer 收据则另行锁定本 dossier 自身的 `output_sha256`。因此，基础载荷或治理契约变化会使 subject 不匹配，producer 论证文字变化会使 output hash 不匹配，两类漂移均不能沿用旧链。

当前 subject 证据文件的关键哈希为：

| Evidence | SHA-256 |
| --- | --- |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `313115BC9874363C379B6B91CCD674E1BD30201010C63FDFA8801CB858AD6C68` |
| `data/governance/schema.md` | `1EE78EBC66BC748A6ADD0088B97E3FC4A7276B18C1338A7144D6428CF0FEC359` |
| `data/editorial/milestones.json` | `5D64AF1D1D7B4E9B4150C4437DDDA3103B2F0AD1062526767B5FAD5623E25BAD` |
| `data/editorial/translation-volume-plan.tsv` | `531B9BD303491B171166321F2C9D01601065E217B7906EF136368F0D112DBE05` |

## 旧 counter-review F1–F3 的逐项回应

### F1 — 缺少合法 producer

本文件正是针对当前 M0 基础载荷重新执行的真实 producer 工作，task ID 为 `/root/codex_governance`，输出路径与迁移观察不同。它没有把迁移档案倒填为生产成果，也没有挪用旧反审。

F1 在“实质 producer 输出”层面已经补齐，但在“有效链”层面尚未闭合：必须先以本文件最终字节哈希登记 producer 收据，再由新的、不同 task ID counter-reviewer 审查该收据，最后由第三个不同 task ID adjudicator 裁定。旧 `M0-foundation-counter-review.md` 审查的是迁移观察，不能作为本次 producer 的下游 child。

### F2 — 生成报告过期

已经在新治理与 subject binding 实现、代码和测试冻结后执行 producer 登记前的完整重建，验证生成时间、输入指纹、报告哈希和 SQLite metadata 会随当前受控输入更新，不再沿用旧反审指出的 `4090039D…15C2B` 历史指纹或 `2026-08-08` 报告作为当前证据。上方记录的是这次可复算构建；链登记后的最终新鲜构建由 adjudication 档案与生成报告共同验证，而不回写本 producer 输出形成循环。

同时保留严格失效规则：任何受控输入或收据登记变化都会要求再次重建。本 producer 只提交可反审工件；最终 adjudicator 只能在最新重建与当前输入指纹一致时接受 M0。

### F3 — 旧布尔与旧锁自举 accepted

M0 当前机器 profile 已新增两项治理检查：

- `codex_task_receipts_valid`：登记簿结构和引用链必须有效；
- `m0_codex_governance_chain_accepted`：必须存在 subject 匹配、三 task ID 两两不同、角色顺序正确、输出无漂移且 adjudicator disposition 为 `accepted` 的 `M0`／`PROJECT` 链。

新构建中第一项为 true、第二项因空链为 false，所以旧三项布尔决定和旧 locks 不再足以产生 accepted。旧决定只保存目标语言、来源结构政策与用途范围的历史／机械事实；新的文学治理状态必须由真实 Codex 链给出。流水线已经把 M0 的缺链显示为机器 blocker，并让 M1/M2 继续受阻。

## 人类生态位清退

项目责任模型现已明确：用户只提供目标、品味、约束及确有必要的范围／授权方向，不承担语料生产、填表、校勘、考据、翻译、双语审稿或签核。所有实质工作均由 Codex 完成。

- `AGENTS.md` 与 `docs/editorial/codex-governance.md` 明确 Codex-only 责任边界；
- `README.md` 和里程碑规程把文学接受定义为三个真实 Codex 任务的生产、反审与裁定；
- 中文对齐、译文状态与阶段控制使用 `producer_receipt_id`、`review_receipt_id`、`adjudication_receipt_id` 及 dossier path，不靠虚构姓名证明独立性；
- 代码只验证 task ID、角色拓扑、哈希、锚点、覆盖、依赖和失效，不依据计数或布尔值裁定文学质量；
- 若目标、用途、授权或根本品味确需用户方向，Codex 可以请求方向，但不能把普通研究难题或复核工作退给用户。

文档中对“不得等待 human editorial labor”的否定性说明不是保留人类岗位，而是明确清退该岗位。`editorial`、`review` 等词仍可描述工作性质或反审阶段，其责任主体只能是真实 Codex task。

离线仓库验证器可以验证 canonical task ID 的语法、三任务互异、工件哈希和链式关系，却不能事后查询编排服务、独立证明一个格式正确的 task ID 确实运行过。本档案的 `/root/codex_governance` 来自本次实际编排；后续收据同样只能登记编排当时真实返回的 ID。不得把正则校验通过冒充为任务存在性的完整机器证明。

## 已知限制与反审重点

1. 本档案完成时尚未登记 producer 收据，也没有针对本文件的新 counter-review 或 adjudication 收据；因此它不能单独使 M0 accepted。
2. 每次新增或更新收据后都必须重新完整构建。只有最终构建新鲜、subject 匹配、输出哈希无漂移的完整链可被接受。
3. M1 仍为 0／2,093 个终态范围，M2 仍为 0 个名词对象；M0 接受也不会把这些阶段折算为完成，更不会放行试译。
4. SQLite 的有效性只证明当前索引与受控语料一致，不证明任何检索结果的文学解释成立。
5. 当前来源排除结论描述的是规则、受控登记与已检查路径；它不能永久证明未来新增文件绝不含违规材料。后续 Codex 任务仍须遵守并审查该边界。
6. 单一中文底本内部证据无法唯一解决的异文可以保持 unresolved；M0 不授权在 M1 中猜测性修复。
7. 本 producer 建议新 counter-reviewer 重点重算 subject 投影、复核新构建新鲜度、以只读方式检查 SQLite metadata，并确认旧布尔值无法绕过收据链。
8. task ID 的真实性具有明确的编排信任边界：仓库保存并复算收据证据，但离线验证器不能识别一个语法正确却人为虚构的 `/root/...`。反审和裁定必须核对各自实际编排身份，不能只依赖格式检查。

## Producer disposition

`completed` — 当前 M0 基础载荷已形成新的、可审查、subject-bound producer 论证；提交独立 counter-review。该状态只表示生产任务完成，不表示 M0 已获接受。
