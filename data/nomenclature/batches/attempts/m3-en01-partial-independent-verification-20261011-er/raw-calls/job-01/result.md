已完成独立机械核验，产物均在当前 job 目录：

- [可读核验报告](./build/cli-construction/m3-en01-partial-independent-verification-20261011-er/job-01/build/independent-verification/report.md)
- [机器可读结果](./build/cli-construction/m3-en01-partial-independent-verification-20261011-er/job-01/build/independent-verification/verification.json)
- [隔离复现脚本副本](./build/cli-construction/m3-en01-partial-independent-verification-20261011-er/job-01/replay/prepare_stream.py)

105 个输入锁、30 个输出锁均通过；22 项检查全部通过。复现的 29 个载荷中，27 个字节完全一致；`manifest.json` 和 `verification.json` 的数据相同，但 `gap_counts_by_package` 键顺序受 Python `set` 迭代影响，导致复现锁表中的这两项哈希不同。源文件及源锁表未改动。

17 个标题锚均核对了 P/C span、表面和 B571 源行哈希；两条 Nie 标题用法虽没有段落上下文哈希，但对应 P 标题记录及锁定原文核验通过。此任务未作文学 C/A 或 acceptance；既有 validator findings、未决项和版本边界保持原状。

当前工具上下文没有宿主 `thread.started` 身份记录，因此未填 task ID、未代签，也未写 receipt。根目录 `AGENTS.md` 与用户给定版本一致。