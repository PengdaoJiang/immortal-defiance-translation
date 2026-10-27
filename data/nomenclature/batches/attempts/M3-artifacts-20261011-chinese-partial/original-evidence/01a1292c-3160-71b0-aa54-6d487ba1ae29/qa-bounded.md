# 器物五处P：只读QA

- 身份：当前 `stdout.jsonl` 首条 `thread.started` 与P/读段范围中的任务ID一致；不同于owner、暂停旧P、CJ和CV。
- 基础锁：逐项核对根A、CJ producer/载荷/handoff、CV review/handoff、暂停旧P日志，以及B571、D82B、正式items/forms/origins/dossiers和段落清单的SHA-256与字节数。
- 差分：5个目标notes逐项old_value与当前只读 `items.tsv` 精确相等；其他CJ 8条notes和7附件没有被复制进新差分。
- 原文锚：237个列明段落的文本SHA与B571段落清单逐条一致；所有差分basis均在读段范围内。369P1–68按段号无缺连续，关键连续链是常见魂幡法不足→求特殊法→老者指路→进洞府取黑简→确认炼魂宗魂幡之术。
- 直接载体：FORM-000124、ZHOR-005733、ZHOR-004649、ZHOR-016758与NOM-001833均与当前只读表行逐字段相等；对应新claim内容只用两个独立proposal key、无稳定claim ID/新receipt。旧claim日期与receipt保存在原样前驱行。
- 边界：无源补丁、正式表/收据写入、外源新增或重访、英语候选、签C/A或接受状态。

自动只读核对脚本为 `qa-bounded.py`。交接锁生成后再运行一次，以核所有锁定产物的SHA-256/字节数；handoff-locks.json不对自身做自引用hash。
