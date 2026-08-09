# M0 基础与 Codex-only 治理裁定档案（v2）

## 任务与链身份

- role: `adjudicator`
- task_id: `/root`
- stage: `M0`
- scope_id: `PROJECT`
- context_policy: `full-context`
- producer_receipt_id: `RCP-20260809-0001`
- counter_review_receipt_id: `RCP-20260809-0002`
- disposition: `accepted`

本裁定由第三个真实 Codex 任务完成。我读取了 `RCP-20260809-0001` 锁定的 producer 档案、`RCP-20260809-0002` 锁定的独立反审档案、当前治理契约、流水线验证结果和 counter 收据登记后的新鲜构建；没有把旧迁移观察、旧反审、裸布尔值或文件名当作验收。

## 上游证据

producer 输出 `data/governance/dossiers/M0-foundation-producer-v2.md` 的登记哈希为 `4EF8D3BF2938A526EA29804B5AD2360A3A85D554C8AB1A5759AF4128420C7856`，其唯一 `subject_sha256` 为 `ECC10E039F1D3603C97DB156AB67415D35C4A39C35052347F74350F3732307D9`。该 subject 绑定底本与 critical 哈希、13 卷／2,079 物理单元／120,697 正文段／10 前置段、结构 signature、语言与用途、来源排除政策、Codex 治理契约、里程碑契约和卷计划。

独立反审输出 `data/governance/dossiers/M0-foundation-counter-review-v2.md` 的登记哈希为 `CB9065F97D7FA624C8FE8A996B2A1B08E92B3C0B84928F340D2C7A39DE4D2C8C`。反审重新验证了 producer 字节哈希与 subject 投影，重建了 baseline、200 条补丁和 critical text，核对结构 signature，并以只读 SQLite 连接确认 `quick_check=ok`、无外键错误以及检索文档计数一致。它还实证空链和 producer-only 链都只能令 M0 保持 `stale`，旧决定与锁不能自举为接受。

counter 收据登记后的构建生成于 `2026-08-09T10:15:55.201166+00:00`，输入 fingerprint 为 `A898FE50FCC07E7B28C2789AE1EC805B41A2BCDA91D16B195E50D555B932E4F7`，source-audit SHA-256 为 `D45B9F3CB09F672756AC7E533622FB7A23E35FC57C477EA4B5746BEAB77605E4`，且当时 `build_is_fresh=true`。它如实报告两条有效上游收据、零条 accepted adjudication，并以缺少本裁定链为 M0 的唯一未满足基础检查。

## 对反审发现的裁定

反审 F1 成立，但不构成返工：producer 对 SQLite metadata 的概括略宽。精确说法是 metadata 保存 source／critical 哈希、input fingerprint、生成时间及 `source_units`、`paragraphs`、`paratext_paragraphs`、`search_documents` 等计数；`volumes=13` 与 `search_fts=122799` 来自数据库表的只读计数。此处按反审的窄定义采纳，不据此宣称数据库具有文学裁判权。

反审 F2 是正常生命周期条件：本裁定收据写入后会改变受控输入，所以上一构建只能证明 counter 阶段证据新鲜。必须在本裁定登记后再做一次完整构建；只有那次报告仍为 fresh、链仍解析且 M0 变为 accepted，本裁定才完成机器闭环。为避免自引用，裁定 dossier 不嵌入其自身登记后的 fingerprint。

反审 F3 是诚实的信任边界：离线仓库能验证 canonical task ID 的形态、互异性、输出哈希、subject 与链关系，不能反查 Codex 编排服务。本链中的 `/root/codex_governance`、`/root/m0_counter_review_v2` 与 `/root` 均来自本次实际编排；不把正则通过冒充任务存在性证明，也不允许未来凭空编造 `/root/...`。

## 文学与代码边界

采纳 producer 与反审的一致判断：SQLite 保留为可删除重建的中文语料检索／concordance 索引；TSV、JSON、Markdown 与 immutable baseline／patch 层仍是真值。代码只硬阻断身份、锚点、覆盖、引用、阶段顺序、哈希漂移和可重建性，不根据频次、枚举或非空布尔值裁定错字、源流、命名、声音、节奏或译文优劣。文学结论必须留在有证据、异议和处置理由的可读 dossier 中，并经过不同 Codex 任务的反审与裁定。

项目不存在等待人类填表、校勘、考据、翻译、双语审稿或签字的岗位。用户只需给出目标、品味、约束以及确有必要的用途或授权方向；常规生产、研究、复核和交付均由 Codex 完成。

## 最终 disposition

`accepted`。

M0 的基础载荷与 Codex-only 治理迁移获得接受，前提是本裁定收据登记后完整重建继续验证本链。此接受只开放 M1 全文对齐与 M2 中文 N0–N1 考据两个独立前置阶段；它不宣称二者已经完成，不开放 N2–N4、试译或正式翻译，也不扩大发布和外部使用权限。
