# M3 自动合成裁定完整性复核：producer dossier

## 身份、范围与建议 disposition

本 dossier 是一次新的、只读的 producer 完整性审查。它没有修改任何 M2/M3 canonical 数据、状态、快照、gate、收据或既有 producer／counter／adjudication artifact，也不自行构成 counter-review 或 adjudication。

建议 disposition：`rework-required`。

这不是说 1,526 个英文候选全部错误。结论是：现有 77 个 M3 batch 的机器链路完整，但其文学接受不能继续由现有 counter 与自动合成 adjudication 证明。现有 producer artifact、候选比较、来源边界、owner 提案和 item hash 可以保留为重审输入；现有 77 份 counter artifact 只能降为召回清单，现有 77 份 adjudication 不能继续充当真实文学裁决。M3 的 `accepted` 结论应在新三任务链完成前视作需要重开，而不是把当前英文直接删除或静默替换。

## Governed subject

subject_sha256: `B568D8CEEC4358C4A02E1746A7C72DA32AF2A831D69A42F7BEF853F2A96BBC83`

该 subject 是我实际审查的锁定 M3 输入集合，不是本 dossier 自身的文件 hash。计算契约如下：

1. 对 `M3-N2N4-0001` 至 `M3-N2N4-0077` 按 batch ID 排序；每个 batch 记录 `batch_id`、producer／counter／adjudication 三文件的字节 SHA-256、producer 的批次 subject 值和有序 `item_ids`。
2. 对 `NOM-000001` 至当前 1,526 个 active item 按 `item_id` 排序；每项记录 `depth`、`focus_review`、是否属于 `SELECTED_OVERRIDES`、是否落入中文或英文跨 owner 精确碰撞、M2 与 M3 的逐项 subject 值、selected rendering ID、canonical owner ID、canonical rendering、counter recommendation 和 adjudication disposition。
3. 外层 payload 固定为 `schema_version=1`、`scope=M3-ADJUDICATION-INTEGRITY-20260827`、上述 77 个 batch 与 1,526 个 item；使用 UTF-8、JSON key 排序、紧凑分隔符 `(',', ':')`、不转义 Unicode 后求 SHA-256，并以大写十六进制表示。

该投影为 821,775 bytes。它绑定所有 231 份锁定 batch artifact 和所有逐项结论；不绑定本 dossier 的措辞，因此后续 counter 可锁定同一 subject 而不把 producer 自身写入被审对象。

## 实际审查方法与覆盖

我先用只读程序做集合与差异召回，程序没有决定任何中文义、owner 或英文优劣。随后对召回项回读 formal item、M2 notes／anchor、M3 producer 的 N2–N4、完整候选组、counter 各项挑战、adjudication 结果及相关 termbase owner。审查覆盖为：

- 77 个 producer、77 个 counter、77 个 adjudication artifact；
- 1,526 个 item 的三方 item ID、顺序、subject、selected rendering、owner 与 disposition；
- 81 个 `SELECTED_OVERRIDES`；
- 859 个 `focus_review` item；
- 40 个 depth A 与 89 个 depth B item；
- 10 组中文精确同形跨 owner、9 组英文精确同形跨 owner，共 28 个不同 item；
- 上述集合并集 888 项；其余 638 项仍检查链路、候选选择、owner 和结论字段，并因 batch-level adjudication 缺陷一并进入重新裁决范围。

机械核验结果没有发现 item 缺失、重复、顺序漂移、subject 漂移、selected rendering／approved row 漂移或 receipt 文件 hash 漂移。`data/governance/task-receipts.tsv` 中存在恰好 231 条对应行：77 producer、77 counter-reviewer、77 adjudicator；三个 task ID 分别为 `/root/m3_contract_audit`、`/root/m3_pipeline_audit`、`/root`，链路和文件 hash 在机械层成立。

这一结果只证明“文件确实接上了”，不证明文学审查发生过。

## 核心发现一：现有 counter 与 adjudication 是自我闭合的接受模板

全部 1,526 项的 counter recommendation 都是 `accepted`，全部 1,526 项的 adjudication disposition 也都是 `accepted`。更关键的是，全部 counter 都包含同一句：

> The checked occurrences support the same M2 owner and do not require a late sense split or a different English root.

全部 counter 也分别重复同一来源合规句、owner 合规句和总括 rationale。逐项插入 item ID、候选、producer 文本和风险，使字符串彼此不完全相同，但并没有形成独立反证。现有 `data/nomenclature/staging/m3-adjudication-synthesis.py` 又规定：counter recommendation 只要不是 `accepted` 就停止；之后直接把 producer/counter 字段拼成 `accepted` adjudication。也就是说，程序没有“记录 adjudicator 已作出的不同判断”，而是从“counter 已接受”推出“adjudicator 接受”。

这与项目要求的 producer → 独立反审 → adjudicator 链不同：合法 adjudicator 必须能在 counter 同意 producer 时仍推翻二者，也必须能在 counter 反对时比较证据后接受、修订或驳回。现有脚本把这两种可能都排除了。

更直接的内在矛盾是：361 个 producer item 只写了首锚，并明确说 middle/late “require owner revalidation”；这 361 项的 counter 仍统一声称已检查复现且 same owner 成立。该 361-item ID 集合的稳定清单 SHA-256 为 `5857FEC24816CBE13FCAD3485569B8D2E2419EAEDA15CCC3E25BA2D154EAFFF8`。这不是个别措辞瑕疵，而是现有 counter 没有把 producer 的“尚待复核”转成真实复核结论。

因此，77 个 batch 都必须重做 adjudication；没有一个 batch 可以仅凭现有 counter/adjudication 原样 grandfather。

## 核心发现二：已确认的实质错误

以下问题已由中文 anchor、M2 明示义界和 M3 backcheck 直接互证，不属于“审美上也许可以更好”。每项均列出错误 anchor、当前 owner/rendering、需要重新判断的问题、受影响 artifact 与同类召回。

### 1. NOM-000188「炼魂」把宗门和另一功法当成 technique 复现

- 当前：`TERM-0138` / `REND-000465` / `Soul Refining`，batch `M3-N2N4-0010`。
- M2 明示义界：本 owner 只收“修士所修、能炼出魂漩的炼魂之术”，正式复现只取 `SU-000370-P0056`、`SU-000517-P0058`；宗门、炼成之魂及其他长词子串排除。
- M3 错误 backcheck：middle `SU-000998-P0016` 是“环绕炼魂宗的仙风漩涡”，owner 是宗门；late `SU-001835-P0021` 是“修炼魂衍道后”，`炼魂` 只是跨词界子串，实际功法为 `魂衍道`。
- counter 错误原句：在逐字复制这两个 anchor 后，仍断言 “The checked occurrences support the same M2 owner”。
- 应重新判断：`Soul Refining` 可否保留为首锚与真实复现的 canonical 候选；中晚 backcheck 必须改用 owner-resolved `SU-000517-P0058` 等真实证据，不得用宗门或子串补齐三时点。
- 受影响：`data/nomenclature/items.tsv` 的 NOM-000188 审批依赖、`rendering-candidates.tsv` 的 REND-000465..466、`dossiers.tsv` 的对应 M3 行、`M3-N2N4-0010.{producer,counter-review,adjudication}.json`、`data/termbase/terms.tsv` 的 TERM-0138，以及 M3 snapshot/下游 M4 term use。

### 2. NOM-000540「道果」把实体果实回灌给抽象修证成果

- 当前：`TERM-0332` / `REND-001286` / `Fruit of the Dao`，batch `M3-N2N4-0027`。
- 正式分义：NOM-000540 是“印成道果”的修证成果；NOM-001494 / `ENT-0727` / `REND-003351` / `Dao Fruit` 是由植物产生、可以取得和吞食的实体果实。
- M3 错误 backcheck：NOM-000540 的 late `SU-001612-P0047` 明写“吞下的三个道果”及“没有消化”，属于实体 owner。其 middle `SU-001534-P0020` 说“尽快获得足够的道果”，也必须按实体链重新判定，不能由表面串自动归入抽象 owner。
- counter 错误原句：仍断言这些 occurrence support NOM-000540 same owner。
- 应重新判断：TERM-0332 的抽象 rendering 是否只由 `SU-000479-P0002` 等抽象修证 anchor 支撑；`SU-001534`、`SU-001612` 是否都应归 ENT-0727。英文 `Fruit of the Dao` 与 `Dao Fruit` 的差异可以保留为候选，但不能靠错误 backcheck 证明。
- 受影响：batches `M3-N2N4-0027` 与 `M3-N2N4-0075`；NOM-000540、NOM-001494；REND-001286..1288、REND-003351..3353；TERM-0332、ENT-0727；两项 dossier 行及 snapshot。

### 3. NOM-001464「罗睺」把地名子串当成凶兽复现

- 当前：`TERM-0736` / `REND-003283` / `Luohou`，batch `M3-N2N4-0074`。
- M2 明示义界：只收 `SU-002036` 起封于罗睺郡的凶兽；person-name NOM-001499 与 place compound `罗睺郡` 均不得按同形合并。
- M3 错误 backcheck：late `SU-002043-P0016` 只有“罗睺郡内”，是在地名内出现，不是凶兽 owner。
- counter 错误原句：复制该 place anchor 后仍断言 same species owner。
- 应重新判断：保留 early `SU-002036-P0054` 与 middle `SU-002037-P0021` 的凶兽证据；另找真实后期凶兽 recurrence，找不到就如实记录只有两段，不得以地名制造 third point。`Luohou` 是否与人物 NOM-001499 同拼音是另一个身份／神话名判断，不由这个地名 anchor 决定。
- 受影响：NOM-001464、REND-003283..3284、TERM-0736、`M3-N2N4-0074` 三 artifact；并联查 NOM-001499 / ENT-0730 / batch `0075` 与罗睺郡 place owner。

### 4. NOM-000059「化神」把跨词界“化神通”当成 realm 复现

- 当前：`TERM-0009` / `REND-000149` / `Spirit Transformation`，batch `M3-N2N4-0003`。
- M2 明示义界：realm 首见 `SU-000020-P0001`；`化神术` 等构词不是该 realm。
- M3 错误 backcheck：late `SU-001831-P0043` 的句子是“被王林方才那一撕之力所化神通震撼”，这里的词界是 `所化 / 神通`，不是 `化神`。
- termbase 另有已确认漂移：TERM-0009 的 `first_source_unit` 仍是 `SU-000046`，而正式 M2 item 已校正为 `SU-000020`。
- 应重新判断：移除错误晚锚，校正 termbase 首见口径；再以真正 realm occurrence 检验 `Spirit Transformation`。当前 rendering 可以保留为候选，不因本错误自动改译。
- 受影响：NOM-000059、REND-000149..151、TERM-0009、`M3-N2N4-0003` 三 artifact、对应 dossier 与 snapshot。

### 5. NOM-000877「欲仙欲死」把普通成语义当成具名毒物复现

- 当前：`TERM-0479` / `REND-002015` / `Ecstasy-and-Agony Poison`，batch `M3-N2N4-0044`。
- M2 明示义界：只收具名毒物；普通“欲仙欲死”表达是反例，不计复现。
- M3 错误 backcheck：late `SU-001956-P0024` 说按摩使血脉流动、产生“飘飘欲仙，欲仙欲死”的感觉；此处没有毒物 owner。
- counter 错误原句：仍断言该 late occurrence 与毒物 same owner。
- 应重新判断：毒物 canonical 只由 `SU-000979-P0047`、`SU-001081-P0040` 等具名毒物 anchor 支撑；晚段必须作为同形成语反例写入，而不是正证。
- 受影响：NOM-000877、REND-002015..2016、TERM-0479、`M3-N2N4-0044` 三 artifact、对应 dossier 与 snapshot。

### 全量同类召回

机器以“锁定 backcheck 的 `Anchor excerpt` 是否包含本项完整中文表层”为召回条件，找到 25 项至少有一个 excerpt 不含完整表层：

`NOM-000051, NOM-000055, NOM-000056, NOM-000057, NOM-000092, NOM-000093, NOM-000094, NOM-000105, NOM-000124, NOM-000131, NOM-000141, NOM-000180, NOM-000197, NOM-000210, NOM-000248, NOM-000250, NOM-000401, NOM-000726, NOM-000735, NOM-000832, NOM-000877, NOM-000881, NOM-001076, NOM-001158, NOM-001311`。

这 25 项不是 25 个已裁定错误：一些 locked excerpt 用字面 `...` 截短，完整 critical paragraph 可能在截断处含表层；一些锚提供的是语义上下文而非逐字首次出现；`SU-000066-P0032` 例如同时含筑基后期与稍后的筑基中期，锁定 excerpt 只因截断未显示后者。合法口径差异必须保留。新的 reviewer 必须打开完整 critical paragraph 逐项裁定，不得由“字符串缺失”自动驳回。

但是，上述五项已由完整 M2 排除规则与可见句法确认是实质错 owner；此外 361 项只有首锚而 counter 声称已验证全书复现。这两个集合证明同类问题不是孤例，必须全量重读，不能只修五项后恢复 77 batch 的 accepted。

## 核心发现三：一个需要回开 M2 owner 的高概率结构问题

### NOM-000227「土遁之术」与 NOM-000233「土遁术」

- 当前分别为 `TERM-0160` / REND-000558 与 `TERM-0165` / REND-000571；两项 canonical 都是 `Earth-Escape Art`，都属 technique，M2 notes 也使用同一句“动用/修炼语境与术法构词共同支持独立技法”。
- `SU-000117-P0001` 的“这土遁之术”在自然汉语中可以是“这门土遁术”的展开说法；`SU-000119-P0022` 又明确把土遁术放入五行遁术系统。现有 M3 family review 只说“Chinese surfaces, anchors, and TERM ledgers remain separate”，却没有给出机制、传承、施术规则或叙事 referent 不同的正证。
- 不同表层、不同首次 anchor 和已经存在两个 TERM row，都不能反过来证明两个概念 owner。按 `termbase-policy.md`，同一概念的表层变体应由 `term-variants.tsv` 管理。
- 建议不是现在强行合并，而是回开 M2：逐次核对全书 `土遁之术`、`土遁术`、`伪土遁术` 和 `五行遁术`，判断 TERM-0160 是否应成为 TERM-0165 的受控表层变体，或是否确有不同传承／机制可维持分立。
- 受影响：NOM-000227、NOM-000233；TERM-0160、TERM-0165；REND-000558..559、REND-000571..573；batch `M3-N2N4-0012` 三 artifact；term-variants 与 snapshot。`Earth-Escape Art` 本身可作为共同候选保留，但在 owner 决定前不能声称两项分别获批。

这是“需要重新判断”，不是本 producer 直接裁定 owner 合并。

## SELECTED_OVERRIDES：81 项逐项处置

81 个 override 已全部对照其旧候选、正式 rationale、M2 义界、N4 family 和最终 rendering。所有 override 都应从 Python 常量迁回可读、可审查的数据／dossier；Python 可以序列化一个已经作出的决定，不能成为决定的唯一原生载体。

下列 42 项的语义纠偏方向有具体中文证据，可以保留为新 counter 的首选候选，但不继承旧 accepted：

`NOM-000028, NOM-000030, NOM-000038, NOM-000093, NOM-000194, NOM-000206, NOM-000272, NOM-000330, NOM-000337, NOM-000340, NOM-000394, NOM-000410, NOM-000413, NOM-000443, NOM-000466, NOM-000477, NOM-000589, NOM-000595, NOM-000603, NOM-000662, NOM-000670, NOM-000754, NOM-000807, NOM-000892, NOM-001036, NOM-001070, NOM-001099, NOM-001104, NOM-001157, NOM-001160, NOM-001162, NOM-001164, NOM-001167, NOM-001204, NOM-001205, NOM-001227, NOM-001242, NOM-001272, NOM-001294, NOM-001301, NOM-001307, NOM-001493`。

“可保留为首选候选”表示其纠偏理由可复用，例如 Reincarnation／Rebirth 分开、Nascent Soul 词族继承、Five-Phase attributive、Cang Incense 不擅自译颜色、Humanward/Earthward/Heavenward triad、有限定的 pinyin，以及把错误 head 纠回 artifact／formation／edict。新 reviewer 仍须把这些形式放回连续英语句子检验。

下列 39 项必须重新做候选比较，旧 override 不能只经形式确认恢复：

`NOM-000014, NOM-000149, NOM-000170, NOM-000173, NOM-000233, NOM-000273, NOM-000305, NOM-000375, NOM-000428, NOM-000556, NOM-000557, NOM-000558, NOM-000591, NOM-000669, NOM-000671, NOM-000702, NOM-000731, NOM-000784, NOM-000820, NOM-000894, NOM-000900, NOM-000901, NOM-000911, NOM-000913, NOM-000935, NOM-000991, NOM-001090, NOM-001128, NOM-001199, NOM-001283, NOM-001293, NOM-001348, NOM-001362, NOM-001389, NOM-001390, NOM-001437, NOM-001490, NOM-001492, NOM-001512`。

重新比较的原因分四类：

1. 连续英语可读性：`Supernormal Power`、`Utmost-Yin Numinous Force`、`Hun-and-Po Jade Slip`、`the Dead Sea of Spiritual Perception`、`Yao-Spirit Jade`、`Yao-Force Crystal` 等容易变成 glossary noun pile，直接触犯“不能只在词表中好看”的冻结品味。
2. 章题是否过度解释或失去含混：`Gold on Cloudglow; One of the Five Phases Missing`、`Hear the Wind, Listen to the Rain; the Soul Remembers Mei`、`Seeker of the Dao: Forget Life, Know Death—Alas`、`Henceforth, Walk the Path of the True Self` 等含 producer 解释性判断，需回到整章揭示顺序与声音。
3. 英语形态和声律：`Ancient God Hide Armor`、`Great Ancient God Cauldron`、`Five Deva Decays` 及各 ordinal、`Threefold Spirit-Splitting Ordeal of the Ancient Dao`、`Heavenly Exalt Nirvana Trial Grounds`、`Grand Heavenly Exalt Sun` 等需实际朗读与句内派生；当前 rationale 主要证明词族一致，未证明文学英语成立。
4. owner／不确定性尚未解：NOM-000233 的 earth-escape owner，NOM-001490 `Nichen Liangjie` 的语义关系，NOM-001512 两类 token/artifact 的标题长度，以及 NOM-001437 的 countable manifestation 都需要新的完整裁决。

42 + 39 恰好覆盖全部 81 个 override，没有遗漏。

## focus_review 与 depth A/B

859 个 focus item 分布在全部 77 个 batch。主要触发原因包括：245 项 M2 high mistranslation risk、99 项 pinyin/semantic world-texture 边界、95 项 head-aware 英语语法重建、79 项 depth D 强反压、70 项高深度来源边界、58 项未确认 Han surname/given split、49 项 depth B 来源／透明度压力、42 项 `尊` title/rank family、35 项 alias/epithet validity、34 项只有一个可用表层 occurrence。另有 replacement-M2 包中的 22 项把风险写在 `remaining_risk` 而没有 `focus_review_reasons`；风险没有丢失，但字段口径不一致。

现有 counter 对 859 项仍是 859 个 accepted，没有一个 `revise`、`split`、`source-insufficient` 或 `owner-reopen`。这说明 focus flag 被转写成“保留但不阻断接受”的模板尾注，没有真正路由文学风险。

全部 129 个 depth A/B 项也都在 focus 集合内。来源 registry 和 N2 disposition 的机械边界大体保留：未发现引用既有本书英文译本、平台目录或 fan glossary 的证据；`attested-professional-correspondence`、`analytical-equivalent` 与 `no-qualified-correspondence-after-search` 在字段层有区分。这部分可作为研究输入保留。

但“有专业 correspondence”不等于所选英文在小说里自然。例如下列 canonical 必须在真实连续文本重试，而不能由研究深度直接批准：

- NOM-000008 `Cultivation of Reality`、NOM-000012 `Cultivation of Immortality`、NOM-000020 `Cultivating the Heart-Mind`：学术 calque 与自然美式文学叙事之间有明显张力。
- NOM-000094 `Hun and Po Souls`：retained terms 与 `Souls` 存在语义／声音上的重复风险。
- NOM-000382 `Domain of Insight`：可能把 `意境` 过度空间化。
- NOM-000485 `Incense and Worship`：更像解释性 bundle，不像可在对白和叙事中派生的 owner 名。
- NOM-000090 `an incense-time`、NOM-000237 `Even Wind and Cloud Change Color`、NOM-000553 `Admiring Attachment`、NOM-001457 `a fury that lifts one's cap`：当前形式在自然度、语域或意外喜剧联想上有直接风险。
- NOM-000913 `Five Deva Decays`：虽然保持 ladder root，却未证明该名词复合在英语中自然；同系列五个 ordinal 也必须一起重审。

这些不是本 producer 提交的替代定名，而是明确的待裁决问题。A/B 研究可保留，英文 selection 不自动保留。

## 跨 owner 碰撞的文学处置

精确中文同形跨 owner 共 10 组：`主魂、吕子浩、天尊、孙云、炼魂、罗睺、许木、道、道果、黄龙`。精确英文同形跨 owner 共 9 组：`Bai Wei, Earth-Escape Art, Heavenly Exalt, Huang Long, Luohou, Lü Zihao, Sun Yun, Xu Mu, Ye Wuyou`。

处置必须分三类，不能因为“碰撞存在”就机械造不同英文：

1. **合法同名／身份借用**：Lü Zihao 原人物与 Wang Lin 借用身份、三个 Xu Mu owner、两个 Huang Long、两个或三个 Sun Yun、Bai Wei、Ye Wuyou 等，英语同形是原文同名事实；正确做法是 entity-aware lookup 和披露区间，不是人为改拼音。
2. **合法语义分义候选**：`道` 的 Dao / One's Dao，`道果` 的 Fruit of the Dao / Dao Fruit，`主魂` 的 Principal Soul / Primary Soul，及 `炼魂` technique / Soul-Refining Order 的不同 head，都有可读中文义界。它们仍需修正错误 backcheck，但不应先合并。
3. **必须重新判断关系**：Earth-Escape Art 两 TERM owner 已单列回开 M2；`天尊` 的早期 personal title 与晚期 countable rank 可以维持两个 semantic owner，却必须说明为何相同 English 仍能靠冠词、复数和句法稳定区分；person/species `Luohou` 需要确认这是原文刻意同名而非神话 identity relation。当前 M3 只写“equal spelling does not merge owners”，不足以完成正面关系判断。

## 合法口径差异与可保留材料

为避免把治理瘦身变成无差别推倒，以下内容应保留：

- 77 batch 的确定性 item 分组、每项 M2/M3 subject、source IDs、候选全集、owner ID 和 artifact hashes；
- M2 critical anchor 与中文义界本身，除本 dossier 明确指出需要回开的 owner／首见；
- N2 来源 registry 和“不声称 whole fictional term attestation”的边界；
- pinyin 人名、同名人物、假身份与别名有效区间；
- producer 中真实 item-specific 的修复理由，尤其 replacement-M2 的 30 项重建；
- 英文候选，而非当前 accepted status。

下列差异不应被当作错误：

- PT/V 前置文本可能早于正文 SU；termbase `first_source_unit` 的口径不能仅凭字符串不同机械判错。一次召回得到 32 个 primary-surface owner 首见不一致，多数属于 PT/V 与旧 termbase 空值／正文口径，需逐项解释；TERM-0009 是本轮已确认的真实漂移。
- 一个 item 只有一个有效 occurrence 并不构成缺陷；缺陷是明知没有中晚复现仍伪造三点或声称已验证全书复现。
- 同名人物共享同一 pinyin 是原书事实，不是 owner collision bug。
- canonical 与句内语法 realization 可以不同；问题是必须由已批准 derivative 和语境证明，不能由代码硬凑字符串。

## 建议修复范围与顺序

1. 将全部 77 个现有 M3 adjudication 视作需要 supersede/reopen；保留其字节作为历史，不覆盖。
2. 首先回开六个优先对象：NOM-000188、NOM-000540/NOM-001494、NOM-001464、NOM-000059、NOM-000877，以及 NOM-000227/NOM-000233 owner relation。前五类是已确认错误，第六类是必须重新判断。
3. 对 25-item anchor recall 打开完整 critical paragraph；对 361 个 first-anchor-only item 明确记录“只有一个有效 occurrence”或补入真正 owner-resolved recurrence。禁止再用子串、地名、宗门、普通成语或另一 owner 凑 early/middle/late。
4. 把 81 个 override 从 Python 常量迁为可读 adjudication input；按本 dossier 的 42 个首选候选／39 个重新比较分流。
5. 对全部 859 focus 与 129 depth A/B 执行真实 item-level counter-review。counter 必须允许 `accept / revise / reject / split-owner / reopen-source`，并对 producer 的 remaining uncertainty 给出具体 disposition。
6. 对其余 638 项仍按 77 batch 完成独立反审与 adjudication；可以简洁，但不得用一个全局接受模板代替逐项争点。
7. 新 adjudicator 必须读 producer 和新 counter 的锁定输出，并能作与 counter 不同的 disposition；确定性代码只负责集合、hash、link、coverage、staleness 和事务写入。
8. 在新的 M3 PROJECT chain 完成前，不把当前 M3 snapshot 当作 M4/M5 的无条件 canonical authority；下游是否 stale 由根任务按正式治理事务处理，本 producer 不直接改状态。

## 残余风险

本轮没有重新翻译 1,526 个词，也没有查询任何既有英文版本。它证明的是现有 acceptance 机制失效，并锁定了六类具体重开范围；它不声称本 dossier 列出的自然度问题已经有唯一替代答案。

最大残余风险有三项：

1. 现有 M4 pilot 已按 M3 canonical 使用若干术语；M3 重裁可能使 pilot 和 style evidence 局部 stale，必须按依赖关系处理，不能为了保住 M4 而倒逼 M3 维持旧词。
2. 1,526 项中仍可能存在本轮未显性的错 owner 或不自然 canonical；由于所有 batch 的 counter/adjudication 同一模板，不能用“未被本 dossier 点名”推定安全。
3. 去除自动接受后，项目仍应保留批次化工作；瘦身的目标是减少空 dossier 和假裁决，而不是取消 source ID、owner、候选、独立反审和可追溯性。

Producer 最终建议：保留研究与候选，撤销对现有自动合成 adjudication 的文学信赖；从已确认的五项错 backcheck和一组 owner relation 开始，重建全部 77 个 M3 batch 的真实 counter/adjudication 链。
