# 固定三行删除的独立技术证据

本 C 的真实 task_id 为 `01a10554-e400-7440-8bca-b92be55b6848`，从本 job stdout.jsonl 第一条 thread.started 取得；不是 owner 或继承身份。日期：2026-10-04。这里只给技术更正候选，需主任务独立裁定及受控安装，不新增文学接受。

已读取并核对 P `01a1052f-6829-7372-8b01-6fa93db337a8` 的 request.json 为 completed、exit_code=0，stdout 首条 thread.started 一致。受审目录：`build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02/candidate/`。逐件锁如下：

| 文件 | SHA256 |
| --- | --- |
| handoff.md | BC56E5038EEE9FEA076F0BC5EDFCD7FD10547E90D2F8B9009229FDABD6BC72F0 |
| milestones.json | F555E653AA9E1C334D3D6AFCDF638EF8BB0FF23AB4C214FF735D6DDA5E27B767 |
| milestones.diff | CF2062D35D46D2B964A2D32FD0FD96ECD3B159F9ADE95ECBCA6FC15C98434608 |
| m2_recovery_successor.py.patch | DDFDA70857F6D1E0E1EE60450434400747EB1EC96B51401E880E7A916419C12E |
| technical-evidence-proposal.md | 04F2EB7823D95ED6E808833F3CB175FF7F17512817D1984CE14239ED7BF6AD36 |

P 的三删除目标正确，完整 LF JSON 仅供结构核对；不得将 LF 文件直接替换 CRLF 主线。旧代码提案不可采用：它要求 JSON producer manifest，但冻结 P 实际只有 Markdown handoff；该 manifest 的 subject 又包含未来 C 的 installed_code 等字段，不能由宿主或 C 替 P 补签。其测试只核 predicate 和 compile，没有执行所提运行时校验链。

本 C 更正限定为：从 before `02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E` 删除 M3 deliverables 中 corpus-manifest.json、candidates.tsv、candidate-links.tsv 三条含 CRLF 的完整行，其余字节保留。确切 after 为 `431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72`，16535 bytes。保留 entities/terms/aliases/relations/term-variants 五表，以及全部其他定义（实际 M0—M7）、依赖和质量条件。

代码更正只接入现有 validate_legacy_asset_successor：先照旧复算七项历史字节变化、父 payload、历史授权及原 P/C；当前 milestones 若与父 after 不同，必须由固定父证明 `2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7` 精确复算以上三删除，检查固定 after 哈希，再逐字节比较 live。只在验证父 payload 已相等之后构造一份内存 live payload，替换其中一个 milestone hash；其他字段仍精确比较。旧证明和旧任务不签新字段。

新分支直接锁上述 P handoff、diff、本可读 C 文件，并通过各自 stdout 首事件核对两个固定且不同的真实 UUID；同时要求 P 作业 completed、exit_code=0。不引入新 JSON 协议、迁移注册表、后继证明文件或门禁。C 文件缺失、字节漂移、真实任务记录不符均失败。pipeline 基准 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`、successor 基准 `FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81`；最终候选代码及测试的独立哈希列于交付索引，避免本证据与代码互相含哈希造成自引用。

本证据固定受审对象和更正边界，不替代随后 counter-review.md 中实际测试结果和限制，不宣称 M2 或 M3 accepted。源、patch、receipt、gate 的保护继续由既有验证器及安装前锁检查负责；这项三行继承不授权这些文件发生变化。
