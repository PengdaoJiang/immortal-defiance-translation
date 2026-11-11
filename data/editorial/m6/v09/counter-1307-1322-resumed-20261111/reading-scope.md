# 独立 C 实际读域与版本

task_id：/root/resume_m6_and_backup/review_v09_1307_1322
role：counter-reviewer
scope：V09 SU1307–1322，16 单元、856 段
producer_task_id：/root/resume_m6_and_backup/produce_v09_1307_1322
dispatch_git_revision：bc6fd8832e8326136898a68551c99d0d5afc7243
base_git_revision：468cab3524f718087e69ae2d25fa25551a2ae2cb

## 本人的两轮全读

第一轮逐单元完整读生成 critical 中文、对应准确候选英语、16 个中英题名、16 个完整 unit.notes 字符串、全部 13 个完整 segment.notes，核辨其余 843 个段落 notes 为缺键而非空串。每单元段数依序为 55、50、53、65、50、55、57、55、57、51、55、46、45、45、62、55。所有段落一一覆盖，没有以命名命中、差异数或旧作者读数代替本人的856段。

候选从上述 base 的16目标文件在内存中应用已锁P changes.json 九条准确 before/after，余847段原字不变；未保存整段镜像或完整候选英文副本。目标base身份与候选身份分列，不能把候选哈希覆写base证据。P根及其三个完整子件均由本人完整阅读，根三子锁已核同。只对准确P对象给C，不改P文件、candidate或after。

第二轮与中英逐段比较分开，独立连续读全部856段最终英语和各题，检查篇章声音、指代、转场、动作次序、引号延续、知识层次与不该被消解的源矛盾。不是只在第一轮末尾再扫九处改词，也没有继承P的连续读数。

两次工具输出曾截断，均当场补足：第一轮1307/1308合并输出后重读1307P52–55及1308P1–9；第二轮1307–1310合并输出后重读1308P33–50及1309P1–20。补读以完整段为单位，未把截断结果冒记完成。其余单元分段或逐章输出读完。

## 全部 notes 与键状态

input-locks.json 的 reading_units 明列每单元完整 unit.notes、每一个已存在段注的完整原文、段ID、注键存在状态、缺键数与空串数。无正文改动涉及任何注；13段注均为存在且非空，843缺键保持缺键，空串0。逐单元非空段注数为1、2、1、1、1、1、1、3、0、0、0、1、0、0、0、1。本C的概述不替代这些整注与被锁目标原件。

16个unit.notes的实际值引用五份制作原件；本人还完整读完这五件：v09-1307-1314 下 production-notes.md、production-resumption-notes.md、production-SU1314.md，以及 v09-1315-1322 下 production-notes.md、production-resumption-20261030.md。它们说明原作者及恢复者各自真实责任，不能拿恢复者名义重签旧作者自核。

另本人完整读五份当前有效局部A：1308-cries-after-A.md、1310-orchid-loulan-A.md、1314-four-realms-P2-A.md、pun-A.md、negation-A.md；对应本批实际全段、完整注、邻接均已包含于全读。旧P/C未变部分继承原真实任务的判断、代价和限制，不重新宣称逐件全链亲读。原A中“当时复算全源”是原作者历史记录，不是本C本次行为或授权。

## source-aware 取读与接口

使用既有 scripts/optimized_translation/scoped_source.py 的 read 路由，只以认证索引、source guards 的 Git blob 身份及需要的源单元选区读取源。索引 ../pinned-source-index-v2.json，539241 B，SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。源容器SHA来自认证索引的既有身份，不是本次全文读取／重hash。未通过 Snapshot 默认全文方式取任何source container。

选区包含1306–1323的单位记录和段落range，唯一选区字节679340；这是唯一range总量，不伪称含重复与补读的总I/O。文学实读严格限16目标单元856段及接口20段。完整选区中其余接口源段未作为本人文学完成计数。

接口只读1306P45–54和1323P1–10双语、两题与完整unit.notes字符串。两接口unit.notes引用的整份制作文件未新读，不能误算为目标五份制作原件之外的完整文档阅读。1323不在目标M6接受范围。1306/1323两个完整目标文件身份只作版本绑定，不代表本人读了两整章。

## 必要准边：实际选择，非整包重审

- AGENTS 的有效规则、continuation当前执行入口／唯一写入及暂停边界、1291–1306最近安装承接、完整taste-profile与translation-style-guide已读。continuation历史不是全量文学读域；初次定位输出有截断，不作全史读完声明。
- 当前PLACES P：通过既有read_judgment_view按reading header明确的Git原件展开。实际亲读 /70、/71、/128、/129、/199 的选择、owner、所需命名理由与适用原P操作；/129还读其完整备选与有效链说明。没有读全包全部actual_uses／全部附件或递归重演旧历史。
- 当前PLACES A：亲读状态、准确P/C绑定及当前继承界，完整item_adjudications /70、/71、/128、/129、/199；未称读整份305580 B。原W producer.md L388–405及最终adjudication.md L24–45亲读；后者含A01、A02与A03开头，不是全部A03。
- 当前ORG P：亲读 /37、/91、/92 的item、selection、owner与当前命名形；完整当前A的三个对应条目及当前接受绑定。另读原item-opinions.tsv L39/L93/L94、producer-inherited.md L95/L96/L271。L73曾随定位读到River Clan历史说明，仅作为实际读过的一行，不以其旧“未注册”说法覆盖继承有效后继。
- 当前CULTURE P：完整读 /55；只读该项不是全2525413 B。另亲读P-BZ-producer.md L82和P-BZ-use-decisions.md L164/L288/L290/L396，核香火、神／魂、力量主语与Dao art界。旧外源英文及研究声明只沿有效链继承，本次没有外访或另取译本。
- 三个P reading header／原件身份及所读当前A／上述原文的精确锁列在input-locks；全容器身份与实际文学读域分开。reader证明表示一致不等于本人读全容器，也不等于本C重签M3。

## 写入与首冻边界

本任务只新写授权C目录四件。counter-review.md、reading-scope.md和input-locks.json先完成，再由本人逐件完整读回后才生成output-locks.json。根只锁本人读过的准确三个子件，不在读回前预签；根生成后仍亲读其完整内容才报告首冻。没有运行optional checker、prepare、工程测试、正式QA、source rebuild或全源hash；没有改正文、旧锁、代码、Git、台账、远端、native或cold。

技术source默认全文读取防回退候选尚未技术C接受的状态按分派保留；此文学C没有测试或接受它。独立文学意见不代下一A，不算正式安装。完成本批后交回唯一写入者，不启动M7。
