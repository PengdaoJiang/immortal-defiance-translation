已完成本 job 的中文版本绑定 P 候选，正式 M2 仍未接受。

- [生产者记录](</./build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/data/nomenclature/discovery/m2-local-version-bind-20261007.producer.md>) 与 [机器可读 P 工件](</./build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/data/nomenclature/discovery/m2-local-version-bind-20261007.producer.json>) 已锁定真实 task ID、当前 subject、中文投影和筛查版本。
- [完整输入 manifest](</./build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/data/nomenclature/discovery/m2-local-version-bind-20261007.inputs.json>)、[候选 P 收据](</./build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/p-receipt-candidate.tsv>)、[差分与冻结锁](</./build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/handoff-locks.json>) 已就绪。C/A 仅预留收据号，没有创建虚假身份或收据。
- 标准只读检查时，3765/3765 输入均有去向、2118 组筛查完整有效。该检查早于13条P收据字段绑定，当时报119项待处理；现已绑定这13项，106项姓名审阅收据仍待真实C。正式接受 QA 和 `m2-repair-assemble --dry-run` 未执行，原因是 C/A 尚不存在。
- 57项输入锁及候选表锁复核无缺失或哈希漂移；正式 M2 registry 未写入，本候选不表示接受。

本 job 产物交主任务归档及后续真实 C/A 审裁。