# M0 基础与 Codex-only 治理独立反审档案（v2）

## 任务身份与受审对象

dossier_id: DOS-M0-FOUNDATION-COUNTER-REVIEW-V2-20260809
artifact_class: foundation-counter-review
role: counter-reviewer
task_id: /root/m0_counter_review_v2
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: isolated-context
counter_review_status: completed
review_of_receipt_id: RCP-20260809-0001
upstream_task_id: /root/codex_governance
upstream_output_path: data/governance/dossiers/M0-foundation-producer-v2.md
upstream_output_sha256: 4EF8D3BF2938A526EA29804B5AD2360A3A85D554C8AB1A5759AF4128420C7856
upstream_subject_sha256: ECC10E039F1D3603C97DB156AB67415D35C4A39C35052347F74350F3732307D9

本任务独立读取当前受控输入、producer 的锁定输出、治理契约、流水线实现、针对性测试和 producer 登记后的当前构建，以反证为目标检查 `RCP-20260809-0001`。没有沿用 `M0-foundation-counter-review.md` 的旧结论，也没有把历史迁移观察接到本次新 producer 链上。

## 反审结论

producer 的核心判断成立：当前 M0 基础载荷的字节身份、补丁重建、结构、SQLite 派生索引、用途与来源边界、Codex-only 责任边界以及 M0 subject binding 均可复算；空收据链或只有 producer 的收据链不能把 M0 判为 `accepted`。

本反审发现一处非阻断的表述精度问题：producer 写称 SQLite `metadata` “记录……上述计数”，容易被理解为同时包含 `volumes` 与 `search_fts` 计数；实际 metadata 键包含 `source_units`、`paragraphs`、`paratext_paragraphs`、`search_documents`，而 `volumes=13` 与 `search_fts=122799` 是只读表查询所得。该差异不改变索引完整性、freshness 或门禁结论，但 adjudicator 应在裁定中明确收窄，不应重复这一宽泛说法。

除该精度问题外，未发现要求新 producer 重做的阻断项。建议 disposition 为：**completed / recommend accepted**。这里的 “recommend accepted” 只是给第三个独立 adjudicator 的建议，不是本 counter-reviewer 自行接受 M0；在有效 adjudicator 收据落盘并完成最终重建前，M0 仍未获接受。

## 可复算证据

### 1. 上游锁与 subject binding

只读执行 `Get-FileHash -Algorithm SHA256 data/governance/dossiers/M0-foundation-producer-v2.md`，得到：

`4EF8D3BF2938A526EA29804B5AD2360A3A85D554C8AB1A5759AF4128420C7856`

它与 `RCP-20260809-0001` 的 `output_sha256` 完全一致。登记行的角色为 `producer`，stage/scope 为 `M0`／`PROJECT`，task ID 为真实上游任务 `/root/codex_governance`，状态为 `completed`；当前登记簿结构校验结果为 `valid=true`、`receipt_count=1`、错误列表为空。

我没有只相信 producer 声明，而是按 `m0_foundation_subject_sha256` 的规范投影独立构造 canonical JSON：纳入 source/critical 哈希、四项结构计数与结构 signature、`zh-Hans`／`en`、完整 use-scope，以及 source policy、Codex governance、receipt contract、milestone contract 和 volume plan 的当前字节哈希；使用排序键、紧凑分隔符、UTF-8 后重算 SHA-256。独立结果为：

`ECC10E039F1D3603C97DB156AB67415D35C4A39C35052347F74350F3732307D9`

同一次检查调用流水线投影函数也得到相同 digest，且 producer dossier 仅声明一个同值 digest。关键证据文件哈希与 producer 记录一致：

| 证据 | 当前 SHA-256 |
| --- | --- |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `313115BC9874363C379B6B91CCD674E1BD30201010C63FDFA8801CB858AD6C68` |
| `data/governance/schema.md` | `1EE78EBC66BC748A6ADD0088B97E3FC4A7276B18C1338A7144D6428CF0FEC359` |
| `data/editorial/milestones.json` | `5D64AF1D1D7B4E9B4150C4437DDDA3103B2F0AD1062526767B5FAD5623E25BAD` |
| `data/editorial/translation-volume-plan.tsv` | `531B9BD303491B171166321F2C9D01601065E217B7906EF136368F0D112DBE05` |

### 2. 基线、补丁、critical text 与结构

以 `python -B`、`PYTHONDONTWRITEBYTECODE=1` 只读调用当前标准库流水线的 baseline 验证、补丁应用和结构切分函数，重建结果如下：

- `仙逆.txt`：20,375,366 bytes；SHA-256 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`；
- 受控补丁：200 条；
- 重建 critical text：20,375,199 bytes；SHA-256 `7B406755CFFC0900A98660E637EE212B0749C7D23CA9F752CC7F6D072580BD14`；与 `build/zh-critical.txt` 字节相同；
- 结构：13 卷、2,079 个 source units、120,697 个正文段落、10 个 paratext 段落；
- 结构 signature：`AC7A68BCCC599EF330950E7AF3533C5B70D6F39E1FDF1CA20172876E0C0396CA`。

这些结果与 `project.json`、baseline manifest、producer 事实和当前构建一致。构建路径没有修改不可变 baseline；中文改动仍只从 `data/editorial/patches.json` 进入 critical 层。

### 3. build freshness 与报告锁

producer 收据创建时间为 `2026-08-09T10:02:44Z`；当前构建 `generated_at` 为 `2026-08-09T10:03:16.902131+00:00`，因此它是 producer 登记后的重建，而不是 producer 文中明确标注的 pre-receipt 构建。

只读复算结果：

- 当前输入 fingerprint：`D38F3A5AA69EE77F893076CE3275B33048B02D71AA0EE9DEF30073B378830428`；
- `build/runs/latest.json` 记录 fingerprint：同值；
- `build_is_fresh(config)`：`true`；
- 当前 `build/reports/source-audit.json` 实际 SHA-256 与 latest 所记值均为 `A4F407914ACA8D8A4082ED9D6B4A53CF127195298147494A204B7668409DAFA7`。

当前 `build/reports/milestones.json` 报告 M0 为 `stale`，12 项 foundation checks 中 11 项为真，唯一失败项／blocker 是 `m0_codex_governance_chain_accepted`。三项历史 decision 均为真且 artifact locks 均 verified，但仍不能覆盖缺失的收据链。

本档案随后若登记为新的 counter-review 收据，登记簿及其输出路径会进入 fingerprint，当前构建将按设计变旧；因此 adjudicator 必须在最终收据写入后再次完整重建。此处的 `build_is_fresh=true` 只证明 producer-only 输入状态的新鲜度，不冒充最终链的新鲜度。

### 4. SQLite 只读完整性与定位

使用 URI `mode=ro&immutable=1` 打开 `build/corpus.sqlite3`，没有写库。结果为：

- `PRAGMA quick_check`：`ok`；
- `PRAGMA foreign_key_check`：0 行错误；
- 表计数：`volumes=13`、`source_units=2079`、`paragraphs=120697`、`search_documents=122799`、`search_fts=122799`；
- search kinds：13 个 volume headings、2,079 个 chapter headings、120,697 个正文段落、10 个 paratext 文档；
- metadata 的 source hash、critical hash、input fingerprint 和 generated_at 均与当前 build 相符。

流水线只在 `build/` 创建该库，freshness 检查把 metadata、实际行数、FTS 行数、critical hash 与当前 fingerprint 交叉验证。检索命中和频次没有被用作改字、定名、翻译或文学接受；SQLite 因而仍是可删除重建的召回索引，不是反向覆盖 critical text 或 dossier 的真值源。

### 5. 空链与 producer-only 链的负向验证

对 `resolve_accepted_receipt_scope(stage="M0", scope_id="PROJECT", subject_sha256=...)` 做了两组只读内存测试：

1. 空但结构有效的 registry：`valid=false`，错误为 `expected exactly one accepted adjudication for M0/PROJECT, found 0`；
2. 当前仅含 `RCP-20260809-0001` 的 registry：同样 `valid=false`，没有 adjudication receipt。

把这两个结果分别送入 `_milestone_row`，同时故意把其他 machine checks、三个旧 decision 和三个 locks 全设为真，两种情况仍均得到 `state=stale`、`machine_pass=false`，blocker 为 `machine:m0_codex_governance_chain_accepted`。实际构建报告与这一反例一致。

此外，`validate_task_receipts` 的汇总字段 `accepted_chains` 只是登记行计数；M0 没有把该计数当作验收依据，而是使用 subject-bound 的 `resolve_accepted_receipt_scope(...).valid`。因此一个孤立布尔、旧锁或格式上存在的 adjudicator 行不能绕过完整链验证。

## 人类生态位与代码／文学边界

针对生产文件执行了如下只读搜索：

`rg -n -i "human|manual (review|approval)|sign.?off|approved_by|reviewed_by|translator_id|editor_id|reviewer_id|user (review|approval)|人类|人工审核|用户.{0,8}(审核|审稿|签字|签核)|译者|签核者" AGENTS.md README.md data docs schemas scripts/novel_pipeline.py`

结果没有发现等待人类译者、编辑、审稿者或签核者的有效门禁字段。残余用户表述只有三类合法事实：用户已批准当前 clean baseline 的历史来源事实、用户已确认英语目标语言、以及未来改变用途／授权／根本品味时由用户给方向；这些都不是把生产或复核工作退回用户。alignment、nomenclature、pilot、translation、stage approval 与 master QA 的责任字段已统一指向 producer/review/adjudication receipt 和 dossier，而非虚构姓名。

`AGENTS.md`、README、Codex governance 章程及各 workflow 均明确区分：代码验证身份、哈希、锚点、覆盖、链接、依赖、失效和可重建性；Codex 可读档案负责错字、来源、含义、声音、命名与译文质量。收据验证器仅能检查 canonical task ID 语法，不能离线证明语法正确的 ID 确实曾由编排服务运行；producer 已正确公开这一信任边界。本反审 task ID `/root/m0_counter_review_v2` 和上游 `/root/codex_governance` 均来自本次实际编排，不把正则校验冒充任务存在性证明。

针对性运行 `python -B -m unittest tests.test_codex_governance -v`，7 项全部通过，覆盖完整哈希链、非法身份、同 task 三角色、复用已关闭分支、重复输出所有权、subject 漂移和缺 adjudication 的负例。本独立任务没有重复运行整套测试；最终集成仍应在 adjudication 收据和重建落盘后执行全套测试与 `doctor`，这是链生命周期要求，不是把文学审查交给机器或用户。

## 发现与 disposition

| ID | 发现 | 严重度 | 处置建议 |
| --- | --- | --- | --- |
| F1 | producer 对 SQLite metadata “记录上述计数”的表述略宽；`volumes`、`search_fts` 是直接表计数，并非 metadata 键。 | 非阻断 | adjudicator 在裁定中明确收窄；无需为此重做 producer。 |
| F2 | 当前 fresh build 只覆盖 producer-only 登记状态；counter-review 与 adjudication 收据写入后必然使其失效。 | 生命周期条件 | 每次登记后重建；只以最终 adjudication 后 fresh build 作 M0 接受证据。 |
| F3 | 离线验证器不能证明 canonical task ID 的实际编排存在性。 | 已知信任边界 | 继续由实际编排身份承担真实性，并由仓库锁定字节证据；不得虚构 ID。 |

最终建议：`completed / recommend accepted`。producer 的实质 M0 结论经反证审查后成立，F1 可由 adjudicator 明确限定而不改变结果；下一步必须由第三个、与 `/root/codex_governance` 和 `/root/m0_counter_review_v2` 均不同的真实 Codex task 读取 `RCP-20260809-0001`、本锁定反审及上述 F1–F3，记录明确 disposition。只有该 adjudicator 给出 `accepted`、其收据链哈希有效且最终构建 fresh 时，M0 才可成为 `accepted`。
