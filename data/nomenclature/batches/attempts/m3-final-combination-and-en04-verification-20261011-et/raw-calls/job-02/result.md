已完成 job-02 的机械组合候选，未写正式数据、收据或接受状态，也未运行 `m3-assemble`。

- [候选组合目录](./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/candidate-combination) 覆盖 3,318 个既有对象、37 个预留 NOM 和 20 条 retired 去向；37 个中文条目仍待正式 M2 接受。
- [主名选择表](./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/candidate-combination/nomenclature/english-main-selections.tsv) 有 3,355 行，其中 3,348 行已链接候选 REND，7 行保留为单字段待 P 确认。新增 2,621 个 REND、521 个 TERM，均使用稳定候选 ID。
- [实际用法载荷](./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/candidate-combination/materialization/actual-use-payloads.jsonl) 汇集 43,723 条记录；0080、组织、标题、0079、物种及 175 条涅试炼用法也已落为可读组合载荷。涅试炼用法按锁定全称接到 NOM-001389（98 条）和 NOM-001390（77 条）。
- [复现脚本](./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/combine_candidate.py)、[交接说明](./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/handoff.md)及[输出锁](./build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/candidate-combination/output-locks.json)已生成；500 个输出文件核验无哈希差异。

交接中注明：调度提供的 EN04 锁摘要只有 63 个十六进制字符；实际锁文件 SHA-256 为 `BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C`，其内各文件哈希及独立 handoff/focused-check 哈希均已核验。EN04 独立验证报告仍未收到，候选不代表接受。

剩余待确认项包括 521 个 TERM 拼音、132 个空类别、85 条未定 owner 路由、28 条 TERM 状态表示建议，以及未从锁定 P/A 得出的 N3 字段；当前 M2 中文后继仍待独立审查与正式接受。