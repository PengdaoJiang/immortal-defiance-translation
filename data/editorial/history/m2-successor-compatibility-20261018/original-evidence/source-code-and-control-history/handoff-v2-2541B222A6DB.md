# M2 后继依赖核验的两处窄修

主任务 `/root` 按独立 v1 报告修正同一个 `_m3_verify_unchanged_m2_dependencies`，尚待独立复验。未改变文学候选、正式表、控制或收据。

准确脚本 `scripts/novel_pipeline.py` 为 `A4DC01E845D35458AEE66C85E97E076DD131ABDCB8E1E987575D7DA3339BDCBF`；`tests/test_m2_accepted_successor.py` 为 `CBC13EA773C0F1CB68908BF2529A4FC21B4692194AACF91F7CDE98ABC2573AA2`。原 M3 successor 测试仍为 `BC2B23E58BB7983A64FE15F2966D6E085C90F7550BC0FE66A35404A52E325902`。完整 v1 脚本和测试已原字节留在 `before-v2/`，分别是6F9F9631…和CB7F7A47…；独立 v1 失败及锁不回写。

相关 screening 组必须全值不变。有效依赖只从整组 required_claim_ids 与全部 inherited members 的 claim_ids、source_ids、external_claims 解析，覆盖另一包成员，不再把所有保留历史 origin 的来源当作当前采用来源。旧与当前所需 claim 按完整 schema 比较，仅排除治理 evidence_receipt_id；status、notes、正文及source_id均保留比较。之后比对应source全字段。未选历史行仍经普通完整逐项subject核验；本修正不放松那些检查，也不要求补回历史来源。

扩充一个原测试的完整有效claim夹具，原正负期望不改；另加两项覆盖未选旧源、共享另一成员claim正文／source重指／status／notes／缺失，以及治理引用单独变化、继承成员显式来源和虚拟claim来源。`python -B -X utf8 -m unittest tests.test_m2_accepted_successor tests.test_m3_successor -q`实际41/41通过，py_compile通过。原模块的2失败／3错误限制仍不声称已解决。

请在新独立目录重跑 v1 的8项真实形状反例和必要回归，保留v1全部实果；不要在旧冻结目录运行会覆写日志的脚本。候选生成使用v1做中文验证，本次窄修仅涉及后续M3共享依赖；主任务会在实际P签定之前把机械输入的代码引用改为准确不可变见证，并保留原未签v1输入／锁。没有实际新P/C/A或完整装配通过可借用。
