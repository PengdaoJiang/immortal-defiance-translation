# TR-V11 SU1604—1607：C 实际阅读范围

实际 C task_id：`01a1aeea-0991-7fb0-8669-1542356dafea`，取自本 job 宿主 `stdout.jsonl` 的 `thread.started.thread_id`。2026-11-06（Asia/Shanghai）。P为`01a1aeda-b363-7f93-97ad-e209aef3fcce`；本C没有代任A。

## 正文和附注

| 单元 | 实际完整双语区间 | 段数 | 题名 | segment notes / 缺键 |
|---|---|---:|---|---:|
| SU-001604 | P0001—P0043 | 43 | 完整中英题 | 1 / 42 |
| SU-001605 | P0001—P0061 | 61 | 完整中英题 | 5 / 56 |
| SU-001606 | P0001—P0060 | 60 | 完整中英题 | 3 / 57 |
| SU-001607 | P0001—P0054 | 54 | 完整中英题 | 3 / 51 |

合计218段，四题、四条unit notes及其完整M5 production原件、12条完整segment notes、206处无notes键。没有用diff、检索命中或程序加载冒全文文学阅读。

先以四个source-unit实际记录定位题名、章号1614—1617、段数及unit critical；逐段由paragraph_id选择paragraph原件的zh_critical，完整对照准确候选英语。source_line仅作记录元数据，从未用作JSONL行号。218段实际patch_ids均[]，并非由unit空数组推定。源整体critical身份沿授权B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；没有重生全语料。

完成双语阅读后，另从1604题名/首段连续顺读至1607末声，包含所有题名、unit notes引用及12条整注。英语读取分前104段、后114段两个连续显示批次；顺序未跳段。第一次读中英、第二次读完整候选英语均已实际完成。P5/P7采用after，非旧base；不是以读过P解释替代读英语。

左邻仅SU1603 P0067—P0072六个完整双语段，单列接口、不计218、不授邻章或前卷批准。目标取同一指定Git修订的SU-001603原字节，中文取同一history按ID。未读SU1608，也没有为本次任务打开1690—1703的单元正文。

## 有效锁链及规范实读

P领域目录 `data/editorial/m6/v11/read-1604-1607-20261106/job-01/` 四件 producer-reading.md、changes.json、input-locks.json、output-locks.json均全文读。首次大输出中被截去的input前部与changes已另取完整段补齐；没有把截断当全文。

规范实际全文：根AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md。当前状态/暂停边界取本派单，不打开整continuation入口、其他角色backlog或历史流水。没有适用技能被调用。

M5领域 `data/editorial/m5/local-20261031/v11-1604-1611/`：
四份production-SU-001604.md至1607全文；local-surfaces-01/02/03/04及local-names-01中本案全部P、C、A全文；全部相应carrier全文；P31另完整读producer-successor/P31-P2.md、P31-P2-carrier.jsonl、1605-P31-C2.md、1605-P31-A2.md。实际旧P31拒件与现行后继都读，没有回用拒件。1604 A首次输出中截去的§3—5.1已定点完整补齐；1606 A、三名A按连续完整章节分两次显示，无遗漏。具体原件定位沿本C input-locks所引用P目录/inputs的明确索引，不另造展开镜像。

四份必要研究原件均全文读，位于data/research/m5/local-20261031/：1604-P40-P-sources.md、1606-P41-P-sources.md、1607-local-names-P-sources.md、1607-P34-P-sources.md。其中URL/访问日期是原角色的接触记录；本C没有新外访或将其转署为本人研究。嵌在局部P/C/A中的旧命名证据及限制随全文读；没有递归打开所有历史M3包、旧build或全史，也不声称新完成那些外部研究。

卷原件实际取 `data/editorial/m5/local-20261102/v11-1780-1784/`：volume-producer-dossier.md只读§1—2责任/作者/范围；volume-producer-original-spirit-successor.md读取时显示并读到完整文本（包括范围外摘文），本次只消费适用责任及original spirit根，不打开其范围外单元、manifest或重审六稿。旧stale是历史状态，不作新hold。真实旧作者和判断责任保持原件身份。

## 窄机械核验与未做范围

本C独立解析P明确45项输入，常规域原件按精确路径取字节；标有git_commit的五个目标文件均以git show明确修订:path取字节，不依当前工作树、不检出旧树。45项大小/hash全部匹配，并在交付起草前复核无漂移。大JSONL只机械扫描索引来选224段；这不等全书文学阅读。

四份基底可由UTF-8、ensure_ascii=false、indent=2、末LF精确复现；只叠P两条完整en替换后，四份候选身份与P锁一致。源顺序/覆盖、四题绑定、原始选段记录身份、单段critical hash、空patch和全部注态已窄核。十个现行联合全串匹配；旧P31独立验证不匹配。计量/检查均只读内存，不输出新正文副本。

一条窄验证命令因括号语法错误未执行，纠正后成功；没有失败写入或未明后台会话。未运行全库QA、native安装、freeze-stage、Git写入、收据/表变更、远端/M7/效率研究，没有派生helper或互投。

全书三源疑及mandatory注的原限制继承；本次没有去各外部锚点新验，也不宣解决。未改有效上游不重新署审。本C支持准确候选但不最终接受；完整新判断、代价和逐项处置见counter-review.md。本人确认本件及其准确身份随output-locks.json冻结，止于本份C交付。

