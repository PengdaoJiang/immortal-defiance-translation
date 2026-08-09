# M0 基础治理迁移独立反审

## 任务身份

- task_id: `/root/literary_rule_cleanup`
- role: `counter-reviewer`
- stage: `M0-foundation-governance`
- scope: `PROJECT-M0`
- receipt_stage_mapping: `M0`
- receipt_scope_mapping: `PROJECT`
- context_policy: `isolated-context`
- reviewed_artifact: `data/governance/dossiers/M0-foundation-migration.md`
- reviewed_artifact_sha256: `E904C88F6813E0B3444BA3C0FA30B3E85A1642827AD6BBC8277080E873B5E789`
- reviewed_on: `2026-08-09T09:24:29Z`
- counter_review_status: `completed`
- disposition_recommendation: `rework-required`

本任务只获得明确审查范围、待审迁移档案和仓库内受控证据，没有继承编写任务 `/root/codex_governance` 的会话推理。审查以尝试推翻迁移档案的主张为目标；未查询外部平台、既有英文版或其他项目外材料。

## 结论

迁移档案对旧制度断点的判断准确：M0 的字节级底本、修订层、结构、用途边界和本地检索基础确实存在，但旧布尔决定和旧式 artifact locks 不能冒充新的三任务文学治理验收链。对这项**观察性诊断**予以接受。

但是，当前证据不能支持“M0 已在新治理制度下接受”。本次反审的总建议因此是 `rework-required`，而不是 `accepted`：尚无可供反审链接的 producer 收据，任务登记簿在观察时只有表头；同时迁移档案引用的生成报告已经相对于当前输入指纹过期。反审完成本身不会补出缺失的 producer，也没有权限替 adjudicator 接受范围。

## 已核实的基础事实

### 1. 底本与修订层身份成立

- 直接读取 `仙逆.txt` 得到 20,375,366 bytes，SHA-256 为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，与 `project.json` 和 `data/source/baseline.json` 一致；`git diff --exit-code -- 仙逆.txt` 无差异。
- `.gitattributes` 将 `仙逆.txt` 标为 `-text -whitespace`，`AGENTS.md` 与 `docs/editorial/source-policy.md` 均禁止修改、重排、改名或覆盖基线。实际保护依赖项目规则与哈希校验共同成立，不能只凭属性文件推导“绝不会被修改”。
- 在内存中按当前 `data/editorial/patches.json` 应用 200 条补丁记录，重建的 critical SHA-256 为 `7B406755CFFC0900A98660E637EE212B0749C7D23CA9F752CC7F6D072580BD14`，与迁移档案所记一致。

### 2. 当前结构事实成立

- 用当前流水线从受控输入重新分段，得到 13 卷、2,079 个物理正文单元、120,697 个正文段落和 10 个前置文本段落。
- 直接重算的结构 signature 为 `AC7A68BCCC599EF330950E7AF3533C5B70D6F39E1FDF1CA20172876E0C0396CA`。
- `data/research/decisions.tsv` 与 `data/research/structure-evidence.tsv` 保存范围题头、重号、无题和跨章重复的本地证据，并明确禁止从数字或外部平台目录虚构边界。

### 3. 语言、用途和来源排除规则成立

- `project.json` 明确 `source_language = zh-Hans`、`target_language = en`。
- `data/editorial/use-scope.json` 明确 `local-workspace-only`，且外部分发、发布和商业使用均未授权。
- `docs/editorial/source-policy.md`、`AGENTS.md`、`data/research/decisions.tsv` 与 `data/editorial/gate.json` 均排除既有英文版和外部平台目录。`data/research/sources.tsv` 当前仅登记本地底本、清理日志和底本校验清单三类本地证据。这里核实的是当前规则和登记资料；它不是对未来所有文件的永久性负面证明。

### 4. 旧锁当前仍逐字匹配

直接重算 `data/editorial/gate.json` 中 M0 三组锁，全部为 `verified`：

- 来源结构组：`data/research/decisions.tsv`、`data/research/structure-evidence.tsv`、`data/editorial/milestones.json`、`data/editorial/translation-volume-plan.tsv`、`docs/editorial/source-policy.md`；
- 目标语言组：`project.json`、`data/research/decisions.tsv`；
- 用途组：`data/editorial/use-scope.json`。

这只证明旧决定锁定的文件没有漂移，不证明 producer、counter-reviewer、adjudicator 三个不同 Codex 任务已经履责。

### 5. SQLite 的派生检索定位成立，但当前构建已过期

- 以只读模式检查 `build/corpus.sqlite3`，正文单元、正文段落、检索文档和 FTS 行数分别为 2,079、120,697、122,799、122,799。
- 库内业务表仅承载 volumes、source_units、paragraphs、search_documents、FTS 与 metadata；没有校勘裁定、名词考据或文学验收表。它符合“可重建检索索引，而非文学真值源”的定位。
- 该库 metadata 的输入指纹仍为 `4090039D42E5BBA1E66EAEFD0B4D7601BCDC67D4219AD2203BF1F86857015C2B`。反审时按当前受控输入重算的指纹为 `7AB76BAF18D176F8522CBF4A0BE0CE0DCF68CC51C0B6E49290596CE9D926C5DC`，`build_is_fresh` 为 false。因此旧库的语料计数可与当前直接重算事实相互印证，但旧报告不能被称为当前有效构建收据。

## 反审发现

### F1 — 缺少合法上游 producer，阻断新治理验收

`data/governance/task-receipts.tsv` 在 `2026-08-09T09:24:29Z` 只有表头。被审文件也明确声明自己是 `migration-observation`，不是 producer、counter-reviewer 或 adjudicator 收据。依据 `data/governance/schema.md`，counter-reviewer 必须指向真实 producer 收据，且其 `input_sha256` 等于 producer 的 `output_sha256`。所以本反审档案可以作为真实的独立审查成果保存，却不能在缺少 producer 收据时被登记成一条有效验收链，尤其不能倒填或虚构 `review_of_receipt_id`。

### F2 — 被引用的 M0 生成报告不是当前新鲜证据

`build/reports/source-audit.json` 与 `build/runs/latest.json` 生成于 `2026-08-08T12:38:16.938161+00:00`；`build/reports/milestones.json` 生成于 `2026-08-08T12:38:25.228541+00:00`。它们锁定的输入指纹为 `4090039D…15C2B`，而当前为 `7AB76BAF…26C5DC`。迁移档案引用的旧 M0 evidence digest `452E414D…AF778` 是历史观察值，不应在重建前继续称为当前 digest。

### F3 — 当前 M0 计算仍由旧布尔与旧锁自举为 accepted

旧 `build/reports/milestones.json` 的 `foundation-integrity-v1` 十项机器检查确为全真，三项决定为真，锁状态为 verified，于是把 M0 计算为 `accepted`。这正是迁移档案指出的新旧制度断点：当前验收语义尚未要求一条有效的 Codex 三任务收据链。只新增说明文档而不改变 M0 的验收依赖，会继续产生“机器基础通过即文学治理接受”的错误状态。

## 返工条件

M0 的新治理状态要达到可接受，至少需要：

1. 由真实且不同于本任务的 Codex producer 形成当前 M0 基础论证工件，指定受控输入 manifest，并登记合法 producer 收据；不得把迁移观察倒填为不存在的生产工作。
2. 在治理契约与受控输入稳定后完整重建，确认 `build/runs/latest.json` 的指纹等于当前输入指纹、SQLite metadata 同步、M0 机器检查仍全部通过。
3. 使 M0 的计算状态明确依赖有效的 producer → counter-reviewer → adjudicator 收据链，或把“deterministic foundation pass”与“governance accepted”拆成两个不混淆的状态；旧布尔和文件锁只能作为机器／历史证据。
4. 新 producer 出现后，由另一个真实反审任务审查其准确输出。由于本文件审查的是迁移观察而非合法 producer 收据，不能事后改写本文件的 `review_of_receipt_id` 来拼接新链。
5. 最终 adjudicator 必须由第三个不同 task ID 承担，逐项处理本文件的 F1–F3，并给出 `accepted`、`rework-required` 或 `unresolved`；本反审建议不能替代裁定。

## 留存判断

底本、critical、结构、目标语言、用途边界、外部来源排除和 SQLite 派生定位均未在本次反审中被推翻。需要返工的是**新治理验收链与构建新鲜度**，不是中文底本本身。继续保留迁移档案作为历史观察是合适的，但在完成上述条件前，不得以它维持或重申新制度下的 M0 `accepted`。
