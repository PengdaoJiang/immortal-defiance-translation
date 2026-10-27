已完成独立机械核验：**0 项异常；草案仍未接受，也未正式写入。** 本次核验身份取自 `thread.started`，未使用继承的 owner ID。

EX 到 FB 的差分为 **491 项未变、10 项修改、43 项新增、0 项删除**。676 个去重输入文件及两层输出锁均核验通过。1,236 条 owner 来源行完整对应；1,232 个临时 ID 连续、无重号；24 个英文 hold 的实际 owner 字段为空。报告还记录了 TERM 待办收敛、FA 读音限制、EZ 附件和 M2 绑定状态。

后续真实 P 待确认事项及 M2 successor 绑定/接受待办仍保持原状态；这些不构成本轮机械遗漏。

- [独立核验报告](./build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/independent-verification.md)
- [EX→FB 差分表](./build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/candidate-diff.tsv)
- [逐文件哈希记录](./build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/file-verification.jsonl)
- [核验结果](./build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/verification-results.json)
- [产物锁](./build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/verification-locks.json)
- [独立复现脚本](./build/cli-construction/m3-owner-combination-independent-verification-20261011-fd/job-01/verify_combination.py)

产物锁 SHA-256：`50BB6F22A6617D773F11B0E73A1F66EAB686D19603978D5B73417BB22F7D72E1`。所有核验产物均写在当前 job 目录。