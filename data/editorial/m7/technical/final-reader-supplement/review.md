# 最后 reader 差异：无缓存 en 安装可用

独立技术复核：`/root/m7_literary_a`（本次原生任务的公开路径；是既有第一组文学 A，但不是此技术实现的作者，也没有重裁自己的文学工作）。**就这段差异，允许唯一正式根 01a0b8cd-4168-7bb2-a7fd-afa33b150d85 用无缓存 CLI 安装两组已经分别完成真实 P/C/A 的三个 en 值及六行真实收据。** 条件仍是实际调用者、当时的 HEAD 与提交内执行入口、代码 pins、before、两个 subject、各自三锁和收据全部通过正式入口原有检查。这不是实际写入结果，不批准未完成的读者注、全书 QA、MASTER 或 M7。

| 实读/实测对象（路径相对项目根） | 精确 SHA256 |
| --- | --- |
| scripts/novel_pipeline.py（1405893 B） | CD27E29C2FD5AFD831F487066755B9C85ADA29D7F7EB9CD2E10FCF90294B759E |
| data/editorial/m7/technical/final-reception/check_current.py（34409 B） | BA233E176F1A6F51DBD9D820CBD986A74075D5AF012173FFF629571C866F88FC |
| 同目录 write_steps.py（36566 B） | 1F7C0BEA5C849B68EA13754D44DF93FDD2696F04BC13B477DEEFAD3EFBF2EB0D |
| 同目录 test_render_witness.py（5352 B） | 463BF8C41657C0E6CC4DB1645621AE6D0104ED6AB7CD1CAB9FAAE2AA7C9F8395 |
| scripts/read_master_chapter.py | 74584FAD3FB021C6D9A66B5269AFB1CEFF3F320B0882397C1FF80B4E68EC8C47 |
| scripts/master_note_text.py | 61C9BE28A7FAF62206FCE94E6D378939F3E6C3429AE0326B95ADC5869F521AB2 |

我读了已有多组事务复审和来源差异复审的范围、未通过夹具及版本截止点。与准确提交 `b6274baa8a0c25eac04be39ba23bd4e95a2490ce` 的 adapter（BBF945CFA93544B517469EEBA6042D296BC8CD65A86C290CC9C552DFDB805049）作源码及 AST 对照，顶层仅 `watch_selection_origins` 和 `prepare_current` 有变，writer 整文件与旧提交逐字相同。前者对单 source、有序 parts 的每件及（若声明）lookup-only original 均走同一个 exporter 来源枚举与域校验，并以声明的整文件 SHA 绑定；后者仅加看两个语义脚本。它不把语法正确的来源等同于选文字节正确：exporter 另核 pointer/range、片段及组合次序摘要，reader 的主动查询另核原锚、释放锚和 original 摘要的往返绑定。来源监听不产生文学选择。

Pipeline 的本段差异位于读者注来源、指纹与母版导出；未改 en 组组合、治理合并、M6 整树回验、唯一写入口或回滚实现。实际 CLI 调用不传 prepared，故重新从实际边界取当前准备；未运行缓存正例，也没有把旧审末轮的“36 通过、1 夹具失败”改称 37 全过。本件没有逐项重跑前审事务或作断电恢复保证。实读 three-en-request 时已核其三个新 code pins 和执行入口中唯一根身份；请求随 HEAD 等边界变化须按真实当时字节绑定，早先曾见的旧 code pins 不能运行。三份 after 和合并旧 registry 前缀是根的另立检查，不冒称本轮重算。

**本轮实际测试**（Python -B unittest discover；各套退出码 0）：tests 下单独运行 test_m7_master_output.py 14/14、test_m7_chapter_presentation.py 17/17、test_m7_master_domain_witness.py 4/4，合计出口 **35/35**；final-reception 下 test_render_witness.py **7/7**。三个出口套件 SHA 依次 9C6081094628A4314AD92FC15FE996F840B794DE95D0FEDED8A3D1B2CC77BEBB、C4248ED6329535DF1413DF57436C7FACAA2C535600D95ACFEEFC3C2EB328E371、997CF8B23889CB312F445F8A1C45224751229A82D09B3AA8704ECE22763BEFA8。实跑含单来源、有序两件、后件文件或文字/组合摘要错误、原注独立绑定与漂移、静默原锚、真实组合跨章/卷末、具体章节样式及 partial 拒绝。

另做一条独立的单项内存试排，不依赖多项测试已打印 OK。由 V06–08 P `selection.json#/segment_notes/165/reader_text` 与冻结 C 对应处分，选 SU-001122-T0024，原文取准确 M6 文件的 `/segments/23/notes`，释放于 SU-001122-T0068。冻结英文 **689 UTF-8 B / D445B9EB35DD580B026FFBC76745927478AC111FC9ED61F8D7DFABFEB47B7183**，纯文与离线 HTML 各只出现一次且晚于 T68 正文；纯文、HTML、默认英文注查询均不展示完整中文原注。主动 lookup-original 从真正导出 JSONL 返回逐字一致的 **684 B / F49B9B5FB7E9FA3643105FBB794495850D0A229E8C41BB47254B1188C27610C6**。该实例的 ReadGuard 正好锁两份实际文本来源与两份语义脚本；单项预览不是注组接受。对真正 reader-notes.json（A927702F98E42323B62081ECFFD2DA999F94D7E50F2DAEC39CEA3B15B0B4A11F）直接走非预览读取，实际报“reader-note selection is still partial; preview only”。没有写正式正文、收据、母版、源码或 Git，没有启动正式事务。
