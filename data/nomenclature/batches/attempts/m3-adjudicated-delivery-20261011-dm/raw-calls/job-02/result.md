本 job 的有界机械核验已完成：36 项全部通过，19 个正式基线/源文件的前后 SHA-256 一致；未写正式表、收据或候选管道，也未作 M3 总验收。

- CW 锁定输入 119/120 匹配。唯一差异是旧版 `AGENTS.md` 哈希；这是 10-11 授权规则更新，不是中文证据漂移。
- 0078 的 BK 候选经 19 处 job 路径归一后与 AT 候选逐字节一致，六条差分及 B571 源锚已核。原始生成器仍未恢复，因此核验仅覆盖当前锁定载荷的复现。
- 0080 的 487 条选定用法、553 条覆盖观察和 67 条嵌套关系均已核；161 个 owner 尚未投影。`REND-004264` 的候选行链接有效，但旧 v 投影仍缺该行。0079 的 85 条 REND 和 5 条 source ID 缺口仍未闭合。
- 20 个退役对象去向、25 个 FORM 引用及表差分已核。`ENT-0348` 的旧字形属于 M1 修补前记录；当前锚为 `叶无忧`，对应补丁已确认，候选状态为 deprecated。
- 收据链无重复下游引用；旧 0078 链仍为 rework-required。本任务未新增收据。job-01 当时没有 handoff 锁，其候选未读取、未核验。

交付文件：

- [核验摘要](./build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-02/delivery-verification.md)
- [完整核验记录](./build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-02/delivery-verification.json)
- [交接锁](./build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-02/handoff-locks.json)
- [可复现核验脚本](./build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-02/verify_delivery.py)