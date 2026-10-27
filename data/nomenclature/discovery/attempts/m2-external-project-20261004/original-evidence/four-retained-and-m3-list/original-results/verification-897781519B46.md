# 定向验证记录

执行范围：只读锁定主线输入，在本 job 的 candidate 上运行；未安装补丁、未写主线文件、未读取三个退役文件内容、未运行全库测试。

- 输入锁核验：milestones `02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E`；pipeline `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`；successor module `FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81`；父兼容证明 `2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7`。均与任务锁一致。
- 完整 milestones 候选 SHA：`F555E653AA9E1C334D3D6AFCDF638EF8BB0FF23AB4C214FF735D6DDA5E27B767`。现有 `validate_milestone_contract(candidate)` 通过；结构化对象深比较确认唯一差异为 M3 `deliverables` 删除三条指定路径。五张 entities/terms/aliases/relations/term-variants 表仍列出，M0/M1/M2/M4—M7 及 M3 其他字段均相等。
- 按精确三行删除、保留底本 CRLF 的内存 after 字节 SHA：`431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72`，16,535 bytes；JSON 与完整候选语义相等。后续 C/主任务须物化并核对该 after copy 后再使用此 SHA。
- 稳定 M0 投影 SHA：`38A2EAE1F9B569046774F9C5FB46E7D260CC1465B2124ECD238ED9F66D86F652`；新文学接受为 `false`。
- 拒绝性夹具通过：M2 或 M4 的非授权字段变动；增加 `仙逆.txt`、patches、task receipts、gate 的 transition；改变 source 身份、receipt contract 或治理 payload 字段。完整结果见 `verify_candidate.py`。
- successor 代码补丁 SHA：`DDFDA70857F6D1E0E1EE60450434400747EB1EC96B51401E880E7A916419C12E`；三个插入 hunk。相对锁定 successor 的 in-memory 应用后 Python `compile()` 通过；`git apply --check` 对 successor 补丁及 milestones 三删除 diff 均通过。主线源文件未写入。具体结果见 `verify_patch.py`。

限制：这些是候选层结构/边界验证，不是安装后运行中的 M0/M1 验收，也不替代所需独立技术 C。完整候选文件的换行由 `apply_patch` 规范为 LF；它的 SHA 不等于 byte-exact after SHA。代码提案要求 C 锁定按三行 diff 从 CRLF before 物化的 after copy，并确认其原始字节哈希为上列值后，子证明才可使用该 after hash。
