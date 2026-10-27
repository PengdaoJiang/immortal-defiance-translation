# M2 accepted-successor v1：独立技术核验

核验者：`/root/m3_final_delivery_verification_sol`，实际 GPT-6.1 Sol/xhigh。结论：**当前 v1 需要修复两处同函数边界；本报告不是独立通过或文学接受。** 主任务已收到两项重现，尚未安装此候选。

## 准确版本与读域

完整阅读交接 `handoff-v1.md`（D5E8B7F1…7717E7D）、准确 5C9F6B56→6F9F9631 的全部 764 行 diff、新增测试全部内容，以及关联的 NAME 见证、完整旧 manifest 继承、共享组和来源校验接口。`pipeline-reviewed.py` 保留被审代码原字节，SHA256 为 `6F9F9631B5DE21E82640CA39B7ED47008205486572547C5E0B889891C59FF2A0`。未用 Git 基线，未阅读或认可尚未签定的计都完整新候选。

本次检查新 P 的 input/output 字节绑定、NAME 阶段拼接、受控四链关闭及事务回滚路径、post-M2 M3 恢复与旧包完整输入继承。真实依赖只为下述重现定位；没有重做 3355 项文学、M2 全部历史或大归档审核。22 个准确直接输入见 `input-locks.json`；代码变更范围见 `pipeline.diff` 和 `diff-summary.json`。

## 两个必要修复

1. **未变 ALLUSIONS 被误拒。** `_m3_verify_unchanged_m2_dependencies`（被审代码 8513–8545 行）把包内所有保留的历史 `chinese-origins` 来源都纳入当前来源比对，而非只取实际有效依赖。完整真实 ALLUSIONS 174 项、不改任何表或 screening，仍失败。最终日志首例是 `SRC-GMW-QINGYUAN-KANSHAN`（`ZHOR-005312 / NOM-003285`）；另有 `ZHOR-003990 / NOM-002121 / SRC-EDUCLOUD-DAYIN-CHAOSHI` 同类。两来源当前未登记，两 claim 都不在当前显式 required/inherited claim IDs 内。原件留存不等于当前来源采用；不能为过校验而补登记或清洗旧行。集合遍历顺序不保证首个报错来源固定。

2. **跨包共享组另一成员的有效 claim/source 未受该 helper 保护。** 实际 `M2-SCREEN-TP96-0042` 同时关联 ALLUSIONS 的 `NOM-000890` 与 TECHNIQUES 的 `NOM-002027`，完整 `required_claim_ids` 为 `ZHOR-019252/019253`。本组没有 inherited_chain。保持组 JSON 不动，在真实 890 依赖子图的私有内存副本中，仅修改另一成员 `ZHOR-019253.claim_text`，helper 仍放行；再单独将其来源改指新附加的测试源 `SRC-OFFLINE-NEW-SHARED`（旧来源各行不改），亦放行。原因是它只收包内 origin 来源，递归只识别 `source_id`，既不解析整组 required claims 的实际行，也不处理成员 `source_ids` 列表。真实组、两 claim 和来源原行见 `actual-dependency-evidence.json`。

第二项是实际依赖图上的**局部 helper 反例**，不是实际已签新 P/C/A，更不声称已穿透全部普通 QA 或正式安装；完整 ALLUSIONS 测试先被第一项阻塞，因此负例单独隔离为 890 子图以避免前一误拒遮蔽结果。

最小联合修复建议：相关组完整 JSON 仍须相同；按整组 `required_claim_ids` 及 `inherited_chain.members` 的 `claim_ids/source_ids/external_claims` 解析有效依赖；比对旧/当前实际 claim 的完整 schema 字段，仅排治理 `evidence_receipt_id`（及读取器附加行号），再比对应来源全字段。不得排除 status、notes、claim 内容或来源限制。未选历史 origin 仍由普通完整逐项 M2 subject/manifest 相等保护，不要求把其来源重新登记。真正有效依赖变化必须走真实后继，不能借旧输入继承。

## 实际运行与限制

- 独立复跑新增 21 + 原 M3 successor 18 项：**39/39 通过**；原始全日志和结构化结果为 `candidate-regression.log/.json`。
- 本人补充检查 **8 项：5 通过、3 失败、0 error**。通过项包括当前 1299 条 NAME 全部当前英文三字段保持、默认视图仍拒中文 literal/notes 漂移、真实签名输入检查接入私有事务、重新签 P 但输入/输出候选哈希不一致仍在写前拒绝，以及本项自有来源漂移拒绝。三失败分别为上述未变完整包误拒、共享另一成员 claim 漂移漏拒和追加测试源重指漏拒。完整返回在 `independent-results.json` / `independent-tests.log`，不能用脚本进程 exit 0 代替其失败列表。
- 事务用例复用作者的**合成夹具与文学 validator 桩**，重新接通真实 `_m2_signed_successor_inputs`；只验证机械绑定/事务，不证明真实文学链或未来真实候选可装。39 项已有回滚等用例被独立复跑，不把作者先前运行算作本人验证。
- `initial-check-results.json` / `initial-check-tests.log` 留存首轮实果：其中 NAME 夹具未对齐当前 106 个 review_receipt 治理格导致一次夹具失败；后续修正只保留当前治理引用，未改产品或实际数据。共享负例后来隔离真实 890 子图，以消除前一误拒的遮蔽；最终以 8 项结果为准，不将首轮计作新增通过。
- 主任务报告旧 `test_m2_external_route` 29 项在精确前后版本均为 2 fail / 3 error；本人本轮没有重复该旧模块，不能报全 suite 通过。

复现：在上述 6F9 代码、CB7F7A47 新测试及 BC2B23E5 原测试环境下，以 `python -B -X utf8` 运行 `tests.test_m2_accepted_successor` 与 `tests.test_m3_successor`，临时目录限定在本目录；再执行本目录 `independent_checks.py`。后者生成私有夹具并保存完整失败；代码更新后不可把重新运行的新版本结果覆盖此冻结目录。准确被审代码和测试副本已保留，后续修复使用新目录。

## 保护边界与安全停点

本次没有运行完整 nomenclature QA、public guard、build 或正式 assembly，没有改正式代码、表、快照、gate、收据或旧锁稿，也没有新增文学裁决。运行前后 registry、M2/M3 snapshots、pilot、style、gate、被审 pipeline 七件 SHA256 全同，完整前后值在 `independent-results.json`。当前正式登记有效、1299 NAME 见证可读只属本次只读实果，不重新授予接受。

本目录冻结后安全停止，等待主任务窄修另版。未来真实 P/C/A、新 M2/M3/M4 恢复及实际候选事务不在本报告通过范围；未启动 M5。
