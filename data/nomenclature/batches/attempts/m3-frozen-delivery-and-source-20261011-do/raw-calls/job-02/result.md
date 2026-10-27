已完成隔离源文候选，真实任务身份取自本 job 的首条 `thread.started`。候选只写在本 job 的 `candidate/`，未改正式源文、patches、M2 快照或收据。

- [交付说明](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/delivery.md)
- [候选 patch ledger](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/candidate-patches.json)
- [源 patch 及 P/C/A 锚点链](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/source-patch-lineage.json)
- [版本影响与后续依赖](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/source-version-impact.json)
- [只读核验记录](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/read-only-verification.json)
- [产物锁清单](./build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/handoff-locks.json)

标准管线生成的 critical 哈希为 `D9A4BA1E…E31F005A`；共采用 30 条源 patch，改变 30 个段落、29 个源单元。候选 patch 契约、精确锚点及替换次数均通过；交付锁中的 64 个文件及 57 项正式输入哈希复核一致。

核验记录也标明现有根 `source-units.jsonl` 的三个 `critical_sha256` 与当前标准管线重建值不同：SU-000169、SU-000289、SU-000298。差异仅在这三项哈希字段，其余行字段和顺序吻合；根清单未改写，候选使用标准管线生成的新清单。

候选未被正式接受，不代表 M3 通过。自动审查拒绝了清理首次失败运行留下的临时目录 `.source-candidate-stage-ozoiktad`（递归清理操作被策略拦截）；该目录仍在本 job 内，不属于冻结候选或其锁清单。我没有重试清理。

现在停止，等待独立版本核验。