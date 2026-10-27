# M4 标准登记入口故障：只读独立诊断

核验者：`/root/m3_final_delivery_verification_sol`，GPT‑6.1 Sol／xhigh。2026-10-18。未修复、未改正式文件、未重跑 nomenclature QA／guard／assembly／build；上一份最终组合报告保持冻结。

## 直接实证

现行 `m0_external_route_compatibility` 调用的既有 `validate_legacy_asset_successor(..., verify_live=True)` 路径实际抛出：

`legacy asset live target differs from the exact reviewed successor: AGENTS.md`

现行门禁校验的 `local_source_structure_policy_accepted` 为 false；M1、M2、M3 及其余已接受组仍 true。M3 组十二项 raw 锁全部相等，M3 snapshot 仍为 `7B2F5B84A5A0041F13EDBBB6D93DF170180FD63E6FC3E20D3E82333572B24CE8`。用原成功 nomenclature 报告和既有准确 3569 行临时登记隔离检查，当前 `validate_m3_naming_snapshot` 仍 valid/complete、链 accepted、errors=[]。这仅用于分支定位，不冒充当前重算报告或跨调用 reuse proof。

官方登记仍 3563 行、valid、errors=[]，SHA256 `23283E984E3E74F6D0773BF7E8C2C5E264D84FDCB17D54240FAEBA8D8A82D9FF`。

## 原因及传播

`scripts/m2_recovery_successor.py:318` 的 `_legacy_live_target_matches` 只认识旧审稿及两个准确 AGENTS 后继。它接受的 dispatch 版本为 `94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1`，本轮用户授权的当前 M4 路线版本却为 `F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A`，实际局部 matcher 返回 false。差分只在开头路线／派工与继承说明；从 TP 政策段起的全部余文逐字相同。完整 diff 保存于 JSON。

旧 M0 milestones raw 锁本来依靠既有精确技术兼容承接，不能把当前 raw 与旧 FD9… 不同单独视为新故障。但当前 AGENTS 未被兼容分支识别，使该兼容失败。`novel_pipeline.py:12310` 捕获其异常后留下 local_source 锁验证 false。

代码条件的明确后果（不是本核验新跑一遍完整命名 QA）：`_m2_external_english_permission`（7137）要求该 local_source 验证为 true；许可 false 后，`validate_nomenclature`（8449–8462）报未获准英文候选，并切入历史英文视图，移除本次校验视图中的 English precedents、renderings 和 M3 dossiers。M4 assembly（18372–18381）重新计算命名后要求其 valid/complete，遂可在两项 M4 控制 validator 之前拒绝。它不是上一份 pilot/style 窄 QA 的失败。

本核验未消费主任务正在另行生成的新完整 nomenclature 报告，不编造其错误数量／逐条内容。上面直接 M0 异常、门禁状态和局部 matcher 均为真实执行结果；完整命名错误链以主任务实算为准。未发现命名语义冲突。

## 最小建议（未实施）

仅在现有精确技术继承位置承接这个已经由用户授权的准确 M4 AGENTS 后继，绑定旧 dispatch 原字节、当前 F7BF… 原字节和实际局部差分；不接受任意路由／文本，不改旧 M0 锁、兼容证据、旧三任务链、M2/M3 snapshot 或命名表，不清空 errors，不强置 valid/complete，不伪造 M2 reuse proof。

局部正负测试应保留所有原有精确路径；新路径仅接受准确授权后继，额外正文／规则编辑、未经授权的阶段路由及其他 foundation/source/governance 漂移必须拒绝。技术候选仍需独立审核后由主任务安装；本诊断没有生成补丁。

完整事实与分支位置见 `m4-entry-diagnosis.json`；输入／输出锁另存同名前缀文件。本次到此交回主任务，不以本诊断重签任何文学接受。
