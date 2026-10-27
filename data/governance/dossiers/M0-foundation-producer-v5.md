# M0 基线与文学治理生产复核（v5）

## 任务身份

dossier_id: DOS-M0-FOUNDATION-PRODUCER-V5-20260827
artifact_class: foundation-production
attempt: v5
task_id: /root/m0_v5_producer
role: producer
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
disposition: completed
recommendation: proceed-to-independent-counter-review
observed_at: 2026-08-27T11:02:43Z

subject_sha256: 688CB3E2DA8E43E96D4DA27B145549554A1968712DA27C5729AF758616066306

本文件是当前 M0/PROJECT 的全新 producer 工件，只对当前工作区载荷作判断，不沿用旧 M0 反审或裁定的结论，也不把下游历史文件的存在当作现行批准。本任务没有修改 receipt registry、gate、规范数据、流水线代码、中文底本或生成报告；本文件完成不等于 M0 已被接受。

## Producer 结论

当前 M0 基线、用途边界和治理合同在其定义范围内完整、一致且可复算。本轮去代码化改造已经把确定性验证收束到身份、哈希、源锚、集合覆盖、链路、状态和生命周期；语义、校勘理由、来源解释、命名取舍、人物声音、节奏与代表性充分性仍由可读 dossier 中的 Codex 文学判断承担。我建议把本工件提交给另一个真实 Codex task 做独立反审，再由第三个 task 裁定。

当前 registry 有 1,689 条收据、440 条 accepted chain，结构与哈希验证有效、无错误；但按本次新 subject 解析 `M0/PROJECT` 时 accepted adjudication 为 0。旧 v4 链已经失去当前 subject 权威，不能接到本次 attempt 上。因此本结论是 `completed` producer recommendation，不是自举的 M0 acceptance。

## 独立复算与来源边界

我从 `仙逆.txt` 的原始 UTF-8／CRLF 字节重新读取基线，应用 `data/editorial/patches.json` 的锚定补丁，重建 corpus audit，再以当前公开 M0 canonical projection 复算本文件声明的 subject。复算结果如下：

| 事实 | 当前值 |
| --- | --- |
| baseline SHA-256 | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| baseline bytes / CRLF 物理行 | 20,375,366 / 126,983 |
| current critical SHA-256 | `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835` |
| patch records / 精确应用实例 | 286 / 1,043 |
| 卷 / source units / 正文段落 / 前置文本段落 | 13 / 2,079 / 120,697 / 10 |
| ordered topology SHA-256 | `4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA` |
| 13 卷 unit 数 | 56, 69, 60, 205, 67, 186, 231, 248, 345, 136, 181, 207, 88 |
| volume-plan canonical contract | `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838` |

当前 M0 组件锁为：

| 组件 | SHA-256 |
| --- | --- |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `7B0555971AEA60C4C44943EB5D985C305BC88505A7FCBB0504340BA3AC7CBEAD` |
| `data/governance/schema.md` | `B4ACD1D60C2894F486653622486276CF27E973E7D3BE1BCF7FC5BF57E4F82440` |
| `data/editorial/milestones.json` | `2135CD7E64F84C6C2890031DEEC7A4A3B6A16EF0927449EA327ED7D3FD5CCF11` |

不可变底本与记录身份完全一致，本任务没有编辑、重排、改名或覆盖它；`source-cleaning-log.md` 未被当作小说正文，清理日志指向的桌面来源也未回灌。全部当前中文修订仍来自声明 baseline hash、精确 anchor 和预期替换次数的 patch ledger；没有补造缺文、猜拆章节，范围题头和重复显示章号继续作为本地来源事实保存。目标语言仍为英语，用途仍为 `local-workspace-only`；既有英译、平台目录、小说站、粉丝词表、外部章节结构和 translation memory 仍被排除。

M0 subject 锁定不可变 baseline、稳定拓扑、项目与语言、用途范围、来源政策、Codex 治理合同、收据合同、里程碑合同及卷计划的稳定覆盖投影。它有意不锁 current critical wording、旧 wording-bearing structure signature 和 `zh_characters_reference` 工作量统计，避免合法 M1 改字反向使自己的入口失效。具体中文文字仍受 patch anchor、source-unit hash、问题台账和 M1 三任务链约束，这一排除没有形成校勘空洞。

## 去代码化文学边界复核

### 通用治理

收据验证已从主流水线拆到 `scripts/pipeline_governance.py`，其职责是 canonical task ID 形态、角色互异、上游 edge、输入／输出 hash、subject、路径、时间和 lifecycle。可读工件不再靠固定字数、固定段落数或一套必填文学 prose slots 才算“有判断”。程序可以证明工件与被审载荷没有漂移，却不能把格式齐全误写成语义正确。

### M1–M3

M1 的 12 source-unit／60,000 汉字上限仍是可重放的上下文容量，不是文学充分性分数。artifact 以 scope 集合覆盖当前台账；机器检查身份、subject、source hash、终态、issue links 与三任务链，不再解析固定 `checks`、`findings`、`rationale` 或 `notes` 模板来裁定校勘质量。

M2 N1 与 M3 N2–N4 的文学包由 active `dossiers.tsv.research_batch_id` 声明，可按姓名关系、词族、修炼体系或其他需要共同阅读的关系组织。代码不固定 20 项上限、77 包数量或 JSON 顺序；完成态只要求 active item 集合无遗漏、无重复，并验证 item subject、来源／候选引用、selected rendering、收据链和 staleness。来源不足只形成风险 warning 或要求 dossier 给出无源／不可唯一裁定的解释，不由数量阈值替代词源与文学判断。

### M4

`pilot-approval.json.required_categories` 是 control 自行声明的非空唯一字符串集合；schema 和 Python 都不含七类字面 enum，也不固定样本数、样本顺序或 49 个 segment。每个 sample 只能引用 control 声明的类别；机器要求稳定 source IDs、集合精确覆盖、顺序不回退、目标文本非空，并允许文学上合理的一对多拆分和多对一合并。

文学上的“代表性是否足够”不能从 `required_categories` 的数量推出：即使一个结构合法的 control 只声明很少类别，仍必须由 collection producer dossier 解释小说实际压力，再由独立 counter-review 反证、adjudicator 裁定。整套 pilot 只使用顶层 `PROJECT-M4-PILOT` 集合级三任务链；sample schema 没有单样本 receipt 字段。style freeze 另用 `PROJECT-M4-STYLE` 链。历史七类、七样本、49 segment 只是 stale evidence，不是未来合同。

### M5–M7 与问题责任

M5/M6 责任边界已经上移到 13 个连续卷包和一个 metadata 包。source-unit JSON 只保存源 hash、段落锚、译文、状态与对齐，不复制单元级 producer／review／adjudication 模板；M5 每包一份 producer 文学工件，M6 每包一条三任务双语链，全书 acceptance 仍另有 PROJECT 链。

`translation-issues.tsv` 的责任字段已改为 `owner_task_id`，验证器只接受 canonical `/root` Codex task path，不接受人名、模型名或虚构角色。该正则只能验证身份形态，不能离线证明编排任务真实存在；真实任务仍须来自当次编排记录，结案理由留在 issue ledger 与相关文学审查链中。当前空台账结构有效，高严重度问题计数为零，但这不会在 M5 尚未开始时伪造翻译完成。

M7 文案已明确要求 Codex producer → counter-reviewer → adjudicator，而非旧的 “two-person” 人员模型。发布、上传、分发、印刷和商业使用仍不在 M7 本地主母版权限内。

针对 M4 动态类别、精确源集合、未知／跨样本来源、合并、拆分、顺序不回退、schema 不冻结 matrix，以及 canonical issue owner 的 8 项定向测试均通过。残余关键词扫描只命中结构所需的非空 ID／译文约束、当前历史说明及已归档历史脚本；未发现 active 固定 20／27／49／77、文学 prose 长度或字面布尔真值门槛。

## 当前阶段状态与生命周期诚实性

在本 producer 落盘时，当前 v5 subject 尚无 accepted M0 chain，所以 M0 处于等待本次独立反审与裁定的短暂重签状态；不能拿旧 v4 accepted chain 冒充当前接受。M1 的 2,093／2,093 个范围自身仍 `valid=true`、`complete_for_translation=true`、无错误；一旦 M0 v5 获接受，其既有锁可恢复为 M1 accepted，若 M0 被退回则 M1 必须按依赖保持 blocked/stale。

其余状态没有被治理改造虚增：M2 为 `in_progress`，N0 覆盖 2,093／2,093，但中文研究与 stale snapshot 未完成；M3 因 M2 依赖和完整性重开而 blocked，当前批准英文 rendering 为 0／1,526；M4 的历史 7 类／49 segment pilot 和 style control 均为 `stale`、当前批准类别为 0，正式翻译入口关闭；M5 为 0／2,079 且 14 个包均未生产，M6 为 0／2,079，M7 blocked。nomenclature、stale M2/M3 snapshot、pilot、style 和空 translation issue ledger 的结构验证均无错误，但“结构有效”没有被当成阶段完成。

## 风险、边界与反审请求

1. 动态 M4 类别刻意把代表性判断交还文学三链；反审必须主动挑战 control 是否漏掉本书真正的声音、语域、命名和结构压力，不能因集合覆盖为真就接受。
2. `owner_task_id` 的 canonical 形态不是任务存在性证明；登记真实 task 的责任仍由实际 Codex 编排和可追溯工件承担。
3. 历史 77 包、七样本、49 segment 和 staging 脚本可保留作证据，但不得被任何 validator、说明文字或后续任务重新当作现行固定合同。
4. M0 只接受基础与治理边界，不会祖父式批准 M2–M7 的具体实现或文学成果；下游文件变更继续由各自 subject、锁、测试与 lifecycle 处理。
5. 本次链完成后必须重新生成报告，确认 M0/M1 恢复接受而 M2–M7 仍保持上述真实未完成状态；不得只修改说明文字宣称完成。

## Producer disposition

`completed`。当前 M0 foundation 与去代码化文学治理边界可以进入独立 counter-review；recommendation 为 `proceed-to-independent-counter-review`。只有后续两个互异的真实 Codex task 锁定本输出并完成反审与裁定后，当前 subject 才可能获得 M0 acceptance。
