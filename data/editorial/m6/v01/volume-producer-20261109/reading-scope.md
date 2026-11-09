# 本次整卷 P 实读范围

实际作者：`/root/integrate_optimized_mainline/produce_v01_volume_synthesis`。本件仅登记本人的阅读。固定Git `40344d19baf525e2102fa1f4442796ac7f5e5e92`，当前56 unit的工作树字节与该commit相同；不追后来的HEAD，不重新开启未变旧链。

## 1. 新英语完整覆盖

SU1—56从各T0001到本单元末段，合计1951段全部依序连续显示并阅读。实际显示批次是1—3、4—8、9—13、14—18、19—23、24—28、29—33、34—38、39—43、44—48、49—53、54—56。39—43一次显示在41T15处被工具截掉短片，随后单独完整补读该段，不把截断当读完。所有其他批次均实际读到末段。

56章段数依次为：

1—14：100、40、46、36、37、26、34、30、28、29、30、38、34、33。

15—28：27、28、32、29、34、32、33、31、35、39、33、33、33、33。

29—42：33、34、34、37、39、36、30、32、32、30、36、32、34、36。

43—56：39、14、19、35、36、32、41、39、41、43、26、33、60、25。

每份完整chapter_title_en和unit notes均随正文读。1951个segment中只有1T76带notes，其完整值为：The critical text reads 修仙体制. The surrounding one-in-ten-thousand comparison is rendered as aptitude/constitution, without editing the Chinese or claiming a new source correction. 其余1950个段注键缺省，不混作空字符串或null，不新增。56个中文题头另经scoped reader完整显示，按序与全部英题逐一对照；52空题及55范围题分别保留。

新候选产生后，另完整连续读SU55全部60段after组合、54T31—33及56T1—8，共71段英语；11个完整改后段亦在changes中读。余下目标完全未变，依本次此前整卷英语新读承接。没有宣称生成after后又重新全读1951段。

## 2. 本人新中文范围，卷内166段

按稳定paragraph_id取zh_critical；source_line只作来源锚，绝非JSONL物理行号。

- SU1：P1、P6、P94—100，共9段，家内小名与离乡亲情。
- SU7：P18—24，共7段，父母安慰、留书与求仙决定。
- SU25：P19—22，共4段，冷静回顾与仍断不了亲情。
- SU30：P14—28，共15段，冬景木工记忆、王浩来访与亲近限度。
- SU37：P17—21，共5段，欲望、断尘概念与修为困难。
- SU41：P24—30，共7段，周姓女子与王林对亲情的不同表述。
- SU43：P1—10，共10段，蜈蚣经验、父亲旧病、取毒动机。
- SU52：P17—33，共17段，药物问答、师者动机与第一次亲手杀人。
- SU54：P13—23，共11段，巨峰下压与破阵，排除旧A剑推进误记。
- SU55：P1—60，全60段，分流、告别、归家和小名全部实际用例。另完整读本unit源记录。
- SU56：P5—25，共21段，再别、洞府、四年跳跃和徐姓女子三人到来。

卷外只读SU57P1—5五段完整中文及T1—5完整英语，另读57题和完整unit notes。用于56问句→57回答及猎兽开端；不读审57其余正文、不批准V02。首卷前界N/A。

reader为已读实现的scoped_source.read(Snapshot(R,固定commit,index,indexSHA),index,indexSHA,unit_ids)。外部索引539241B，SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。全部56题需要对应source-unit记录，机械取数涉及56+接口unit完整段区间，但英语1951新读、中文166+5新读、旧双语1951继承三项严格区分。未全扫描原书、重建source或做新的admission。

## 3. 旧判与领域原件阅读

六安装说明及六最终A的adjudication.md、reading-scope.md、output-locks.json均全文实读；各output根指定子件的准确SHA/bytes已核。首次合并显示截断的第一片A后部已独取补齐，不称其未读。旧A完整input锁只按必要导航选择使用，不声称六套input与全部上游P/C都再次全文新读。

实际阅读M5 volume-producer-reference-correction.md与volume-producer-dossier.md全文，保真实旧48章/新8章作者；SU055最终原production-notes全文。其余旧生产notes、命名及文化全量用途，按六有效片A所明示的完整链继承，不将旧角色的读数冒作本人新读。当前unit notes完整字符串本轮都已读，它们指向的每个历史附件并非都新读。

为新小名问题实际读：当前WANGLIN P item_records/1全部字段分次显示；其中exact_current_projection完整值单独显示补齐，先前合并输出的截断不作覆盖。另读其顶层actual_producer_confirmation，而非整包历史metadata。当前C item_reviews/1、A item_adjudications/1完整；A item0也作本名上下文显示读取，不作全项新审。原handoff物理第2条只读完整/full_inherited_P_line、/frozen_FS_selection_payload及列明的当前责任说明，不称整条大载荷或整个用途库已读。旧M3-wanglin-20261007-complete/adjudication.md全文用以辨历史条件与后来继承，不把旧rework状态覆盖当前有效接受。aliases.tsv的ALIAS-0001、entities.tsv的ENT-0001完整行已读。当前MATERIALS A item2/4/5完整读，原药物P用途则继承片A有效读判。

根AGENTS、translation-production、codex-governance、governance schema、style guide、taste profile及style-freeze全文新读。work-package仅TR-V01有效记录；volume plan表头/第一卷行；metadata的V01-T0011作为卷题接口，显示也含其他metadata但不对它们作新接受。三个source/subject reader实现按锁中范围读，当前执行字节与固定commit核同。

源、人称、词义核读与整卷实际文学判断见producer-reading.md。四处旧A概括错误是本人核实后排除，不重写旧报告；11处目标字段变更是本人的新提案，不借旧A签名。

## 4. 输出与技术边界

input-locks列56固定目标、六安装/A根、必要规则和本次选读原件、具体中文选区、源index及唯一候选subject；hash锁住容器身份，不自动声称全文阅读。完整subject由现有novel_pipeline.translation_work_package_subject_sha256计算，scope明确含TR-V01、volume_id V01及56有序source_unit_ids，不拿只含status的登记行代替范围。

当前已安装subject和加11after后的候选subject分别保留，不把二者混成同一个“已接受整卷”。候选只在内存组合，无整卷正文镜像。无全书QA、cold、源重建、正式unit/notes/status/receipt/continuation/Git/Drive写入。本人首次output锁之前将完整回读本域四件；冻结完成事实由output-locks确认，不在此提前自证。父线程唯一正式出口，独立整卷C/A未由本人代行。
