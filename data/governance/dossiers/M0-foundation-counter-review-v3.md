# M0 稳定基础与治理独立反审（v3）

## 任务身份与锁定输入

dossier_id: DOS-M0-FOUNDATION-COUNTER-REVIEW-V3-20260810
artifact_class: foundation-counter-review
attempt: v3
role: counter-reviewer
task_id: /root/m0_counter_review_v2
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: isolated-context
counter_review_status: completed
review_of_receipt_id: RCP-20260810-0001
upstream_task_id: /root/codex_governance
upstream_output_path: data/governance/dossiers/M0-foundation-producer-v3.md
upstream_output_sha256: 90B46CB2F0A8C5D5172EA9546E94BBBB9C3C82380C9782F6F2EF912F3EB05A04
upstream_subject_sha256: 51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10

本任务是针对 `RCP-20260810-0001` 的全新独立反审。审查重新读取当前仓库、producer v3 的锁定字节、M0 投影实现、旧链、新 producer-only 登记状态、producer 收据后的 fresh build 与 SQLite；没有把 v2 反审结论或其 disposition 接到 v3 链上。

## 结论与 recommendation

v3 producer 的核心论证成立：新的 M0 subject 把不可变 baseline、卷／物理单元有序拓扑、稳定卷计划合同、目标语言、用途、来源政策和 Codex-only 治理绑定在一起，同时排除 M1 合法文字修复必然改变的 critical wording、wording-bearing legacy signature 与派生字符工作量统计。当前载荷可复算；旧 v2 链不能沿用；`RCP-20260810-0001` 单独不能自举接受；当前 producer-only build 虽 fresh，M0 仍为 `stale`。

反审发现两项需要 adjudicator 精确限定、但不要求重做 producer 的非阻断 finding：

1. producer 中“当前解析的明确错误是旧 subject mismatch”记录的是 lifecycle stale 写入前的生产观察。当前 post-producer registry 已把旧三行标为 `stale`，所以当前 scope resolver 的直接错误是 `found 0`；对旧三 ID 直接验链仍同时复现 subject mismatch。两种证据不矛盾，但裁定必须注明时间切片。
2. v3 M0 subject 锁的是稳定的卷／source-unit 拓扑与卷计划合同，不是“所有 corpus 拓扑字段”：individual paragraph wording、当前 paratext count、legacy signature 和 critical hash 不在 subject 内；每卷 `expected_paragraphs` 则通过 volume-plan contract 受锁。此边界适合 M0 作为 M1 入口，但 adjudicator 不应把它扩写成 paragraph／paratext 的最终 M1 验收。

最终 recommendation：**completed / recommend accepted**。该建议只提交给第三个独立 adjudicator；counter-reviewer 不接受自己的范围。必须在本反审收据、adjudication 收据落盘并完成最终 fresh rebuild 后，M0 才可能成为 `accepted`。

## 独立证据

### 1. producer 字节锁与登记

执行：

```text
Get-FileHash -Algorithm SHA256 data/governance/dossiers/M0-foundation-producer-v3.md
```

得到 `90B46CB2F0A8C5D5172EA9546E94BBBB9C3C82380C9782F6F2EF912F3EB05A04`，与 `RCP-20260810-0001.output_sha256` 完全一致。该收据为 `/root/codex_governance`、`producer`、`M0`、`PROJECT`、`full-context`、`completed`，声明的 subject 为 `51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10`。

当前登记簿结构验证为 `valid=true`、4 行、错误为空。三条 v2 历史收据均为 `stale`；唯一当前 producer 是 `RCP-20260810-0001`。这符合“保留旧工件并新开 attempt”，没有改写旧 dossier 或把旧 counter-review 接到新 producer 上。

### 2. M0 canonical subject 独立重算

以 UTF-8、排序键、紧凑 JSON 分隔符独立组装当前实现公开的规范投影，纳入：

- `project.json` 中 immutable baseline 的 expected 身份和从实际文件复算的 path/hash/bytes/physical-lines/CRLF；
- 去除 legacy `structure_signature_sha256` 后的 expected topology；
- ordered topology digest、卷／单元数、逐卷单元数、范围章、重号章、源行和显示章号覆盖；
- project ID、`zh-Hans`、`en`、完整 use-scope；
- source policy、Codex governance、receipt contract、milestone contract 的当前字节哈希；
- 卷计划中 checkpoint、卷 ID、首尾单元、单元数、段落数与交付顺序的 canonical contract digest。

三条独立路径结果相同：

| 路径 | SHA-256 |
| --- | --- |
| 独立 canonical payload | `51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10` |
| `m0_foundation_subject_sha256(current_audit)` | `51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10` |
| 当前 source-audit 报告值 | `51AC082B72CF3F621C93262914BBB73B308F95C70B575E1B693F5A87684D8C10` |

卷计划 stable contract digest 独立结果为 `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838`；完整 TSV 的来源追溯哈希为 `25745DA509C9A084B79A2AB29D7643DA96C75197112005C6EB4CE480F6F80EFC`。`validate_translation_volume_plan` 返回 `valid=true`、13 个 checkpoint、错误为空。

关键政策证据与 producer 记录一致：

| 证据 | 当前 SHA-256 |
| --- | --- |
| `project.json` | `6E3B3BE4B76D47D8553424644CB859CA0B44EB1C0301CF0807354A7C407F2C63` |
| `data/editorial/use-scope.json` | `837E18327814E9A7EF7675156D521EA66F387A82DB3E1A67011F8857470850D4` |
| `docs/editorial/source-policy.md` | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/codex-governance.md` | `313115BC9874363C379B6B91CCD674E1BD30201010C63FDFA8801CB858AD6C68` |
| `data/governance/schema.md` | `1EE78EBC66BC748A6ADD0088B97E3FC4A7276B18C1338A7144D6428CF0FEC359` |
| `data/editorial/milestones.json` | `5D64AF1D1D7B4E9B4150C4437DDDA3103B2F0AD1062526767B5FAD5623E25BAD` |

### 3. baseline、critical 与 stable topology

用 `python -B` 且 `PYTHONDONTWRITEBYTECODE=1` 只读执行 baseline 验证、补丁应用和 corpus 切分，得到：

- baseline：20,375,366 bytes；SHA-256 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`；
- approved patches：286 条，应用 1,043 个精确实例；
- 重建 critical：20,375,160 bytes；SHA-256 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`；与当前 `build/zh-critical.txt` 字节相同；
- 13 卷、2,079 个 source units、120,697 个正文段落、10 个 paratext 段落；
- wording-bearing legacy signature：`3737E5097E6FC8F0DC0A88CBB16F9B378F55E742155B4BD8BF4C42EF894C39CE`。

我另按公开字段手工构造 ordered topology JSON：卷使用 ordinal/ID/declared-number/source-line；单元使用 ordinal/ID/volume/declared range/occurrence/heading-kind/source-line。独立 digest 与流水线函数均为：

`4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA`

该投影对卷题、章题、critical heading 和 source-anchor hash 的 wording-only 变化不漂移，对 source line 等拓扑变化会漂移。M0 因而不再因普通 M1 改字反向失效；真正改变卷／source-unit 拓扑或 stable volume-plan contract 的变化仍会使 subject 漂移，这属于应有失效，不是死锁。

当前三项 M0 gate lock groups 均为 `verified`：local source structure policy、英语目标语言、`local-workspace-only` 用途。其余阶段 decision 为 false，空 lock group 的内部验证结果不代表对应阶段已接受。

### 4. 旧链 stale 与 producer-only 负例

当前旧链状态为：

```text
RCP-20260809-0001 stale
  -> RCP-20260809-0002 stale
       -> RCP-20260809-0003 stale
```

用当前 subject 对旧三 ID 直接调用完整链验证，得到三项反证：producer/counter-review 不再是 `completed`、adjudicator 不再是 `accepted`、旧 producer dossier 的 subject 不匹配当前 governed payload。旧链因此既不能按 lifecycle 状态接受，也不能靠把状态改回去绕过 subject binding。

对当前 scope 运行 `resolve_accepted_receipt_scope(stage="M0", scope_id="PROJECT", current_subject)`，结果为 `valid=false`，错误为：

```text
expected exactly one accepted adjudication for M0/PROJECT, found 0
```

这证明当前仅有 `RCP-20260810-0001` 的新 attempt 没有自举路径。实际 milestones 报告中 12 项 M0 machine checks 有 11 项为真，唯一失败项和唯一 blocker 均为 `m0_codex_governance_chain_accepted`；旧 decisions 与 verified locks 不能替代新 counter-review 和 adjudication。

### 5. 当前 post-producer build freshness

producer receipt 创建于 `2026-08-09T17:41:18Z`。当前 build 的 `generated_at` 为 `2026-08-09T17:55:05.226616+00:00`，明确晚于 producer 收据；它不是 producer dossier 中已正确标注的 pre-receipt build。

只读复算：

- 当前 input fingerprint：`EF74B786FB8127CB68C6D2B630112B9FA7ACBC53DBFE6AA51456F19CF9F9E1AE`；
- `build/runs/latest.json` 记录：同值；
- `build_is_fresh(config)`：`true`；
- current source-audit 实际 SHA-256 与 latest 记录均为 `B528F7A8E09CDBA7AF29FCCFB596E1C4040C2AB186BA39442CDB8E2FA108BFBC`；
- latest M0 state：`stale`。

本反审 dossier 尚未登记时不进入 receipt-output fingerprint。主线新增本反审收据后，登记簿和本输出会使 build stale；adjudication 收据又会使其再次 stale。最终 adjudicator 只能以其收据登记后的完整重建和 `build_is_fresh=true` 为接受条件。

### 6. SQLite 仍是派生索引

使用 `mode=ro&immutable=1` 打开 `build/corpus.sqlite3`：

- `PRAGMA quick_check = ok`；
- `PRAGMA foreign_key_check` 返回 0 行；
- `volumes=13`、`source_units=2079`、`paragraphs=120697`、`search_documents=122799`、`search_fts=122799`；
- metadata 的 source hash、critical hash、input fingerprint、generated_at、source-unit/paragraph/paratext/search-document 计数与当前 build 一致。

producer v3 已准确区分 metadata 字段与对 `volumes`、`search_fts` 的直接表查询。数据库位于 `build/`，由受控输入重建，只用于召回、定位、过滤、频次和共现；没有证据表明检索命中被当作唯一校勘、源流、命名、翻译或文学接受结论，也没有反向覆盖 baseline、critical 或 dossier 的路径。

## target/use/source policy 与 Codex-only 边界

`project.json` 当前仍是 `source_language=zh-Hans`、`target_language=en`；英文书名保持 pending，未在 M0 偷渡定名。`use-scope.json` 仍为 `local-workspace-only`，external distribution、publication、commercial use 均为 false。source policy 仍把 `仙逆.txt` 设为唯一正文权威，把 cleaning log 设为 provenance 而非正文，并全面排除既有英译、小说站和外部平台目录。

针对生产文件搜索 `approved_by`、`reviewed_by`、`translator_id`、`editor_id`、`reviewer_id`、human/manual sign-off 与用户审核／签核表达，没有发现等待人类生产、审稿或签字的有效门禁。README 中“用户已审核 clean baseline”是历史来源事实；用户确认英语及未来用途／授权变更是允许的方向输入，不是把项目劳动退回用户。

Codex governance 明确规定 producer → counter-reviewer → adjudicator 三个真实且不同 task ID；代码只核验语法、哈希、锚点、覆盖、拓扑、依赖、staleness 与可重建性，不裁定错字、源流、命名、声音或译文质量。离线验证器不能反查编排服务这一限制仍被明确披露；本任务 `/root/m0_counter_review_v2` 与 producer `/root/codex_governance` 均来自实际编排，最终 adjudicator 必须使用与二者不同的真实 task ID。

针对性运行：

```text
python -B -m unittest -v \
  tests.test_milestones.MilestoneTests.test_m0_subject_ignores_m1_writing_level_changes \
  tests.test_milestones.MilestoneTests.test_m0_ordered_topology_signature_ignores_wording_only \
  tests.test_milestones.MilestoneTests.test_m0_subject_drifts_for_baseline_topology_and_contract_changes \
  tests.test_codex_governance.CodexGovernanceTests.test_final_state_without_adjudication_is_rejected \
  tests.test_codex_governance.CodexGovernanceTests.test_subject_payload_drift_invalidates_an_old_dossier
```

5 项全部通过。它们分别证明 wording-only 排除、拓扑变化失效、baseline/contract 变化失效、缺 adjudication 不接受及 subject 漂移不接受。最终整套测试仍应在 adjudication 登记和重建之后运行；机器测试不能替代本反审或第三方裁定。

## Findings 与处置建议

| ID | Finding | 严重度 | 建议处置 |
| --- | --- | --- | --- |
| F1 | producer 的旧链错误文字属于 pre-stale 时间切片；当前 resolver 直接报 `found 0`，但直接验旧链仍复现 subject mismatch。 | 非阻断精度 | adjudicator 同时记录时间切片、current error 与 direct old-chain error。 |
| F2 | subject 锁定卷／source-unit ordered topology 与卷计划合同，不锁 current critical、legacy wording signature、individual paragraph wording 或 paratext count。 | 非阻断范围边界 | 接受时按此窄定义表述；paragraph／paratext 最终性仍由 M1 与当期 QA 负责。 |
| F3 | 当前 fresh build 只覆盖 producer-only 状态；新增 review/adjudication receipt 后必然失效。 | 必须满足的生命周期条件 | 每次登记后重建；最终只接受 adjudication 后 fresh build。 |
| F4 | 仓库只能验证 canonical task ID 语法，不能离线证明编排存在。 | 已知信任边界 | 依赖实际编排身份并锁定输出字节；不得把正则通过写成任务真实性证明。 |

## Counter-review disposition

`completed / recommend accepted`。

理由：producer output hash、M0 subject、baseline、critical 重建、stable ordered topology、volume-plan contract、policy hashes、旧链失效、producer-only blocker、post-producer freshness 与 SQLite 完整性均经独立复算成立；F1–F4 均是裁定必须明确记录的时间／范围／信任边界，不改变 v3 M0 稳定载荷本身。若 adjudicator 不愿采用 F2 的窄范围定义，则应给出 `rework-required`，而不能用更宽泛的“全 corpus topology 已永久锁定”措辞接受。
