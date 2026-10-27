独立窄技术核验通过：准确 E77 候选可由主任务唯一正式 writer 受控安装，范围内无须退原生产者修改。本 job 未安装，未运行正式 publicguard、全项目 QA 或全 registry 验证；本结论不授予文学接受，M3 仍未通过。

日期：2026-10-15。真实核验任务 `01a13f6f-7711-7eb3-987f-e5699dd9e6fa`，GPT-6.1 Sol/xhigh；身份取本 job stdout 首个 `thread.started`，不使用 owner 或继承环境 ID。生产者为另一个真实任务 `01a13f5f-4f2a-7cb3-87bf-1484670805b7`。已全文读根 AGENTS.md、准确 handoff、补丁、目标 helper 与新增 12 项测试；只为本次依赖读取原独立报告，继承其稳定结论，不重开中文文学范围及 3355 文学池。

可安装代码：生产者 `candidate/scripts/novel_pipeline.py`，SHA-256 `E77B7927467D23DC379F0DA365018B20DD37E4DA3C010CD82DCB08D393C1444B`。独立核实指定 handoff、output-locks、patch 的全部给定 SHA，并核同输出锁内 23 个文件。相对已接受 `FBE3535141AE557552AADF17C9D4E7BC17F78C99222E544ABED2C1D36053B59C`，helper 外字节和 AST 完全相同，四个支持模块与原 31 项测试逐字节不变。在本 job 副本实际执行补丁 check/apply 后精确重现 E77。政策继续沿用已接受 `F2E9A3EC063E05115CC3E61C4B4213A27778AE1E868575AFFE47FD73080E7CC9`；本次未产生政策变更。

实际命令均从本 job 执行，结果文件也只在本 job：

- `python -B verify_inputs.py`：给定关键锁、全部生产者输出锁、函数外字节、支持模块、原测试与补丁回放通过；见 `difference-observation.json`。
- `python -B run_tests.py`：实际子进程为 `python -B -m unittest discover -s candidate/tests -p test_*.py -v`，在本 job 的原字节副本运行，43 项通过，0 失败、0 错误；unittest 报 15.419 秒，子进程总计 16.730 秒。见 `unit-test-observation.json` 与两份 `unit-tests.*.log`。
- `python -B verify_current_binding.py`：当前正式 snapshot、当前正式 registry 的精确三行内存读视图、真实 P/C/A 输出和实际 NAME 的有界标准验证通过；见 `current-binding-observation.json`。未写 registry 文件，未伪造 `valid` 或 accepted 结果，未调用全项目 guard。

新增测试只重定向隔离工作区路径，实际调用标准 registry、收据链与 NAME helper；未 mock 任何接受、subject 或 guard 成功。已核其正反例实质有效：旧对象 root 及 P 自署锁仍须匹配，字符串 root 则须用 P 真实收据签署的 canonical manifest；P input SHA、subject/projection/screening、唯一 exact NAME 路径、两锁 SHA 和实际字节均被约束。缺失/重复/异目录 NAME、越界根与引用、漂移、缺链/错误边/同身份/非 accepted 状态、中文字段与姓名结构、成员增删重复以及退役/复活/降级均确实拒绝。既有测试与本次实际绑定检查足够，无另增测试版本。

新分支不将机械准备者或 `actual_producer_not_signed_here` 标记充作文学作者，无 basename 搜索、任意 fallback、日期或作者硬编码。旧格式的 P 锁绑定仍在；历史英文视图仍只回填 `pinyin_form`、`recommended_strategy`、`status`，`review_receipt_id` 仍按旧规则排除于中文比较，当前行不被改写。N4 两类结构、中文正字法授权、专业计数及真实 accepted 三身份链均在未改字节内；原独立报告的旧 M2 guard、47 表达和 273 拼音接口事实按准确版本继承，本轮未重做或冒称重新核验。

实际当前绑定不是停留于生产者的一次性 snapshot：使用正式 snapshot SHA `4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418`、正式 registry SHA `C942B241984E5C8436AE81018B23C7DF5F92DEEB37C626EA558E606EB6616444`（3402 条）。仅将原始 7004/7005/7006 三条交标准验证器，算得三条有效、一条 accepted 链；其余 3399 条未校验。A 为真实 `01a13f46-5e10-70f1-bfe7-bc38a42c3308`，P/C/A 三身份独立。P 收据输入等于 canonical manifest `68C9A6883305B8374732A4F721707210DB293DE3E0D536CE4DC4D0BDEDE821BB`；subject `052621B0…`、projection `4A03BAC5…`、screening `2627A97D…` 均精确一致。screening 实际字节来自 manifest 所指冻结 v2 文件，没有读取 data 下旧 dispositions 作替代。

1299 行当前正式 NAME 全部成功取得受约束视图，输入行未改写；相对签署见证，实际只存在 106 处预期的 `review_receipt_id` 更新。正式 NAME SHA `589ECC60B73B500DAA37966B15A541EADBB64EB69E4DD3122F26783FF154FFAA`，见证 SHA `FC9F0D4FA28A475E596C356014B32ABC83DCB6200359527F5108117995B68560`。所有锁定外部输入在验证前后完全相同；正式代码仍是 C1C084。旧 FBE 的 `str.get` 失败诊断沿生产者冻结观察继承，本轮没有重复无价值失败。

无候选缺陷。核验脚本首次将 manifest 的 path/SHA 对象与输出锁含额外 bytes 的对象整体比较，产生本地断言；检查确认绑定字段一致后，已仅修正本人未冻结脚本，最终命令通过。生产者 E77、他人稿、正式文件及宿主文件均未改写。

`input-locks.json`、`output-locks.json` 连同本报告和实际观察构成本次技术交付；无治理收据、无新接受层。最终安装及所需标准 guard 由主任务在稳定窗口归还后完成。
