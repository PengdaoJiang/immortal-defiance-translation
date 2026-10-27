技术候选已冻结，未安装、未合入、未接受。目录成员变动测试初次重跑未触发漂移拒绝；我补上了对浅层 glob 完整成员集合的绑定，并复跑后 **10 项测试全部通过**。

产物均在本 job：

- [producer.md](./build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/producer.md)：实现边界、依赖调用链、限制与未执行事项
- [m3-entry-reuse.patch](./build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/m3-entry-reuse.patch) 和 [m3_m2_validation_reuse.py](./build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/m3_m2_validation_reuse.py)：完整最小候选
- [test_m3_m2_validation_reuse.py](./build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/test_m3_m2_validation_reuse.py) 与 [verification-bounded.json](./build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/verification-bounded.json)：有界合成测试及结果
- [handoff-locks.json](./build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/handoff-locks.json)：45项输入、5项产物锁值均复核一致；任务ID与本次 `thread.started` 一致

`git apply --check` 通过，根 pipeline 哈希仍为 `E5162A5A…C0B6D156C`。未运行真实全库 M2 guard、完整 `validate_nomenclature` 或正式 `m3-assemble`；候选仍需新独立技术 C 和根 A 审理。