# M0 基础与治理生产刷新（v4）

## 任务身份

dossier_id: DOS-M0-FOUNDATION-PRODUCER-V4-20260827
artifact_class: foundation-production
attempt: v4
task_id: /root/literary_governance_consistency_audit
role: producer
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
disposition: completed
observed_at: 2026-08-27T10:23:58Z

subject_sha256: 639F7A09C18592C11BBBD05C1AE4C29111CA330AF576504E43F27C09543BC7F9

本文件是一次全新的 M0 producer attempt。当前任务完整读取最终工作区中的 baseline、补丁、稳定拓扑、用途范围、来源政策、Codex 治理合同、收据合同、里程碑合同、卷计划及本轮治理瘦身实现，并从不可变中文源重新分段、独立重建 M0 canonical payload。它不改写或复用旧 M0 producer、counter-review 或 adjudication，也不修改 receipt registry、gate、canonical 数据、流水线代码或生成目录。

## Producer 结论

当前 M0 基础载荷在其定义边界内完整、一致、可复算，并且符合 `AGENTS.md` 的来源、用途和 Codex-only 责任约束，可以提交新的独立 counter-review。该结论只表示本 producer 工件完成，不表示 M0 已获接受。

登记簿当前有 1,686 行并通过结构、身份、哈希、链路与生命周期验证；两个旧 M0 attempt 的六行收据均为 `stale`。按当前 digest 解析 `M0/PROJECT` 时，accepted adjudication 数为 0。因此后续必须由另一个真实 Codex task 审查本文件的锁定输出，再由第三个真实 task 审查完整新链并裁定；任何旧反审或旧裁定都不能接到本 attempt 上。

## 独立复算

我先从 `仙逆.txt` 直接读取严格 UTF-8／CRLF 字节，应用 `data/editorial/patches.json` 的受控锚定修订并重建 corpus audit；随后以两条路线计算当前 M0 digest：

1. 调用当前流水线公开的 M0 foundation 投影函数；
2. 不调用该投影函数，按其公开字段规范用标准库重新组装对象，再用 UTF-8、键排序、紧凑 JSON 分隔符和 SHA-256 独立散列。

两条路线都得到本文件元数据中声明的同一 digest。复算同时确认：

| 事实 | 当前值 |
| --- | --- |
| baseline SHA-256 | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| baseline bytes / CRLF 物理行 | 20,375,366 / 126,983 |
| 当前 critical SHA-256 | `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835` |
| 已批准补丁记录 / 精确替换实例 | 286 / 1,043 |
| 卷 / source units / 正文段落 / 前置文本段落 | 13 / 2,079 / 120,697 / 10 |
| ordered topology SHA-256 | `4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA` |
| 显示章号覆盖 | 1–2,088；范围展开后无缺号、无越界号 |
| 本地结构特例 | 2 个范围标题；717、1362、1373、1389、1455、1740 六个重复显示章号 |

13 卷的物理单元数依次为 56、69、60、205、67、186、231、248、345、136、181、207、88。卷计划验证为 13 个与当前拓扑逐项相符的卷行；其 canonical contract digest 为 `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838`。

当前 M0 组件锁为：

| 受治理组件 | SHA-256 / canonical digest |
| --- | --- |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `7B0555971AEA60C4C44943EB5D985C305BC88505A7FCBB0504340BA3AC7CBEAD` |
| `data/governance/schema.md` | `B4ACD1D60C2894F486653622486276CF27E973E7D3BE1BCF7FC5BF57E4F82440` |
| `data/editorial/milestones.json` | `A8833F309C8ACBC5C93BEF41A86D35E6881821F74C9C1BE392176197F7EA818E` |
| volume-plan canonical contract | `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838` |

里程碑合同与卷计划的当前结构验证均通过；gate 中所有值为真的既有决定锁也无字节漂移。为复核本轮代码约束瘦身，我独立运行 `tests.test_chinese_alignment`、`tests.test_nomenclature`、`tests.test_pipeline` 与 `tests.test_milestones`，共 126 项测试全部通过；`git diff --check` 亦通过。

## M0 subject 的边界

本次 M0 投影纳入：

- baseline 的预期与实际 path、SHA-256、bytes、physical lines 和 CRLF 计数；
- 去除旧 wording-bearing structure signature 后的 expected topology；
- 当前 ordered topology、卷／单元计数、卷级分布、范围章、重号章、源行位置及显示章号覆盖；
- project ID、源语言 `zh-Hans`、目标语言 `en`；
- `data/editorial/use-scope.json` 的完整内容；
- source policy、Codex governance、receipt contract、milestone contract 的当前字节哈希；
- 卷计划的 checkpoint、卷 ID、首尾单元、单元数、段落数和交付顺序形成的稳定 canonical digest。

它明确排除 current critical hash、旧 structure signature、卷计划中的 `zh_characters_reference` 工作量统计，以及 receipt IDs、dossier paths 和生命周期时间戳。critical wording 本来由 M1 合法修订；若将它锁入 M0，会使 M1 的正常工作反向使入口失效。当前 critical 仍由补丁锚、source-unit hash 与阶段 QA 约束，只是不作为恒定 M0 subject。

本轮检查的 M1 artifact 合同、M2/M3 package 实现、M4 control、M5/M6 工作包 schema、翻译单元 schema、完整性重开和 staging 退役并非全部直接进入 M0 投影。它们在这里是验证 M0 治理原则是否被下游正确落实的实现证据，不会因本次 producer 完成而被永久“祖父式批准”。将来这些下游文件若回退，应由对应阶段、测试和必要的治理重开处理；只有 M0 已纳入的合同组件变化才直接改变本 digest。

## `AGENTS.md` 合规复核

### 来源与用途

- `仙逆.txt` 的路径、字节数、行尾和 SHA-256 与 `project.json`、baseline manifest 一致；本任务只读，没有编辑、重排、改名或覆盖它。
- `source-cleaning-log.md` 只作为来源证据存在，没有进入正文；清理日志所指桌面文件没有被回灌。
- 所有当前中文变化都来自声明 baseline hash 与精确锚点的 patch ledger；没有补写缺文、猜测拆章或改造本地重复章号。
- 目标语言仍为英语，用途仍是本地工作区；既有英译、平台目录、小说站、粉丝词表和 translation memory 继续在来源与命名研究范围外。

### Codex-only 责任

- 用户没有被设置为校勘者、译者、反审者、签署者或 gate 人工工位；范围、品味或授权之外的全部生产责任仍由 Codex 承担。
- 文学接受仍要求三个互异的 canonical Codex task IDs。receipt registry 负责角色、上游 edge、输入／输出 hash、subject、状态和时间；可读 dossier 负责意义、来源、修正、声音、命名与异议。
- 当前验证器不能反查编排服务来证明 task 曾运行，因此真实 task 身份仍由实际编排产生并由仓库保存；语法正确的 ID 不被误写成机器证明的人员身份。

## 治理瘦身逐项审查

### M1 中文全文对齐

M1 保留每批至多 12 个 source units、60,000 汉字和 canonical ledger 顺序。这些是上下文窗口、可重放组装与工作量容量，不是文学结论。producer、counter-review 和 adjudication artifact 现在按 scope 集合精确覆盖，数组顺序不再被当作编辑权威；机器只要求 scope identity、subject、source hash、终态、issue set 和 receipt/hash chain。

旧 JSON 中的段落数、源行、patch IDs、四个 `checks`、`findings`、`rationale` 与 `notes` 可作为已锁定历史证据继续存在，但 Python 不再要求这些固定 prose slots、不再要求四个字面布尔值为真，也不据它们裁定校勘充分性。diplomatic／critical 对读、连续性、全文变体、题头、反例与理由仍必须由 Codex 在可读工件中判断。

### M2 与 M3 名词研究包

M2 N0 artifact 以 scope 集合而不是数组顺序覆盖，只硬校验 identity、subject、source hash、inventory status、item set 和链路。M2 N1 与 M3 N2–N4 的 package 由 active `dossiers.tsv.research_batch_id` 显式声明，可依关系簇、姓名家族、概念系统或其他适合共同阅读的文学单元组织；没有固定 20 项上限、固定 package 数或 JSON 顺序权威。

完成态才要求 active item 恰好覆盖一次；进行中的阶段可以只声明已进入复核的包，但不能借部分覆盖宣称完成。机器验证 package ID、item set、subject/input hash、引用 ID、selected rendering、chain 与 staleness；A/B 研究材料不足和少见 D 路由形成风险 warning，不能单凭来源数量自动判定文学失败或成功。逐项形态、小说义、检索边界、反例、声音、生态位和剩余不确定性继续属于三任务可读审查。

### M4 collection 与 style 双链

当前合同把 representative pilot 作为一个显式声明的 collection，由一条 producer → counter-reviewer → adjudicator 链审查全部 source-bound samples；style freeze 使用独立的 `PROJECT-M4-STYLE` 链。历史七类、七个样本、49 个 segment 是已保留的旧实验事实，不是未来 control 的固定类别数、样本 ID、顺序或段落配额。

### M5/M6 卷级与 metadata 链

`translation-volume-plan.tsv` 与 metadata source manifest 当前派生 13 个连续卷包及一个 `TR-META` 包。M5 每包只用一个 producer 文学工件，整书接受另用 PROJECT 三任务链；M6 对每个卷包和 metadata 包执行完整三任务双语复核与裁定。2,079 个 source-unit JSON 只负责当前源 hash、段落 ID、译文、章题、状态与精确对齐，不再携带可选的单元级 producer/review/adjudication/dossier 字段。

这种结构把文学责任放在可连续阅读的卷和完整 metadata 上，同时保留逐段可追溯性。当前 14 个 M5 与 14 个 M6 package 全部 `not-started`，translation unit 文件为 0，metadata translation 不存在；没有把 schema 建成“已完成”的替身。

### M3 integrity reopen 与 staging 退役

`RCP-20260827-1502` 已将自动合成的 M3 接受方式裁为 `rework-required`，并显式关闭依赖权威：M2 中文快照、M3 英文命名快照、pilot 与 style freeze 均为 `stale`；gate 中 M2、M3、pilot 和 style 决定均为 `false`，nomenclature manifest 的 Chinese/English completion 也为 `false`。目前 1,506 个 M2 accepted item rows 分布于 76 个现行包，只是未被重开部分的保留输入，不能越过缺失的完整 active-item 覆盖宣称 M2 通过；M3 没有 active accepted dossier rows。

旧 77 包、七样本和 49 segment 的文件仍作为历史证据保存，但不因文件存在获得现行权威。`data/nomenclature/staging/` 与 `data/editorial/staging/` 均已不存在；当前非 stale/superseded 收据中没有任何输出指向这两个路径。不可改写的完整性 dossier 对旧 staging 脚本的引用由 exact-hash history copy 和 retirement completion addendum 解释；流水线今后的候选默认位于 ignored、可丢弃的 `build/staging/`，不与 formal canonical data 混同。

## 限制与 counter-review 请求

1. 本 producer 没有 receipt，且当前没有 accepted M0 chain；请独立复算 canonical payload，并在本文件字节锁定后只创建一个新的 counter-review child。
2. 本任务按约束没有运行写入式完整 build，也不宣称现有 `build/` 在本文件落盘后仍 fresh。以上 baseline、critical、topology、合同和 registry 事实来自直接只读重算；最终 accepted 状态仍须在新 receipt chain 登记后由主线重建复验。
3. 请确认 critical hash 与旧 wording signature 排除出 M0 不会放松 M1 的 source hash、patch anchor、issue 与 alignment 约束，也不会形成 M0→M1 自失效死锁。
4. 请分别尝试用顺序变化、额外可读字段、简短但真实的 prose、来源数量例外和旧历史文件存在性来推翻本轮瘦身结论，确认机器只拒绝 identity、coverage、hash、linkage 与 staleness 错误。
5. 请确认 13 卷拓扑、12／60k 分批容量和 14 个翻译工作包是来源／工作量结构，而非由代码替代的文学判断。
6. M0 接受只恢复 M0 foundation 权威；它不恢复当前已关闭的 M2/M3/M4，不授权 pilot、M5、发布、上传、分发、印刷或商业使用。

## Producer disposition

`completed`。当前 M0 foundation 已按最终治理合同重新生产并绑定当前 digest，提交全新的独立 counter-review；M0 本身仍待新反审与新裁定。
