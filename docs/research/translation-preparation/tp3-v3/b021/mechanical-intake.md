# B021 机械接收

本记录只核对公开执行记录、锁稿哈希、事件顺序和原文输出完整性；没有重做文学判断，也不声称盲读。接收任务 ID 取自本 job 的 `stdout.jsonl` 第一条 `thread.started.thread_id`：`01a0ff04-f926-7e43-9b2c-eb3780d28b71`。请求记录为 `gpt-6-luna` / `max`；这是请求配置，不是服务端路由证明。全权限为用户授权的单次调用范围，读写边界仍是职责约束。

## 机械结果

原 checker 的 `thread.started` 唯一，ID 与 `request.json`、`check.json` 一致；原生产者 ID 不同。request 终态为 `completed`、CLI exit code 为 0，并有一条 `turn.completed`。这些只说明执行终态。受审 production markdown、production JSON、ingestion JSON 的当前 SHA 均与预定值匹配。

按 `stdout.jsonl` 的一基物理行序号：三个完整窗口在第 14、16、18 行完成；盲稿在第 21 行冻结并打印两项锁定 SHA；第 24 行完成三项受审输入哈希核验；第 26 行才首次输出 production 正文。首次候选打开没有采样墙钟时间，故只报告可验证的事件顺序。

三个窗口共 174 段、8,508 字符，首末 ID、顺序、每段文字、段数和字符数均与只读登记库相符。阶段二 287 条精确段落显示与申报范围多重集合一致，285 个唯一 ID；`SU-000669-P0007`、`P0008`各重复显示一次，来自重叠候选范围。14 个查询共 355 条命中记录、349 个唯一 ID，所有 `complete=true` 且结果 ID／文字与登记库完整相符。六条跨查询重复已逐 ID 记录；查询另重复显示阶段一已读的 `SU-000672-P0048/P0049/P0051/P0052`。这些均按显示记录计，不重复算作唯一覆盖。

第 31 行有一次 `眉儿` 查询启动路径错误（命令返回 1）；该失败启动没有返回原文。此前同一命令中 `幻眉` 的 15 条结果完整显示；`眉儿` 随后在第 33 行成功返回完整 4 条结果。没有截断或恢复调用。输出完整性以实际显示与只读登记库对照为据，不由命令退出码推断。

## 初选覆盖审计与成本口径

沿用现存 `build/translation-preparation/tp3-v3/b021-initial-coverage-audit.json`，SHA256 `B1FC5056DC89728E1FAA700B57BE13B74AE0AF4B381687DFD7E0A3051AA13975`，与 ingestion 中引用的值相同。该版本记录 1,872 段、99,080 字符、无缺失／部分 ID。本接收复用审计元数据，没有重解析初选日志。原 checker 的三项 reviewed inputs 不含审计文件本身；因此这里只证明版本链和哈希，不声称 checker 读过审计正文。

原 checker request 用量：输入 3,975,094 tokens（缓存 3,729,920）、输出 97,233、reasoning 输出 71,871；记录时长 3,501.552 秒。其阅读记录另报先行阅读输出 7,384 tokens、阶段二 59,488 tokens（工具 `original_token_count` 汇总，含元数据／包装及失败启动，不是账单）。实际账单或逐请求 credit 变化不可得。服务端模型路由未独立验证。

## 原件与建议归档映射

九个原 job 文件的 SHA、五份锁稿的预期指纹、源版本、完整读数和字段口径均在 `b021-check-display-audit.json`。原 job 及其相对引用基准为：

`./build/translation-preparation/tp3-cli-b021-check-b026-b027-20261003/job-01`

建议根任务按字节原样整理：

- `blind.md` → `docs/research/translation-preparation/tp3-b021-blind.md`
- `check.md` → `docs/research/translation-preparation/tp3-b021-check.md`
- `blind.json` → `build/translation-preparation/tp3-v3/b021-blind.json`
- `check.json` → `build/translation-preparation/tp3-v3/b021-check.json`

这只是映射建议，本任务未复制或改写外部文件。原 job 保留为来源；不得把搬移后的目录当成原相对引用的解析基准。

**状态：**机械接收完整，有一项已恢复的 reader 启动失败及上述范围重叠记录；不裁定候选语义、价值、approved 状态或正式接受。

输出 SHA256：`b021-check-display-audit.json` = `DA1311194AA416AED032A8408226B484CE71EF02C5DC95E9381DCE062A26C454`；本文件 SHA 由 `mechanical-intake.json` 绑定；机器接收单的 SHA 由宿主最终回报。
