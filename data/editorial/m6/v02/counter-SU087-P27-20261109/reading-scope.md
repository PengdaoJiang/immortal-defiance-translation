# SU87P27 独立 C：实际阅读范围

作者：`/root/integrate_optimized_mainline/review_v02_087_revision`。新 P：`/root/integrate_optimized_mainline/revise_v02_087_p27`。身份来自本任务的真实 canonical NEW_TASK，不使用原 P/C 身份，也没有冒充 A。正式出口是 `/root/integrate_optimized_mainline`。

## 实际文学阅读

- **新 P 四件全部全文读**：producer-revision.md、changes.json、input-locks.json、output-locks.json。准确派工字节全部相符，包含完整 before/after、producer reasoning、读域、限制和冻结声明。旧 C 的建议没有代替本次阅读。
- **当前合同全部全文读**：AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md。当前仓库没有 `.agents/skills` 或 tracked `.agents` 文件；没有假称消费不存在的仓库 skill。当前 AGENTS 是旧 P 以后操作后继，另三件仍等于旧锁，不篡改历史身份。
- **本次直接中英对读18段**：SU-000087-P0001—P0006、P0020—P0031。每个选择段的完整 zh_critical、完整当前 en、ID/hash/patch字段均显示并读；P25完整 segment.notes 同读。P2另读原 P `/changes/4` 的完整记录及候选 after，明知 current before 尚未安装该候选，不拿旧能量词冒充本片候选。P1—6只服务于P25注内 escape 的限制，不授新整章接受。
- **另轮连续英语回读12段**：SU87P20—31，仅在内存把P27置成新 P 的完整 after，按原次序读全部英语及P25整注。没有声称对417段做第二轮顺读。
- **额外完整读的 notes**：87P39、89P11、89P31，均读到末尾。连同P25，共四条既有 segment.notes；89P31注中的P31/P33玄孙、P34孙儿及88P1太爷爷全部保留。此三条属于完整注文本阅读及不变核验，不是额外正文中英阅读，故不计入18段。
- SU87完整题名／unit metadata与对应source-unit记录已读。没有改题或unit.notes；不把这一小窗说成57段全读。

## 继承原件的实际阅读

- 原 P `data/editorial/m6/v02/read-085-092-20261106/job-01/producer-reading.md` 和 output-locks.json 全文；changes.json只完整读 `/changes/4`，全部31条作机械 before／指针／映射检查，未文学重签其余30条。
- 原 P input-locks.json读取所有顶层元数据及reference_groups，并显示读取 rules、production-contract、style、taste、baseline-87、baseline-89、source-paragraphs、source-units、prior-production-86-92 这9项完整descriptor。八baseline descriptors均用于机械核锁；总计78项的原表未全读，不逐级递归验证。
- 原 C `data/editorial/m6/v02/counter-085-092-20261106/job-01/` 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json四件全文。包括87P27具体异议和建议、31项旧处分、385保留支持与一个返修、完整notes/命名和源疑边界。读到原 C 的全片结论不等于本人再次完成全片阅读。
- `data/editorial/m5/local-20261028/v02-086-092/production-notes.md` 累计v1—v6全文，保实际作者只负责86/87/88/89/90/92而非91的边界；P25联合正文与注的继承不等于本C重审其旧P/C/A全文。
- `data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/local-source-issues.json` 三记录全文，只守源疑及mandatory notes限制；未读那些远处正文、未重开上游。
- 关于92P8，本次只读上述原 P/C报告与新P的保留说明；没有读该段源文／候选记录，也没有新签AP-01。本次没有改变其有效责任和待整片A的用途处分。

## 真实读取路径与窄核

当前明确 Git 是 `2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`。规则、原P/C报告和锁、相关历史原件及英文段实际从本 checkout 的同路径领域原件读取，并与该显式 Snapshot 的Git blob字节相等核验。新P四件是已冻结但未安装的新领域原件，只按自身输出锁和派工bytes/SHA核验，不声称已经入Git；没有读旧edb8对象、恢复旧工作树或全局hash搜索，不声称旧对象在本机可达或不可达。历史原件仍保历史root、旧读取地址和旧身份，本C另记当前真实消费方式，不重写它们。

源用现有 `scripts/optimized_translation/scoped_source.read` 加明确 `Snapshot(commit)`，消费派工已认证索引，仅获取SU87的unit及paragraphs字节范围，共38669源字节。索引是临时定位助手，不进入持久依赖。永久引用仍是两件真实data/source/history原件的路径、Git blob、bytes、SHA及稳定ID选择器。读器核对应源基础和范围hash及paragraph critical/diplomatic hash；未为本任务重扫全书计算源文件hash。读取整个SU87范围是访问粒度，只有上述18段被显示并作文学阅读；source_line=3727从未作为物理行选择器。

新P四件、原P输出锁三件、原C输出锁三件均准确核锁。新P锁列的17个非源输入机械核 bytes/SHA与HEAD；不据此冒称每个整文件都被文学阅读。八当前unit与原P冻结baseline描述的bytes/SHA一致；原31条before、唯一指针和映射有效，新P27不冲突。新before等于当前pointer；after恰好只有一个短语替换；在内存改后回置，完整unit与原值相等。四注、标题、其他字段与缺键保持，P27无notes键仍无。完整417段数只是八文件结构计数，不是本C阅读数。

以上是范围、锁与差分检查；未跑全库QA/tests、source重建、cold准入、正式安装或阶段freeze。未读整份continuation或其他backlog；未读现成英译或平台目录，未外部研究。没有派生助手、联系旧CLI、互投、Git写入/提交/推送或上传。

## 交付与限制

本 C 给出的新文学意见只有：支持准确P27 after，原C的具体异议在该候选中得到解决，无新增必修或本地hold。旧31项及385保留支持属于原角色；下一整片A仍须完整消费有效P/C链、显式处置局部后继及417段范围。本C不替它签字，不把无新异议改写成正式accepted。

最终 counter-review.md、reading-scope.md、input-locks.json 须逐件全文回读后才首次output-locks；output-locks生成后亦全文回读并另报自身bytes/SHA。仅四件置于本次领域目录，不制造候选整章或整个责任链镜像。
