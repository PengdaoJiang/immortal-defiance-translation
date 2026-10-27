# M0 基础与文学治理最终裁定（v4）

## 任务与链身份

dossier_id: DOS-M0-FOUNDATION-ADJUDICATION-V4-20260827
artifact_class: foundation-adjudication
attempt: v4
task_id: /root
role: adjudicator
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
review_of_receipt_id: RCP-20260827-1601
producer_receipt_id: RCP-20260827-1600
producer_task_id: /root/literary_governance_consistency_audit
counter_review_task_id: /root/m3_integrity_producer
producer_output_sha256: 4C455E8FA14247831BD3C27560794AF2582FE975DD00BD04C8F8E14B33D95E87
counter_review_output_sha256: 381311858902A6E2B350C4E5688A2495328BB0B0E7CBFDCEE2F057DC201C205F
governed_subject_sha256: 639F7A09C18592C11BBBD05C1AE4C29111CA330AF576504E43F27C09543BC7F9
disposition: accepted
adjudicated_at: 2026-08-27T10:42:24Z

本裁定由与 producer、counter-reviewer 均不同的真实 Codex task `/root` 完成。我已完整读取 `RCP-20260827-1600` 锁定的 producer v4、`RCP-20260827-1601` 锁定的独立反审、当前 M0 投影实现、治理合同、里程碑合同、来源与用途政策、生命周期登记簿，以及反审期间关闭三项 finding 后的代码、数据状态和测试证据。旧 M0 v2/v3 链只作为 `stale` 历史证据，没有接入本 attempt。

## 裁定结论

接受当前 M0 foundation 与文学治理边界。

本接受的准确范围是：不可变中文 baseline 的字节身份；卷与物理 source-unit 的稳定有序拓扑；卷计划的稳定覆盖合同；中文源语言、英语目标语言、本地工作区用途；来源排除；Codex-only producer → counter-reviewer → adjudicator 责任；以及 receipt 的身份、hash、edge、subject 和 lifecycle 合同。

本裁定不把下游实现永久并入 M0 subject，也不接受 M2、M3 或 M4。当前 M2/M3 均为 incomplete，M4 依赖证据为 stale，M5/M6 尚未开始；既有英文版、平台目录、小说站、粉丝词表和 translation memory 继续排除。发布、上传、分发、印刷和商业使用仍未授权。

## 对 producer 与反审 findings 的处置

### F1：M4 一对多分段

采纳反审并确认已关闭。旧 validator 曾把同一中文段落在两个连续英文 segment 中出现视为重复，从而让 Python 决定英语节奏。当前合同只要求 declared source set 与 target coverage 集合相等、source 属于当前 unit/sample、target ID 唯一、segment 内 source ID 唯一、source 顺序不逆行；同一 source ordinal 可以在相邻 target segments 重复。合法 split 与 merge 已通过测试，omission、unknown、cross-sample 和倒序仍失败。因此放宽的是文学 segmentation，不是来源身份或可逆性。

### F2：M7 `two-person` 旧措辞

采纳反审并确认已关闭。master 命令现明确要求 Codex producer、counter-reviewer、adjudicator 三任务链；实际 M7 validator 本来也没有等待人类岗位。用户仍只提供目标、品味、约束和真正改变范围或授权的方向，不承担生产、审稿或签字劳动。

### F3：stale receipt 仍挂 active 状态

采纳反审并确认已关闭。337 条旧 M3 name-analysis 和 21 条旧 M2 Chinese-origin claim 仅将 lifecycle status 降为 `superseded`；另有 64 条 name-analysis 与 271 条 origin claim 已在更早 superseded chain 下。文字、来源、receipt ID 和历史证据全部保留。现在以 `approved`／`supported` 指向 stale 或 superseded receipt 的 active 行为 0；真实 nomenclature QA 为 structurally valid、零 error，同时如实报告 M2/M3 incomplete，历史英文行只产生非权威 warning。

### F4：M0 subject 的窄边界

采纳为必要范围条件。current critical wording、旧 wording-bearing structure signature、下游 schema／代码和字数工作量统计不进入 M0 subject；否则 M1 的合法改字会反向破坏入口。它们并未失去约束：M1 继续锁 patch anchor、critical/source-unit hash、issue、scope coverage 和三任务链；M2–M7 各自用当前 subject、stage gate、counter-review 和 regression QA 管辖。不得把本裁定扩写为“全项目永久批准”。

## 机器事实与文学责任边界

当前代码只应拒绝可客观复算的失败：身份错误、集合漏项／重复／越界、source 或 subject hash 漂移、receipt edge 断裂、lifecycle 失效、引用未知、状态与来源不一致、不可重建。它不得通过固定 prose key、字符数、模板措辞、来源数量、数组顺序、统一 recommendation 或自动 adjudication 证明错字、词源、名字结构、英文自然度、叙事声音或文学充分性。

本轮已落实这一边界：

- M1 artifact 按 scope 集合覆盖，历史 checks/findings/rationale/notes 可保留但不被 Python 解析为文学证明；12 SU／60,000 Han 仅是工作量上限。
- M2 N0、M2 N1、M3 N2–N4 只硬校验 package/scope/item 身份、集合、hash、引用、selected ID、链路与 staleness；动态 package 可按关系簇、词族或概念系统组织，A/B 来源不足为 review warning 而非自动裁决。
- M4 使用 pilot collection 链与独立 style 链，类别、样本数、顺序和段落配额由 control 声明；历史七样本／49 segment 不成为未来固定合同。
- M5/M6 使用连续卷级与 metadata packages；2,079 个 unit JSON 只保留源 hash、译文和段落对齐，不携带微型治理收据。

这些结构仍要求 producer 写出真实可读论证，counter-reviewer 对锁定输出提出独立挑战，adjudicator 明确处置异议。代码不解析 prose，不等于可以没有文学判断。

## 独立核验

裁定前复算得到：M0 subject 仍为 `639F7A09C18592C11BBBD05C1AE4C29111CA330AF576504E43F27C09543BC7F9`；producer 与 counter 输出 hash 分别与收据完全一致；receipt registry 在 adjudication 前为 1,688 行、valid、零错误、accepted M0 chain 为 0；两个旧 M0 attempt 六行全部 stale。

当前 policy component hashes 与两份上游档案记录一致。针对 M1、nomenclature、M4、governance、pipeline 和 termbase 的核心回归共 150 项通过；`git diff --check` 通过。反审另独立通过 pilot／pipeline 45 项，并验证当前 stale pilot 结构为 valid、M2/M3 completion false、active M3 accepted dossiers 为 0。

本 adjudication 文件和随后新增的 receipt 会改变 build input fingerprint。因此最终接受必须以 `RCP-20260827-1602` 登记后执行一次完整 fresh build 为闭环条件：registry 必须解析唯一有效的 `1600 → 1601 → 1602` M0/PROJECT accepted chain，M0 与 M1 才可在生成报告中恢复 accepted。若 subject、上游文件、receipt edge 或 true-decision artifact lock 漂移，本裁定自动失效。

## 最终 disposition

`accepted`。

接受的是窄而稳定的 M0 foundation 及其文学治理边界；所有被重开的研究与翻译阶段继续保持关闭，直到各自新的真实三任务文学链和确定性 QA 都完成。
