# v2 来源安装技术 C 交稿

真实 C task：`01a1057e-90fe-7810-bd7c-e6dcace21d0a`（本 job 的 thread.started）。已核对受审 P `01a10565-212e-7003-89d7-90dd60116634` 的 completed request、thread.started 和三锁。

建议原样采用 P patch；本 C 未提出生产代码返修。[精确建议补丁](adopted-source-registry-v2.patch) 的 SHA-256 为 `7F26E89731801B6FDD4FD6700083FAEC937FE2AC65F44C36DB6EF3565CAFEBA6`，与 P 相同。它修复 v2 对旧 recall 来源投影的错误依赖，并接入当前真正已审的 TP-only source 消费；不改变非 v2 路径。

[counter-review.md](counter-review.md) 是实质反审稿，包含 report 信任边界、当前 group/member/selected claim 绑定、PROJECT 和整体 QA 保留范围，以及实际候选 17 个未选追加来源的精确 ID 与历史引用事实。这 17 个仍应被本补丁拒绝，不能声称全池可安装，也不能直接删表或扩成 unused 白名单。

实际检查 85/85 通过：复用 P 65 项、本 C 19 项完整装配检查、1 项静态检查。只在本 job 运行，完整补丁在内存生效，主线未应用。复跑入口为 `python -B counter-source-tests.py`；只读结构对账入口为 `python -B audit-current-sources.py`。输出分别见 test-results.txt/json、current-source-audit.json。复跑会更新本 job 检查输出；交审锁定后如需重跑，应在后继 job 复制适配，不回写本稿。

实际 -m 候选：74 行正式前缀完全保持；766 个追加来源中 749 个被选、17 个未选，无重复 ID。保存报告仍为整体 388 错误，screening 3765/3765 valid/complete=true；本 C 未重跑全池文学验收，未碰另两任务的来源标签或姓名/TP/0046 衔接。

37 个受保护输入前后哈希一致，冻结 pipeline 仍为 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。正式来源、receipt、gate、底本、M0/M1 与旧锁未改。本次是待独立 A 的技术交稿，不是 M2 接受或正式安装完成。最终文件哈希见 [sha256.json](sha256.json)。
