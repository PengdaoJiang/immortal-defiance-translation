# M2 AGENTS live-target compatibility：独立技术核验

- `task_id`：`01a12ba1-0073-73c1-8623-11124b6984e6`（取自本 job 宿主 `stdout.jsonl` 首条 `thread.started.thread_id`）
- 技术处分：`verified-technical-only`
- 新文学接受：`false`
- 受审补丁：`build/cli-construction/m2-current-authorized-operations-compatibility-20261011-fo/job-01/candidate/m2_recovery_successor.py.patch`

## 结论与理由

补丁的转换边界足够严格。它只为 `AGENTS.md` 加入一项完整字节转换：锁定稿中的旧“当前执行入口”调度段必须唯一出现，现行两段不得已存在；生成值必须与 live 文件整文件相等。原锁定字节仍直接匹配，既有单句合法后继仍保留；非目标路径、额外字节及旧段重复或缺失均不被此转换放行。实现没有按当前文件哈希动态白名单。

我用补丁 hunk 对正式脚本做保留原始行尾的逐行重建，结果与隔离脚本全文件逐字节相同，SHA256 均为 `CD6B0C520C527EC893A7F08299017E650A8200E48FCCC87838297D380A7DC6A0`。补丁改动限于匹配常量/辅助函数和 matcher；`verify_live` 校验、历史证据锁、既有文学接受链、源文/M1/M2判定及 matcher 的调用点没有被改动。测试也验证了 current AGENTS 的精确映射和受保护政策章节逐字节不变。

## 实际核验与测试

- 已核 handoff、补丁、隔离脚本、指定测试及锁定基底；所有派单哈希均吻合。当前 `AGENTS.md` 哈希也与派单一致。
- `git apply --check`：通过。
- 指定局部回归：6 项全部通过，包含输入/输出锁、旧合法版本、路径限制、保护政策篡改拒绝、保护章节字节相等及转换源重复/缺失拒绝。
- 附加边界断言：通过；核了路径别名、尾随额外字节、映射结果单字节改动和重复旧段。
- 未运行标准 M0 整体验证或全项目 QA；该验证留待根任务按正式安装后的 live 状态执行。本核验没有生成文学收据或改变文学接受状态。

## 应用时的行尾记录

本仓库 `core.autocrlf=true` 且 `*.py eol=lf`。在临时 job 内副本上直接执行常规 `git apply` 会把输入脚本中 308 个 CRLF 行尾规范化为 LF，得到 SHA256 `FA5F66C333094E0AB6B97210BA9BE2E921BACDD66A0B4F2337CD49656A09CD8B`；这与隔离脚本的 SHA 不同，但将两者行尾统一为 LF 后内容相等。隔离脚本则保留输入混合行尾，且与按补丁 hunk 保留原始行尾重建的结果逐字节相同。根任务安装时应记录实际采用的输出哈希，并据此运行标准 dry-run。

## 输入与输出锁

输入逐项锁及本报告 SHA256 见同目录 `artifact-locks.json`。该报告仅作独立技术核验，不构成自动接受。
