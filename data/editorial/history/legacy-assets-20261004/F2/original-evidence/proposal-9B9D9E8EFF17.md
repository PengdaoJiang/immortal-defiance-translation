# F组旧英语资产去冗余提案

状态：P草案，尚未独立审查或接受。未写入receipt；真实task_id由宿主依据本次thread.started记录。

## 输入与锁定

本次只读快照根目录 build/cli-construction/legacy-assets-20261004-inputs 中F组四路径。正式表与20260828候选表两两同字节，按两份独立内容全表处理：

- data/nomenclature/english-precedents.tsv 与 build/staging/m2-repair-20260828-candidate/nomenclature/english-precedents.tsv：1,711行，SHA-256 B66591E90649C03F2C84DC4CFB71D2BE6BE654D16989A7A172FD982DD846B424。
- data/nomenclature/rendering-candidates.tsv 与 build/staging/m2-repair-20260828-candidate/nomenclature/rendering-candidates.tsv：3,451行，SHA-256 8985BB0B40B2CA38FA0DED49E22AF106DE4513D964E7B9EA0F11B55CABB0FF00。

edits.json记录四路径、哈希、每个文本字段的非空数与精确值数，以及本提案涉及的逐组ID。没有读取name-analysis、原著、TP/N0、source registry或外部页面；没有更动冻结表、主线或管线。

## English precedents：区分外部证据与本地候选

1,711行中，542行是status=verified且source_id非空的来源记录（395条analytical-equivalent、147条attested）；其余1,169行都是status=excluded、source_id为空的本地候选/分析记录。后者的english_form与rendering-candidates中同item_id的候选逐一精确相同，且每个键只有一个匹配项。因此从N2专业对应证据入口移出这1,169行，不会丢失候选词形；不把它们算成已完成的负向检索或N2覆盖。

1,169行仍有288行经过去流程话术后的局部风险/边界提示。edits.json逐一保留其原文、新读法、来源ENPR ID及精确对应的候选映射；提示只作为未核实的历史本地线索，供门禁后的完整M3任务按当前已接受中文材料处理，不构成英语证据、已接受释义或额外派工。其余881行的风险栏仅剩旧M2风险级别、C/D合成审查状态、depth D/反压要求、固定单例压力测试或无具体内容的旧审查命令，移出当前读视图。原表及历史值不改。

另有50条source_id与locator齐全、status=verified的记录，其english_form只是固定占位文本“bounded professional negative control”。将其在M3读视图表达为“所引专业来源范围内未找到合格精确对应”，english_form置空；保留每条来源、定位、sense_scope、source限制和具体风险。此处是有边界的旧检索结果，不声称穷尽，也不变成候选译名。其余来源支持的对应事实、局部义项、论据、反例、声源/语域条件及来源日期保持可用；status=verified不代表英译已获批准。

另从读视图清除176条完全相同的strengths套话。它没有提供逐条比较信息；source_id、locator及具体强弱项仍在。其余文本一律保留，完全相同的限制语可在读视图共享一次并映射全部ID。

## rendering candidates：保留候选集，去掉逐行重复与旧流程义务

3,451条覆盖1,526个item_id；每项历史上有2–5条候选（2条1161项、3条332项、4条32项、5条1项）。其中1,526条shortlisted、1,925条rejected；每个item恰有一条shortlisted和一条非空旧receipt，receipt共77个。候选表不设定未来每项必须产出几条候选，也不恢复旧77批自动合成接受。所有english_form、strategy、rejected反例和非通用的notes继续保留；旧status与receipt只作历史追踪，均不是approved。

register、semantic_review、ecological_review、phonology_review、morphology_review、false_association_review、derivatives七列在每个item的全部候选行中逐字相同，3,451行零例外。M3读视图按item共享这些实际文字和完整行ID映射；phonology_review只挂在该item旧shortlisted候选上，不再暗示每个rejected词形都做过该项独立测试。独有的语义边界、家族/称谓/声源限制和具体反例都保留。

清除false_association_review的三种通用控制套话（合计2,583行），保留所有非模板局部风险。清除derivatives中662行“仅许可已列派生形式”的空泛许可尾注：这些值没有列出派生形式；其余742种文字保留一次/item，保留明确的词族根和形态条件。

notes中，477行“保留作审计控制”的尾注改为共享一次的实际比较内容，即语义承诺降低但类别识别或文学回响会减弱；434行只有“符合锁定M2 owner/词族、仍需反审和裁定”的通用句，以及238行无逐项论据的“综合最佳”句，从当前读视图移除。其余notes逐字保留；完全相同的文字共享显示并映射到所有候选ID。完整旧/新文本与ID见edits.json。

## 消费位置与阶段影响

M2的锁稿校验在scripts/novel_pipeline.py第7223行排除这两张英文表作为中文证据；本提案不改M2、不新增前置门槛。所有读视图调整只在M1、M2分别通过后由M3消费。

需要主任务在正式装配时处理一个确切的旧计数依赖：scripts/novel_pipeline.py第8502–8543行把verified和excluded行都计入precedent_decisions，第8785–8791行又以每个active item至少一行作为M3完整条件。无来源的1,169条excluded旧本地行因此可以充当N2覆盖。应让这个判定来自现有M3锁稿链中的逐项N2处置，或移除这项原始行数条件；旧excluded行不得满足它。继续要求完整M3对象/实际用法审查、正式接受的M3 dossier，以及每个active对象恰有一个经过完整审裁的canonical rendering。

## 自查

我从冻结snapshot_root读取并核对四个路径的字节数、SHA-256、TSV行数和字段；候选变体、重复字段、77个receipt值及1,169组跨表匹配均作了全表检查。所有技术投影仍是草案，不等于文学接受。没有运行测试，没有研究文化来源，没有批准或创建英文名。
