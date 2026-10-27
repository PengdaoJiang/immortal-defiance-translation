# 术语、实体与身份关系政策

## 唯一归属

- `terms.tsv`：境界、概念、能力类别、功法类别及可复用普通名词。
- `entities.tsv`：唯一指称的人物、组织、地点、法宝和具名事物。
- `aliases.tsv`：同一实体可直接使用的昵称、爱称、化名和称号；必须标注关系类型与有效区间。
- `relations.tsv`：借用身份、夺舍身份、分身/本体、化身、传承或魔念等不能简化为同义别名的关系。主语和宾语必须是 `entities.tsv` 中真实存在的 `entity_id`，不得再用自由文本名称代替外键。
- `term-variants.tsv`：同一术语概念的可审计中文表层变体。变体继承 canonical term 的英文，不产生第二个概念所有者；例如 `凝气期` 指向 canonical `凝气`。
- `data/nomenclature/items.tsv` 与 `chinese-origins.tsv`：承接既有条目及已核中文证据、登记实际研究结论的 M2 账本，不是第二套 canonical 词库。当前 v2 以全输入去向和必要中文外源研究为准，不要求每个输入新增条目、N1 档案或外源断言。
- `name-analysis.tsv` 的姓名结构、构词、关系与披露限制属于中文研究；其 `pinyin_form`、`recommended_strategy` 与英文 `approved` 属于 M3。`english-precedents.tsv`、`rendering-candidates.tsv` 只在 M1、M2 分别 accepted 后由 M3 使用；M3 覆盖全部 active 命名对象及实际称名用法。历史 2,093 范围 N0 重审不构成该阶段前置。

同一中文项只能有一个 canonical owner。频次是检索证据，不是语义证明；单字、同形词和复合词命中必须由 Codex 在完整语境中核对。`first_source_unit` 指该语义的首见，不是任意子串首见。

旧 `candidates.tsv`、`candidate-links.tsv` 与 `corpus-manifest.json` 已退役，仅保留为历史取证材料，不是现行召回队列、翻译输入或 M3 待办。其旧晋升、子串计数及逐候选审计要求不恢复；当前输入去向和接受状态以现行名词研究记录与三任务链为准。

种类枚举、状态枚举、频次阈值与研究深度只承担稳定索引、检索和风险路由，不是封闭的文学本体，也不得由程序据此裁定词义、源流、身份关系或英文优劣。文学结论必须来自可读 dossier，并经未参与生产的 Codex 任务独立反审；有实质分歧时交第三个裁定任务。程序只验证锚点、引用、哈希、覆盖与收据完整性。

## 状态

- `provisional`：历史工作占位，只可用于检索和发现冲突，不得作为考据证据，也不得直接进入代表性试译。
- `freeze-candidate`：内部证据充分但尚未完成 N2–N4 英语对应、文学设计与三任务链验收；不得作为代表性试译的 canonical。
- `approved`：已经完成 N2–N4 并由 producer、独立 counter-reviewer 与 adjudicator 验收的 canonical。M4 必须按其概念 owner、词族、大小写、派生和称谓有效区间使用；连续文本若暴露问题，应提交上游变更请求，不得静默换译。
- `deprecated`：保留历史记录，但不得新用。

表中英文字符串的权威性由该行状态和有效 M3 治理链共同决定；旧表中的 `promoted` 或历史 `approved` 字样不能恢复已失效的接受。任何英文都不得倒灌成中文源流结论，未经当前 N2–N4 接受的值不得进入试译。

canonical 词头与已裁受控表层可以有明确的名词／动词构式、大小写、冠词、单复数或全／短式区别。字面一致的既有晋升路径继续有效；确有区别时，可在该 item 的 M3 producer `n4_system_review.promotion_representation` 中逐项声明准确的 item、selected REND、canonical owner、双方中文和英文、关系、理由、条件及证据锁。声明必须属于同一精确 subject 的完整有效独立 P/C/A 链，producer 全文字节由后继 C/A 锁定，所绑定的当前 owner 与 REND 均须已获准。机器仅检查这些实值与追溯绑定，不推导词形、中文同一性或文学优劣；草稿、旧链、错版本和未声明的字面差异不能取得这一晋升依据。该可选说明不新增 owner 或英文变体表，不要求无关对象补填，也不把承载提案本身当作接受。

原 P 的 `canonical_owner_english_form`／`canonical_owner_zh`、`relation_type`、`literary_disposition`、`applicability` 可以原样承载相应实值、关系、判断及条件；与 `owner_english_preferred`／`owner_zh_form`、`relation`、`literary_reason`、`conditions_and_limits` 同时出现时必须一致。显式 TERMVAR 关系须绑定实际 approved 变体、item、owner 及锚；显式 FORM 关系须绑定该 item 的实际中文形式、owner 与锚，并保留准确条件载体及其 hash-locked 附件。字段兼容不转化为词形推断或文学分类枚举。

`proper-name-pinyin-route` 可在本 item 当前完整有效 P/C/A 中，通过既有 `n2_correspondence.disposition`、`source_ids` 及 `justification` 使用中文机构正字法参考。来源保持真实语言、类型、访问日期和限制；仅支持已定姓名结构的转写规则，不证明个体读音、身份或完整英语名称的外部出现。对应 ENPR 继续是 `analytical-equivalent`；中文正字法支持不计入 qualified professional English 或 attested 数量。普通 analytical-equivalent 与 attested 的英语专业来源资格保持原约束，草稿、旧链、错版本及跨 item／source 借用不能授权。

对会影响命名或使用的共享词族，应在相关成员间协调构词、派生、大小写与概念边界，保留有证据的词义区别。修真/修仙/修道，神/元神/神识，朱雀，星/星域，逆/逆天，涅，道，尊，以及人物姓名/道号格式，可作为既有检查线索；范围按实际证据和使用影响确定，不按预列清单逐格补研，也不逐章临时决定。“核心术语冻结”仍只是 N4 的验收结果，不是脱离中文考据的另一个阶段。

## 境界模型

主修炼链、过渡境、劫难序列、力量称号和平行种族体系分开建模。`天人五衰` 是碎涅劫难序列；金尊、天尊、跃天尊、大天尊是称号/力量层次，不能机械并入第三步固定境阶；古神星级、仙遗族叶级、仙卫品级和修真国等级均为平行体系。

## 频次证据与版本口径

当前用法核读依据所锁定本与稳定段落锚点。检索命中和频次用于定位，不代替语义核读，不把旧候选表的字面子串计数当作未完成文学工作。确有版本或锚点变化时，只对受影响内容衔接；已经可信核清的未变部分继承。

## 机器校验

`python -X utf8 scripts/novel_pipeline.py doctor` 会校验 termbase；`build` 会在写出其余生成物前执行同一严格校验，并生成：

- `build/reports/termbase-audit.json`：现行五表的结构与引用检查；旧候选计数审计已退役。
- `build/reports/termbase-audit.md`：便于 Codex 研究与反审任务复核的摘要。

校验覆盖现行五表的 TSV schema、枚举、ID 与中文所有权唯一性、alias/relation 外键、关系时间区间和 SU/首见行证据；不恢复旧候选晋升链接、旧三表指纹依赖或逐候选频次核验。

机器校验通过仅说明数据结构和追溯链成立，不说明某个词义、谱系或译名已在文学层面成立。拟采用的书外结论仍须有来源、适用理由与限度，并经独立复核和裁定；无需书外研究或有界检索未获有益线索的输入，沿已有去向及风险抽查边界继承，不另做全面负向证明。英译选择仍按 M3 的独立双语反审与裁定接受。
