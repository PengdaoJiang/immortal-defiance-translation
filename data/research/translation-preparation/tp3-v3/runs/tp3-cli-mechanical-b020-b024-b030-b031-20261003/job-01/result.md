本接稿任务真实 ID：`01a0feea-f794-7993-987a-cf2e77048797`，取自当前 job 的首条 `thread.started`。请求配置为 Luna/max；未独立验证服务端路由。核验限于机械证据，不构成文学审读或候选接受；两份初选覆盖审计均复用，未重读初选全文。

- **B020**：任务 completed、exit 0；身份唯一且与生产者不同。先行 3 源共 195 段 / 10,564 字；阶段二 20 个完整窗口（17 新、3 复读）及 3 个精确段调用，均与公开输出逐字匹配。90 个显式锚点均存在且有精确显示。
- **B024**：任务 completed、exit 0；身份唯一且与生产者不同。先行 5 源共 290 段 / 16,030 字；阶段二 15 个完整窗口、8 次 query（100 个完整命中）及 2 次精确段调用。1,248 个显式锚点均存在且有精确显示。

**B024 例外：**核查 ledger 称 `--window 743 744` 缺少 P0046、P0047，随后作了两次恢复；但公开 `aggregated_output` 已含这两段完整原文，且无截断标记。两次恢复命令也确实完整输出。因此审计保留“ledger 声称缺漏”与“公开日志原窗已完整”的差异，不推断原执行者当时看到的模型视图。B024 另有 4 个非零命令事件（item_50、52、55、57）；任务级仍 completed、exit 0，后续终结核验命令成功。

四份 canonical 产物均只写入当前 job：

| 产物 | SHA256 |
| --- | --- |
| [b020-check-display-audit.json](./build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/b020-check-display-audit.json) | `7EE45D5AAD70F565286AE5342C7EEE8B872ED4C571632E993FCBD5DF3BF59A5B` |
| [b024-check-display-audit.json](./build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/b024-check-display-audit.json) | `42CDE270DA9D0E8119DB5675B372E208B205B5A6385D6804B4BCC4433A360040` |
| [mechanical-intake.md](./build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/mechanical-intake.md) | `2BB244EF664B5EDDCC2E703F927A8695EB5521D56096A27E7E14CCDAFA565FC0` |
| [mechanical-intake.json](./build/translation-preparation/tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-01/mechanical-intake.json) | `EBCB0FA183A8F312F4CEB1F4136498F49034812CC8DBE6DD73C93175851DFDCE` |