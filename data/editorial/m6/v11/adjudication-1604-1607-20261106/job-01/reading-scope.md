# TR-V11 SU1604—1607：A 实际阅读范围

实际最终 A：`01a1aefe-6cf7-7740-a495-edde0dc74ab2`；来源为本job宿主stdout首thread.started。P `01a1aeda-b363-7f93-97ad-e209aef3fcce`、C `01a1aeea-0991-7fb0-8669-1542356dafea`，均另核首事件，三个身份不同。2026-11-06，Asia/Shanghai。

## 完整正文

|单元|双语全区间|段数|完整段注／缺notes键|
|---|---|---:|---:|
|SU-001604|P0001—P0043|43|1／42|
|SU-001605|P0001—P0061|61|5／56|
|SU-001606|P0001—P0060|60|3／57|
|SU-001607|P0001—P0054|54|3／51|

合计218段逐段中英完整阅读，四个完整source-unit记录和中英题名、四条unit notes引用及其四份M5 production全文、12条segment notes全文。源只取指定history的zh_critical，paragraph_id选择而非source_line作文件行号。全部218实际patch_ids=[]，单段hash逐项核验；不以unit空数组推定。

准确候选为指定edb8cca217b424e02b647f79716cbddfaba9e7fc四目标原字节叠P changes两条完整after；P5／P7读的是改后全文。完成全双语后，另从1604题首顺序读到1607末声的全部候选英语，分104段、114段两个连续显示批次，包含题／unit notes引用／全部整段注，无跳段、无以diff代读。没有把四章候选另存文件。

左邻SU1603 P67—72六段完整双语，只作接口，未计218、未批准邻章，也未消费其unit note所指整章任务。右邻未读；未打开1690—1703单元正文。

## 本轮锁链与必要旧原件

M6 P目录 `data/editorial/m6/v11/read-1604-1607-20261106/job-01/` 的 producer-reading.md、changes.json、input-locks.json、output-locks.json全部全文。M6 C目录 `data/editorial/m6/v11/counter-1604-1607-20261106/job-01/` 的counter-review.md、reading-scope.md、input-locks.json、output-locks.json全部全文。首次合批输出被总额度截断的P input、changes／output、C counter／reading已各单独全文补读；不以截断充全文。

规范：根AGENTS.md全文，production／style／taste全文。规范合批被截的production M6及后半、style开头另定点补齐。同版本不再次全文读。当前授权取派单摘录，没有打开整continuation或其他角色待办。

原件选择复用P input-locks.json准确 `/inputs` 表，本A实际读量如下，零基索引和reader亦在本job input-locks：

- 9／11／13／15：M5四production全文。
- 16—39：全部指定局部P、C、A、carrier全文，包含P31原拒件及P2/C2/A2后继。1606 A按前150行／其余行连续两段读；三名A按前125行／其余行连续两段读；其余各件完整显示，没有漏中间节。嵌入旧准根和研究限制随正文读，但不将其原作者的新访／旧读转署本人。
- 40—43：四份保留研究原件全文，含各URL、访问日与未访限度，无本人新外访。
- 4：卷producer dossier第1—2节责任、范围和三作者；提取另显示第3节开头的读取声明，未接着读取该节其余内容，不宣完整卷dossier阅读。
- 5：original-spirit successor前75行，涵责任、前驱继承、原作者读责、六行变化表、当前根及TERM-0157纠错、original／primal与spirit限度；最后显示下一节标题。只消费本片元神根与责任边，不读其余旧P42／1703摘文或manifest、不恢复旧stale。

没有递归读取所有历史M3、旧build树、全卷或全史；旧有效结论依本次完整读取的领域原件和实际适用范围承继。旧局部A原身份不迁移到本A。

## 窄核与判断分界

45项明确目录输入按直接域路径或显式Git revision:path核bytes/SHA，全部匹配；P/C各四件按冻结manifest和派单锁核同。源文件全字节用于身份，逐行机械扫描只为定位224段，不冒全书文学阅读。

218＋6实际zh_critical hash、空patch、四unit记录／四组段记录身份、有序源／目标ID、非空en、源锁绑定均窄核。四基底的UTF-8 JSON ensure_ascii=false、indent=2、末LF可精确复现；叠两改后的身份与P/C锁一致。非en全等、12整注全串及206缺键全保、十现行联合全串匹配、旧P31不匹配。没有失败写入，没有全库QA、源重建、native安装或freeze-stage；这些窄核不代文学终裁。

本A的独立新增判断、对P/C所有结论及竞争的处置、各实际场景的适用和残余限制在adjudication.md。结论为接受准确局部候选，无新增hold；未宣整卷／全M6批准。四指定输出经本人回读确认再锁，主任务唯一正式接收和安装。交根后停止。
