# 实际消费说明（交第三裁，未接受）

本候选继承派工基线 `3DB91D5A904DC1CF00655EF8EC4A12D74A75C9B1FDF2D529A1626EB6DC8B0E71` 和指定 P 草稿；只实现既有文学链的机械表示。当前 PROJECT 仍须核精确投影：完整原 C 与 A 差分优先、P 未冲突部分，不能把此校验当语义自动匹配。旧任务不签未来表，不增加原著或外源重研层。

1. 现有 v2 disposition 仍保完整 `input_ids`、`item_ids`、`required_claim_ids`、当前 `local_anchors` 和锁定 `evidence`。可选 `inherited_chain.schema_version=2`（本次纠正后的嵌套契约；不是正式 v1 路线变更）保 P/C/A 的真实三 ID、原稿路径/哈希、C 锁 P、A 锁 C、`adopted` 或 `adopted-with-limits` 及 A 可定位的明确处分摘句。引用的原稿、原附件全部列在 evidence。
2. 每个 member 精确列 `item_id,input_ids,claim_ids,source_ids,name_analysis_ids,external_claims,local_anchors,adjudication_excerpt,reviewed_scope,projection_sha256`。普通 NOM 用正式 `claim_ids`，`external_claims=[]`；仅 TP 的意象/语式用 `item_id=""`、空 claim/name ID 列表，并把正向主张放在 `external_claims`。每条字段为 `claim_type,lineage,claim_text,source_id,locator,evidence_excerpt_or_fact,accessed_at,notes`，复用同一来源注册表；不分配 NOM/ZHOR，不把正向改成 no-extra。普通组仍需原有独立 N1；未提供有效继承链不能走 TP 正向例外。
3. `reviewed_scope={artifact:{path,sha256},start_line,end_line,sha256}` 定位原 P/C 或其确已锁定附件里的完整成员行/节。行号从 1 起、两端包含；范围 SHA 按 Python `read_text(encoding="utf-8")` 的换行规范化后，`splitlines(keepends=True)` 拼接所得文本计算。代码验证完整 ID token、范围、内容哈希和链归属；当前 PROJECT 检查选择的是完整适用意见而非不相关/已撤文字。A 可总括采用完整锁 C，不必重抄成员、当前锚或 claim 全文。
4. 原锁表/附件可列 `attachments=[{artifact:{path,sha256},locked_by:{path,sha256}}]`，按锁依赖顺序列出；父稿必须已在链中且正文确有子稿完整哈希。后来生成的投影表不能冒作旧任务已读附件。来源表的总入口可定位原稿中的下属页 URL；具体词页、来源资格及撤挂仍由精确 PROJECT 投影检查承担。
5. `projection_sha256` 用 `_m2_external_inherited_member_projection` 和 `canonical_payload_sha256` 计算，覆盖现行主张、完整源 metadata、在用中文姓名分析、成员/锚/原范围、解释/限制/表达指导。改值后旧哈希失效；重算哈希也会改变 PROJECT subject。PROJECT 原有 `group_reviews/group_adjudications` 必须完整列普通正向、继承正向和 identity 的真实当前成员及 group 哈希；此处是装配映射核对，不再调查旧原著/外源。负向仍只记录实际抽查。
6. 原 formal receipt 如存在须与旧原稿、身份、前驱和有效状态一致；空新 receipt 字段不制造签名，也不能绕过已登记失败链。无需追加且未引用的旧 N1 仅保历史报告；显式引用的旧失败链仍拒绝。无关旧 claim 收据不强改成 PROJECT 签字，历史姓名行不挤入当前成员。

实际验证：真实 five-local-gaps 的 698/1109 原 P/C/A、真实 TP 社会天地链的 TP-104 均通过机械消费；698 使用实际 `SRC-MOE-REVISED` 总入口 metadata。仅验证这些载荷，不声称整池投影已接受。最终 **57 原测试 + 13 P 测试 + 18 C 测试 = 88 通过**。复现命令：`[historical staging]/nlp-py313/Scripts/python.exe -B -X utf8 candidate/tests/run_targeted.py`；候选代码由 runner 显式编译加载，临时目录限本 job。

合并注意：工作期间主线由并行 E 更为 `E2B331DC97B0E7DE24F71423D4031BFF76408B2E2EE81A61AB1A672215A07912`，涉及旧 N0 调用/报告。本候选未吸收该活稿，禁止整文件覆盖主线；主任务应按本 P/C 差分合并并保留 E 的三处调整。M0 核心锁小任务和 `m2_recovery_successor.py` 不在本交稿。正式接收仍走 `m2-repair-assemble`，M0/M1、原子交易、PROJECT 和 M3 先后门禁保持；本 job 未作正式装配。
