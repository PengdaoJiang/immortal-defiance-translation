独立机械核验已完成。本次真实 task ID 为 `01a12980-7838-7bb0-a3c2-5fb70b19375c`，与候选整理任务不同。

- 18 项核验全部通过：冻结稿 source-lock **200/200**、output-lock **100/100** 匹配；1309 项表格变更逐字段重放，最终 12 张表与候选一致。
- job-02 的 36 项旧前件及其 3 个锁定输出复核匹配；它未检查本次 v2，未作为 v2 独立核验。
- 本 job 的 274 个交付文件均已锁定。交付物：[核验报告](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01/verification.md)、[机器记录](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01/verification.json)、[交接锁](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01/handoff-locks.json)。

未解接口已记录：候选说明使用 `v-base-reproduced`，锁定脚本还会读取固定的 `JOB/v-base`；本次在 job 内补生成该 V 输出，未放松检查。另按 source-impact 保留 0080 F01–F05 的 D758→B571 重绑定待办。0079 的 85 个 REND 与 5 个 source 缺口仍排除；发现的旧 P 缓存未改。

本产物只核验当前 partial candidate；没有创建收据或执行正式合并，M3 尚未完成。