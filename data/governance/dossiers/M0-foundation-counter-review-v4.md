# M0 基础与文学治理独立反审（v4）

## 任务身份与锁定输入

dossier_id: DOS-M0-FOUNDATION-COUNTER-REVIEW-V4-20260827
artifact_class: foundation-counter-review
attempt: v4
task_id: /root/m3_integrity_producer
role: counter-reviewer
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: isolated-context
review_of_receipt_id: RCP-20260827-1600
upstream_task_id: /root/literary_governance_consistency_audit
upstream_output_path: data/governance/dossiers/M0-foundation-producer-v4.md
upstream_output_sha256: 4C455E8FA14247831BD3C27560794AF2582FE975DD00BD04C8F8E14B33D95E87
counter_review_status: completed
recommendation: accepted
observed_at: 2026-08-27T10:39:37Z

subject_sha256: 639F7A09C18592C11BBBD05C1AE4C29111CA330AF576504E43F27C09543BC7F9

本任务未参加上游 M0 v4 producer 的生产。反审先锁定 `RCP-20260827-1600` 的输出字节，再从当前 baseline、补丁、拓扑、用途、政策、治理合同、里程碑合同和卷计划独立重建 M0 投影；旧 M0 counter／adjudication 只作生命周期反例，不沿用其结论。程序用于复算 hash、集合、引用和状态，文学治理判断由本档案逐项作出。

## 结论

上游 producer 的核心结论成立，最终 recommendation 为 `accepted`。当前 M0 subject 在其窄定义内可复算、来源边界正确、Codex-only 三任务责任清楚，也没有把 M1–M6 的文学判断压缩成模板字数、固定表格槽或来源计数。

反审期间发现过两个真实残余：M4 pilot 曾拒绝合法的一对多目标分段；M7 master 命令仍使用 “two-person” 旧措辞。两项均在本档案锁定前完成实质修复并通过针对性测试，因此列为已关闭 findings，不再构成 `rework-required`。另对 M3 integrity reopen 后遗留的 stale receipt 引用做了全量复核，现行权威已正确清零。

`accepted` 只是 counter 对第三个独立 adjudicator 的建议，不是本任务自行接受 M0。它也不恢复 M2、M3 或 M4，不授权 pilot、全文翻译、发布、上传、分发、印刷或商业使用。

## 1. Producer 锁与 M0 subject 独立复算

`M0-foundation-producer-v4.md` 的实际 SHA-256 与 `RCP-20260827-1600.output_sha256` 完全一致，文件中恰有一个受治理 subject 字段；producer receipt 为真实 task `/root/literary_governance_consistency_audit`、`producer`、`M0/PROJECT`、`full-context`、`completed`，没有 review edge。

我使用两条独立路线复算：

1. 从不可变 baseline 读取严格 UTF-8／CRLF 字节，应用受控 patch ledger、重新切分 corpus，再调用公开 M0 投影函数；
2. 不调用该投影函数，按公开字段手工组装 canonical JSON，以 UTF-8、键排序、紧凑分隔符和标准库 SHA-256 散列。

两路结果相同，并与本文件唯一 subject 字段一致。复算事实为：

| 项目 | 结果 |
| --- | --- |
| baseline SHA-256 / bytes / CRLF physical lines | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` / 20,375,366 / 126,983 |
| current critical SHA-256 | `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835` |
| patch records / exact applications | 286 / 1,043 |
| volumes / source units / body paragraphs / paratext paragraphs | 13 / 2,079 / 120,697 / 10 |
| ordered topology SHA-256 | `4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA` |
| volume-plan canonical contract | `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838` |
| source policy | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| Codex governance | `7B0555971AEA60C4C44943EB5D985C305BC88505A7FCBB0504340BA3AC7CBEAD` |
| receipt contract | `B4ACD1D60C2894F486653622486276CF27E973E7D3BE1BCF7FC5BF57E4F82440` |
| milestone contract | `A8833F309C8ACBC5C93BEF41A86D35E6881821F74C9C1BE392176197F7EA818E` |

当前 receipt registry 为 1,687 行且 `valid=true`、零错误。相对 producer 所见的 1,686 行，唯一预期增量就是 producer 自身的 `RCP-20260827-1600`。两个旧 M0 attempt 的六行仍整链 `stale`；当前没有 accepted `M0/PROJECT` adjudication，故新 producer 不能自举接受。

### Subject 边界判断

把 current critical hash、旧 wording-bearing structure signature 和 `zh_characters_reference` 排除出 M0 是正确的。它们会被合法 M1 改字或工作量重算改变；若纳入，M1 会反向使自己的入口失效。M0 仍锁定不可变 baseline、卷／source-unit 有序拓扑、显示章号结构、项目与语言、用途范围、政策和治理合同、以及卷计划的稳定覆盖合同。M1 继续用 patch anchor、critical/source-unit hash、issue 和完整 alignment ledger 管辖具体文字，没有形成验证空洞。

M4 实现、M3 历史表和 M5/M6 schema 不直接进入此 subject。producer 已明确把它们称为当前实现证据而非“祖父式批准”；这一限定必须保留。未来下游代码回退不会自动改变 M0 digest，须由对应阶段测试、counter-review 和必要的 lifecycle reopen 阻断。

## 2. 文学治理瘦身的对抗性复核

### M1：机器分批不等于校勘结论

12 个 source units／60,000 汉字是卷内上下文与负载上限；批成员仍由当前 source 拓扑派生，不能改变 scope 身份。producer、counter 和 adjudication artifact 的强制字段只保留身份、subject、source hash、scope 终态、issue links 和 disposition。scope 数组乱序不改变集合覆盖；旧 `checks`、`findings`、`rationale` 或 `notes` 可以留在历史 JSON，但 Python 不再要求固定 prose slots 或四个字面布尔值。

因此，代码能证明 2,093 个范围没有遗漏、hash 未漂移、链路完整；它不能仅凭模板宣布错字、边界、语篇连续性或未决恢复已经读懂。实际文学结论仍须在三个不同 Codex task 的可读工件中形成。

### M2/M3：动态文学包与来源数量例外

M2 N1 与 M3 N2–N4 的 package membership 来自 active `dossiers.tsv.research_batch_id`，没有固定 20 项、固定 77 包或数组顺序权威。进行中可只声明已进入复核的包；只有 completion flag 为真时才要求 active item 精确覆盖一次。required artifact fields 是 item ID、item subject、chain identity、recommendation／disposition 和 selected rendering identity，不含固定长度的形态、声音或理由模板。

M2 对 A/B 项要求存在受支持的上游证据，或由 dossier 明确作出 no-source／unresolvable disposition；这是“必须有证据或解释”的完整性约束，不是 Python 判断词源。M3 对专业英语来源不足只发风险 warning；没有用来源条数自动接受或否决定名。selected rendering、owner、词族、语域、声律、衍生形式和跨卷连续性仍由 Codex 文学链决定。

### M4：collection 链、动态类别与合法分段

pilot 是一个由 control 自行声明样本与类别的 collection，整体使用一条 `PROJECT-M4-PILOT` 三任务链；style freeze 另用 `PROJECT-M4-STYLE`。schema 和 validator 不硬编码七个 sample ID、49 segments、类别字面 enum 或样本顺序。里程碑合同仍要求代表性覆盖普通叙事、空间动作、修炼说明、诗性／哲思、近文言／仪式、对白和姓名类型；这些文学维度可由 producer 组合进适当样本，是否充分由 counter 与 adjudicator 判断，不能由一个任意类别字符串自动证明。

反审最初发现 pilot validator 虽允许 many-to-one 合并，却用 source occurrence counter 拒绝同一中文段落映射到两个连续英文 segment。这与正式 translation unit 的一对多合同冲突，也会让 Python 替英语节奏决定分段。最终实现已删除“每个 source 恰好一次”的限制，改为：

- declared source set 必须与 target coverage 集合精确相等；
- source ID 必须属于当前 unit 和当前 sample，两个 sample 不能宣称同一 source；
- target segment ID 全局唯一，segment 内 source IDs 唯一；
- source 顺序不得在 segment 内逆序，也不得跨 segment 回退；
- 同一 source ordinal 可在相邻 target segments 重复，从而表达明确的一对多文学分段。

新增测试同时证明合法 split／merge 通过，遗漏、unknown、cross-sample 和倒序仍失败。真实历史 pilot 保持 `stale`，7 samples／49 segments 的结构验证为 valid、零错误，但不恢复 M4 权威。

### M5/M6：卷级责任而非 2,079 条微收据

十三卷和 metadata source manifest 派生 14 个连续文学包；数量来自验证后的源结构，不是代码选择的文学篇幅。M5 每包只有 producer 工件，整书是否接受由独立 PROJECT 三任务链判断；M6 每包才要求完整 producer → counter-reviewer → adjudicator 链，并另有 PROJECT 接受链。source-unit／metadata JSON 已移除四个可选 legacy 微治理字段，只保存源身份、source hash、目标文字、章题、状态和显式段落覆盖。

机器可要求整卷完整、非空、状态一致、源段落至少覆盖、snapshot 可重放；它不按英文词数、中文字符数或 dossier 字数判断文学完成。当前 14 个 M5 和 14 个 M6 package 都为 `not-started`，translation unit 为 0，metadata translation 不存在，因此 schema 没有伪造完成态。

### M7 旧措辞

`command_master` 曾打印 “two-person book-master approval”。实际 validator 和 control 已是三个互异 Codex task 的 producer／counter-reviewer／adjudicator 链；最终提示已同步改成准确的 Codex 三任务表述。这是已关闭的界面措辞问题，没有发现 M7 实际 gate 等待人类签字。

## 3. M3 integrity reopen、stale lifecycle 与历史权威

`RCP-20260827-1502` 为 `rework-required`，现有 77 个自动合成 M3 batch acceptance、旧 M3 PROJECT chain 及依赖的 M4 chain 均已 lifecycle-stale；M2 土遁簇和旧 M2 PROJECT snapshot 也已重开。最终状态复核为：

| 检查 | 最终结果 |
| --- | ---: |
| stale-M3 receipt 所引用的 name-analysis 降为 `superseded` | 337 |
| 更早 superseded-chain 所引用的 name-analysis 为 `superseded` | 64 |
| stale receipt 所引用的 Chinese-origin claim 降为 `superseded` | 21 |
| 更早 superseded-chain 所引用的 Chinese-origin claim 为 `superseded` | 271 |
| 仍以 `approved`／`supported` 指向 stale 或 superseded receipt | 0 |
| active accepted M2 dossiers | 1,506 |
| active accepted M3 dossiers | 0 |

直接运行当前 validator 得到：receipt registry valid；nomenclature valid；`chinese_research_complete=false`、`english_naming_complete=false`；历史 English rows 只产生“preserved as historical review input” warning。M2 snapshot、M3 snapshot、pilot 和 style freeze 均为 `stale`，gate 中 M2/M3/pilot/style 均为 false。这验证了“历史存在不构成现行权威”，也避免旧行状态把完整性重开静默抬回 accepted。

`data/nomenclature/staging/` 和 `data/editorial/staging/` 已不存在；非 stale/superseded receipt 中指向旧 staging 的输出为 0。旧自动接受脚本仅保留 exact-hash history copy 作缺陷证据，未来 disposable candidate 位于 ignored `build/staging/`，不承担 canonical 权威。

## 4. 来源与用途排除

baseline 仍是唯一正文权威，cleaning log 只作 provenance；中文修订全部来自带 baseline hash 和精确 anchor 的 patch ledger。当前 `sources.tsv` 有 71 条：本地项目证据、中文 primary／scholarly sources 与专业英语术语／研究来源均按用途分级。对 title、owner、locator 和 notes 的全量召回未发现 Wuxiaworld、Webnovel、NovelUpdates、既有《仙逆》英文版、粉丝译本或平台目录来源行；专业英语来源只为组件、术语边界和 false-association control，不声称小说整词已有权威英译。

目标语言仍为英语，用途仍是 `local-workspace-only`。M0 接受不改变发布、分发或商业授权。

## 5. Findings

| ID | Finding | 初始严重度 | 最终处置 |
| --- | --- | --- | --- |
| F1 | M4 pilot 的 occurrence counter 拒绝合法 one-to-many 文学分段，机器越界决定英语 segmentation。 | 阻断 | 已删除该拒绝；保留集合、身份、sample 隔离与非回退校验；split／merge 与负例测试通过。closed。 |
| F2 | `command_master` 使用 “two-person book-master approval” 旧措辞，与三 Codex task 合同不一致。 | 低 | 已改为 Codex producer-counter-reviewer-adjudicator chain；实际 gate 本来也没有人类岗位。closed。 |
| F3 | 337 条 name-analysis 和 21 条 Chinese-origin active status 曾引用 stale M3/M2 receipt；另有 64／271 条引用更早 superseded chain。 | 阻断现行权威 | 四组均只降为 `superseded`，原文字节与 provenance 保留；active stale/superseded receipt 引用为 0，M2/M3 completion 均 false。closed。 |
| F4 | M0 subject 不吸收下游 schema／代码和 current critical wording。 | 非缺陷、范围条件 | producer 已准确披露；M1 与各下游阶段继续独立负责 hash、文学链和 regression gate。接受时不得扩大成全项目永久批准。 |

没有未关闭的 blocking finding，也未发现新的固定 prose 模板、字符／词数门槛、来源计数或自动 recommendation→adjudication 路径仍能产生现行文学 acceptance。

## 6. 验证与残余风险

最终只读／测试证据：

- `validate_task_receipts`: 1,687 rows，valid，0 errors；
- `validate_nomenclature`: valid，M2/M3 completion false，active M3 accepted dossiers 0；
- `validate_pilot_approval` 对真实 stale pilot: valid，complete false，0 errors；
- `python -B -m unittest -v tests.test_pipeline tests.test_milestones`: 45/45 passed；
- producer output hash、两路 M0 subject、四个 component hashes 和 volume-plan digest 全部重算一致。

残余风险不是机器当前误接受，而是未来任务误把历史数据的存在当作批准：stale M3 proposals、approved-looking termbase wording、七样本 pilot 和 style examples 都仍可作重审输入。新 M2/M3/M4 必须使用新的 producer、独立 counter-reviewer 和 adjudicator，不能把历史词形或计数直接升级。另，离线 validator 只能验证 task ID 语法与已登记 hash edge，不能反查编排服务；真实 task 身份仍由本次实际编排和锁定输出承担。

## Counter-review disposition

`completed / recommendation accepted`。

理由：producer 锁、当前 M0 subject、baseline 与 topology、政策／治理合同、M1–M6 machine/literary 边界、M3 reopen、stale lifecycle、staging 退役和来源排除均经独立复算或对抗性检查成立；反审发现的三项实质问题已在输出锁定前关闭，并有针对性负例证明没有以放松身份、覆盖或 staleness 校验换取通过。最终 M0 是否 accepted，仍须由第三个与 producer、counter 均不同的真实 Codex task 审查本锁定反审并裁定。
