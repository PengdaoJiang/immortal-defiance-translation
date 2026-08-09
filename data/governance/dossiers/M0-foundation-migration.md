# M0 基础状态迁移档案

## 档案身份

- dossier_id: `DOS-M0-MIGRATION-20260809`
- document_class: `migration-observation`
- stage: `M0`
- scope_id: `PROJECT`
- migration_status: `codex-receipt-chain-required`
- observed_on: `2026-08-09`
- prepared_by_task_id: `/root/codex_governance`
- preparation_context_policy: `full-context`

本文件是新治理制度启用时对已有 M0 状态的可读观察，不是 producer、counter-reviewer 或 adjudicator 收据。`prepared_by_task_id` 只如实记录本迁移说明由哪个 Codex 任务编写，不能据此推导 M0 已经形成三任务验收链。

## 当前可复核基础

截至观察时，现有生成报告把 M0 计算为 `accepted`：`foundation-integrity-v1` 的 10 项机器检查全部通过，旧式的三项布尔决定均为真，既有 artifact locks 显示为 `verified`。该报告记录的 M0 evidence digest 为：

```text
452E414DFE87B256B768288CFAA3A56553CD33EEBF9354F9F2F4A6CEB71AF778
```

可复核的基础事实包括：

- `仙逆.txt` 的受控身份为 SHA-256 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，20,375,366 bytes；项目规则禁止修改、改名、重排或覆盖它。
- 当前 critical text SHA-256 为 `7B406755CFFC0900A98660E637EE212B0749C7D23CA9F752CC7F6D072580BD14`。
- 当前结构为 13 卷、2,079 个物理正文单元和 120,697 个正文段落；结构 signature 为 `AC7A68BCCC599EF330950E7AF3533C5B70D6F39E1FDF1CA20172876E0C0396CA`。
- `build/corpus.sqlite3` 是可重建的派生检索库。现有 source audit 将其标为 valid，并记录 2,079 个正文单元、120,697 个正文段落和 122,799 个可检索文档；它不是真值来源，也不承载唯一的文学结论。
- `project.json` 确认源语言 `zh-Hans`、目标语言 `en`；`data/editorial/use-scope.json` 保存当前用途范围。
- 现有规则排除一切既有英文版和外部平台目录，不允许其进入结构、元数据、考据、命名或翻译证据路径。

主要观察来源：

- `project.json`
- `data/source/baseline.json`
- `data/editorial/patches.json`
- `data/editorial/gate.json`
- `data/editorial/milestones.json`
- `data/editorial/use-scope.json`
- `docs/editorial/source-policy.md`
- `build/reports/source-audit.json`（生成于 `2026-08-08T12:38:16.938161+00:00`）
- `build/reports/milestones.json`

`build/` 下报告是派生产物，可以重建；上述数值只是本次迁移观察，不把生成报告提升为文学真值。

## 旧制度与新制度的断点

旧 M0 依赖三个布尔决定及文件锁：

- `local_source_structure_policy_accepted`
- `target_language_confirmed`
- `intended_use_confirmed`

这些记录足以说明当时的项目配置与机器验证状态，却没有证明 producer → counter-reviewer → adjudicator 三个不同 Codex 任务曾经实际完成独立工作。原记录中的“人工接受”措辞同样不符合项目现已明确的 Codex-only 责任模型。

因此：

- 不把旧布尔值倒填为 Codex 收据；
- 不为不存在的反审和裁定虚构 task ID；
- `data/governance/task-receipts.tsv` 在迁移起点只保留表头；
- 在新治理口径下，M0 的当前状态应理解为“机器基础已建立，Codex 三任务验收链待迁移”，而不是凭本档案再次宣布完成；
- M1/M2 的实际文学生产必须直接采用新收据契约，不等待用户承担任何审校或签核工作。

## 后续迁移条件

若项目决定让 M0 同样受新文学责任链约束，应由三个真实且不同的 Codex 任务依次完成：

1. producer 基于当前受控输入形成新的 M0 基础论证工件并登记真实收据；
2. counter-reviewer 在独立上下文中核查基线保护、结构政策、用途边界、外部来源排除与可重建性，并锁定 findings；
3. adjudicator 审阅前两项工件，处理异议后登记 `accepted`、`rework-required` 或 `unresolved`。

在这三项真实收据出现前，任何代码都不得把本迁移说明、旧姓名字段、三个布尔值或一个 `valid` 报告解释成新制度下的文学验收链。
