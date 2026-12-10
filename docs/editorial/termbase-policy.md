# 术语、实体与身份关系政策

## 表的职责

正式词库位于 `data/termbase/`：

- `terms.tsv`：境界、概念、能力或功法类别及可复用普通名词。
- `entities.tsv`：唯一指称的人物、组织、地点、法宝和具名事物。
- `aliases.tsv`：同一实体的昵称、爱称、化名和称号，记录关系类型及有效区间。
- `relations.tsv`：借用身份、夺舍、分身／本体、化身、传承、魔念等关系；两端以真实 `entity_id` 关联。
- `term-variants.tsv`：同一术语的中文表层变体，继承 canonical term 的英文，例如“凝气期”指向“凝气”。

同一语义对象保有一个 canonical owner，同形异义按实际所指区分。频次帮助定位；单字、同形词和复合词在完整语境中核对。`first_source_unit` 记录该语义的首见。

`data/nomenclature/items.tsv` 和 `chinese-origins.tsv` 保存输入去向与中文研究结论。`name-analysis.tsv` 的姓名结构、构词、关系及披露限制属于中文研究；拼音、英文策略及英文接受属于 M3。M1、M2 分别验收后，M3 使用 `english-precedents.tsv`、`rendering-candidates.tsv`，覆盖 active 命名对象及实际称名用法。研究记录、专业对应和候选为正式词库提供依据，各自状态清楚区分。

旧 `candidates.tsv`、`candidate-links.tsv` 和 `corpus-manifest.json` 已退役，现存内容用于历史取证。当前去向和接受依据为现行研究记录及真实 P／C／A 链。枚举和频次承担索引、检索及风险路由；词义、源流、身份和英文选择由可读论证与独立审裁确定。

## 状态与查阅

- `provisional`：研究占位，用于检索和发现冲突。
- `freeze-candidate`：内部证据已充分，等待 N2–N4 英语对应、文学设计及独立验收。
- `approved`：经生产、独立反审和终裁接受的 canonical，连同词族、大小写、派生和称谓有效区间使用。
- `deprecated`：已退出当前使用的历史记录。

查阅当前正式译名，以实体／术语表的 `status=approved`、`en_preferred` 及其有效责任链为准；别名查看 `en_alias` 和有效区间。候选及书外先例分别保存备选理由和外部证据，正式采用由对应独立链确认。英文选择与中文源流各据自身证据。具体问题或获授权纠偏按实际影响形成后继，保留旧版本及其理由。

## 词头与受控表层

canonical 词头与已裁表层可有名词／动词构式、大小写、冠词、单复数或全／短式区别。字面一致时沿现有晋升路径；有区别时，在该 item 的 M3 producer `n4_system_review.promotion_representation` 中记录准确 item、selected REND、canonical owner、双方中文及英文、关系、理由、条件和证据锁。

该说明属于同一 subject 的完整有效 P／C／A，后继 C／A 绑定 producer 原字节，当前 owner 与 REND 均为已批准值。机器核对实值和绑定；文学论证说明差异为何成立。说明随有关对象提供，继续使用既有 owner 和表结构。

原字段 `canonical_owner_english_form`／`canonical_owner_zh`、`relation_type`、`literary_disposition`、`applicability` 可承载相应实值；与 `owner_english_preferred`／`owner_zh_form`、`relation`、`literary_reason`、`conditions_and_limits` 同时存在时，两套值一致。显式 TERMVAR 绑定实际 approved 变体、item、owner 及锚；显式 FORM 绑定该 item 的中文形式、owner 及锚，并保留准确条件载体和锁定附件。

`proper-name-pinyin-route` 可在本 item 的有效链中，通过既有 `n2_correspondence.disposition`、`source_ids` 和 `justification` 使用中文机构正字法参考。它支持已定姓名结构的转写规则，个体读音、身份和整名外部出现另据相应证据。来源保存真实语言、类型、日期和适用范围；对应 ENPR 为 `analytical-equivalent`，与专业英语来源或整名 `attested` 分开计量。各类资格均按实际 item、source 和有效版本核对。

## 词族与文化转用

共享词族协调构词、派生、大小写与概念边界，同时保留有证据的词义差别。修真／修仙／修道，神／元神／神识，朱雀，星／星域，逆／逆天，涅，道，尊，以及姓名／道号格式，是已有线索；修订范围由实际证据和用途确定。核心术语冻结属于 N4 的验收结果。

有据的宗教、神话、历史或文学源词，可以通过专业英语对应、派生或文学构词，成为小说的人物、境界、力量和意象。文化回声与小说改造可以并存；具体选择比较语义、身份、机制、披露、声音和语域。排除某一路线时，说明该语境中的关键误读；多个成立方案之间也可按文学效果取舍。

词根的文化对应、小说的新组合、作者直接取材，是不同主张。书外证据可支持构件，小说组合由文学论证负责；`attested` 只记录证据实际支持的名称，分析性对应保留其自身类型。来源的语言、访问情况和支持范围如实保存。

共用词根的不同人物、族类或地名仍各有 owner，关系和披露依原文。确认的姓—名采用规范拼音，其他结构结合文化依据和小说用法比较。旧 rejected、拼音或其他选择连同理由及版本保存；依据发生变化时修订有关结论和实际用法，未变判断及真正未决项继承。获裁后由唯一正式写入者接入现有表和控制。

## 境界与实际用法

主修炼链、过渡境、劫难、力量称号和平行种族体系分别描述。`天人五衰` 属于碎涅劫难序列；金尊、天尊、跃天尊、大天尊是称号／力量层次；古神星级、仙遗族叶级、仙卫品级和修真国等级各为平行体系。

用法核读依据准确版本和稳定段落锚点。检索命中与频次用于定位；文学判断核对实际语境。版本或锚点变化时衔接受影响内容，可信未变部分继承。

## 数据核验

维护时按实际变化选择检查范围。当前默认的 `python -B scripts/novel_pipeline.py doctor` 仅执行已接受成品的只读核对（与 `restore_master.py --check` 相同），不检查词库；历史全阶段诊断 `python -B -X utf8 scripts/novel_pipeline.py doctor --full-stage`（需精确历史原件）或显式运行 `build` 才会执行词库检查，后者同时输出 `build/reports/termbase-audit.json` 及 `.md`（可再生成工作报告，完工交接前须保持 `build/` 为空）。当前成品查读见 [项目首页](../../README.md)。

校验覆盖五表 schema、枚举、ID、中文所有权、alias／relation 外键、关系时间区间及 SU／首见行证据。文学接受另由有来源、有适用理由的完整独立链承担。外部研究沿已有输入去向和风险抽查范围继承；英译选择经过 M3 及其实际后继的独立双语反审与裁定。
