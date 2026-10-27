# M2 live AGENTS compatibility handoff

- 实际线程身份（本 job `stdout.jsonl` 首条 `thread.started`）：`01a12b99-d532-71c1-ae3a-55e89643a694`。
- 状态：仅候选，未安装、未接受；没有新增文学 receipt 或接受状态。

## 核验结论

基于 incident 中锁定的 AGENTS before/candidate-after 与仓库现行 `AGENTS.md` 逐字比较，candidate-after 到 live 的唯一区别，是“当前执行入口”中原一段调度／交接规则被替换为现行两段规则。没有其他字节差异。现行转换明确限制在这个完整段落：旧段必须唯一出现，且新段不得已在输入中；否则不转换。

底本与英语目标、来源禁令、M1/M2/M3阶段顺序和授权、三种不同真实 Codex 身份、Codex文学责任、M4/TP5及翻译未授权边界均未变化。保护章节及 construction-route 首段的逐字相等由局部测试覆盖。没有发现需要另行批准的实质差异。

## 候选实现

`candidate/m2_recovery_successor.py.patch` 只扩展 AGENTS 精确兼容匹配。保留锁定 successor 直接匹配和原有 2026-10-07 单句 successor；新增对 current execution-entry 完整段落的唯一字节转换。`verify_live` 检查与其调用点未改；没有当前 hash 白名单、整文件忽略或任意差异放行。

`candidate/m2_recovery_successor_isolated.py` 是未写入正式路径的隔离脚本副本。`tests/test_agents_live_target_compat.py` 是标准库独立回归测试，可在仓库根目录运行：

```powershell
py -3 build/cli-construction/m2-current-authorized-operations-compatibility-20261011-fo/job-01/tests/test_agents_live_target_compat.py
```

六项测试通过：当前准确字节、锁稿及旧合法版本、非 AGENTS 路径拒绝、底本／目标语言／来源禁令／真实身份／阶段和 M4 边界篡改拒绝、保护章节逐字不变、旧段重复／缺失／新段已存在时拒绝。`git apply --check .../m2_recovery_successor.py.patch` 通过；补丁只涉及该脚本（51 additions / 3 deletions）。

## 输入与输出锁

| 材料 | SHA256 |
|---|---|
| `AGENTS.md` 当前 live | `94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1` |
| `scripts/m2_recovery_successor.py` 输入 | `F7300FB538C155D726B8F3F18BE54FEB87FCF3199CC8F7D751BD50E5B3C3D6D0` |
| `M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json` | `2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7` |
| 锁定 AGENTS candidate-after | `8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5` |
| `tests/test_m2_recovery_successor.py`（已读） | `CF216892781F716C952EB1C82FB6B690D007B871C78BD3E568E6A83F2B56D294` |
| `tests/test_m2_external_foundation.py`（相关段已读） | `A61709A433DADC21F09FB5BB60F1361CB8A5B53B1A8DEDCFA07B659B6A70042C` |
| 本候选 patch | `0BB26D531AB15F84C491E7D2B787B4AE8A36024C0CF142342FD7CA99AD15EE2D` |
| 隔离脚本副本 | `CD6B0C520C527EC893A7F08299017E650A8200E48FCCC87838297D380A7DC6A0` |
| 局部测试 | `D16D38A2708C1C466F0B83EC24FFF4AB29C2CC00F8553EBD236AA911F9187D4E` |

## 后续边界

请由另一真实技术任务独立阅读候选补丁和测试，再由主任务决定是否根应用；本交付不代替该独立核验。主任务随后按既有流程重跑标准 dry-run。此 job 的所有写入都在本 job 目录；没有改正式文件。检查时仓库 status 同时显示正式 `AGENTS.md` 已修改、`scripts/m2_recovery_successor.py` 与 `tests/test_m2_recovery_successor.py` 未跟踪，安装时请按主任务掌握的工作树状态处理。
