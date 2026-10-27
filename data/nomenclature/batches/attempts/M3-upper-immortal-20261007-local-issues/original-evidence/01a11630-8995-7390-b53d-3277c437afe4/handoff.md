# 局部返修P交接

P：`01a11630-8995-7390-b53d-3277c437afe4`；真实身份仅取本job首条thread.started。2026-10-07，M3，completed P、非accepted。

UI-003选择 **a mere High Immortal-class qi adept**；UI-020选择 **Do you wish to go there now, High Immortal?**。实际理由见producer.md。唯一差分exact-delta.json共5处：R1在直接P的uses.jsonl、uses.md、producer.md，N1在前两份；无虚构producer的N1旧值。其余31处、原13条DUP／10条保留去向不变。

直接旧P锁 `B2AF09C4AB2AA5704F860252CCB830BBF2EE60BB3DBCD38D48FEF0D749644F2F`，直接旧C锁 `7B30A6F93B2F9D8909E5B98CA157010D13DA8AB42E4C70000C51CD20BDD3BBBC`；局部A及全部实际依赖见input-locks.json。主体 `8AE6E3342F1D00A0C51F334D3C3B45AEC5D2907B04A23E70E4429BF233C74554`。新稿仅覆盖两处实际字节，不重发33处整包；与旧P主体、解释及DUP一起消费时须保原署属和限制，不能回写旧锁。

source-evidence.md列44个连续中文段和直接旧源记录／URL／原访问日期／接触层级。无新外访。有限QA通过，现行B571／D82B／F0CA保原绑定；F0CA只核快照声明，未跑PROJECT。

下一步必须由另一真实任务独立双语C审本次实际新字节，再由与本轮P/C互异且适格的A明确裁定；根若产生或反审本次结论须另交A。主任务唯一正式安装／收据写入。本P不签新C/A、不接受其余整包，也不预签未来采用。

本job产物只在当前目录；根、源、他人稿、冻结稿和宿主维护文件未改。handoff-locks.json最后写出后冻结即停。复核命令 `python packet.py verify` 只读；prepare/freeze拒绝改写已冻结产物。此脚本只打包局部差分和源窗，不绕过正式novel_pipeline验证。
