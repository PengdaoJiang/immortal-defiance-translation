已完成技术候选修复。主线未修改，`scripts/novel_pipeline.py` 前后 SHA-256 均为 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`；补丁只允许**通过现有 inherited P/C/A 校验的当前 claim**，在 `lineage="uncertain"` 时计入合格中文外源。未改变源资格、语言、锚点、scope、projection、独立身份或旧 N1／非 external 路径限制。

定向测试 **14 项全部通过**，包括 PROJECT 审查缺失时仍不完成、补齐后才完成。j3 结构筛选到 121 条符合源元数据条件的 uncertain claims，分属 119 个通过 inherited-chain 校验的组；现有验证恰对这 121 条报出该资格错误。j3 总体验证仍不完整，不能据此视为全池验证或 M2 接受。

交接稿：[handoff.md](./build/cli-construction/resume-m2-lineage-qualification-20261004-i/job-01/handoff.md)；[补丁](./build/cli-construction/resume-m2-lineage-qualification-20261004-i/job-01/lineage-uncertain-qualified-inheritance.patch)；[测试脚本](./build/cli-construction/resume-m2-lineage-qualification-20261004-i/job-01/test_lineage_qualification_candidate.py)；[测试输出](./build/cli-construction/resume-m2-lineage-qualification-20261004-i/job-01/test-output.txt)。

SHA-256：补丁 `4CE74F26FF4BB9B1809D19DB3393426C59A91DDCEA77DB06FBB967A98F97D828`；测试脚本 `A21BC7E3F4E0E391BC49B1461B2A9889E7299FE949864B6A9B5FBCE7EDA5CDA5`；测试输出 `34D8BFCCED7267CAA8A988F9415AF1D4520B45D47DE379AFB928A39A0967A5EF`；交接稿 `7F3F219274674FE57589AE84E7A78DF8C7BB37E7AFE0AFD6ADECE4277004805A`。

测试留下的 job 内 Python `__pycache__` 清理请求被工具策略拒绝，交接稿已记录；主线和受控文件未受影响。候选补丁未合并，本任务未写入 receipt 或宣布阶段接受。