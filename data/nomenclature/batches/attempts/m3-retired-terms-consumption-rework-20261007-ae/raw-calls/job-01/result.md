已完成并冻结本 job 的返修候选，真实 producer task ID 从本 job `stdout.jsonl` 首条 `thread.started` 记录取得：`01a11485-875b-7ab0-abcd-25ae58cf0b18`。

- [producer.md](./build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01/producer.md)：列明14项当前去向、消费边界及227号14锚路由。
- [terms-status-candidate.tsv](./build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01/terms-status-candidate.tsv)：原14行字节继承，SHA-256 `7CCA4E3D…83A6F9DB`。
- [enpr-status-candidate.tsv](./build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01/enpr-status-candidate.tsv)：三行仅状态改为 `deprecated`，SHA-256 `FEA32364…CEC611BA`。
- [targeted-qa.md](./build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01/targeted-qa.md) 与 [handoff-locks.json](./build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01/handoff-locks.json)：记录定向核验、52项输入锁和本次身份来源。

当前英语权限核验通过；三条ENPR对应的校验分支在候选后不再触发。NOM-000289 的M2主体不变，候选M3主体值为 `1AE6B587…ED78264`。未提交FORM修改、未改正式表，也未运行整库英语QA或M3装配；产物仍待独立C、适格第三A审阅及主任务正式合并。