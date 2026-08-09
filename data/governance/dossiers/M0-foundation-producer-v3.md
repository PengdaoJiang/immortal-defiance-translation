# M0 基础与治理生产刷新（v3）

## 任务身份

dossier_id: DOS-M0-FOUNDATION-PRODUCER-V3-20260810
artifact_class: foundation-production
attempt: v3
role: producer
task_id: /root/codex_governance
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
producer_status: completed
produced_at: 2026-08-09T17:38:32Z
prior_attempt_producer_receipt_id: RCP-20260809-0001

subject_sha256: 51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10

本文件是一次全新的 M0 producer attempt，不是对 `M0-foundation-producer-v2.md` 的改写，也不复用其收据、反审或裁定。实际编排任务 `/root/codex_governance` 在本次新 turn 中重新读取了当前受控输入、M0 投影实现、治理合同、收据登记簿、fresh build、SQLite 元数据和里程碑报告，并独立重算受治理载荷。

旧 v2 链锁定的是旧 subject `ECC10E039F1D3603C97DB156AB67415D35C4A39C35052347F74350F3732307D9`。本轮合同与结构锁迁移后，当前 subject 已变为本文件上方声明的 `51AC…8C10`；旧链因而不能接受当前 M0，三个旧收据将由后续登记步骤保留原成果并标记为 `stale`。本 producer 不修改登记簿，也不把旧 counter-review 或 adjudication 接到新 attempt 上。

## 范围与结论

本次 producer 判断覆盖：

1. 不可变中文 baseline 的字节身份与来源边界；
2. 当前 corpus 的卷、物理单元、顺序、范围章、重号章和显示章号覆盖等稳定拓扑；
3. 英语目标语言、本地工作区用途、来源排除规则与 Codex-only 治理合同；
4. 13 卷生产计划中稳定的卷界、单元数、段落数和交付顺序；
5. M0 三任务收据链、subject binding、旧链失效和构建新鲜度；
6. SQLite 作为可删除、可重建派生检索索引的定位。

生产结论为：**当前 M0 基础载荷完整、一致、可复算，可以进入全新的独立 counter-review；M0 本身仍未获接受。** 当前 gate 的三个既有锁均已重新核实为 `verified`，但 subject-bound v2 链已经失效，M0 报告因此保持 `stale`。只有本档案的新 producer 收据、另一个真实 Codex 任务的反审收据和第三个真实 Codex 任务的 adjudication 收据形成全新有效链，并在登记后重建为 fresh，M0 才能恢复 `accepted`。

本判断不声称 M1 中文全文对齐、M2 中文名词盘点与溯源、英文定名、试译、全面翻译或母版已经完成，也不授权上传、发布、分发、印刷或商业使用。

## 独立复算

我没有直接采用任务消息给出的 digest。除调用当前 `m0_foundation_subject_sha256` 外，另行按实现公开的规范投影组装 canonical JSON：UTF-8 编码、键排序、紧凑分隔符、保留非 ASCII 字符，再独立计算 SHA-256。三个结果一致：

- 独立 canonical payload：`51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10`；
- 当前流水线函数：`51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10`；
- `build/reports/source-audit.json` 报告值：`51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10`。

同时直接读取文件字节重算：

- `仙逆.txt` SHA-256：`0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`；
- `build/zh-critical.txt` SHA-256：`852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`；
- `build/reports/source-audit.json` SHA-256：`60C0959ACF5BEA1B3B8EB96980CE365D4BAF29396A8950F57099B36446269EDB`；
- 当前输入 fingerprint 与 `build/runs/latest.json` 记录均为 `36A060649E8563036DE7DA59167B44A8CC9047F49F9F0DFE1830D01175085FA1`；
- `build_is_fresh(config)` 返回 `true`。

这组交叉核验同时排除了“报告字段自称正确但底层文件或输入指纹已经漂移”的情形。

## 当前机器事实

### 不可变 baseline 与当前 critical

- `仙逆.txt`：20,375,366 bytes、126,983 个 CRLF 物理行，实际身份与 `project.json`、`data/source/baseline.json` 一致；它仍是唯一正文权威，构建不得修改它。
- 当前补丁账本有 286 条受控记录，完整构建应用 1,043 个精确替换实例。
- 当前 critical SHA-256 为 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`。
- 当前 critical 是本次 producer 核实的工作区现况，但它**不属于 M0 subject**。M1 的合法中文修复本来就会改变 critical wording；若把 critical hash 锁进 M0，就会使 M1 每次正常工作都反向使其入口 M0 失效，形成阶段死锁。

### 稳定 corpus 拓扑

- 13 卷、2,079 个物理 source units、120,697 个正文段落、10 个显式前置文本段落；
- 卷级单元数依次为 56、69、60、205、67、186、231、248、345、136、181、207、88；
- ordered topology SHA-256：`4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA`；
- 当前 wording-bearing legacy structure signature：`3737E5097E6FC8F0DC0A88CBB16F9B378F55E742155B4BD8BF4C42EF894C39CE`。

M0 现在锁定 ordered topology、卷／单元计数、范围章、重号章、源行位置和显示章号覆盖，而不锁定会随 M1 文字修复变化的旧 structure signature。两个本地范围标题和六组重复章号仍按本地来源事实保存；该拓扑锁不授权猜测性拆章、补写或重编号。

### fresh build

最终 producer 前置构建的可复算坐标为：

- generated_at：`2026-08-09T17:37:14.836149+00:00`；
- input fingerprint：`36A060649E8563036DE7DA59167B44A8CC9047F49F9F0DFE1830D01175085FA1`；
- source-audit SHA-256：`60C0959ACF5BEA1B3B8EB96980CE365D4BAF29396A8950F57099B36446269EDB`；
- `build_is_fresh=true`。

该构建发生在本 v3 dossier 和新收据写入之前。新文件及后续收据进入受控证据链后，主线必须再次重建；这里记录的是 producer 观察和生产依据，不企图将 dossier 自身写进一个自引用 fingerprint。

### gate 与当前 M0 状态

合法变化导致漂移的 `project.json` 与 `data/editorial/translation-volume-plan.tsv` 两个既有锁已经按当前字节重签；当前 M0 三个 lock groups 均为 `verified`。当前机器检查共 12 项，除 `m0_codex_governance_chain_accepted=false` 外其余 11 项通过；M0 的唯一 blocker 是：

```text
machine:m0_codex_governance_chain_accepted
```

这证明旧布尔决定和重新验证的 artifact locks 不能自行把 M0 提升为 accepted。收据登记簿本身结构有效，但当前 `M0/PROJECT` 解析失败，明确错误是旧 producer dossier 的 subject 与当前 governed payload 不一致。

## 当前 M0 subject 的语义边界

本次 M0 投影纳入：

- baseline 的预期与实际 path、SHA-256、bytes、physical lines 和 CRLF 计数；
- `project.json` 中去除 legacy structure signature 后的 expected topology；
- 当前 ordered topology、卷／单元计数、卷级单元分布、范围章、重号章及显示章号覆盖；
- project ID、源语言 `zh-Hans`、目标语言 `en`；
- `data/editorial/use-scope.json` 的完整内容；
- source policy、Codex governance、receipt contract 和 milestone contract 的当前字节哈希；
- 卷计划的 checkpoint、卷 ID、首尾单元、单元数、段落数和交付顺序所形成的 canonical contract digest。

它明确排除：

- critical text SHA-256；
- wording-bearing legacy structure signature；
- 卷计划中的 `zh_characters_reference` 派生工作量统计；
- receipt IDs、dossier paths 和生命周期时间戳。

这些排除不是降低审计强度，而是把 M0 稳定基础与 M1 合法文字修复分开。critical、旧 signature 和中文字符参考值仍由当前构建及相应阶段 QA 验证，只是不作为 M0 接受链的恒定 subject。

当前关键证据为：

| Evidence | SHA-256 / canonical digest |
| --- | --- |
| `project.json` | `6E3B3BE4B76D47D8553424644CB859CA0B44EB1C0301CF0807354A7C407F2C63` |
| `data/editorial/use-scope.json` | `837E18327814E9A7EF7675156D521EA66F387A82DB3E1A67011F8857470850D4` |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `313115BC9874363C379B6B91CCD674E1BD30201010C63FDFA8801CB858AD6C68` |
| `data/governance/schema.md` | `1EE78EBC66BC748A6ADD0088B97E3FC4A7276B18C1338A7144D6428CF0FEC359` |
| `data/editorial/milestones.json` | `5D64AF1D1D7B4E9B4150C4437DDDA3103B2F0AD1062526767B5FAD5623E25BAD` |
| volume-plan canonical contract | `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838` |
| `data/editorial/translation-volume-plan.tsv`（完整文件，供来源追溯） | `25745DA509C9A084B79A2AB29D7643DA96C75197112005C6EB4CE480F6F80EFC` |

## 旧链失效与新 attempt

旧链为：

```text
RCP-20260809-0001  producer         /root/codex_governance
  -> RCP-20260809-0002  counter-reviewer  /root/m0_counter_review_v2
       -> RCP-20260809-0003  adjudicator      /root
```

这三项输出在各自历史时点形成了一条真实、完整、曾获接受的链；其字节证据必须保留，不能改写成 v3。现在的失败不是角色顺序、task ID 或文件哈希损坏，而是上游 producer 锁定的旧 subject 已不再等于当前 M0 payload。合同从“锁 critical wording／旧结构 signature”迁移到“锁 immutable baseline／ordered topology”，卷计划也从完整文件字节锁迁移为排除派生字符统计的稳定 contract projection。因此旧链将按治理合同标记为 `stale`，而不是被删除或伪装成仍适用。

本 v3 必须获得一个全新的 producer receipt，随后只能有一个全新的 counter-review child；新 adjudicator 再审查两项新工件并给出 disposition。新链内部三项 task ID 必须两两不同；旧 counter-review 与 adjudication 均不能复用。

## SQLite 的派生定位

以 read-only URI 直接打开当前 `build/corpus.sqlite3`：

- `PRAGMA quick_check`：`ok`；
- `PRAGMA foreign_key_check`：0 项错误；
- `volumes`：13；
- `source_units`：2,079；
- `paragraphs`：120,697；
- `search_documents`：122,799；
- `search_fts`：122,799。

metadata 记录 source／critical hash、生成时间、input fingerprint 以及 source-unit、paragraph、paratext 和 search-document 计数；`volumes` 与 `search_fts` 是本次只读表查询值，不冒充 metadata 字段。数据库只供 Codex 做召回、定位、上下文窗、卷章过滤、频次和共现查询。它位于 `build/`，可以从受控输入重建，不承载唯一的校勘结论、名词源流、文学解释、译名决定或验收状态，也不得反向覆盖 baseline、critical text 或可读 dossier。

## Codex-only 责任与信任边界

本项目全部语料整理、校勘、考据、翻译、反审、裁定、QA 和工件维护由 Codex 完成；用户只提供目标、品味、约束以及真正涉及范围或授权的必要方向，不承担生产、填表、审稿或签字。

代码只核验 task ID 形态、角色拓扑、哈希、锚点、覆盖、依赖、失效和可重建性，不以计数、枚举或布尔值裁定错字、源流、命名、人物声音或译文优劣。离线仓库验证器也不能反查编排服务来证明一个语法正确的 task ID 确实运行过；本文件的 `/root/codex_governance` 来自当前实际任务，新反审与裁定同样必须使用编排真实返回的 task ID。

## 已知限制与反审请求

1. v3 producer 收据尚未登记，新反审和新裁定尚未发生；本文件单独不能使 M0 accepted。
2. 当前 fresh build 是 producer 的前置依据。每次新增或变更 receipt 后都必须重建，最终接受只认 adjudication 登记后的 fresh build。
3. 当前 critical `852B…B835` 和 legacy structure signature `3737…39CE` 是已核实的现况，但不属于 M0 subject；反审应确认这一排除确实消除了 M0→M1 的自失效死锁，同时没有放松 topology 验证。
4. 旧链目前仍以历史状态值存在于登记簿，但 current-subject resolution 已经失败；后续迁移必须将其三行标为 stale，并保留原输出与哈希。
5. SQLite 完整性只证明派生索引与当前构建一致，不证明任何检索命中的文学解释正确。
6. M0 通过只开放 M1 与 M2 两个独立中文前置阶段，不折算它们的进度，也不放行试译或正式翻译。
7. 建议 counter-reviewer 独立重算 M0 canonical payload、直接核对 baseline／critical 字节、重查 topology 与 volume-plan contract、验证旧链 subject mismatch，并在本 producer receipt 写入后再次确认 build freshness 生命周期。

## Producer disposition

`completed` — 当前 M0 稳定基础已经按新合同重新生产并绑定当前 subject，提交全新的独立 counter-review。该 disposition 只表示本 producer attempt 完成，不表示 M0 已经接受。
