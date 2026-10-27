# NOM-001663 单字段 C：有限只读 QA

执行 `python bounded-review-qa.py`，最终结果通过，结构化结果见 `qa-bounded.json`。脚本只读输入及本 C 产物并向标准输出报告；不生成或安装 critical text，不写正式表或收据，不调用 PROJECT gate。

- 21 个直接文件锁核实；其中 AGENTS 当前字节与 P 旧声明不同，作为用户已明确允许的 10/11 授权分工更新同时保留两个哈希。其余指定锁一致。该例外不放宽源文或受审 P/C 字节核验。
- 四个 helper 的首条 thread.started 均核实；新 P、本 C、旧 P、旧 C 和根任务身份五者互异。只锁首事件，未冻结宿主持续维护的整份日志。
- 新 P 的载荷与本 C 受审副本相等；唯一差分字段是 NOM-001663.notes。old_value 与正式 items.tsv 当前值相等，亦与旧 P 的 old_value 一致。
- 从旧 P new_value 施行五处唯一替换可精确得到新 P new_value，没有遗漏的 notes 文本差分。此项核差分穷尽性，不代作文学判断。
- 48 个本 C 实读段落的 generated 行号、正文及 SHA-256 均与 B571 读本和锁定清单一致；新 P 的 23 个直接锚全部包含其中。两种阅读数量分别记载。
- ZHOR-005733 与 FORM-000124 两个当前完整原行与旧 P 保留值一致；日期、旧 receipt 和 `other` 枚举未变。没有新 claim、外源或英语候选。
- D82B 快照的 B571/F0CA 绑定一致；未重算 projection，未安装源修。

首轮执行曾因脚本误将旧 P 的 `preserved_related_claim_rows` 字典视为列表而报 TypeError；已仅在本 job 未冻结脚本中改为按 ZHOR-005733 键读取，复跑通过。不是输入漂移或文学反例；输入和旧稿均未改。

本 QA 不认证全部器物、持有全史或 M3 已通过；文学意见见 review.md，最终采用须由根 A 明示裁定。
