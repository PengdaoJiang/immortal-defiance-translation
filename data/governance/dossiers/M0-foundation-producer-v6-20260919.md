# M0 基础政策与路线修订生产复核（v6）

## 实际任务与范围

dossier_id: DOS-M0-FOUNDATION-PRODUCER-V6-20260919
artifact_class: foundation-production
attempt: v6
task_id: /root/route_audit_architecture
role: producer
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
disposition: completed
recommendation: proceed-to-independent-counter-review
observed_at: 2026-09-19T08:45:12Z

subject_sha256: 45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7

本任务实际参与了路线工程审视及卷计划投影锁修正，随后在政策冻结通知后承担本次 M0 producer；使用完整会话上下文，不声称隔离反审。本文件须交给另一真实任务审查，之后由第三任务裁定。本任务未修改历史文学工件、历史收据或 M2 continuation，也未接受 M2–M7。

本次生产输入的 canonical manifest 是 `scripts/novel_pipeline.py:m0_foundation_subject_sha256` 所构造的稳定基础载荷；其摘要即上面的 subject，可作为本 producer 收据的 `input_sha256`。它包含不可变 baseline 身份、稳定有序拓扑、项目及语言、用途、来源政策、治理章程、收据合同、里程碑合同和卷计划稳定覆盖投影。下表同时保存本次阅读文件与现场复算事实，不能据此把整个工作区都扩展为 M0 文学接受范围。

## 生产结论

本次治理与里程碑政策修订保留了英文全书本地主母版这一终点、独立中文前置闸门、逐范围／逐项覆盖、真实三任务责任及用户无需参与生产审核的边界。新增内容让共享阅读、语义关系分包、有限范围补审与历史继承有了明确责任，同时说明未实施的工程迁移不能由文档宣告生效。我建议以此新 subject 建立独立反审和裁定链。

这不是沿用 M0 v5 的接受。治理章程与里程碑合同实际变更，新 subject 不再匹配旧 `RCP-20260827-1700 → 1701 → 1702` 链。旧工件保留其原字节与身份；新链的接受及 gate 相应锁定由后继反审、裁定和登记步骤完成。

## 来源、结构与机器复算

我从不可变底本原始字节重新读取文本，在内存应用受控补丁并分段，未调用写入型 build／assemble。随后重算稳定 M0 subject、卷计划合同、当前 receipt registry 与 gate 锁，得到：

| 事实 | 复算值 |
| --- | --- |
| baseline SHA-256 | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| baseline bytes／CRLF 物理行 | 20,375,366／126,983 |
| current critical SHA-256 | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| current critical bytes | 20,375,175 |
| 卷／source units／正文段落／前置文本段落 | 13／2,079／120,697／10 |
| ordered topology SHA-256 | `4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA` |
| 卷计划稳定覆盖投影 | `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838` |
| 卷计划验证 | `valid=true`，与当前 corpus 的范围、段落、次序及参考字数一致 |
| 当前 registry | 1,734 条收据，441 条结构有效 accepted chains，`valid=true`，errors 为空 |
| 按本次 subject 解析 M0 旧链 | 不有效：旧 producer subject 不匹配当前治理载荷 |

baseline 的 UTF-8／无 BOM／CRLF 身份与 manifest 一致；Git 中 `仙逆.txt` 和 `source-cleaning-log.md` 没有差异。没有读取或回填桌面原件，没有将清理日志当作小说正文。范围章、重复显示章号与稳定 SU 身份仍按本地来源政策保存。具体中文修复及 M1 文学结论继续由它们自己的证据链负责，本 M0 重算没有重新裁定这些句子。

## 实际政策变化及锁定文件

| 本次 M0 组件 | SHA-256 |
| --- | --- |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242` |
| `data/governance/schema.md` | `B4ACD1D60C2894F486653622486276CF27E973E7D3BE1BCF7FC5BF57E4F82440` |
| `data/editorial/milestones.json` | `FD9C9CB137A8590340A192563B64119822061D1B2EB43384938D7B0F5B328E02` |
| `project.json` | `6E3B3BE4B76D47D8553424644CB859CA0B44EB1C0301CF0807354A7C407F2C63` |
| `data/editorial/use-scope.json` | `837E18327814E9A7EF7675156D521EA66F387A82DB3E1A67011F8857470850D4` |

我另外做了仅在内存生效的摘要替换试验：保留本次稳定结构和其他组件，只将治理章程、里程碑合同摘要代回 v5 档案记录的 `7B0555971AEA60C4C44943EB5D985C305BC88505A7FCBB0504340BA3AC7CBEAD`、`2135CD7E64F84C6C2890031DEEC7A4A3B6A16EF0927449EA327ED7D3FD5CCF11`，所得 subject 精确回到 v5 的 `688CB3E2DA8E43E96D4DA27B145549554A1968712DA27C5729AF758616066306`。这个对照只说明本次 subject 变化来自真实政策更新，不能给旧链赋予新政策权威。

我完整读取路线方案及五份流程文档；它们是政策解释与当前执行边界，并非 M2 文学接受输出。本次读取版本如下：

| 文件 | SHA-256 |
| --- | --- |
| `docs/workflow/route-revision-20260919.md` | `3F74A9FA42EA9517182B0B7467465B0404CBCF0E9C08AA5A73F1F07C732139F5` |
| `docs/workflow/milestones.md` | `07E2EFB865ADF043C1DDB93D8B89BBD48EAF6B812F81EAB94C481DA375B8AE4C` |
| `docs/workflow/full-text-alignment.md` | `19DB1238C729C25DF6CB1F86AFEB0744B94C3E969AF78D5CA94B239435EA3D6E` |
| `docs/workflow/nomenclature-research.md` | `3F6BF0CCBDC7D7DA54EBE339660691DD04D3DA81FB17716AF3D1945057504A6E` |
| `docs/workflow/pretranslation-gate.md` | `890A170A0F2193E6549F9A3B630D89CBFE589AFC1FA6041E57D989171E924EB2` |
| `docs/workflow/translation-production.md` | `5FD7B2CA8B58E31A2B4C4412D8EE148492EF2652EE6897B6C693588890F68C19` |

## 文学治理判断

共享阅读不会造成 M1/M2 互相代签：同一中文场景可同时产生校勘发现与名物发现，但两套覆盖、判断与各自三任务链仍独立。按词族、人物身份链或器物经历共读，也没有减少逐项可追踪的中文结论及反审。风险分级只改变证据深度，不能以抽样批准低风险条目。这些安排减少重复检索，同时保留本项目最关键的中文权威和文学责任。

本次章程把重新审读、继承旧判断和机械重打包明确分开，是必要纠正。新任务不得只改 task ID／hash 后自称重读；只有实际新核读的结论才能按新任务身份登记。对未变成果，需要解释继承范围并保留旧责任。这一要求允许简短但可追索的判断，不增加固定 prose slots、字符数、统一 recommendation 或要求“零分歧”的机器门槛。

情节记忆与研究者全书知识可能帮助上下文判断，也可能把后揭身份提前泄漏。新政策要求任何身份、称谓或规则记忆回到中文源位置，并保留场景可披露上界；M4 必须检验所用记忆和局部修订方法。我接受它作为未来工作的检查方向，不在本 M0 文件里声称这些方法已经通过本书试译，亦未把社区示例译文或词表引入语料。

八个里程碑的全书验收 DAG 保持原样。M3 的簇内 N2→N3→N4 排程不绕过 M1/M2；M4 的代表性矩阵和风格冻结仍是全书生产入口。M5/M6 允许提前审阅冻结的完整卷稿，但不意味着 M6 全书可以在 M5 全书接受前通过。

## 卷计划工程修正及验证边界

本任务修复了同一统计列同时被“排除于 M0 subject”和“整表字节锁定”两种相矛盾规则约束的问题。V06 参考字数 573548 与当前中文 corpus 一致，保持不变。新增显式 `translation-volume-plan-contract-v1` 投影，只可用于 `gate.json` 的 `local_source_structure_policy_accepted` 组、`data/editorial/translation-volume-plan.tsv` 这一精确路径；其他文件继续使用字节锁。稳定七字段的顺序、范围、单元数和段落数仍进入摘要，统计本身仍由 corpus 验证，不能乱填。

`python -B -m unittest tests.test_gate_projections -v` 的七项针对性测试均通过，覆盖统计变化不失效、七个稳定字段变化均失效、未知投影／错路径／错组拒绝、真实政策字节变化失效、旧 byte lock 不被静默改义、畸形 schema 拒绝、工作量仍核验实际 corpus。原有 `test_m0_subject_ignores_m1_writing_level_changes` 亦通过。另一个旧 M0 合同变化测试原先给 TSV 追加单列 `changed` 制造畸形表；根任务把该用例改为合法范围变化后，我重新运行 `test_m0_subject_drifts_for_baseline_topology_and_contract_changes`，通过。共九项有针对性的检查由本任务实际运行通过；这不意味着全量测试通过，根任务已报告仍有 M0 待登记及既有 M1/M2 恢复状态相关的失败。

投影修正自身不需要改写 v5 文学结论；本次 v6 的必要性来自已变更的治理章程与里程碑政策。现场 gate 的卷计划投影项已经匹配，但 M0 来源组因仍持旧 milestones 锁而为 `drifted`，M1 历史锁也为 `drifted`；目标语言和本地用途锁 verified，M2、M3、pilot、style 决定仍关闭且锁为 inactive。后续裁定若接受 v6，只能按当前政策重锁必要 M0 项，不得顺便宣布 M1 或 M2–M4 已重新接受。

## 不能由本次 M0 提前完成的事项

1. M2 可信反审覆盖须重新分类和核读。本任务没有重审那 4,943 条文学记录，也没有证据把它们统称有效或无效；路线方案已知的模板新增范围和内容错位须由新的实际反审处理。
2. 当前 M2 包仍使用全局文学账 hash。包级依赖锁和增量装配只是迁移方向，旧 subject 与锁继续生效；本任务未删除它们或扩展旧事故白名单。
3. 当前卷级 M5 subject 锁当前 target documents；只有全书 M5 已接受时，现实现才按历史接受方式处理后续改译。要在全书 M5 前晋升某卷 M6 的实质改译，仍须实现并验证卷级不可变初稿、明确的同卷开工条件及差异重放。在此之前，只能对冻结卷稿审读、登记问题与建议，不能把提前反审解释为现有 target-tree 迁移已经实现。
4. gate、政策以及接下来真实新增 M0 receipts 会改变旧 M2 continuation 所锁的 prestate。必须保存旧事故输入并提供明确的继任治理迁移，不能给旧错误字符串、旧 gate 或旧 receipt 数换新 hash 以假装历史未变。
5. 被忽略的 `build/staging/` 仍含后续恢复所需生成器。移到受控脚本及保存不可替代输入属于下一恢复节点，本任务未完成这项迁移，也不宣称当前 M2 恢复已能从空 build 目录完整重放。

这些事项限制后续施工与文学接受，不使本次基础政策本身相互矛盾。建议独立反审重点挑战：稳定投影是否只排除了派生统计，路线文档是否把“迁移方向”冒充“已可执行能力”，历史继承是否保留了实际责任，以及新的 M0 subject 是否完整体现真实政策变化。只有反审及第三任务明确裁定后，才可登记本 v6 的正式接受；此后仍须运行新鲜构建和相应 QA。
