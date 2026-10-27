完成全量范围筛查：核对了 3,355 项主选（含 2,119 个有 owner 项），命中 10 条共享多对象 P 行、20 个对象位置。发现 9 个非空主选与对应 P 项值不符：6 项为明确字段错接，3 项保留给既有 P/C/A 判断；另有 NOM-003297 的 held 原始表达错接，其 `english_main` 仍为空。

产物均在当前 job 的 `build/` 下：

- [筛查报告](./build/cli-construction/m3-grouped-producer-row-association-screen-20261011-ez/job-01/build/association-screen-report.md)
- [逐组实值与 P/C/A 锁](./build/cli-construction/m3-grouped-producer-row-association-screen-20261011-ez/job-01/build/shared-producer-row-groups.jsonl)
- [覆盖与命中统计](./build/cli-construction/m3-grouped-producer-row-association-screen-20261011-ez/job-01/build/screen-metrics.json)
- [只读复现脚本](./build/cli-construction/m3-grouped-producer-row-association-screen-20261011-ez/job-01/build/reproduce_association_screen.py)

锁、3355 项 ID 对齐及 10 条 P 原行核验均通过。未改候选或锁定输入；产物未获自动接受。