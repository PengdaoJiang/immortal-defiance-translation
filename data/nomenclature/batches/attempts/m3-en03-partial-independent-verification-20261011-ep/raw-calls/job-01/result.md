已完成独立机械核验：**22 项检查全部通过**。60 个锁定输入（含 20 个明确任务哈希锁）一致，16 个冻结输出与本 job 隔离重放逐字节一致。

三个晚到主选均已同步到用法载荷、渲染候选和 owner 投影。根部记录已澄清 1344P8 属于 NOM-002009，670P55 是另一处源修；NOM-001344 仍属 persons，未迁入本流。冻结交付中“root to reconcile”的旧说明保留原样，未改写。

交付仍是未接受的部分候选：85 个 owner 路由、132 个词类及最终 rendering 字段待后续处理；未分配标准编号、未运行全量标准验证，也未写 receipt。当前证据没有可用的 `thread.started` 身份记录，因此未填写 task ID。

- [独立核验报告](./build/cli-construction/m3-en03-partial-independent-verification-20261011-ep/job-01/verification-report.md)
- [输入输出核验锁](./build/cli-construction/m3-en03-partial-independent-verification-20261011-ep/job-01/build/verification-locks.json)
- [独立检查程序](./build/cli-construction/m3-en03-partial-independent-verification-20261011-ep/job-01/build/verify_partial.py)

在当前 job 目录可用 `py -3 build/prepare_delivery.py` 重放，再用 `py -3 build/verify_partial.py` 核验。