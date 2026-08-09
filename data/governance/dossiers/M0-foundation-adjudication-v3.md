# M0 稳定基础与治理裁定（v3）

## 任务与链身份

- role: `adjudicator`
- task_id: `/root`
- stage: `M0`
- scope_id: `PROJECT`
- context_policy: `full-context`
- producer_receipt_id: `RCP-20260810-0001`
- counter_review_receipt_id: `RCP-20260810-0002`
- producer_output_sha256: `90B46CB2F0A8C5D5172EA9546E94BBBB9C3C82380C9782F6F2EF912F3EB05A04`
- counter_review_output_sha256: `82E70E16C18FA310F43FBADFF302D09EDC97419367638BB93DB778B71EF3B259`
- governed_subject_sha256: `51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10`
- disposition: `accepted`

本裁定由与 producer `/root/codex_governance`、counter-reviewer `/root/m0_counter_review_v2` 均不同的实际 Codex 任务完成。我完整阅读了 v3 producer、锁定的独立反审、当前治理合同、M0 subject 实现、旧链生命周期、构建报告及 SQLite 派生索引证据；没有把旧 v2 裁定、裸布尔值、文件存在或机器计数当作本次接受。

## 裁定结论

接受 v3 M0 稳定基础。其准确范围是：锁定不可变 baseline 身份、卷与物理 source-unit 的有序拓扑、稳定卷计划合同、中文源语言与英语目标语言、本地用途、来源排除政策及 Codex-only 三任务治理。它有意不锁 M1 合法改字会改变的 critical wording、题头措辞型 legacy signature、逐段文字、当前 paratext 数量或字数工作量统计。因此本接受为 M1 提供稳定入口，却不冒充 M1 的逐段全文对齐结论。

本裁定只确认 M0。它不宣称 M1、M2、英文命名、试译或翻译已完成，不开放正式翻译，也不扩大发布、上传、商业或外部分发权限。

## 对反审 F1–F4 的处置

### F1：旧链错误的时间切片

采纳。v3 producer 写作时，旧链尚处于 lifecycle 状态迁移的观察窗口；现在三条 v2 收据均已明确标为 `stale`，所以当前 resolver 首先报告没有 accepted adjudication。若绕过 resolver 直接以当前 subject 验旧三 ID，仍会同时得到 lifecycle 状态错误及旧 dossier subject mismatch。两种结果属于不同时间切片，不构成矛盾，也不允许恢复旧链。

### F2：M0 拓扑范围必须窄定义

采纳。M0 锁的是卷／source-unit ordered topology 与卷计划合同，而非“所有 corpus 字段永久不变”。逐段措辞、段落级校勘、前置文本的最终归属、题名文字与所有 critical 改动由 M1 当前哈希、逐 scope 账本、补丁与问题链负责。今后不得用本 M0 接受替代 M1 证据。

### F3：收据写入后的 freshness

采纳并执行。counter-review 收据登记后已重新完整构建：`generated_at=2026-08-09T18:03:40.273537+00:00`，input fingerprint 为 `EDCA2950DB4BC858132141634C3BEADFF302AF723C67A9E097CA0F45CE15C2BC`，source-audit SHA-256 为 `CB68C5F8CCDD66C3C7EA7A6A3DF86A71E4E00D8DD5F9387FD097E27FDA743252`，当时 `build_is_fresh=true`。本 adjudication 及其收据进入登记后会再次改变受控输入，故必须再构建；只有最终构建解析本完整链且保持 fresh，本接受才闭环。

### F4：离线 task ID 信任边界

采纳。仓库只能验证 task ID 语法、三者互异、输出路径、字节哈希、subject 与父子链，不能离线查询编排服务。本链三个 task ID 都来自本次实际任务；正则合法本身绝不被描述为任务真实性证明，未来也不得凭空补造 `/root/...`。

## 证据判断

producer 与 counter-review 对下列事实的独立重算一致：baseline SHA-256 为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`；当前 286 条批准补丁在 1,043 个锚点重建 critical SHA-256 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`；语料仍为 13 卷、2,079 个物理单元、120,697 个正文段落；ordered topology digest 为 `4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA`。这些事实支持当前 M0 subject，但 critical 文字本身继续由 M1 管理。

SQLite 的 `quick_check`、外键、结构表和全文索引计数均一致。它继续保留为可删除重建的语料检索层，只提供定位、召回、频次、共现和上下文窗，不保存唯一文学真值，不自动判错字、源流、命名或译文质量，也不得反写 baseline／critical／dossier。

项目继续实行 Codex-only：生产、反审、裁定、考据、翻译与 QA 都由 Codex 完成；用户提供目标、品味、约束及真正改变范围或授权的方向，不承担项目劳动或签字岗位。

## 最终 disposition

`accepted`。

接受条件是本文件字节哈希被新的 adjudicator 收据锁定后再执行完整构建，并由当前流水线解析 `RCP-20260810-0001 -> RCP-20260810-0002 -> 新 adjudicator receipt` 为唯一有效的 `M0/PROJECT` accepted chain。若该后构建不 fresh、subject 漂移或任一上游工件漂移，本裁定自动失效，不得凭此文本继续放行。
