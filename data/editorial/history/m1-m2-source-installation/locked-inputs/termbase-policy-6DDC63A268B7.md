# 术语、实体与身份关系政策

## 唯一归属

- `terms.tsv`：境界、概念、能力类别、功法类别及可复用普通名词。
- `entities.tsv`：唯一指称的人物、组织、地点、法宝和具名事物。
- `aliases.tsv`：同一实体可直接使用的昵称、爱称、化名和称号；必须标注关系类型与有效区间。
- `relations.tsv`：借用身份、夺舍身份、分身/本体、化身、传承或魔念等不能简化为同义别名的关系。主语和宾语必须是 `entities.tsv` 中真实存在的 `entity_id`，不得再用自由文本名称代替外键。
- `term-variants.tsv`：同一术语概念的可审计中文表层变体。变体继承 canonical term 的英文，不产生第二个概念所有者；例如 `凝气期` 指向 canonical `凝气`。
- `candidates.tsv`：全书召回后的待裁定队列；进入 canonical 表前仍可改译、拆分或否决。
- `candidate-links.tsv`：候选晋升后的唯一 canonical 指向。候选行必须改为 `promoted`，且恰有一个 `promoted-to` 链接；canonical 层自己的 `provisional/approved` 状态与“已从候选队列晋升”相互独立。
- `data/nomenclature/items.tsv` 与 `chinese-origins.tsv`：正式翻译前 N0–N1 的全量对象盘点和中文内部溯源账本；不是第二套 canonical 词库。
- `name-analysis.tsv` 的姓名结构、构词、关系与披露限制字段属于 N1；其 `pinyin_form`、`recommended_strategy` 与 `approved` 状态属于 N2–N4。`english-precedents.tsv`、`rendering-candidates.tsv` 也只能在整本 N0–N1 完成后启用，获批结果再晋升到本目录。

同一中文项只能有一个 canonical owner。频次是检索证据，不是语义证明；单字、同形词和复合词命中必须由 Codex 在完整语境中核对。`first_source_unit` 指该语义的首见，不是任意子串首见。

种类枚举、状态枚举、频次阈值与研究深度只承担稳定索引、检索和风险路由，不是封闭的文学本体，也不得由程序据此裁定词义、源流、身份关系或英文优劣。文学结论必须来自可读 dossier，并经未参与生产的 Codex 任务独立反审；有实质分歧时交第三个裁定任务。程序只验证锚点、引用、哈希、覆盖与收据完整性。

## 状态

- `provisional`：历史工作占位，只可用于检索和发现冲突，不得作为考据证据，也不得直接进入代表性试译。
- `freeze-candidate`：内部证据充分但尚未完成 N2–N4 英语对应、文学设计与三任务链验收；不得作为代表性试译的 canonical。
- `approved`：已经完成 N2–N4 并由 producer、独立 counter-reviewer 与 adjudicator 验收的 canonical。M4 必须按其概念 owner、词族、大小写、派生和称谓有效区间使用；连续文本若暴露问题，应提交上游变更请求，不得静默换译。
- `deprecated`：保留历史记录，但不得新用。

`promoted` 仅用于 `candidates.tsv`，表示该证据记录已移交给 canonical owner；它不表示英文译名已经批准。已存在 canonical owner 的中文项不得继续以 `provisional` 或 `freeze-candidate` 留在候选队列中，避免双真源。表中英文字符串的权威性由该行状态和 M3 治理链决定：`approved` 行的英文是当前 canonical；其余状态的英文仍只是候选或历史占位。任何英文都不得倒灌成中文源流结论，任何非 `approved` 值都不得跳过 N2–N4 进入试译。

冻结必须按词族进行：修真/修仙/修道，神/元神/神识，朱雀，星/星域，逆/逆天，涅，道，尊，以及人物姓名/道号格式。不得逐章临时决定；所谓“核心术语冻结”只是 N4 的验收结果，不是脱离中文考据的另一个阶段。

## 境界模型

主修炼链、过渡境、劫难序列、力量称号和平行种族体系分开建模。`天人五衰` 是碎涅劫难序列；金尊、天尊、跃天尊、大天尊是称号/力量层次，不能机械并入第三步固定境阶；古神星级、仙遗族叶级、仙卫品级和修真国等级均为平行体系。

## 频次证据与版本口径

`candidates.tsv` 的 `corpus_count` 永远指向不可变 diplomatic baseline，而不是应用补丁后的 critical text。口径、源路径和源 SHA-256 锁在 `data/termbase/corpus-manifest.json`：

- 默认规则是对解码后的全书进行非重叠 Unicode 字面子串计数。
- 同形词过滤必须在 manifest 中声明确定性规则，不能靠手工改数。目前 `清水` 从其语义首见行起计数；`李元` 排除紧随其后的 `封`。
- critical text 的当前计数由流水线每次动态计算，只作为差异报告，不回写 `corpus_count`，也不因错字修复要求手工漂移候选表。
- 任何频次口径变更都必须升级 manifest schema 或显式规则，不得无痕改数。

## 机器校验

`python -X utf8 scripts/novel_pipeline.py doctor` 会校验 termbase；`build` 会在写出其余生成物前执行同一严格校验，并生成：

- `build/reports/termbase-audit.json`：完整逐候选 diplomatic/critical 计数与结构化错误。
- `build/reports/termbase-audit.md`：便于 Codex 研究与反审任务复核的摘要。

校验覆盖精确 TSV schema、枚举、ID 与中文所有权唯一性、alias/relation 外键、关系时间区间、SU/首见行证据、候选晋升链接、基线 SHA 和 diplomatic 频次。critical 频次差异为 informational；diplomatic 频次或外键漂移会使 doctor/build 失败。

机器校验通过仅说明数据结构和追溯链成立，不说明某个词义、谱系或译名已在文学层面成立。充分检索后无可考上游、或确认作者性生造／重组的结论，必须在 nomenclature dossier 中写明检索范围、内部构词证据、反例与不确定性，并由独立 Codex 任务复核后方可进入 canonical 层。
