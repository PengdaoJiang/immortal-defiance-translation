# TP3 B020 / B024 CLI 机械接稿核验

本次只核公开执行证据、输入哈希、事件顺序和原文段落显示。没有重新审读初选全文，也没有做语义判断、文学评估或候选补核。只读原文索引用于比对工具输出中的段落 ID 与原文是否逐字一致；不据此判断引文含义。

## 身份与结论

- 本接稿任务真实 ID：`01a0feea-f794-7993-987a-cf2e77048797`，来自当前 job 的首条 `stdout.jsonl` `thread.started.thread_id`。请求 `gpt-6-luna/max`；这只是请求配置，不是服务端路由证明。
- B020：核查 ID `01a0fec5-e542-7090-86df-d2383386c3cb`，请求 Luna/max；生产者 `01a0fe91-ebe8-70c0-b3de-f803d59d9bfa`，两者不同。任务 completed、exit 0、唯一 thread.started 与唯一 turn.completed 相符。
- B024：核查 ID `01a0fecb-5578-76e3-b29d-86e906809371`，请求 Astra/xhigh；生产者 `01a0feb0-b2e3-7ad3-a376-51b0892bdbf7`，两者不同。任务 completed、exit 0、唯一 thread.started 与唯一 turn.completed 相符。
- 两批 request、prompt、blind.md/json、check.md/json 实际哈希都符合指定值；三份受审输入的声明 SHA 与文件实际 SHA 一致。原文快照、registry、scope、reader SHA 均符合指定版本。
- 两份既有初选覆盖审计均复用：各自 producer ID、生产者 request/stdout 哈希及审计记录吻合，审计报告完整显示且无缺段。本任务没有重读初选全文。

## 阶段、显示与计数

| 批次 | 先行固定全文 | 阶段二新增 / 复读 | Query | 精确锚点显示 |
| --- | --- | --- | --- | --- |
| B020 | 3 源，195 段 / 10,564 字 | 20 窗：17 新、3 复读；1,264 段 / 67,449 字；另 3 个精确段读取，151 字 | 0 | 90 个锚点均存在且原文精确显示 |
| B024 | 5 源，290 段 / 16,030 字 | 15 个完整新窗口，1,153 段 / 61,713 字；另 2 个单段调用，181 字 | 8 次、100 命中 / 6,405 字；56 个 query-only 唯一段 / 3,799 字；44 个命中段也在全文显示 / 2,606 字 | 1,248 个锚点均存在且原文精确显示 |

B020 阶段二窗口与精确段调用、B024 全部窗口、段调用及 query 输出均逐项对照只读源索引；任务声明的源版本与公开输出匹配。B024 读到 24 个完整源：批内 19 源 / 1,099 段 / 59,544 字，批外 5 源 / 344 段 / 18,199 字。Query 显示单独计数，没有并入全文覆盖。

### B024 显示差异

B024 ledger 将 `--window 743 744` 中 `SU-000744-P0046`、`SU-000744-P0047` 记为显示缺口，并记录两次 paragraph 恢复。公开 stdout 的该 window `aggregated_output` 却含这两个段落的完整原文，且没有截断标记；两次后续 paragraph 命令也都完整输出。记录为“核查 ledger 声称缺口并恢复”与“公开聚合日志原窗已完整”之间的差异，不推断原执行者实际看到的单独模型视图。

B024 的 `fully_displayed` 计数按其字段分类排除了单独列出的恢复调用：窗口加 query 为 1,253 段 / 68,118 字，恰等于 1,153 段 / 61,713 字加 100 命中 / 6,405 字；另列 2 段 / 181 字恢复。若仅把 stdout 中全部命令输出相加，则出现 1,255 段 / 68,299 字，因为原窗已有两个段落，后续段落调用再次显示。新唯一计数 1,209 段 / 65,512 字等于全文新读 1,153 / 61,713 加 query-only 56 / 3,799；重复计数 44 / 2,606 与 query 命中中已由全文显示的部分一致。数值按窗口、query、恢复类别分别保留。

## 先行冻结顺序

事件顺序按 `stdout.jsonl` 1 起始行号记录，不推造时间：

| 批次 | 先行哈希输出 | 三份输入哈希输出 | 首次打开生产稿正文 | 顺序 |
| --- | ---: | ---: | ---: | --- |
| B020 | 第 37 行 | 第 40 行 | 第 42 行 | 冻结 → 输入哈希 → 正文打开 |
| B024 | 第 31 行 | 第 33 行 | 第 34 行 | 冻结 → 输入哈希 → 正文打开 |

两批固定先行源的完整输出都先于冻结哈希；阶段二原文命令都在受审稿打开之后启动。冻结、哈希检查、首次生产稿正文读取不是同一命令。

B024 公开事件另有 4 个非零 `command_execution`（item_50 `-1`、item_52 `1`、item_55 `1`、item_57 `1`）；宿主任务仍 completed/exit 0，后续终结核验命令成功。B020 没有非零命令事件。逐项事件号与命令指纹见对应审计 JSON。

## Canonical 文件映射

根任务可从以下固定项目相对路径逐字节收存；本次仅在当前独占 job 新建这些文件。

| 文件名 | 项目根相对路径 | SHA256 |
| --- | --- | --- |
| `b020-check-display-audit.json` | `build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/b020-check-display-audit.json` | `7EE45D5AAD70F565286AE5342C7EEE8B872ED4C571632E993FCBD5DF3BF59A5B` |
| `b024-check-display-audit.json` | `build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/b024-check-display-audit.json` | `42CDE270DA9D0E8119DB5675B372E208B205B5A6385D6804B4BCC4433A360040` |
| `mechanical-intake.md` | `build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/mechanical-intake.md` | 记录在 `mechanical-intake.json` |
| `mechanical-intake.json` | `build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/mechanical-intake.json` | 自身 SHA 在最终交付信息中报告 |

未改宿主 prompt/request/stdout/stderr/result、生产者或核查者文件、原文、正式表、补丁、receipt、门禁、锁稿、通用研究源库或配置；没有读取既有英文小说、没有外部查询、发布或上传。
