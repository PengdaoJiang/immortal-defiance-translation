# M0 基线与文学治理独立反审（v5）

## 任务身份与锁定输入

dossier_id: DOS-M0-FOUNDATION-COUNTER-REVIEW-V5-20260827
artifact_class: foundation-counter-review
attempt: v5
task_id: /root/m0_v5_counter
role: counter-reviewer
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: isolated-context
review_of_receipt_id: RCP-20260827-1700
upstream_task_id: /root/m0_v5_producer
upstream_output_path: data/governance/dossiers/M0-foundation-producer-v5.md
upstream_output_sha256: BAD2E13F527642708D5ECB8AB793F8783A27C2CBFB8981D74BD4ED7FAB697AFA
counter_review_status: completed
recommendation: accept
observed_at: 2026-08-27T11:13:49Z

subject_sha256: 688CB3E2DA8E43E96D4DA27B145549554A1968712DA27C5729AF758616066306

本任务没有参与 v5 producer 的生产，也没有继承其会话推理。反审先核对 `RCP-20260827-1700` 所指文件的实际字节，再读取当前 baseline、来源与用途政策、Codex 治理章程、收据合同、里程碑合同、gate、名词与 M4 验证实现及针对性测试。旧 v4 链只作为失效传播的反例，不沿用其文学结论。本任务没有修改 receipt registry、gate、代码、canonical 数据、producer、中文底本或生成报告。

## 反审结论

producer 的核心判断成立；明确 recommendation 为 `accept`，即提交第三个、与 producer 和本任务均不同的真实 Codex task 作 full-context adjudication。当前没有未关闭的 blocking finding。

这个 recommendation 不是 M0 acceptance。当前 subject 下尚无 accepted `M0/PROJECT` adjudication；只有后续 adjudicator 锁定本反审、登记完整 `1700 -> counter -> adjudication` 链，并在链完成后重建实时报告，M0 才可能恢复 `accepted`。M2、M3、M4 仍分别保持未完成、blocked 或 stale，M5 不得启动。

## 锁、subject 与来源完整性

producer 文件实际 SHA-256 为 `BAD2E13F527642708D5ECB8AB793F8783A27C2CBFB8981D74BD4ED7FAB697AFA`，与给定锁及 `RCP-20260827-1700.output_sha256` 一致。当前公开 M0 projection 以现有可审计结构对象和当前合同字节复算为 `688CB3E2DA8E43E96D4DA27B145549554A1968712DA27C5729AF758616066306`，与 producer 唯一声明的 subject 一致。当前组件哈希亦逐项一致：

| 组件 | SHA-256 |
| --- | --- |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `7B0555971AEA60C4C44943EB5D985C305BC88505A7FCBB0504340BA3AC7CBEAD` |
| `data/governance/schema.md` | `B4ACD1D60C2894F486653622486276CF27E973E7D3BE1BCF7FC5BF57E4F82440` |
| `data/editorial/milestones.json` | `2135CD7E64F84C6C2890031DEEC7A4A3B6A16EF0927449EA327ED7D3FD5CCF11` |

不可变 `仙逆.txt` 的实际 SHA-256 为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`、大小 20,375,366 字节，与 baseline manifest 和 `project.json` 一致，且工作树没有该文件的改动。patch ledger 明确断言同一 baseline hash，并以源行／期望文本／期望次数约束修改；`source-cleaning-log.md` 仍只作 provenance，桌面文件仍标为 read-only provenance，没有自动回灌路径。目标语言为 `en`，用途为 `local-workspace-only`，发布、上传、分发、印刷和商业利用均为 false。没有发现把既有英译或平台目录重新接入现行证据路径的入口。

M0 排除 current critical wording、旧 wording-bearing structure signature 与 `zh_characters_reference` 是正确的层级边界：三者会随合法 M1 改字或工作量重算变化；具体中文文字仍由 patch anchor、source-unit hash、issue ledger、2,093 个 M1 scope 及其三任务链约束。该排除不会使 M1 校勘失去来源绑定。

## 对抗性检查与 findings

| ID | 严重度 | 反证性发现 | 处置 |
| --- | --- | --- | --- |
| F1 | 无阻断 | 当前 registry 结构、hash edge、角色、生命周期与 task-path 形态有效。加入 producer 收据后共有 1,690 条收据、440 条 accepted adjudication；按 v5 subject 解析 `M0/PROJECT` 得到 0 条 accepted adjudication。旧 v4 三行整链为 `stale`，不能接到 v5。 | 通过。保持当前新链；counter 和 adjudicator 必须各自使用新的互异真实 task ID。 |
| F2 | 无阻断 | M2 N1 与 M3 N2-N4 package membership 来自 active `dossiers.tsv.research_batch_id`。反例 fixture 允许 35 项 M2 关系簇与 31 项 M3 姓名簇，不受旧 20 项或 77 包限制；数组顺序不构成权威。简短或自由字段不会由 Python 判定文学充分性，重复、遗漏、subject、引用、selected rendering 和链路错误仍会失败。A/B 来源不足、少见 D 路由和候选不足为 review warning，而非机器文学裁决。 | 通过。逐项意义、源流、声音、词族与定名优劣继续由可读 producer、counter-review 和 adjudication 判断。 |
| F3 | 无阻断 | M4 schema 的 `required_categories` 是 control 自行声明的非空唯一字符串集合，没有七类字面 enum、固定样本数或 49-segment 配额。sample 不含 receipt 字段；整个 collection 只引用顶层 `PROJECT-M4-PILOT` 三任务链，style 另用 `PROJECT-M4-STYLE`。合法 one-to-many split 与 many-to-one merge 通过；遗漏、unknown、cross-sample、逆序及跨 segment 回退仍失败。 | 通过。机器只证明声明集合、来源身份、精确覆盖、顺序、hash 与链；代表性是否足够必须由 collection dossier 的文学论证和独立反审裁定。 |
| F4 | 无阻断 | `translation-issues.tsv` 唯一责任列为 `owner_task_id`；validator 拒绝不符合 canonical `/root/...` 的值。当前空账本结构有效，但空账本和高严重度计数为零不会在 M5 尚未开始时制造翻译完成。 | 通过并保留限制：正则只能证明形态，不能离线证明任务真实运行；登记时仍必须使用编排实际返回的 task ID。 |
| F5 | 提示 | 当前 gate 的 true 决定只有 M0 来源结构、目标语言、M1 对齐与用途，四组 artifact lock 均逐字节 verified；M2、M3、pilot、style 决定为 false，其历史锁即使漂移也只显示 inactive。v5 subject 没有 accepted M0 chain，因此依赖状态不能把旧 v4 acceptance 祖父式带入当前运行。 | 通过。第三任务裁定前保持 gate 关闭；不得翻转 M2-M4 决定或创建正式译文。 |
| F6 | 提示 | `build/reports/*` 最后一次完整构建仍锁定旧 v4 M0 subject，因而其中显示的 M0/M1 accepted 不是 v5 当前状态。producer 已明确披露此点，并要求新链完成后重建；current subject resolver 已拒绝把旧报告当作 v5 acceptance。 | 非阻断的生成物新鲜度事项。adjudication receipt 登记后必须运行完整 fresh build，确认唯一当前 M0 chain 生效、M0/M1 恢复 accepted，而 M2-M7 不被虚增；若不能得到该结果，裁定不得闭环。 |

针对治理与 M4 的 38 项测试全部通过；针对动态 M2/M3 package、非模板化文学 prose 与来源／语域边界的 6 项测试全部通过。测试证明的是反例行为和机械边界，不被提升为文学接受本身。

## 里程碑诚实性与 gate 判断

producer 对阶段状态的描述是诚实的：M1 的 2,093 个 scope 证据仍完整，但在当前 v5 M0 chain 未接受期间必须受依赖约束；M2 的 N0 覆盖不能抵消中文研究与 snapshot 未完成；M3 的历史 77 包、1,526 个旧 rendering 和 termbase 词形只是 stale 重审输入，当前批准 rendering 为零；历史 pilot/style 亦为 stale；M5/M6 为零，M7 blocked。

gate 的安全性不依赖自由文本说明。它要求当前 M0 subject 的 accepted 三任务链、依赖 milestone、machine checks、decision 值与 true-decision locks 同时成立；现状缺少当前 M0 adjudication，且 M2-M4 decision 明确为 false，所以不存在通过旧文件、空问题账本、历史 7/49 pilot 或已填 termbase 绕开 M4 的路径。

## 残余边界与 adjudicator 建议

1. M0 subject 有意不永久锁定全部下游 schema 与实现；因此本 recommendation 只接受当前 foundation policy 和治理边界，不把 M2-M7 的文学成果或未来代码变更祖父式批准。
2. 动态 M4 control 可以在机械上声明很少类别；它是否遗漏本书真实的叙事声音、关系语域、命名压力、修炼说明、空间动作、诗性与近文言压力，只能由下一轮 collection 三任务链反证和裁定。机器集合覆盖不能替代该判断。
3. `owner_task_id` 与 receipt task path 的离线正则都不能查询编排服务；真实身份责任仍在创建收据时的实际 orchestration 记录。
4. adjudicator 应锁定本文件字节，逐项审查 producer 与本反审，并仅在 receipt chain 有效后重建全部报告。若 fresh build 未保持 M2-M7 的真实关闭状态，应作 `rework-required`，不能靠说明文字覆盖报告。

## Counter-review disposition

`completed`，recommendation 为 `accept`。没有未关闭的 blocking finding；建议进入独立 full-context adjudication。这个 recommendation 不自行接受 M0，不恢复 M2-M4，不授权 M5 或任何外部发布行为。
