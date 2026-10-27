已完成本 job 的 0078 机械复现，真实身份记录为 `01a1158d-3271-7892-b1be-2c4c69357abb`。标准 pipeline 哈希与 B614 锁一致；重建得到的 subject 和 input manifest 也与锁定值一致。

逐文件比较结果：row diff、2041 行 effective uses 和 6 行 use-line diff 均与 AT 旧产物字节完全相同。候选 JSON 有 19 处 job-local 用法文件路径差异；将新路径替换回旧路径后，整份 JSON 与旧候选逐字节相同。18 项、5 条插入、7 条表更新、115 项处置、4 条未决、8 条章题及14条场景说明均按锁定范围保留。

旧生成器的历史源码仍缺失：AZ 记录的旧源码哈希与当前文件不符，因此本次证明的是**现行生成器及锁定输入**可复现这些内容，不能证明历史运行使用的源码版本。BD P 与 BG C 仍只绑定 AT 原字节；本 job 未签文学复审或接受，需由主任务核对裁定。

- [复现说明](./build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/reproduction-report.md)
- [逐字段与哈希比较记录](./build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/reproduction-comparison.json)
- [新 handoff](./build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/handoff-locks.json)
- [本 job 生成的候选](./build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/packages/0078/producer-candidate.json)