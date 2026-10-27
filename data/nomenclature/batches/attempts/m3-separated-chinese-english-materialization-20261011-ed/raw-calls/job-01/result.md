DV v7 的有限机械核验已完成，隔离复现通过；结果仍是未接受的分层候选。

- 104 项输入锁、138 项输出锁及 200 项来源锁全部匹配；DV 自带及重放检查均为 29/29。
- DM 的 1309 条操作在统一 V 路径后完全一致。12 张基础表中 11 张与 DM 字节相同；来源表只增加 5 条 0079 A 映射来源，原有 832 行未改。
- 0079 有 94 项决定、14 个形式、9,666 行实际用法映射。85 个历史 REND 缺口有侧车决定；其中 `NOM-000952` 仍明确留空，且没有分配正式 REND ID。
- CX 的 37 个 payload 与原 P 内容逐条一致。DG 实际只有一条已裁字段更新 `NOM-000544.notes`，与 CX payload 分开。
- 这不证明 3318 个 active 对象已完整装配或通过全量实际用法 QA，也不是 M3 接受、C/A 或正式收据。

产物均在当前 job 目录：

- [核验报告](./build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-01/verification.md)
- [有限检查清单](./build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-01/verification-checks.json)
- [适配差异说明](./build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-01/adapter-diff.md)
- [核验锁](./build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-01/verification-locks.json)，SHA-256：`334DA2FE556DE9E5A0A203E22F16E582FD33C11F16CE2CF2960BD22B24775327`
- [隔离重放 handoff](./build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-01/candidate-delivery-independent02/handoff-locks.json)