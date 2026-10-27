已完成指定闭区间 **1,056/1,056 段**：继承 c/job-02 的 60 段并保留原署属，本 job 续读 996 段。

- [阅读判断与批次日志](</./build/cli-construction/m3-lengths-four-way-resume-20261007-k/job-01/use-review.md>)
- [逐段用法映射](</./build/cli-construction/m3-lengths-four-way-resume-20261007-k/job-01/use-map.jsonl>)

核对结果：候选池共 4,764 段，首末锚点与任务声明一致；本区间 1,056 个段落均有映射，JSONL 有效，无漏段或区间外段。另记录了两处候选式未命中的“寸寸”语义用法。

产物仍是内部阅读草稿，未接受；未代签任务身份，也未创建冻结锁或 receipt，供宿主依据本次 `thread.started` 记录身份。