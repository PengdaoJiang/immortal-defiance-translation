本 job 的独立机械核验已完成并冻结。任务身份取自首个 `thread.started`：`01a12995-0033-79f0-908c-11f7f7f5b094`。

冻结稿的57项输入、64项输出均通过哈希和长度核对。本地复现覆盖64项输出；30条补丁、30段、29个源单元已核对。正式源单元清单与标准重建有3处差异，且仅为 `critical_sha256` 字段，具体值已记录。未改正式源文、表格、收据或旧锁；本核验不代表接受或安装。

交付文件：

- [核验报告](./build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/verification.md)
- [核验结果](./build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/build/verification-results.json)
- [补丁精确差异](./build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/build/patch-diff.json)
- [源单元清单差异](./build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/build/source-unit-manifest-diff.json)
- [handoff-locks.json](./build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/handoff-locks.json)
- [输入输出哈希锁](./build/cli-construction/m3-source-successor-independent-verification-20261011-dr/job-01/build/input-output-hash-lock.json)