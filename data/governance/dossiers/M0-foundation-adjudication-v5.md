# M0 基线与文学治理裁定（v5）

## 裁定身份与锁定链

dossier_id: DOS-M0-FOUNDATION-ADJUDICATION-V5-20260827
artifact_class: foundation-adjudication
attempt: v5
task_id: /root
role: adjudicator
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
producer_receipt_id: RCP-20260827-1700
producer_task_id: /root/m0_v5_producer
producer_output_sha256: BAD2E13F527642708D5ECB8AB793F8783A27C2CBFB8981D74BD4ED7FAB697AFA
counter_review_receipt_id: RCP-20260827-1701
counter_review_task_id: /root/m0_v5_counter
counter_review_output_sha256: E4669B65186E8059233F299AE215EBC3B3830339291712965EFB16AB7937F1D5
adjudication_status: accepted
disposition: accepted
observed_at: 2026-08-27T11:17:00Z

subject_sha256: 688CB3E2DA8E43E96D4DA27B145549554A1968712DA27C5729AF758616066306

本裁定完整读取并核对 producer 与隔离 counter-review 的锁定字节、当前 M0 subject、治理合同、里程碑合同、gate 锁、相关实现和定向测试。三个任务 ID `/root/m0_v5_producer`、`/root/m0_v5_counter` 与 `/root` 真实且互异；本任务没有把 producer 的结论或反审的 recommendation 当成自动接受条件。

## 裁定结论

接受当前 M0/PROJECT v5 foundation。producer 对基线、用途、治理边界和阶段状态的陈述成立；counter-review 的六项对抗性检查没有留下 blocking finding，其关于生成物新鲜度的提示不是文学或治理缺陷，而是本链登记后必须完成的可复算验证步骤。

本接受只确认基础合同和“机器事实／Codex 文学判断”的责任边界，不接受 M2–M7 的具体文学成果，不恢复 stale M2/M3/M4 工件，不授权 M5，也不扩大本地用途权限。

## 逐项裁定

### 1. 不可变底本与中文责任链

`仙逆.txt` 的 SHA-256 仍为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，与 baseline manifest 一致，工作树无该文件差异。中文改字仍只能经声明 baseline hash、精确 anchor 和预期次数的 patch ledger 进入 `build/`；清理日志与桌面 provenance 没有进入 corpus。M0 对合法 M1 文字变化保持层级隔离，而 M1 的 source hash、scope、issue links 和三任务链继续约束实际中文校勘。

### 2. 文学判断不再由模板非空冒充

接受 producer 与反审的共同结论：命名 validator 不再以 `literal_elements`、`allusion_or_resonance`、`relationship_scope`、`disclosure_constraint`、`cultural_assumptions`、`strengths`、`risks`、五类 `*_review` 或 `register` 的非空状态判定文学质量。表格可以保留简明投影，但词源、语义、生态位、声音、韵律、误联想与译名得失必须在 hash-locked producer、counter-review 和 adjudication dossier 中被实际讨论。

程序仍可拒绝未知 item/source/receipt、错误 subject、失配 hash、重复或遗漏成员、非法状态、CJK 冒充英文 canonical form，以及选择结果与已记录策略不一致；这些是身份与内部一致性检查，不是文学裁决。

### 3. 拼音是默认路线而非无例外法令

确认姓—名结构仍须记录可核验的姓与名部件，二者拼合必须等于受治理中文形式。标准姓前名后拼音继续作为项目默认；若完整文学三链证明另一策略更合适，机器不得只因偏离默认而否决。只有在已选择 `pinyin` 策略时，`pinyin_form` 与最终英文形式才作为同一决定的内部一致性受到检查。

### 4. M4 代表性由动态 control 与文学三链承担

当前里程碑合同不再预写死七类、七样本、49 段或样本顺序。control 声明本轮集合，机器验证稳定 source IDs、精确集合覆盖、未知／跨样本引用、顺序不回退、目标身份和收据链，并允许合理的一对多与多对一。代表性是否真正覆盖本书的声音、语域、关系、命名和结构压力，由一个 collection-level producer → isolated counter-reviewer → adjudicator 链审理；style freeze 另有独立链。历史 7/49 只保留为 stale evidence。

### 5. 真实任务身份与生产粒度

`translation-issues.tsv` 使用 `owner_task_id`，机器只接受 canonical `/root/...` 形态，不再容纳“译者”“编辑”“专家”或模型名等自由文本假角色。离线正则不能证明编排存在性，故创建记录时仍只能填写实际任务 ID。M5/M6 的文学责任在卷级与 metadata 工作包上闭环，不再为 2,079 个 source unit 复制三链；source unit 保留段落锚、源 hash、译文状态和 QA 事实。

### 6. 阶段状态与权限

本裁定不把结构有效误写成阶段完成。登记接受收据并重建后，预期 M0 与 M1 恢复 `accepted`；M2 仍为局部重开的 `in_progress`，M3 与 M4 仍因真实依赖和 stale 文学权威而 blocked，M5–M7 保持未生产／未批准。若新鲜构建不能得到这一状态，本链必须立即按生命周期失效处理，而不能用本文件覆盖机器事实。发布、上传、分发、印刷和商业使用继续未经授权。

## 对 counter-review findings 的 disposition

| Finding | 裁定 |
| --- | --- |
| F1 receipt、hash edge、旧 v4 stale 与新 subject 隔离 | 接受；以 `1700 → 1701 → 1702` 建立唯一当前链。 |
| F2 动态 M2/M3 packages 与非模板化文学 prose | 接受；保留集合、引用、subject、hash 与 lifecycle 检查。 |
| F3 动态 M4 control、集合级三链及一对多／多对一 | 接受；代表性充分性明确归文学三链。 |
| F4 canonical `owner_task_id` 及离线真实性边界 | 接受；不得把格式合法冒充任务真实存在。 |
| F5 gate true-decision locks 与下游 inactive decisions | 接受；不得祖父式恢复 M2–M4。 |
| F6 旧 build 需在本链完成后刷新 | 接受为闭环验证要求；立即执行完整 build、doctor、gate、nomenclature QA 与回归。 |

## 最终 disposition

`accepted`。当前 M0 foundation 与去代码化文学治理边界获得本次三任务链接受。该 disposition 仅在收据输出哈希、review edge、subject 与后续新鲜构建保持一致时有效；任何漂移按现行 lifecycle 规则使依赖状态失效。
