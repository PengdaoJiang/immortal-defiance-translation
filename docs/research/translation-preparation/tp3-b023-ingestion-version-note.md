# B023 CLI 收存记录版本说明

此说明仅记录收存元数据的公开写入沿革，不重开候选文学判断。生产初选、先行盲稿和源文均未改；此前回复称“收存映射字节未改”不准确，特此更正：canonical 的 `b023-cli-ingestion.json` 后来被我改写过。

- 2026-10-02 23:02:10Z，公开线程 `01a0fed4-2b60-7a63-a016-d40fe6e5bcc0` 第49号命令先检查目标不存在，再写入初始映射。公开结果为 SHA256 `F71F46A6DC9AF8888F9CF172A20D49FD8FA6980FCC76FB8BF1FAE3497F936A89`。该版本的 `saved_utc` 为 23:02:10Z，执行调整文件检查项的 expected 为生产运行输入 `C8C4...`、actual 为当时已知的用户授权后续版本 `DA1790...`。
- 23:18:17Z，第161号命令尝试将该项 actual 更新为当时当前的 `10F2E9...`，并改写说明与 `saved_utc`。命令把字面反斜杠加 n 追加到 JSON 尾部；Python 随后报告 JSONDecodeError（Extra data，line 97 column 2），但 PowerShell 继续执行哈希命令并以退出码0结束。canonical 当时变成无效 JSON，SHA256 `CE939734EBE35EF52762EBD2A53DA3681374FF3E28BADF609B2F9D34148057F7`。
- 23:20:00Z，第165号命令尝试去除尾部转义字符并重载；转义判断再次不匹配，Python 在写入前解析失败，canonical 仍是同一无效哈希 `CE939734...`。外层同样因后续哈希命令返回0，不能把它视作 JSON 修复成功。
- 23:20:30Z，第167号命令根据末两字节明确为反斜杠与 n，移除该错误后解析 JSON，更新同一执行调整检查项的 actual 与说明、把 `saved_utc` 记为 23:20:30Z，再验证 JSON。成功结果为当前 canonical SHA256 `11DE82E38A92B683D04595C491280C36184E68C81E94276EA602BA5535D9D914`。

以冻结原件与当前 canonical 逐字段比较，仅有两项差异：顶层 `saved_utc` 从 `2026-10-02T23:02:10Z` 变为 `2026-10-02T23:20:30Z`；`input_checks[7]`（execution-adjustment 文件）的 actual 从 `DA1790...` 变为 `10F2E9...`，note 同步说明生产运行记录仍以旧版 C8 输入为准、后续文件变动属已授权更新。该检查项的 expected `C8C4...` 未改；其余 JSON 字段相同。canonical 是更正后的收存映射，不再是初始 F71 原件。

我从第49号公开初始写入命令中的完整清单另存 `build/translation-preparation/tp3-v3/b023-cli-ingestion-original.json`，并实测 SHA256 与当时公开写入结果完全相同（`F71...`）、JSON 可解析。此独立副本供追溯，不覆盖 canonical，也不声称从别处重构。

核实当前受保护输入：生产报告 SHA256 `1ADDD132E4F5F5F2D1410FFF477B8AD5735E02BD2895671A9885AC9F85E07484`、生产 JSON `0B22B3527479A3510E296E5355325FA03CC89CCE378B3A5BAD51EB1A48BA40EA`、盲读报告 `644092AE35C648FEDF40FA58905104B49ECA41193223B7A588968D05CA78F891`、盲读 JSON `68E7464ECC015FD7BC62AEA9C77ACFAAC3537438175AD16467B0933073D2B3FF`、源快照 `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`，均与受审/锁定值一致。当前执行调整文件为已授权版本 `10F2E9...`。这次差异是登记文件更正，不是源污染或生产稿变化。
