0079 机械准备已完成，稿件与 SHA-256 锁在 [交接稿](./build/cli-construction/m3-mechanical-handoff-20261006-j/job-01/m3-0079-mechanical-preparation.md) 和 [锁文件](./build/cli-construction/m3-mechanical-handoff-20261006-j/job-01/m3-0079-mechanical-preparation.sha256)。

已复核预留编号与正式表、0078 提案均无冲突；复用了根任务同版本 M2 入口验证，并核对 0079 的锁定输入和现有表头。尚无冻结的完整文学 P，因此未生成候选行、subject hash、receipt 或 assembly candidate；早期 N4 续读也未读取或等待，不应阻挡就绪内容送审。

交接稿记录了 pipeline 的复用缺口：0079 manifest 函数会逐包重跑 M2 入口检查。稿中提出了调用级传递已锁验证结果的最小接口供根裁定，同时保留最终 `m3-assemble` 的真实验证。未改根代码，未运行测试或最终装配；产物仍未接受。