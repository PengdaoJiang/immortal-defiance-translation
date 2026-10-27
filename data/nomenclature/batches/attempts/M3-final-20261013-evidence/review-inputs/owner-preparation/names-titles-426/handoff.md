# EY job-01 冻结交接

派单的426项承载准备及指定退休/三构式接口均已完成并冻结。完成的是表示准备，不是最终PROJECT P或accepted；实际本任务身份由宿主 `thread.started` 识别，本稿不代签收据或终裁。所有正式ID留空，局部键仅供唯一编号出口使用。

准确基底为 `m3-effective-consumer-successor-20261011-ex/job-01/build/`。candidate组合锁为 `201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182`；外层锁为 `DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773`。54个实际输入文件逐项列在 [input-locks.json](input-locks.json)，当前中文D9A4与给定基底相符。M2后继未接受；没有消费EW。

- [可读准备稿](preparation.md)：处理原则、实际冲突、退休最小表示、用法覆盖边界及426项紧凑索引。
- [owner-carriers.jsonl](owner-carriers.jsonl)：426项实际字段、逐项已知/待最终P确认、精确P/A/源锚和用法回指。
- [entities.preparation.tsv](entities.preparation.tsv) / [terms.preparation.tsv](terms.preparation.tsv)：270/156行现行表头的局部承载稿；标准ID空、status provisional，需结合 [local-row-map.tsv](local-row-map.tsv) 消费，不能直接安装。
- [field-dispositions.tsv](field-dispositions.tsv)、[field-conflicts.jsonl](field-conflicts.jsonl)：418项英语原值，8项字段保留；拼音83项确切引用、343项留空；类别4项保留，非空类别亦为最终P确认的表示提议。
- [owner-reuse-suggestions.jsonl](owner-reuse-suggestions.jsonl)：4个同形owner接口，未靠同形自动合并。
- [conditional-constructions.jsonl](conditional-constructions.jsonl)：NOM30/322/1996完整既裁构式，未另选无条件词头。
- [retired-ENT-0348.proposal.json](retired-ENT-0348.proposal.json)：仅提出first_source_unit/notes两字段替代表示，历史SU899、夜无忧原形和NOM514/ENT0199去向完整保留；该表示替代本身待最终P确认。
- [evidence/items.jsonl](evidence/items.jsonl) 与其同目录证据：426项完整原载荷，674实际用法材料记录、3共享用法容器、114局部后继载荷、12精确接口操作及478个当前源锚记录。typed实际用法关联48项，不冒称426项新做逐跨度复审。
- [verification.json](verification.json)：生成者自检通过；673实际用法段的D9A4散列/跨度一致。未冒充独立审核或正式全管线QA。

英语单字段交回限 NOM1913、2469、2692、3034、3029（当前表与有效链优先级）、2869（纯数字与有条件No.）、1996、2732（条件构式）。其余内容继续承接，不因这些局部接口冻结全部内容。NOM3178遵十四接口A只应用命名片段；旧“秦九言”预览未整行回装。37新增的三处首锚修正及两项NAME后继按EU限定范围承接，未把EU整体转成accepted。

冻结锁见 [output-locks.json](output-locks.json)。锁存在后 `prepare_carriers.py` 只校验输入输出，零写入；`verify_preparation.py` 只重核且对照冻结报告。若要复现，应在另一获授权的工作目录复制4个脚本（inspect_scope.py、prepare_carriers.py、verify_preparation.py、finalize_preparation.py），依次运行后3个；不可在已交审/冻结的本目录删锁再覆盖。脚本只整理局部提案，不修改标准管线或冒充正式验证。

没有未完成的本job生产步骤；保留字段已给精确材料与处分，交最终P确认。M2/M3接受、正式编号、安装和独立检查均不由本稿宣称完成。
