# 私域小读器调试边界（非生产故障）

1. 第一次 `probe.py` 错按 `candidate-root/governance/task-receipts.tsv` 取路径，实件在标准 `candidate-root/task-receipts.tsv`，故 FileNotFoundError；未调用阶段 validator。随后按实际标准入口更正私域路径。
2. 第一份 probe 对无 inherited_chain 的003416也直接调了继承 helper，得到 keys/version mismatch；标准外层根本不在此组调用该 helper。最终记录为 not_called，不冒该组存在安装错误。
3. 初次 witness-check 对候选 registry（84E70）选择旧7684—86和新7731—33六输出，选中输出及 registry结构真实 valid，但旧0CE的 `_m2_external_name_witness` 正确报 `M2 NAME view requires the current accepted PROJECT P/C/A`。定点解析真实子错误为 `producer and counter-review receipts must be completed` 与 `adjudicator disposition must be accepted, not superseded`。候选中旧三行已全为 superseded，不能用于活旧态。没有恢复旧行、捏造 valid、关闭后验或改生产代码；最终分别在真实正式20F236读域选旧三输出、在84E70读域选新三输出。只验证六个实际已有输出，不是完整 registry output QA。

以上为实际执行中已发生的私域定位错误及保护拒绝，保留不包装成无失败。原真实事务报告仍仅有首12切片，没有完整 errors 数量。
