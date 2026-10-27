# B组旧资产去冗余粗筛提案

状态：P草稿，待独立审查；未签收、未accepted。按任务要求，本稿不代签真实task_id。

## 范围与处置

已按scope清单核验并完整阅读B组10份快照输入；10份SHA-256均匹配。审查限于这些文件及为辨认schema实际依赖而读取的`novel_pipeline.py`具体代码点；未查原著、TP、锁定研究或其他资产，未做外查或文学重研究。

| 输入 | 处置 |
| --- | --- |
| `docs/workflow/full-text-alignment.md` | 提议删除M2旧N0全书重读前置及泛化全局依赖迁移负担；保留M1覆盖、三任务责任、局部依赖和跨批文学关系。 |
| `docs/workflow/translation-production.md` | 提议把M4旧N0门槛改为现行M1/M2/M3顺序；压缩泛化依赖迁移说明和纯收据总数预测。保留各阶段实际覆盖、双语质量和独立责任。 |
| `docs/editorial/codex-governance.md` | 提议把旧M2逐项独立反审／全量N0规则改为当前正向全审、排除项风险抽查；缩短重复的全局锁迁移程序。 |
| `docs/editorial/source-policy.md` | 原样保留。来源权威、补丁边界及单一底本的不确定性规则均有直接文本效果，且本文件短而集中。 |
| `docs/editorial/taste-profile.md` | 保留全部taste规则和七类实例；只把重复的M4验收链条件改为引用风格指南，留下该档案独有的可证伪偏好与变更影响要求。 |
| `docs/editorial/termbase-policy.md` | 提议撤销全书N0/N1作为M3前置的旧表述；把固定词族必填清单改为按实际共词关系与使用影响确定范围。 |
| `docs/editorial/translation-style-guide.md` | 保留S01–S14、R0–R3及所有实例；删除要求每条规则都必须由样本或人工边界例占位的风格冻结条件。 |
| `data/governance/schema.md` | 原样保留。此文件是收据字段、身份、哈希和三任务链的唯一机器合同；字段具备真实责任与失效语义。 |
| `data/nomenclature/schema.md` | 提议明确v2为当前M2路线、压缩v1 N0/N1的默认执行义务，并修正旧M3全N0门槛及对排除项的穷尽搜索要求。保留v1历史解释、全部现有表结构及v2筛查和审裁合同。 |
| `build/staging/m2-repair-20260828-candidate/nomenclature/schema.md` | 原样保留为候选旧schema历史输入；不改写成v2、不设为当前默认消费，也不据此要求全表迁移或重签。 |

## 共用删减理由

- `R1`：现行M2覆盖固定输入去向、完整审查拟采用外部结论，并对排除项作有限风险查漏；旧2,093范围N0重读、每项N1 dossier和排除项逐项反审已不适用。历史状态继续按原记录保留。
- `R2`：M1、M2、M3顺序与P/C/A独立责任保留；删去同一规则在入口、阶段页和schema里的重复防御句，避免把既往全局包装迁移或重复签收变成新前置。
- `R3`：保留能影响译文准确性、叙事披露、声音、词义、身份、来源和质量的约束。删改仅针对无新增文学证据的机械槽位或预定清单逐格完成义务。
- `R4`：所有既有文学taste/style选择及其有效反例留存；只集中重复的阶段验收说明，不减弱规范本身。

## Schema代码依赖与兼容

提案只改规范说明，不改表、manifest、receipt、gate、validator或历史文件。具体依赖如下：

- `scripts/novel_pipeline.py:7068-7069`以`schema_version == 2`及`acceptance_profile`选择当前外部筛查路线；`7584-7586`按该profile允许`acceptance_profile`和`screening_evidence`。最小兼容：保留这些v2键及既有v1解释分支，不把v1记录重标成v2。
- `scripts/novel_pipeline.py:7454-7462`的M2修复事务要求候选`n0-inventory-coverage.tsv`与正式账本字节一致，再以`_chinese_only=True`校验。最小兼容：保留该账本和现有输入锁，不清表、不重建、不为文档精简改写旧receipt。
- `scripts/novel_pipeline.py:4456`仍生成`M2-N0-*`批次身份，`5613`仍装载该coverage路径。这些具体v1/历史消费点在本提案中不删除；当前v2分流按它自己的screening evidence和接受路线处理。

以上是待审P，不是正式接受或写入授权。
