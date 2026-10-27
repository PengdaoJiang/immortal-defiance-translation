# v2 有界独立复验

结论：本次约定的两项缺口已修正，必要正负测通过；没有新增阻塞发现。身份仍为 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh，仅技术核验，无文学裁定或正式安装。

- 准确代码 `5C9F6B5622510A5EFE3111EC9DD337F8C11A672A715F03472EBC4D84FBC76DD1`，测试 `BC2B23E58BB7983A64FE15F2966D6E085C90F7550BC0FE66A35404A52E325902`。全文核 v1→v2 差分；AST 仅 `capture_m3_naming_snapshot` 改变，其他原技术稿不动。
- v1 的错误 stage、错置旧 P/C 两个负例现均拒绝。旧链须为 M3/PROJECT、准确角色与链边、hash 边、单一闭合终态，并与新 PROJECT 不重用；额外7个字段突变子例亦拒绝。
- exact stale raw 现在按自身 hash 归档，与新 capture 使用既有 `_atomic_replace_file_set`。新 snapshot 仍经过真实 PROJECT/subject/snapshot 验证。碰撞拒绝、已有同字档案、第二次替换失败回滚均有独立实跑，未丢失 stale 原字节或留下失败事务新档案。
- 本通道12项独立检查全部通过（其中一项含7个负子例）；独立复跑候选18测试全部通过。未重复 v1 已有效的6 preflight、未变 carrier/控制事务检查或根的5 legacy 选择测试；不称全 suite 通过。

真实当前3569行 registry 经标准 `validate_task_receipts` 只读实核 valid/0错；快照测试仅在测试进程中将这一准确返回绑定为 fixture，并把 staging ROOT 指向私有目录。PROJECT 链、subject、新快照验证器未 mock。7个突变子例刻意模拟非法 map，用于局部拒绝测试，不声称标准 registry validator 接受过非法 map。旧 captured 见证仍为明确的合成测试输入，不是新增历史证据。

完整实果见 `independent-results.json`、`independent-tests.log`、`candidate-regression.json` 和 `.log`。v1 报告、失败记录及32件输出锁保持原字节；新副本/输出仅在本 `v2/`。本次保护的正式文件及当前候选代码前后未变。没有执行真实 assembly、全量 QA、build 或 guard，没有改正式文件、规则、收据。后续实际候选和正式事务仍由主任务按标准流程执行；此报告不宣称本轮文学纠偏或整体交付已完成，M5未启动。
