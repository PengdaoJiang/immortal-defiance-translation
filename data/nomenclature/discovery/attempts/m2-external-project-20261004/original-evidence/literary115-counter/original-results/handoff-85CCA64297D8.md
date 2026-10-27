# 文学115包装C交接

交稿任务：`01a10527-ec07-7cf1-8863-206477aea36a`（本job首条thread.started）。受审包装P：`01a104d3-2dd0-70d2-9b83-c1cda579953c`。P的5400秒timeout failed保持原状；本C不代其补handoff或完成状态。

**处置建议：原稿有误，提交本job三份完整替换载荷供第三任务裁定。尚非accepted。**

| 文件 | SHA256 |
|---|---|
| [payload/chinese-origins.tsv](payload/chinese-origins.tsv) | `4A4E407EC5A5722A69D8F3F22A6810632851717E5370179C616236A2135B93E0` |
| [payload/sources.tsv](payload/sources.tsv) | `3BC7709476CB99F99028B536F41724280D824A291A920BC646C5E2EC37ABD8B4` |
| [payload/input-dispositions.fragment.json](payload/input-dispositions.fragment.json) | `B931E366356B8D45F04A59C582D17E24C1D691ABD30BF905334139F8BABDE9DC` |

115输入／48 NOM owners／83 reuse／32其余去向不变；83中TP012仅辨误，不是制度源流。33条ZHOR沿原号，110条TP外证符合八字符串结构，110条来源均有实际当前挂接。原来源最大110，新增111凤毛麟角、112魔头、113无情、114道；无新增ZHOR、NOM或forms。

不复用退出号：ZHOR-018262、018270、018274；对应错误多余分叉、导航入口、卷目定位，不伪作独立内容正证。来源017、021、041、093退出本片段。完整差分见 [field-diff.json](field-diff.json)，文学理由和83组逐项意见见 [counter-review.md](counter-review.md)。原P、旧研究链及32组原对象保持原样。

原P实际用了973条旧names，宋五德member含NAME-000851，换空names会缺项。本C不提交name-analysis，移除本片段该membership并按空names重算，未改正式称名。根任务必须在第三裁后消费真实合并names，重算membership／projection交PROJECT，不拿本稿或旧任务代签未来包装。

标准pipeline锁 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。局部仅缩115 census／48 owners：原稿实际旧names与替换稿空names均valid、局部complete、无errors；external_satisfied_inputs仍0。全census3765，本片段不代表其余3650，非主线剩余缺口，未晋升M2。

[repair_payload.py](repair_payload.py) 可重建载荷、差分和审计摘要；`python -B repair_payload.py --check`只在内存重建并比已交字节，随后复核标准局部验证。复现受输入锁保护，主锁存在后禁止覆写已交输出。验证记录见 [validation-report.json](validation-report.json)，身份／输入锁／精确统计见 [audit-summary.json](audit-summary.json)，本次所有交付文件由 [main-lock.json](main-lock.json) 绑定。

后续由与本C及原包装P不同的真实任务读取锁定P/C并明裁。根单写入现有m2-repair-assemble，按已有授权处理各组整篇A复制尾文及32组的装配清理，保留有效中文义项与称名。无需重跑失败P或重做三批研究；本C没有外查、辅助、receipt、gate、正式表改写或M3英语／翻译产物。交主锁后停止。
