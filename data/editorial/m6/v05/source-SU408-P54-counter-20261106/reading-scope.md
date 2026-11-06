# SU408P54 局部 C：实际阅读范围

2026-11-06，真实 canonical `/root/m6_v01_counter_astra`。这是已完成范围记录，不是新的待办或接受层。判断见同域 counter-review.md；所有持久引用均相对仓库根。

## 新文学阅读与准确候选

实际完整双语对读 `SU-000408-P0032—P0074`，连续 43 段；随后另行按源序完整顺读同 43 段准确候选英语。六组为 7＋6＋9＋7＋9＋5＝43，没有跳段或抽差分替代。题名“聪明莫若帝王”／None Wiser Than an Emperor、SU408 完整 source-unit 记录、unit notes 字段及其所指完整累计说明全部读；基底全部 segment notes 只有 P40，一并完整读。候选另有 P54 新 notes，逐句全读。

源只从 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 以 paragraph_id 取 zh_critical；unit 元数据取 `source-units-8E0A7047DCB2.jsonl` 的 SU408 完整记录。source_line 不用作 JSONL 行号。已窄核这 43 个 ID、边界及实际文本 SHA 与各 critical_sha256 相符；源原件整体 hash 的核验不是 120697 段通读。

英文读取当前与指定 edb8 基底同字节的 SU408 原件。内存中按原整片 P 精确 before 回放六个 SU408 en after（T29、T42、T50、T51、T57、T64），再保留局部 P 的完整 P54 en 并仅新增 P54 notes；没有输出另一份全文。T29 不在新连续 43 段中，其完整 before/after/reason 是全 changes 阅读的一部分，未另计小说新读一段。P40 完整 en 与 notes 已核等于 M5 有效 P2；P54 原 notes 键实际缺席，非空串／null。

P54 不是原 33 条 en 差分之一。原 33 条和剩余正文不被本 C 改写；全片 520 阅读／519 非依赖结论仍归原 P 和完整 C。我实际读的 43 段含 P54 及其 42 邻段，不称新读 74、519 或 520；没有另读章间邻缝或开启下一片。

## 全文读过的当前 P/C 原件

以下三个域各四件均实际全文读过，不用摘要代读：

1. `data/editorial/m6/v05/source-SU408-P54-20261106/job-01/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。新 P 的全部理由／竞争／完整联合 after／有限检索／QA 限度均读，原 UUID `01a1aef0-5590-7680-bd41-cc20b2f13601`。
2. `data/editorial/m6/v05/read-404-411-20261106/job-01/`：同四名。原 33 条完整 before/after/reason、全部场景论证与必要准用索引均读；不是逐段重读其 520 源文。
3. `data/editorial/m6/v05/counter-404-411-20261106/job-01/`：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。根在其冻结后新增交入；完整读其全部 33 处分、全场景、旧链用途、两摘要纠偏、P54 hold 和实际范围。未读取未冻 C 稿。

第三域的原 C 为 `01a1aef0-555e-7171-bc6c-8e9312c07796`。其所新读的 404P54 focal point、405P57 和 407 计数等证据，在本报告明示作为该 C 的结论继承，不冒作本 C 的新增章阅读。未据这些摘要或引用再递归扩读命名库。

## M5 与 M1 的实际读取

M5 `data/editorial/m5/local-20261028/v05-407-414/production-notes.md` 全文读；同域 local-issues 下 producer/source-proposals.jsonl、source-proposals-p2.json、source-proposals-p3.json、counter-review/source-counter-review.md、adjudication/source-adjudication.md 五件全文读，全部有效五载体及完整 mandatory notes、理由／竞争／原未知均读。P40 的 P2 是本次连续新读实际载体；另外四个只作有效原链消费，不增新小说段数。曾截断的累计说明和 P1 输出已单独全文补读；截断部分不以阅读声明代替。

M1 准确路径及 SHA 见 input-locks.json 的文件集，导航来源是局部 P input-locks.json#/m1_bounded_pointer_lookup：

- zh-review.tsv：只取完整 SU408 行。
- M1-V05-02 的 m3-thirty-20261011、m3-local-three-20261006、r1-source-merge-30-20261003、原始四版 P/C/A：顶层来历／身份／锁及各自完整 SU408 scope record/review/adjudication。共有十二件，没有以其全文件 hash 声称重审十二完整批次。
- 三个相应 carryover batch mapping：原链身份和内容锁、SU408 scope-inheritance、changed-payload／input-delta 与共同来历字段。只核本项继承；不沿所列退役地址恢复旧树，不重开原共同历史判断。

一次读取器最初只过滤 scope_records、使其他 scope 数组也被输出且截断；随后已按 scope_records／scope_reviews／scope_adjudications 三类精准重取十二件的 SU408 完整记录，截断不计读完。无关输出不作为新覆盖或本案实质依据。

AGENTS.md、本职 translation-production.md、translation-style-guide.md、taste-profile.md 与此前本任务已全文读版本的字节哈希一致，按派工准许继承规则阅读；未读整入口或别职 backlog。四个现行直接内容锁仍列入本输入集。

## 锁与技术限度

input-locks.json 列明 41 个当前必要直接文件：12 个当前 P/C 文件、6 个 M5 域原件、16 个 M1 有界指针文件、2 个源原件、1 个 target 基底、4 个职责／风格文件。它们均已逐件实核 bytes/SHA；相应 read_scope 不等于全文件文学通读。没有复制整链正文、全表或候选章。

原 P 的 74 段 scoped QA 结果沿锁定报告有效继承，本 C 不重跑 pipeline、不读或锁其 validator/status 为自己的新直接验证输入。其五个限定阴性检索索引也只沿 P 的锁与有限声明继承，本 C 不重复搜索；因此这些七项不是本 C 的直接文件集。身份日志由原角色及根说明绑定，本 C 不冻结或改宿主日志，亦不冒称重新证明不可见身份路由。

准确变化对象只有 P54 retained-en／added-notes 联合；新 C 不产生另一 after。三全书源疑、其他 mandatory notes 和声音／披露限制不消失。支持本案交不同 A；安装 hold 仍须实际 A 裁定，不能将本职 43 段反审当成全片最终接受。

本人确认本件所列阅读已经实际完成。此处到四件冻结即停；没有正式目标、中文、源表、旧锁、收据、Git、远端或 M7 操作。

