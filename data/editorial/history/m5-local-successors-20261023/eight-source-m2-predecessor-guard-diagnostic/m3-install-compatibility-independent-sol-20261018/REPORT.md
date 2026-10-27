# 第三次 M2 写前失败：限定 guard 诊断

执行者：`/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。仅技术诊断，不作文学裁定、正式写入或接受。

实际失败记录保留原件 `build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m2-standard-install-20261023-attempt3.json`：11:56:24 UTC 写前退出，通用错误为 `M3 v2 requires independently accepted current M1 and M2, with locked formal projection`。当次正式代码 raw `14E7964610211AF0D08FC5CBC6E1644B2107C9D8F288DB18939BF19281E3B2AE`。

## 已取得的真实子结果

沿真实 7631/32/33 输入，使用既有 `_m2_source_predecessor_reads` 的完整源/M1前检与十文件旧 7404 / D9 读域；未修改 validator 或返回值。

- `subresults.json`：真实新 M1 前检通过；旧态 M0 valid、旧 M1 valid/complete（2093 scope / 182 batch、零错误）、gate 八组均 verified，含 guard 所需五组。
- `chinese-subresults.json`：同一真实旧 Chinese-only report 为 valid/chinese_research_complete，零错误；其 projection `F757B30DBBD0E50B8EC399FB507973D3BEE32F7EB00CBFC68075F59F47958D6C` 精确等于旧 2698 快照。直接复用该报告验证 snapshot，valid/complete/receipt_chain_accepted 均 true、零错误；原快照及重新计算 subject 都为 `233F455B5F6CF1BB660932D971C1F2EE513F601F42D701149948264412EE45CB`。
- 两段诊断退出后，24 个真实正式前态字节不变。registry C70E、gate 2740、M2 2698 未被写入。未重复运行外层 M3、装配、全书 QA 或 1251/27 旧套件。

这些是各部件在同一旧态读域下的真结果，不等于第三次事务成功，也不等于观察器嵌套后的原 guard 已通过。

## 精确嵌套缺口

现行 `validate_nomenclature` 在 `12661` 附近用 `M3M2GuardReadSet` 包住真实 guard。观察器比较 logical path 的 `os.stat` 与打开句柄的 `fstat`。十文件旧态中，原八个绑定返回内存只读句柄；新增两个 metadata 使用严格已验证的旧物理 `Path` 句柄。

`observer-subresults.json` 以真实 EBE/EA50 旧原件和 BFB1/8E0A 当前原件复现该唯一机械交互：无 observer 时，两 logical 读取均逐字节等于已签旧原件；套现行 observer 时，两者均以 `M2 guard dependency changed while opening` 拒绝。before/after 指当前 formal 文件，opened 指准确旧物理文件，所以不是内容漂移。单元文件即使等长也因真实 inode/时间不同而拒绝。异常后内旧读域与外当前读域均准确恢复。

这项微型复现不模拟接受，也未直接重跑第三次完整嵌套 guard。它定位了与六类独立部件全正相符的观察器/历史句柄兼容缺口。后续最小私有候选及真实组合测试另在 `../m5-eight-source-m2-guard-read-domain-20261023/`，不能用本报告冒称该候选已通过。

M4 只读准备按根新优先级已中止：只完成此前准确控制/用途/代码位置阅读，未完成新的交集计算或文学适用结论。原 M4 原件未动。
