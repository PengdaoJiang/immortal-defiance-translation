# M6 TR-V02：SU-000087-P0027 独立局部 P 返修

本次新 P 的真实 canonical task_id 是 `/root/integrate_optimized_mainline/revise_v02_087_p27`。父任务 `/root/integrate_optimized_mainline` 是唯一正式组合、ID、安装、收据及 Git 出口。本任务不是原 P `01a1af58-c01f-7991-960f-f2e20247dc6e`，未联系或唤醒旧 CLI，也不代原 P 重新签字。原 C 为 `01a1af76-24cd-7401-a40a-b26b2cd05289`。当前准确基底为 Git `2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`。

## 判断与准确改动

已完整消费原 C 对 87P27 的具体意见，并直接读取生成中文、当前完整 en 和前后场景，意见与实际证据一致。中文第三句为“但既然踏上了修仙之路，若要想安全的走下去，只有让自己变得强大”。踏上、继续走和使自己强大的主体都是王林。原英语的 `having set foot` 是完成分词短语，后接的主句主语却是 `the only way`，因此形成悬垂；读者可从上下文猜回王林并不使该语法关系正确。

我选择把第三句开头的 `But having set foot` 改成 `But now that he had set foot`。有限从句显式给出 `he`，承接 P26 的王林；`now that` 表示“既然”的既定前提，并非新增人物此刻才入道的事件；`had set foot` 保此前踏上修仙路的时序。`the only way to walk it safely was to make himself strong` 保安全继续的条件与自强结论，仍是人物的内心判断，不变成旁白保证或替屠戮辩护。另一个可成立的句法是把主句改成 `he could walk it safely only by making himself strong`，但它改动更多，没有必要。采用原 C 提议的有限从句是本人的独立新 P 确认，不是把 C 的建议自动当作已经批准或安装。

完整准确 after 如下，且与 changes.json 唯一记录逐字相同：

The more he encountered the cultivation world, the more he felt danger all around him. One careless moment could cost him his life. But now that he had set foot on the path to immortality, the only way to walk it safely was to make himself strong.

前两句和第三句 `set foot` 之后的文字逐字不变。源段开头仍实际作“于是接触”；本次仅修第三句关系，不借此猜校中文、不重写继承的前两句。P27 原本没有 segment.notes，仍不新增。完整 before 从当前 pinned unit 的实际字符串取得，未据摘要重建。

## 实际阅读与继承边界

- 全文读当前 AGENTS、P 锁所指 translation-production、style-guide 和 taste-profile。后三件字节仍等于原 P 锁；当前 AGENTS 是 2026-11-09 的操作规则后继，字节与旧 P 的历史锁不同，不篡改旧锁。
- 全文读原 P producer-reading、原 C counter-review、reading-scope、input-locks、output-locks，以及原 P output-locks。原 P changes 完整读 /changes/4（87P2）与 /changes/18（92P8），另读 /changes/0（85P6）作为原格式示例，不对该示例作新文学签认；全31项作无碰撞及 before 的机械核对；原 P input-locks 只消费本次所需元数据与选择器。没有宣称重读全部417段或原78项完整依赖链。
- 直接完整中英对读 87P20—31，覆盖吞主后的退离、林外反思、自保求强、珠子材料之念以及紧接的袭击。P22/P24/P25的退离已完成，P27的思考仍在P29遭袭之前。又读87P1—6以守住P25注中“escape”只为夺简避死的限制，另读87P39/P50、89P11/P31和92P8。共23个源段落的完整 zh_critical、相应当前完整 en 与已有 notes；87P2、92P8还读原 P 的完整候选 after，不把当前未安装 before 当后继。
- 源仅取两件既存 data/source/history critical JSONL，以稳定ID经现有 scoped_source.read 和明确 Snapshot commit 有界读取；source_line=3727 是原记录元数据，绝非JSONL物理行。访问取得SU87/89/92三个单元字节范围，不把额外取到的记录说成文学阅读，不冷重建或重验全书。永久输入仅记录原领域 path、bytes、SHA、Git身份及选择器。
- 全文读86—92累计production-notes，继承原作者实际负责86/87/88/89/90/92而非91的责任，以及87P25与89P11的有限联合译注。未递归重建其旧命名链。本次无新命名、声源或条件冲突，只有局部句法差异。

## 不变部分和未决限制

原31项 candidate after 仅引用 `data/editorial/m6/v02/read-085-092-20261106/job-01/changes.json` 的 `/changes`（原P身份和准确字节见 input-locks），不复制整表、不重签，也不暗中撤销任何一项。新 P27 原不在该31项中，故新增记录与旧改动不相交。八件当前unit与原P的Git edb8cca217b424e02b647f79716cbddfaba9e7fc基底字节相同；这只是机械身份核验，不授新文学接受。

四条完整 segment.notes 已实际读并原样保留：87P25的否定缺失／错置不能唯一恢复；87P39的三个师兄与P50二男一女不能强行拉齐；89P11的“城隍”不作已校字或城隍神；89P31完整保本处及P33玄孙、P34孙儿、88P1太爷爷的代际张力。没有只保注首句或据流畅英文消除源疑。

92P8原P的 cinnabar field／the field 候选及原C对该新用法的支持仍保持其实际身份和效力，不恢复更早丹田hold，也不把旧三窍A说成已批准92新句。本任务不重判AP-01或替整片A签字。全书三处源疑与mandatory notes沿既准范围继承；我只读现存三项源疑记录以守住限制，未重审那些远处正文。记录中的历史状态字串不用于推翻已生效M5后继，也不被改写成中文已修。

## 窄核与交接

已核原P四件、原C输出锁三件的准确身份，八基底与旧31条before及新before的对应、新段critical hash、唯一指针、完整段ID和源ID。在内存仅置换 /segments/26/en 并回置比较，其他所有字段、标题、注释及缺键均不变。没有跑全库QA/tests、重建源、正式安装检查或阶段冻结；继承有效旧检查，不把散列核对当文学判断。

本次只在本领域目录写 producer-revision.md、changes.json、input-locks.json、output-locks.json。前三件须从准确领域路径全文回读确认后才首次冻结；output-locks不自锁，其自身bytes/SHA另报。后续仍由另一个真实身份的C和整片A审理，未预填其身份或结论。本返修不是接受、正式安装或M6完成。

未修改旧锁、正式unit、中文源、receipt、状态、continuation、Git index/ref/commit/push；无外部上传、派生、互投、M7或效率研究。GitHub至少数小时量级汇总、Drive原频率均由父任务统一处理，本任务没有改变保存频率。
