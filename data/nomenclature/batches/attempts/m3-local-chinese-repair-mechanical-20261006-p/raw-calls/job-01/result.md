已完成本 job 的机械交接，当前产物均为**未接受候选**。

- [精确差分与影响清单](./build/cli-construction/m3-local-chinese-repair-mechanical-20261006-p/job-01/m2-local-repair-diff.json)：列明两行 before/after、锚点与 item subject 差分，以及可继承内容。
- [迁移说明](./build/cli-construction/m3-local-chinese-repair-mechanical-20261006-p/job-01/mechanical-handoff.md)：说明 3765 项去向和 2118 组可沿用；重点指出 stage-evidence 的 `prior_snapshot` 必须绑定本次确切 stale 前版，并更新筛查锁；旧 PROJECT 输入清单不能复用。
- [依赖锁](./build/cli-construction/m3-local-chinese-repair-mechanical-20261006-p/job-01/handoff-locks.json)：锁定31项依赖及两份内容产物；文件已解析，锁定路径与 SHA-256 核对通过。该文件不自锁。

实际身份记录为 `01a11052-7e62-7dd2-b476-fab011fe22ee`。未重开 gate、未创建 P/C/A 或 stale archive，未运行全库验证或正式装配，也未将任何状态标为 accepted。