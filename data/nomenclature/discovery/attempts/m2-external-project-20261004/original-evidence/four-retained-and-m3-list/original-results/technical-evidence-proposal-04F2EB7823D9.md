# 有限技术后继与证据提案

## 范围与锁

本候选只触及 `data/editorial/milestones.json` 中 M3 `deliverables` 的三项历史显示/交付要求。输入 milestones SHA 为 `02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E`。本 job 完整候选为 `candidate/milestones.json`；结构差分见 `candidate/milestones.diff`。

技术源锁为 `scripts/novel_pipeline.py` SHA `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`、`scripts/m2_recovery_successor.py` SHA `FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81`。它们只在本 job 内作为审阅基线，不被写入。继承证明 `data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json` SHA `2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7` 原字节保留，旧七项迁移、原 P/C 和历史来源均不重签。

## 建议的有限后继

在既有 `m0_external_route_compatibility` 中仅增加一个固定后继分支，读取唯一后继 `data/governance/incidents/M0-M2-LEGACY-ASSETS-DELIVERABLES-COMPATIBILITY-20261004.json`。分支先以现有 `validate_legacy_asset_successor(..., verify_live=False)` 验证上游七项已接受技术迁移和既有 M0 receipt 链，再验证新后继自身：

1. predecessor 必须精确等于上述当前兼容证明及其锁定 SHA；不得改写父证明或重用较早 predecessor。
2. 唯一 `milestone_transition` 的 `path` 必须为 `data/editorial/milestones.json`；`before_copy` 必须是父证明中该文件的既有 candidate copy，before SHA 必须等于父证明 after SHA。after copy 必须在受控候选目录内并由独立 C 锁定。
3. 对 before/after 都运行现有 `validate_milestone_contract`。对 before 原始字节仅删除这三条完整 JSON 行（连同行尾），其余字节包括 CRLF 原样保留；结果必须逐字节等于 after copy。再深拷贝 before JSON，只在 M3 `deliverables` 各移除下列单一、精确字符串一次；整个 after JSON 必须与这个结果相等，且 P 的完整 `milestone_candidate` JSON 解析结果也必须等于 after：

   - `data/termbase/corpus-manifest.json`
   - `data/termbase/candidates.tsv`
   - `data/termbase/candidate-links.tsv`

4. `current_payload` 必须严格等于父 `current_payload` 仅将 `milestone_contract_sha256` 替换为 after 文件 SHA 的结果。去掉该 SHA 后的 canonical 稳定投影须仍等于父证明的 `stable_projection_sha256`；`new_literary_acceptance` 固定为 `false`。
5. 安装后验证 live M0 payload 与上述后继 payload 完全相等，并复用现有 receipt 校验。M0/M1 接受记录、patch、source、gate、治理和 DAG 不因这份显示清退而重签或放宽。
6. 子证明锁定 P 的完整 `milestone_candidate` 和三删除 `milestone_diff`。P manifest 的候选 SHA 分别精确对应这两个文件。`technical_evidence` 仍沿当前有限 P/C 约定：两个不同的 canonical Codex task ID；各自来自 host `thread.started`；C 的输入 SHA 等于 P 的锁稿 SHA，disposition 为 `verified-technical-only`、`new_literary_acceptance=false`。C 锁 before/after、P 完整候选与 diff、代码补丁、锁定的 pipeline 与 successor 基线，并提交可读 counter-review及实际拟安装的完整 successor 代码候选。子证明锁住该代码候选 SHA，运行时必须与安装后的 successor 文件逐字节相等。当前文档不填写或代签任何 task ID，也不声称 C 已发生。

这个分支只认一个固定 predecessor、一个路径、一个结构化三项差分和一个稳定 payload 投影；不接受任意 milestone 变更，不改变 M0—M6 其余字段、DAG、质量条件或文学结论。代码候选见 `candidate/m2_recovery_successor.py.patch`。

现有约束仍接管非本次迁移：`m0_foundation_payload` 重算并比较 immutable baseline 字节身份；`DECISION_REQUIRED_LOCK_PATHS["full_text_alignment_completed"]` 继续要求 `data/editorial/patches.json` 等 M1 锁；`validate_gate_artifact_locks` 对 gate 保持严格结构、必需路径及哈希核验，唯一已有例外仍是经 M0 compatibility 验证的历史 milestones 锁；继承函数继续校验原 M0 receipts 和已锁追加行。新后继自身也只有一个 milestone transition，因而不能把 source、patch、receipt 或 gate 当成本次差分。定向脚本验证的是这些拒绝边界；它不声称运行过整套项目接受流程。

## 隔离定向验证

`candidate/verify_candidate.py` 只读取当前 milestones、锁定证明及技术锁，并通过现有 `validate_milestone_contract` 检查完整候选。它同时从 locked CRLF 输入内存删除三条完整行，记录可用于 byte-exact after copy 的 SHA；它检查三项之外的 milestone 变动、源/patch/receipt/gate 路径加入 transition、稳定 payload 改动均失败。它不打开三个已退文件，也不运行全库回归。实际输出由 `candidate/verification.md` 记录。
