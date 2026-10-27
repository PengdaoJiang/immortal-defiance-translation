已完成这份有限机械准备；没有安装补丁、迁移正式表或产生接受。

候选只含裁定允许的三处一字修正：17889 行“化身中期→化神中期”、9017 行“化身后期→化神后期”、18517 行“婴便期→婴变期”。标准 pipeline 的只读投影中，三处各命中一次；候选 critical hash 为 `B57118A8…139F1EB0`。未扩改鼎期、突破结期或十四层。

两条 M2 form 候选也已合并规划：FORM-000201“八极魔君”首锚移至 SU-000145-P0047，保留原 P0006 证据；FORM-000552“黑衣魔君”归 NOM-001836，首锚 P0032、保留 P0037 共现证据。不新增“上官老魔”。M2 的 3765 输入和 2118 组成员关系不变；候选只需同步一处本地锚与 ZHOR-006643 引文，并在同一新 PROJECT 链中绑定两条 form。

标准接口核查发现：M1 每个批次 manifest 都锁四份完整全局输入账本，因此正式改动会使 182 个 manifest 全部漂移；当前 `m1-assemble` 没有局部续接或 dry-run 接口。需要先按标准链重绑批次；实质中文修订限于这三个 scope。之后再做一次合并的 M2 P/C/A 与 `m2-repair-assemble --dry-run`。该 dry-run 尚未运行：它依赖正式 M1 接受、M2 gate 重开、snapshot 变 stale，以及届时确切 stale snapshot 的历史副本锁。

交接稿、候选、投影结果及输入锁已写入本 job：

- [机械交接](./build/cli-construction/m3-local-chinese-combined-preparation-20261006-y/job-01/mechanical-handoff.md)
- [M1 补丁候选](./build/cli-construction/m3-local-chinese-combined-preparation-20261006-y/job-01/m1-patch-candidates.json)
- [M1/M2 合并差分](./build/cli-construction/m3-local-chinese-combined-preparation-20261006-y/job-01/combined-local-repair-diff.json)
- [标准 pipeline 投影结果](./build/cli-construction/m3-local-chinese-combined-preparation-20261006-y/job-01/pipeline-trial.json)
- [输入与产物锁](./build/cli-construction/m3-local-chinese-combined-preparation-20261006-y/job-01/handoff-locks.json)：32 项依赖锁、4 项产物锁；本任务真实 task_id 为 `01a11081-55b4-7210-8c5e-21d6c1b70d6f`。