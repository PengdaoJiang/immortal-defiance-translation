# 本次 C 的有限只读 QA

`bounded-review-qa.py` 对上游只读；`--write-report` 仅在未冻结时写本 job 的 qa-bounded.json。冻结后默认运行只输出检查结果，不写文件。它不重新生成小说，不替代 scripts/novel_pipeline.py 的正式验证或任何文学裁定。

已核的对象是派单指定 handoff 的完整 SHA-256、P 六项输出、十五项直接输入锁，以及真实首条 thread.started 所示 P/C 互异身份。旧 DC 只作输入文件哈希核对，没有重放其输出或继承其阅读量。

机械核对覆盖五条 notes 的目标集合和精确旧值、P 237 个独立段落的连续范围及文本哈希，并核每段全文为 B571 生成文本的一整行；369 为 P1–68 无缺。逐段哈希来自锁定段落清单，文本行匹配是辅助一致性核对，不是独立段落寻址或全文阅读证明。

FORM-000124、NOM-001833 notes、ZHOR-004649/005733/016758 的保留字段与当前表完全相等。两 successor 仍是独立 proposal key，未分配新 claim ID/receipt、未 accepted；016758 的外源字段与历史行完全相同，只有本书适用说明修正，日期分开。没有外源再访问。

C 的 delta-dispositions.json 原样复制受审五条差分与两个 successor，并给逐项意见；程序核对复制内容完全相等。source-read-scope.json 记录 258 段实际显示阅读，程序核其锚和文本；这些数目不认证其他范围。F0CA 只核 D82B 现行快照的绑定，不宣称重新计算或接受中文 projection。

文学结果为四条 notes 建议采用、一条局部返修，两 successor 建议限域采用。QA 通过并不抹去 NOM-001663 的行动归属错误，也不接受任何未来改稿。

复核命令：`python -X utf8 bounded-review-qa.py`。组装脚本只写本 job 的 C 范围/处分文件，冻结前拒绝在已有 handoff-locks.json 的目录改稿；`--freeze` 先执行只读核对，再锁全部完成产物。handoff 不自引用哈希；宿主管理的 stdout/request/result 不列为本 C 冻结产物，身份只引用首事件。
