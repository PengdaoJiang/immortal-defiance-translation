已完成单一组合候选，产物仅写入本job。候选含 **3,375条当前M2项目、3,355个M3活动成员（18包）**；6,459条实际用法均保留，其中2,012条有结构化或精确键关联，其他记录按来源边界保留。未运行M3组装，没有新增收据或接受状态。

- [交接说明](</./build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/handoff.md>) · [核对报告](</./build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/reconciliation-report.md>)
- [候选文件锁](</./build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination/output-locks.json>) · [实际用法路由索引](</./build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination/materialization/actual-use-routing-index.jsonl>)
- [验证摘要](</./build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/validation-summary.json>) · [完整校验错误清单](</./build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-validator-errors.jsonl>)

候选锁覆盖608个文件，job输出锁覆盖618个文件；`python -B compose_candidate.py --verify`通过。只读validator报告757个候选 `canonical_owner_id` 在当前termbase中不存在，因此其nomenclature校验失败，snapshot校验也随之报错；候选中文projection哈希仍与正式M2快照完全一致。正式门状态未变：M1/M2为true，M3为false。