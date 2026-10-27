已完成本 job 的机械交接。正式 M2→M3 pipeline 入口复验通过；本次 `task_id` 取自 `stdout.jsonl` 的 `thread.started.thread_id`：`01a10fb7-ab0c-7041-b91e-aedd89bb901a`。

| 包 | 对象 | 检索候选表层 | 命中记录 / 子串出现 |
|---|---:|---:|---:|
| M3-N2N4-0078 | 18 | 19 | 1,676 / 1,864 |
| M3-N2N4-0079 | 94 | 108 | 10,663 / 12,168 |

检索覆盖 120,697 段正文、10 段 paratext、2,079 个单元标题及 26 个卷标题字段。结果只是 `zh_critical` 子串定位，不代表已阅读或确认词界。全量索引含 3,318 个 active 对象及可用的旧 M3 dossier 路径；旧稿正文未读入。

产物状态均为本地未接受生产稿；未作命名判断，也未生成英文候选或 receipt。锁内产物哈希及 18 项输入锁核对一致。

- [交接说明](</./build/cli-construction/m3-first-production-20261006-a/job-01/handoff.md>)
- [0078 中文输入](</./build/cli-construction/m3-first-production-20261006-a/job-01/m3-n2n4-0078-input.json>) · [机械命中](</./build/cli-construction/m3-first-production-20261006-a/job-01/m3-n2n4-0078-hits.jsonl>)
- [0079 中文输入](</./build/cli-construction/m3-first-production-20261006-a/job-01/m3-n2n4-0079-input.json>) · [机械命中](</./build/cli-construction/m3-first-production-20261006-a/job-01/m3-n2n4-0079-hits.jsonl>)
- [3318 项索引](</./build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl>) · [再现脚本](</./build/cli-construction/m3-first-production-20261006-a/job-01/build_handoff.py>) · [哈希锁](</./build/cli-construction/m3-first-production-20261006-a/job-01/handoff-locks.json>)