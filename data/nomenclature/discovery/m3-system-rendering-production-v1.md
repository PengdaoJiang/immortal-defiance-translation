# M3 概念与术法系统 N3/N4 文学定名生产包 v1

## 结论

本包严格覆盖正式 active items 中 `kind ∈ {cultural-concept, realm, ability, technique, formation, other}` 的 445 项，只是 discovery producer proposal，不改正式 TSV、termbase、receipts、milestone 或 gate。每项均读取正式 M2 义界和 critical 锚；A/B 项另绑定已锁定的 `m3-core-english-precedents-v1.jsonl` N2 边界。未读取或采用现有 termbase 英文占位。

- 精确范围：ability 57；cultural-concept 78；formation 43；other 39；realm 73；technique 155。
- N2 绑定（仅本范围 A/B）：attested 33；analytical 22；no-match 15。
- focus review：211；非 focus：234。
- JSONL SHA-256：`b66048c640b5d90a57d3d112476c967dd30eb3ca2aadd2a7bee2b091515dd9e3`。
- 禁源：既有《仙逆》英译、平台目录、小说站、fan wiki/glossary、搜索摘要、AI/MT 均未咨询或采用。

## 九个 N4 family

| family_id | 系统 | 受控根 | 禁止吞并 | 覆盖项数 |
|---|---|---|---|---:|
| FAM-M3-01-CULTIVATION-PATHS | cultivation pathways | Cultivation of Reality, Cultivation of Immortality, Cultivating the Dao | generic cultivation for every root; training; leveling; self-improvement | 9 |
| FAM-M3-02-REALM-LADDER | realm ladder and ordeals | stage, realm, tribulation, decay, impairment | level as universal suffix; rank as universal suffix; generic breakthrough; power tier | 73 |
| FAM-M3-03-DAO-HONOR | Dao, Way, and honorific rank | Dao, Way, Exalted, Celestial Exalted | Tao as an untracked variant; path for every Dao owner; lord for every honorific; god for every honorific | 41 |
| FAM-M3-04-SPIRIT-SOUL-QI | spirit, soul, consciousness, numinous force, and qi | Original Spirit, Spiritual Perception, soul, hun, po, numinous, qi | spirit for every shen, hun, po, or ling root; soul for every shen, hun, po, or ling root; energy for every qi; mana; aura for every qi | 103 |
| FAM-M3-05-COSMIC-CAUSALITY | causality, rebirth, life/death, Origin, Insight Domain, and Way of Heaven | Karma, Rebirth, Life and Death, Origin, Domain of Insight, Way of Heaven | fate for every causal relation; samsara for a single rebirth; source for every Origin; artistic conception for Insight Domain; divine law for Way of Heaven | 89 |
| FAM-M3-06-IMMORTAL-DEMON-BUDDHA | immortal, yao, demonic, Buddha, Asura, Chan, and Nirvana | Immortal, Yao, Demonic, Buddha, Asura, Chan, Nirvana | demon for both yao and mo; god for immortal; Zen in a Chinese setting without reason; Nirvana as a synonym for resurrection; devil as a universal mo rendering | 44 |
| FAM-M3-07-TECHNIQUES-ABILITIES | arts, methods, formulas, and operative abilities | Art, Method, Formula, Power, Perception, Intent | magic for every fa or shu root; power for every ability; spell for every technique; skill; move | 212 |
| FAM-M3-08-RESTRICTIONS-SEALS | restrictions, seals, curses, marks, and patterns | Restriction, Seal, Curse, Mark, Pattern | seal for every jinzhi root; formation for every restriction; spell; rune for every mark; curse for every prohibition | 39 |
| FAM-M3-09-FORMATION-ARRAYS | formations and arrays | Formation, Array, Domain, Wheel, Mirror | magic circle; spell circle; array for every zhen root without register review; barrier for every formation; domain for every formation | 43 |

九系中特意把禁制/封印与阵法/阵列拆开：前者是控制、封闭、诅咒或印记机制，后者是构造出的空间系统。含 Dao、Spirit、Soul、Qi、Origin、Nirvana 等根的术法可同时进入 secondary family，但仍只有一个 primary owner category。

### 跨包专名根检查

| family_id | 跨包受控根 | 本包成员 | producer 结论 |
|---|---|---|---|
| `ethnonym.daogu` | `Daogu`＝道古族群、世系、政体、血脉、肉身及其继承力量/术法 | NOM-001195 道古气；NOM-001210 道古化命术 | 分别定为 `Daogu Qi`、`Daogu Life-Transforming Art`；不得拆成 *Ancient Dao*，并须与 world/residual 的 Daogu Lineage/Clan/Imperial City 等同根回代。 |
| `toponym.luotian` | `Luotian`＝罗天星域、其修士及派生专名 | NOM-001193 罗天幻镜 | 定为 `Luotian Mirror of Illusion`；M2 已说明是罗天修士布置的镜形术阵，不得拆成 *All-Heaven*。 |
| `lexeme.seven-hued` | `Seven-Hued`＝七彩力量及其跨类别派生专名 | NOM-001303 七彩劫；NOM-001361 七彩三变 | 分别定为 `Seven-Hued Tribulation`、`Three Seven-Hued Transformations`；与 name/world/residual 的 title/place/artifact/living-name 根一致，*Seven-Colored* 只留作被拒对照。 |
| `proper.tianniu` | `Tianniu`＝天牛本体、魂、洲、器物与职位的单一专名根 | NOM-001352 天牛魂 | 定为 `Tianniu Soul`；“天外之牛”词源可在叙述解释，但不得以 *Heavenly Bull* 取代 canonical root。 |
| `ethnonym.ancient-god` | `Ancient God`＝古神族及派生构词的开放专名复合词 | NOM-000493 古神之气 | 定为 `Ancient God Qi`；与 inheritance/artifact/place 等同根，不因前置修饰功能改写成 *Ancient-God*。 |
| `title.thunder-immortal` | `Thunder Immortal`＝雷仙称号、制度与派生建筑/阵法的开放专名复合词 | NOM-000748 雷仙大阵 | 定为 `Great Thunder Immortal Formation`；与 Hall/Order/Envoy/title 同根，禁用竞争拼法 *Thunder-Immortal*。 |

另有冻结 owner 约束：TERMVAR-0001 已把 NOM-000053 凝气期固定为 NOM-000052/TERM-0005 凝气的 explicit-realm-form。两项 canonical 均为 `Qi Condensation`；中文 `期` 只授权语境派生 *the Qi Condensation stage*，不另建 owner 或 preferred form。

## 境界阶梯防冲突

- `early-cultivation`：Qi Condensation → Foundation Establishment → Elixir Formation → Nascent Soul → Spirit Transformation → Nascent-Soul Transformation → Ascendant Stage
- `three-nirvana-realms`：Nirvana Scrying → Nirvana Purification → Nirvana Shattering
- `four-void-realms`：Void Nirvana → Void Spirit → Void Mystery → Void Tribulation
- `five-devas-decays`：First Decay of the Devas → Second Decay of the Devas → Third Decay of the Devas → Fourth Decay of the Devas → Fifth Decay of the Devas
- `heaven-treading`：Heaven-Treading Path → Half-Step Heaven-Treading Realm → Heaven-Treading Realm

仅记录中文正式清单明确支持的局部序列；不把三损、劫、衰、门、路等不同机制强拼成一条总等级。初/中/后、半步、之上及序数项均回指 parent item，不另造根。

## 自检

- exact set：445/445，item_id 与 record_id 均唯一。
- 空值：selected 0；候选少于 2 项 0；七维缺项 0；早中晚探针缺项 0。
- 重复：selected 英文规范化后仅 1 组预期同形（NOM-000052/NOM-000053=`Qi Condensation`，同一冻结 owner）；独立 owner 重复 0；单项候选重复 0。
- 英文 Latin：selected 与所有 candidate 中 CJK 命中 0。
- 同形异义：两个 `道` owner 分别为 `Dao` 与 `One's Dao`，未合并；`Daogu` 族名根与普通 Dao/Way 系不合并；`Luotian` 专名根与普通 *all heaven* 组合义不合并。
- family：九个 family 均被实际引用；每项至少一个 family。
- M1：正式三条不可唯一恢复项均不在本轮六 kind 范围，本包未暗中引入任何 `unresolvable-source` owner。
- N4：每项含 early 锁定锚、middle 与 late 表面串挑战探针；后两者明确要求重新确认 owner，绝不把同形命中冒充复现。

## 高风险边界

- `Domain of Insight` 不继承审美学的 *artistic conception*；`Nirvana` 保留源词但不等于佛教涅槃或通用复活。
- `Original Spirit`、`Spiritual Perception`、Soul、Hun、Po、Numinous、Qi 各有独立词根；禁止统一写成 generic spirit/soul/energy。
- Immortal、Yao、Demonic、Buddha、Asura、Chan 各自分系；Yao 与 Demonic 不合并。
- Art、Method、Formula、Restriction、Seal、Curse、Formation 不互作通用后缀。
- `Daogu` 只承载 M2 已证明的道古族群/血脉/政体根，禁止 *Ancient Dao* 分解；`Luotian` 只承载罗天星域词族，禁止 *All-Heaven* 分解。
- `Seven-Hued`、`Tianniu`、开放复合词 `Ancient God` 与 `Thunder Immortal` 均按跨包唯一根回代；颜色近义、词源直译和临时连字符不得成为自由变体。
- `Qi Condensation Stage` 仅是 NOM-000053 在具体句法中的可用 stage 派生，不是独立 canonical rendering。
- `Laws of Xiangang`、`Nine-Annihilation Litian Formation`、`Zilin Faith Art` 等保守保留不确定专名组件，并已进入 focus review。

## Natural-English grammar correction audit

The independent cross-package preflight exposed deterministic derivative corruption in the original discovery generator. The producer reread every affected selected form and replaced the visible proposal fields rather than hiding the repair only in formal synthesis.

- M3XFA-0015 plural exact set: 89 unique items = 49 mass/proper/already-plural/ordinal-or-clausal invariants + 40 genuine top-level-head plurals.
- M3XFA-0015 attributive exact set: 12 unique items = 8 natural article-free pre-head forms + 4 coordinated/clausal forms with no independent attributive.
- Plural rule: in `HEAD of COMPLEMENT`, only the actual top-level head may inflect; complements remain unchanged. Proper, mass, ordinal-stage, complete-clause, and already-plural citation forms remain invariant.
- Attributive rule: articles and commas are never welded into whole-string hyphen chains. Coordinated/clausal names use apposition, an of-genitive, or an item-specific syntactic recast.
- Traceability: each affected JSONL record now contains `grammar_correction_audit` with its previous and corrected forms; both duplicated grammar paths carry the same corrected value.

Plural A-only IDs (27): `000011, 000014, 000016, 000033, 000036, 000075, 000080, 000094, 000112, 000388, 000409, 000503, 000511, 000575, 000578, 000601, 000726, 000743, 000830, 000936, 000952, 001050, 001051, 001130, 001178, 001224, 001361`.

Plural B-only IDs (47): `000008, 000012, 000062, 000110, 000197, 000205, 000215, 000222, 000283, 000382, 000394, 000411, 000420, 000465, 000491, 000551, 000576, 000582, 000708, 000746, 000751, 000812, 000919, 001060, 001061, 001076, 001079, 001084, 001102, 001103, 001120, 001142, 001152, 001170, 001187, 001207, 001222, 001223, 001239, 001241, 001244, 001251, 001256, 001311, 001375, 001437, 001469`.

Plural A/B overlap IDs (15): `000216, 000291, 000678, 000900, 000901, 000911, 000913, 000935, 001019, 001090, 001110, 001150, 001189, 001295, 001476`.

Attributive IDs (12): `000112, 000136, 000197, 000388, 000727, 001015, 001073, 001111, 001130, 001224, 001255, 001256`.

## 逐项索引

| item_id | kind | D | 中文 | selected | primary family | focus |
|---|---|---:|---|---|---|---:|
| NOM-000006 | cultural-concept | A | 道 | Dao | FAM-M3-03-DAO-HONOR | yes |
| NOM-000008 | cultural-concept | A | 修真 | Cultivation of Reality | FAM-M3-01-CULTIVATION-PATHS | yes |
| NOM-000011 | ability | D | 仙法 | Immortal Methods | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000012 | cultural-concept | A | 修仙 | Cultivation of Immortality | FAM-M3-01-CULTIVATION-PATHS | yes |
| NOM-000013 | cultural-concept | A | 修道 | Cultivating the Dao | FAM-M3-01-CULTIVATION-PATHS | yes |
| NOM-000014 | ability | B | 神通 | Supernormal Powers | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000015 | cultural-concept | A | 道 | One's Dao | FAM-M3-03-DAO-HONOR | yes |
| NOM-000016 | technique | C | 道法 | Dao Arts | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000019 | technique | C | 夺基 | Foundation Seizure | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000020 | cultural-concept | A | 修心 | Cultivating the Heart-Mind | FAM-M3-01-CULTIVATION-PATHS | yes |
| NOM-000029 | realm | B | 元婴 | Nascent Soul | FAM-M3-02-REALM-LADDER | yes |
| NOM-000033 | ability | B | 仙术 | Immortal Arts | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000036 | ability | B | 法术 | Arcane Arts | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000048 | ability | B | 神识 | Spiritual Perception | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000049 | cultural-concept | A | 灵气 | Spiritual Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000051 | technique | B | 功法 | Cultivation Method | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000052 | realm | B | 凝气 | Qi Condensation | FAM-M3-02-REALM-LADDER | yes |
| NOM-000053 | realm | C | 凝气期 | Qi Condensation | FAM-M3-02-REALM-LADDER | yes |
| NOM-000054 | realm | B | 筑基 | Foundation Establishment | FAM-M3-02-REALM-LADDER | yes |
| NOM-000055 | realm | B | 结丹 | Elixir Formation | FAM-M3-02-REALM-LADDER | yes |
| NOM-000056 | realm | C | 结丹期 | Elixir Formation Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000057 | technique | C | 搜魂术 | Soul-Searching Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000059 | realm | B | 化神 | Spirit Transformation | FAM-M3-02-REALM-LADDER | yes |
| NOM-000062 | cultural-concept | C | 散功 | Dissolution of Cultivation | FAM-M3-01-CULTIVATION-PATHS | no |
| NOM-000063 | technique | C | 引力术 | Attraction Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000065 | technique | C | 地裂术 | Earth-Rending Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000066 | ability | C | 灵力 | Numinous Force | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000067 | realm | C | 筑基期 | Foundation Establishment Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000072 | realm | C | 元婴期 | Nascent Soul Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000074 | technique | B | 禁制 | Restriction | FAM-M3-08-RESTRICTIONS-SEALS | yes |
| NOM-000075 | formation | B | 阵法 | Formation Arts | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000076 | ability | C | 剑气 | Sword Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000080 | cultural-concept | A | 五行 | Five Phases | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000087 | ability | C | 寒气 | Frost Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000093 | cultural-concept | B | 轮回 | Rebirth | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000094 | cultural-concept | A | 魂魄 | Hun and Po Souls | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000095 | realm | B | 婴变 | Nascent-Soul Transformation | FAM-M3-02-REALM-LADDER | yes |
| NOM-000096 | realm | C | 婴变期 | Nascent-Soul Transformation Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000097 | realm | C | 化神期 | Spirit Transformation Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000103 | technique | D | 莲花剑气 | Lotus Sword Qi | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000105 | cultural-concept | A | 因果 | Karma | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000110 | realm | C | 凝气十四层 | Fourteenth Layer of Qi Condensation | FAM-M3-02-REALM-LADDER | no |
| NOM-000112 | cultural-concept | A | 黄泉 | The Yellow Springs | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000113 | ability | C | 阴寒灵力 | Yin-Cold Numinous Force | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000114 | formation | C | 护山大阵 | Great Mountain-Guarding Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000115 | formation | C | 无形化虚大阵 | Great Formless Void-Transformation Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000121 | technique | C | 相面之术 | Physiognomy Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000122 | cultural-concept | A | 修罗 | Asura | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | yes |
| NOM-000123 | technique | C | 火球术 | Fireball Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000126 | technique | D | 化神术 | Spirit-Transformation Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000129 | realm | C | 结丹后期 | Late Elixir Formation | FAM-M3-02-REALM-LADDER | no |
| NOM-000130 | technique | C | 血炼之法 | Blood-Refining Method | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000131 | realm | C | 筑基中期 | Middle Foundation Establishment | FAM-M3-02-REALM-LADDER | no |
| NOM-000132 | realm | C | 筑基后期 | Late Foundation Establishment | FAM-M3-02-REALM-LADDER | no |
| NOM-000136 | cultural-concept | A | 魔道 | The Demonic Path | FAM-M3-03-DAO-HONOR | yes |
| NOM-000140 | cultural-concept | B | 炉鼎 | Human Crucible | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000141 | cultural-concept | B | 灵魂 | Soul | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000144 | ability | C | 阴寒之气 | Yin-Cold Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000146 | formation | D | 小迷踪 | Lesser Bewildering-Traces Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000147 | cultural-concept | C | 诡功 | Uncanny Cultivation | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000148 | realm | C | 筑基初期 | Early Foundation Establishment | FAM-M3-02-REALM-LADDER | no |
| NOM-000150 | realm | C | 元婴中期 | Middle Nascent Soul | FAM-M3-02-REALM-LADDER | no |
| NOM-000151 | technique | C | 极境 | Apex State | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000152 | realm | C | 元婴后期 | Late Nascent Soul | FAM-M3-02-REALM-LADDER | no |
| NOM-000153 | realm | C | 始境 | Beginning Realm | FAM-M3-02-REALM-LADDER | yes |
| NOM-000157 | formation | C | 传送阵 | Transport Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000167 | realm | C | 元婴初期 | Early Nascent Soul | FAM-M3-02-REALM-LADDER | no |
| NOM-000177 | realm | C | 化神后期 | Late Spirit Transformation | FAM-M3-02-REALM-LADDER | no |
| NOM-000181 | realm | C | 假丹境界 | False-Elixir Realm | FAM-M3-02-REALM-LADDER | no |
| NOM-000183 | realm | C | 结丹初期 | Early Elixir Formation | FAM-M3-02-REALM-LADDER | no |
| NOM-000185 | realm | C | 结丹中期 | Middle Elixir Formation | FAM-M3-02-REALM-LADDER | no |
| NOM-000188 | technique | C | 炼魂 | Soul Refining | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000191 | technique | C | 瞬移之术 | Instant-Shift Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000193 | realm | C | 化神中期 | Middle Spirit Transformation | FAM-M3-02-REALM-LADDER | no |
| NOM-000197 | cultural-concept | A | 天道 | The Way of Heaven | FAM-M3-03-DAO-HONOR | yes |
| NOM-000198 | cultural-concept | A | 道心 | Dao-Heart | FAM-M3-03-DAO-HONOR | yes |
| NOM-000205 | cultural-concept | C | 界律法则 | Laws of Realm Order | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000207 | formation | D | 龟甲玄灭阵 | Tortoise-Shell Mystic-Annihilation Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000209 | cultural-concept | C | 渡劫 | Undergoing Tribulation | FAM-M3-01-CULTIVATION-PATHS | no |
| NOM-000210 | cultural-concept | A | 本源 | Origin | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000211 | ability | C | 极境神识 | Apex Spiritual Perception | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000214 | cultural-concept | A | 悟道 | Awakening to the Dao | FAM-M3-03-DAO-HONOR | yes |
| NOM-000215 | technique | C | 神道之术 | Art of the Divine Way | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000216 | cultural-concept | C | 识海 | Sea of Consciousness | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000221 | cultural-concept | A | 元神 | Original Spirit | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000222 | technique | C | 炼器之术 | Art of Artifact Refining | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000223 | technique | C | 神道术 | Divine-Way Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000227 | technique | C | 土遁之术 | Earth-Escape Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000230 | technique | C | 大自在修罗术 | Great Unbound Asura Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000231 | technique | C | 伪土遁术 | False Earth-Escape Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000232 | technique | C | 五行遁术 | Five-Phase Escape Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000233 | technique | C | 土遁术 | Earth-Escape Technique | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000235 | technique | C | 炼器术 | Artifact-Refining Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000240 | formation | C | 锁国大阵 | Great Nation-Locking Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000243 | formation | D | 噬血天魔阵 | Blood-Devouring Celestial-Demon Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000247 | technique | C | 死咒术 | Death-Curse Art | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000248 | ability | C | 杀气 | Killing Aura | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000249 | ability | C | 死气 | Death Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000250 | formation | C | 九离尸骨阵 | Nine-Severance Bone-Corpse Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000255 | formation | D | 九离龙蛟阵 | Nine-Severance Dragon-Floodwyrm Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000264 | formation | C | 斗龙大阵 | Great Dragon-Battling Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000276 | technique | C | 逆流术 | Counterflow Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000278 | formation | C | 古传送阵 | Ancient Transport Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000279 | other | C | 雾气化海 | Mist Becoming Sea | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000283 | ability | C | 神通之术 | Art of Supernormal Power | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000285 | technique | C | 缩地成寸 | Shrink Earth to an Inch | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000289 | cultural-concept | A | 禅 | Chan | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | yes |
| NOM-000291 | technique | C | 禁制之术 | Art of Restrictions | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000292 | realm | C | 化神初期 | Early Spirit Transformation | FAM-M3-02-REALM-LADDER | no |
| NOM-000296 | cultural-concept | B | 怨气 | Resentful Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000299 | technique | C | 玄天魔欲诀 | Mystic-Heaven Demonic-Desire Formula | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000301 | cultural-concept | C | 古神传承 | Ancient God Inheritance | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000302 | technique | C | 古神诀 | Ancient God Formula | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000304 | technique | D | 墨流化神术 | Inkflow Spirit-Transformation Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000306 | technique | C | 夺灵术 | Numinous-Seizing Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000309 | cultural-concept | A | 乾坤 | Heaven and Earth | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000318 | technique | C | 上古禁术 | Ancient Forbidden Art | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000319 | cultural-concept | C | 天劫 | Heavenly Tribulation | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000326 | ability | C | 煞气 | Baleful Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000331 | technique | C | 炼丹之术 | Elixir-Refining Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000333 | cultural-concept | A | 佛 | Buddha | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | yes |
| NOM-000340 | ability | D | 初婴之气 | First-Infant Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000348 | cultural-concept | A | 祭天 | Sacrifice to Heaven | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000350 | cultural-concept | A | 阴阳 | Yin and Yang | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000351 | cultural-concept | B | 血祭 | Blood Sacrifice | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000354 | cultural-concept | C | 结婴 | Forming the Nascent Soul | FAM-M3-01-CULTIVATION-PATHS | no |
| NOM-000355 | realm | B | 问鼎 | Ascendant Stage | FAM-M3-02-REALM-LADDER | yes |
| NOM-000361 | formation | C | 上古传送阵 | Primordial Transport Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000369 | cultural-concept | A | 浩然之气 | Flood-Like Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000372 | cultural-concept | B | 顿悟 | Sudden Awakening | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000374 | realm | C | 婴变初期 | Early Nascent-Soul Transformation | FAM-M3-02-REALM-LADDER | no |
| NOM-000375 | other | C | 五彩极境 | Five-Colored Apex Domain | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000379 | cultural-concept | C | 化凡 | Transformation into a Mortal | FAM-M3-01-CULTIVATION-PATHS | no |
| NOM-000382 | cultural-concept | A | 意境 | Domain of Insight | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000388 | cultural-concept | C | 岁月 | The Passing Years | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000394 | cultural-concept | C | 轮回天道 | Heavenly Way of Rebirth | FAM-M3-03-DAO-HONOR | no |
| NOM-000401 | ability | C | 仙界之气 | Immortal-Realm Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000402 | cultural-concept | A | 飞升 | Ascension | FAM-M3-01-CULTIVATION-PATHS | yes |
| NOM-000409 | realm | C | 三损 | Three Impairments | FAM-M3-02-REALM-LADDER | no |
| NOM-000410 | cultural-concept | B | 转世 | Reincarnation | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000411 | ability | C | 天地之力 | Force of Heaven and Earth | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000414 | ability | C | 兽魂 | Beast Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000419 | realm | C | 问鼎初期 | Early Ascendant Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000420 | cultural-concept | C | 天道开启 | Opening of the Way of Heaven | FAM-M3-03-DAO-HONOR | no |
| NOM-000422 | ability | C | 仙气 | Immortal Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000424 | other | C | 幻相 | Illusory Aspect | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000428 | cultural-concept | A | 造化 | Transformative Opportunity | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000435 | realm | C | 婴变中期 | Middle Nascent-Soul Transformation | FAM-M3-02-REALM-LADDER | no |
| NOM-000438 | realm | C | 婴变后期 | Late Nascent-Soul Transformation | FAM-M3-02-REALM-LADDER | no |
| NOM-000441 | cultural-concept | A | 闻道 | Hear the Way | FAM-M3-03-DAO-HONOR | yes |
| NOM-000444 | ability | C | 奴印 | Slave Seal | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000445 | cultural-concept | C | 残魂 | Remnant Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000448 | cultural-concept | C | 仙力 | Immortal Force | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | no |
| NOM-000461 | ability | C | 妖气 | Yao Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000465 | cultural-concept | A | 天命 | Mandate of Heaven | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000466 | ability | C | 主魂 | Sovereign Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000468 | formation | C | 聚灵阵 | Numinous-Gathering Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000470 | technique | C | 魂幡之术 | Soul-Banner Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000475 | technique | C | 抽魄之术 | Po-Extraction Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000476 | technique | D | 绿丹大法 | Great Green-Elixir Method | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000478 | technique | C | 锁神之术 | Spirit-Locking Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000479 | formation | C | 通天大阵 | Great Heaven-Reaching Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000480 | technique | C | 炼体之术 | Body-Refining Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000482 | cultural-concept | A | 孺慕 | Filial Affection | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000485 | cultural-concept | A | 香火 | Incense and Worship | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000487 | formation | C | 朱雀奇阵 | Vermilion Bird Wondrous Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000488 | formation | C | 朱雀阵 | Vermilion Bird Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000489 | technique | C | 朱雀印 | Vermilion Bird Seal | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000491 | cultural-concept | A | 道统 | Transmission of the Way | FAM-M3-03-DAO-HONOR | yes |
| NOM-000492 | cultural-concept | C | 命魂 | Life Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000493 | ability | C | 古神之气 | Ancient God Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000494 | technique | C | 朱雀诀 | Vermilion Bird Formula | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000497 | formation | C | 朱雀玄阵 | Vermilion Bird Mystic Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000501 | realm | C | 问鼎之上 | Beyond the Ascendant Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000502 | realm | C | 碎涅 | Nirvana Shattering | FAM-M3-02-REALM-LADDER | no |
| NOM-000503 | realm | C | 碎涅三境 | Three Nirvana Realms | FAM-M3-02-REALM-LADDER | no |
| NOM-000504 | realm | C | 净涅 | Nirvana Purification | FAM-M3-02-REALM-LADDER | no |
| NOM-000505 | realm | C | 窥涅 | Nirvana Scrying | FAM-M3-02-REALM-LADDER | no |
| NOM-000506 | realm | C | 窥涅初期 | Early Nirvana Scrying | FAM-M3-02-REALM-LADDER | no |
| NOM-000507 | realm | C | 碎涅期 | Nirvana-Shattering Stage | FAM-M3-02-REALM-LADDER | no |
| NOM-000511 | cultural-concept | A | 祭祀 | Ritual Offerings | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000515 | cultural-concept | C | 朱雀传承 | Vermilion Bird Inheritance | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000517 | technique | D | 万幻天魔道 | Myriad-Illusion Celestial-Demon Dao | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000524 | technique | C | 困封咒 | Confining Seal Curse | FAM-M3-08-RESTRICTIONS-SEALS | yes |
| NOM-000526 | cultural-concept | A | 菩提 | Bodhi | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | yes |
| NOM-000531 | ability | D | 极品仙术 | Supreme-Grade Immortal Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000534 | ability | C | 剑意 | Sword Intent | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000536 | ability | C | 魔气 | Demonic Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000538 | ability | C | 妖力 | Yao Force | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000539 | technique | C | 九转炼仙诀 | Nine-Turn Immortal-Refining Formula | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000540 | cultural-concept | B | 道果 | Fruit of the Dao | FAM-M3-03-DAO-HONOR | yes |
| NOM-000541 | technique | C | 引仙术 | Immortal-Summoning Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000545 | ability | C | 意境入体 | Embodied Insight Domain | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000546 | technique | C | 禁制印诀 | Restriction-Seal Formula | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000547 | technique | C | 杀戮仙诀 | Immortal-Slaughter Formula | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000550 | technique | C | 杀戮剑诀 | Slaughter Sword Formula | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000551 | ability | C | 生之烙印 | Brand of Life | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000553 | cultural-concept | B | 濡慕 | Admiring Attachment | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000559 | technique | C | 魔禁 | Demonic Restriction | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000560 | technique | C | 炼魂术 | Soul-Refining Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000562 | technique | C | 古神之术 | Ancient God Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000564 | ability | C | 杀戮之气 | Slaughter Qi | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000565 | cultural-concept | C | 魔之念 | Demonic Thought | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000567 | cultural-concept | C | 血魂 | Blood Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000574 | technique | D | 仙禁 | Immortal Restriction | FAM-M3-08-RESTRICTIONS-SEALS | yes |
| NOM-000575 | technique | C | 梅花十八禁 | Eighteen Plum-Blossom Restrictions | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000576 | technique | D | 巨灵九修 | Nine Cultivations of the Giant Spirit | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000578 | cultural-concept | A | 八卦 | Eight Trigrams | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000579 | ability | D | 龙气 | Dragon Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000582 | cultural-concept | C | 杀戮道 | Dao of Slaughter | FAM-M3-03-DAO-HONOR | no |
| NOM-000583 | technique | C | 转轮之术 | Turning-Wheel Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000584 | technique | D | 妖燃 | Yao Ignition | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000590 | cultural-concept | B | 道念 | Thought of the Dao | FAM-M3-03-DAO-HONOR | yes |
| NOM-000593 | cultural-concept | A | 天威 | Heaven's Might | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000594 | cultural-concept | C | 问鼎之悟 | Insight into Ascendance | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000595 | cultural-concept | A | 元气 | Original Breath | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-000599 | realm | B | 阴虚 | Yin Void | FAM-M3-02-REALM-LADDER | yes |
| NOM-000601 | technique | C | 道化黄泉 | Dao Transforms the Yellow Springs | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000602 | technique | C | 凝化泉魂 | Condense the Spring Soul | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000604 | ability | C | 第二元神 | Second Original Spirit | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-000605 | technique | C | 大挪移之术 | Great Translocation Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000609 | realm | B | 阳实 | Yang Substance | FAM-M3-02-REALM-LADDER | yes |
| NOM-000611 | formation | C | 第二道封印 | Second Seal | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000614 | cultural-concept | C | 元力 | Origin Force | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000615 | formation | C | 三才剑阵 | Three Powers Sword Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000618 | technique | C | 定身术 | Body-Stilling Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000626 | formation | D | 炼仙化魔大阵 | Great Immortal-Refining Demon-Transforming Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000632 | technique | C | 斩罗诀 | Luo-Severing Formula | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000633 | formation | C | 七星剑阵 | Seven-Star Sword Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000660 | technique | C | 换血大法 | Great Blood-Exchange Method | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000670 | technique | C | 心意五行诀 | Heart-Intent Five-Phases Formula | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000678 | cultural-concept | C | 规则之力 | Force of the Rules | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000697 | technique | C | 雷元术 | Thunder-Origin Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000704 | technique | C | 道魇 | Dao Nightmare | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000708 | ability | C | 雷的规则 | Rule of Thunder | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000717 | ability | C | 因果意境 | Causality Insight Domain | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000718 | technique | D | 寂灭指 | Extinction Finger | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000719 | technique | D | 化魔指 | Demon-Transforming Finger | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000723 | ability | C | 魔莲 | Demon Lotus | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000726 | technique | C | 四大禁术 | Four Great Forbidden Arts | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000727 | cultural-concept | C | 禁 | The Prohibition | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000728 | technique | C | 破灭禁 | Annihilation Restriction | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000729 | cultural-concept | C | 虚 | Void | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000738 | ability | C | 黑龙印记 | Black Dragon Mark | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000743 | technique | C | 撒豆成兵 | Scatter Beans into Soldiers | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000746 | ability | C | 雷之本源 | Origin of Thunder | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000748 | formation | C | 雷仙大阵 | Great Thunder Immortal Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000751 | ability | C | 呼风之术 | Art of Summoning Wind | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000761 | technique | C | 封纹 | Sealing Pattern | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000770 | technique | D | 搜神术 | Spirit-Seeking Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000775 | formation | C | 九绝损神阵 | Ninefold Severance Spirit-Harming Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000776 | technique | C | 损神印 | Spirit-Harming Seal | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000779 | formation | C | 雷域 | Thunder Domain | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000780 | technique | C | 古神碎星 | Ancient God Star-Shattering | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000781 | technique | C | 梦道 | Dream Dao | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000787 | technique | C | 九曲天刀 | Nine-Bend Heavenly Blade | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000795 | technique | C | 接神术 | Spirit-Receiving Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000796 | technique | C | 七夕术 | Qixi Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000807 | ability | C | 玄空兵界 | Mystic-Void Armament Domain | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000808 | technique | C | 画地为牢 | Draw Earth into a Prison | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000812 | ability | C | 唤雨之术 | Art of Calling Rain | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000820 | formation | C | 百万兽血锁天神 | Million-Beast Blood Heaven-Locking Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000825 | other | C | 次空涅 | Lesser Void Nirvana | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000826 | technique | C | 古神傀儡之术 | Ancient God Puppet Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000829 | formation | C | 吞阵 | Devouring Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000830 | formation | C | 封界九十九阵 | Ninety-Nine Realm-Sealing Formations | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-000832 | other | C | 月牙印记 | Crescent Mark | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000842 | technique | C | 幽冥引路 | Netherworld Guidance | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000849 | technique | C | 双欲仙诀 | Twin-Desire Immortal Formula | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000857 | cultural-concept | B | 真阳 | True Yang | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000860 | other | C | 日月印记 | Sun-and-Moon Mark | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000868 | other | C | 青龙印记 | Azure Dragon Mark | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000875 | technique | C | 残夜 | Waning Night | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000876 | technique | C | 尸卫 | Corpse Guardian | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000884 | technique | C | 蕴灵 | Numinous Gestation | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000885 | technique | C | 炼魂成仙 | Refine the Soul into an Immortal | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000886 | technique | C | 仙魄 | Immortal Po | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000892 | technique | C | 梵天 | Brahma Heaven | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000894 | technique | C | 功灵 | Method Spirit | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-000897 | formation | C | 封界大阵 | Great Realm-Sealing Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000900 | realm | C | 天人第三衰 | Third Decay of the Devas | FAM-M3-02-REALM-LADDER | no |
| NOM-000901 | realm | C | 天人第二衰 | Second Decay of the Devas | FAM-M3-02-REALM-LADDER | no |
| NOM-000906 | technique | C | 枯符之术 | Withered-Talisman Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000911 | realm | C | 天人第一衰 | First Decay of the Devas | FAM-M3-02-REALM-LADDER | no |
| NOM-000912 | other | C | 空级 | Void Grade | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-000913 | realm | B | 天人五衰 | Five Signs of Decay of Devas | FAM-M3-02-REALM-LADDER | yes |
| NOM-000916 | technique | C | 天运一指 | Heaven's Fortune Finger | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000919 | ability | C | 初之规则 | Rule of the Beginning | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000921 | technique | C | 朱雀九玄变 | Vermilion Bird Ninefold Mystic Transformation | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000922 | technique | C | 九玄第一变 | First Mystic Transformation | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000923 | cultural-concept | A | 涅槃 | Nirvana | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | yes |
| NOM-000926 | technique | C | 三世火元 | Three-Lifetime Fire Origin | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-000935 | realm | C | 天人第四衰 | Fourth Decay of the Devas | FAM-M3-02-REALM-LADDER | no |
| NOM-000936 | other | C | 古魔星点 | Ancient Demon Star Points | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | no |
| NOM-000937 | technique | C | 古魔道纹 | Ancient Demon Dao-Pattern | FAM-M3-08-RESTRICTIONS-SEALS | yes |
| NOM-000952 | realm | C | 一损两劫 | One Impairment and Two Tribulations | FAM-M3-02-REALM-LADDER | no |
| NOM-000968 | realm | C | 二劫 | Second Tribulation | FAM-M3-02-REALM-LADDER | no |
| NOM-000993 | cultural-concept | C | 量劫 | Cosmic Calamity | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-000994 | formation | C | 九步封天阵 | Nine-Step Heaven-Sealing Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-000996 | technique | C | 生死禁 | Life-and-Death Restriction | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-000997 | technique | C | 岁月禁 | Time Restriction | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001000 | other | C | 闪电印记 | Lightning Mark | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001002 | technique | C | 破罗 | Luo-Breaking | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001009 | realm | C | 空灵 | Void Spirit | FAM-M3-02-REALM-LADDER | no |
| NOM-001010 | technique | C | 百世血元化婴之术 | Hundred-Lifetime Blood-Origin Nascent-Soul Transformation Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001015 | ability | D | 极 | The Apex | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001016 | realm | C | 踏天 | Treading Heaven | FAM-M3-02-REALM-LADDER | no |
| NOM-001019 | other | C | 规则之星 | Star of Rules | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001020 | technique | C | 碎指 | Shattering Finger | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001040 | technique | C | 第九道规则 | Ninth Rule | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001041 | technique | C | 流月 | Flowing Moon | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001049 | cultural-concept | C | 师尊如父 | A Master Is as a Father | FAM-M3-03-DAO-HONOR | no |
| NOM-001050 | formation | C | 三大禁制 | Three Great Restrictions | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001051 | realm | C | 涅劫四境 | Four Nirvana-Tribulation Realms | FAM-M3-02-REALM-LADDER | no |
| NOM-001053 | technique | D | 定神术 | Spirit-Stilling Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001054 | realm | C | 空劫 | Void Tribulation | FAM-M3-02-REALM-LADDER | no |
| NOM-001055 | realm | C | 空涅 | Void Nirvana | FAM-M3-02-REALM-LADDER | no |
| NOM-001056 | realm | C | 空玄 | Void Mystery | FAM-M3-02-REALM-LADDER | no |
| NOM-001058 | ability | C | 流月之术 | Flowing-Moon Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001060 | other | C | 因果本源 | Origin of Causality | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001061 | other | C | 生死本源 | Origin of Life and Death | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001062 | ability | C | 雷霆本源 | Thunderbolt Origin | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001073 | cultural-concept | A | 彼岸 | The Other Shore | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-001076 | ability | C | 火之本源 | Origin of Fire | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001077 | ability | C | 虚火 | Void Fire | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001078 | ability | C | 虚火境界 | Void-Fire Domain | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001079 | technique | C | 吞灵噬体绝天大法 | Great Heaven-Severing Method of Devouring Spirit and Body | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001081 | formation | D | 封神大阵 | Great Spirit-Sealing Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-001084 | realm | C | 空之四境 | Four Realms of the Void | FAM-M3-02-REALM-LADDER | no |
| NOM-001085 | technique | C | 翻天印 | Heaven-Overturning Seal | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001087 | technique | C | 青云灵术 | Azure-Cloud Numinous Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001088 | technique | C | 投影分身 | Projected Double | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001090 | realm | C | 天人第五衰 | Fifth Decay of the Devas | FAM-M3-02-REALM-LADDER | no |
| NOM-001100 | technique | C | 聚雷印 | Thunder-Gathering Seal | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001102 | ability | C | 灵念之雷 | Thunder of Numinous Thought | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-001103 | ability | C | 雷之六道 | Six Paths of Thunder | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001108 | ability | C | 雷图 | Thunder Diagram | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001109 | technique | C | 七剑斩天山 | Seven Swords Sever the Heavenly Mountain | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001110 | formation | C | 七百万天地亿万生灵大阵 | Great Formation of Seven Million Worlds and Countless Beings | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-001111 | technique | C | 遁尘炼雷 | Escape Dust, Refine Thunder | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001117 | ability | C | 血脉之雷 | Bloodline Thunder | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001120 | realm | C | 空门 | Gate of the Void | FAM-M3-02-REALM-LADDER | no |
| NOM-001128 | technique | D | 龙甲神通 | Dragon-Armor Supernormal Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001130 | technique | C | 天荒地老 | Heaven Wanes, Earth Ages | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001142 | technique | C | 骗道 | Dao of Deception | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001148 | technique | C | 古魂禁 | Ancient Soul Restriction | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001150 | other | C | 禁制本源 | Origin of Restrictions | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001152 | ability | C | 虚之本源 | Origin of the Void | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001158 | ability | C | 业火 | Karmic Fire | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001161 | ability | C | 九色归一 | Nine Colors Return to One | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001163 | technique | C | 朱雀森罗炎 | Vermilion Bird All-Encompassing Flame | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001165 | realm | C | 破空五指 | Five Fingers That Shatter the Void | FAM-M3-02-REALM-LADDER | no |
| NOM-001169 | technique | C | 梦道种魔 | Seed the Demon in the Dream Dao | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001170 | technique | C | 骗道之术 | Art of the Dao of Deception | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001173 | technique | C | 焚界之术 | Realm-Burning Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001174 | technique | C | 井中捞月 | Scoop the Moon from a Well | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001178 | other | C | 三命 | Three Lives | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001185 | ability | C | 雷火本源 | Thunderfire Origin | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001187 | ability | C | 水之本源 | Origin of Water | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001189 | technique | C | 三命之术 | Art of Three Lives | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001192 | formation | C | 星阵 | Star Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-001193 | formation | C | 罗天幻镜 | Luotian Mirror of Illusion | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-001194 | technique | C | 血葵术 | Blood-Sunflower Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001195 | other | C | 道古气 | Daogu Qi | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-001199 | technique | C | 三命神通 | Three-Lives Supernormal Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001202 | other | C | 幽冥魂 | Netherworld Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-001203 | formation | C | 九灭黎天阵 | Nine-Annihilation Litian Formation | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-001207 | other | C | 杀戮本源 | Origin of Slaughter | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001210 | technique | C | 道古化命术 | Daogu Life-Transforming Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001215 | technique | C | 破魂一剑 | One Sword to Break the Soul | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001216 | other | C | 涅力 | Nirvana Force | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001217 | other | C | 灵神 | Numinous Spirit | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-001222 | other | C | 仙族不灭体 | Undying Body of the Immortal Clan | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | no |
| NOM-001223 | technique | C | 仙祖三印 | Three Seals of the Immortal Ancestor | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001224 | technique | C | 九曲三相 | Nine Bends, Three Aspects | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001235 | other | C | 太初本源 | Primordial Origin | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001239 | technique | C | 因果印 | Seal of Causality | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001240 | other | C | 雷本源 | Thunder Origin | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001241 | technique | C | 生死印 | Seal of Life and Death | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001242 | realm | C | 万空骨门 | Myriad-Void Bone Gate | FAM-M3-02-REALM-LADDER | no |
| NOM-001244 | realm | C | 我意雷劫 | Thunder Tribulation of My Will | FAM-M3-02-REALM-LADDER | yes |
| NOM-001245 | realm | C | 幻真劫 | Illusion-and-Truth Tribulation | FAM-M3-02-REALM-LADDER | no |
| NOM-001247 | realm | C | 本我劫 | True-Self Tribulation | FAM-M3-02-REALM-LADDER | no |
| NOM-001249 | technique | C | 定空术 | Void-Stilling Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001251 | other | C | 古族之力 | Force of the Ancient Clan | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001254 | technique | C | 开天之刀 | Heaven-Opening Blade | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001255 | cultural-concept | A | 红尘 | The Red Dust | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-001256 | formation | C | 生死真假因果阵 | Formation of Life, Death, Truth, Falsehood, and Causality | FAM-M3-09-FORMATION-ARRAYS | yes |
| NOM-001258 | formation | C | 生死大阵 | Great Life-and-Death Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-001261 | formation | C | 转轮阵法 | Turning-Wheel Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-001264 | technique | C | 撕天之术 | Heaven-Rending Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001272 | realm | C | 九阳尊 | Nine-Yang Exalted | FAM-M3-02-REALM-LADDER | yes |
| NOM-001276 | other | B | 七魄 | Seven Po | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-001277 | other | B | 三魂七魄 | Three Hun and Seven Po | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-001278 | other | C | 第三魂 | Third Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-001279 | other | C | 第二魂 | Second Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-001280 | technique | C | 幻中幻 | Illusion Within Illusion | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001283 | realm | C | 古道三分神 | Three Divided Spirits of the Ancient Dao | FAM-M3-02-REALM-LADDER | no |
| NOM-001289 | technique | C | 三命术 | Three-Lives Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001293 | technique | C | 轮回一体术 | Rebirth-as-One Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001294 | formation | C | 五行阵 | Five Phases Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-001295 | other | C | 五行本源 | Origin of the Five Phases | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001296 | formation | C | 九转心轮 | Nine-Turn Heart Wheel | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-001300 | cultural-concept | C | 空灭 | Void Annihilation | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001302 | formation | C | 七伏杀 | Sevenfold Ambush-Killing Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-001303 | realm | C | 七彩劫 | Seven-Hued Tribulation | FAM-M3-02-REALM-LADDER | yes |
| NOM-001305 | formation | C | 五花八门 | Myriad-Gates Formation | FAM-M3-09-FORMATION-ARRAYS | no |
| NOM-001307 | technique | C | 云道天术 | Cloud-Dao Heaven Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001310 | other | C | 本源真身 | Origin True Body | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001311 | other | C | 仙罡法则 | Laws of Xiangang | FAM-M3-06-IMMORTAL-DEMON-BUDDHA | yes |
| NOM-001317 | technique | C | 多重幻术 | Layered Illusion Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001320 | technique | C | 地火变 | Earthfire Transformation | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001322 | other | C | 火龙魂 | Fire-Dragon Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-001328 | other | C | 烛火意志 | Candleflame Will | FAM-M3-05-COSMIC-CAUSALITY | yes |
| NOM-001329 | technique | C | 仙祖八极道 | Immortal Ancestor's Eight-Extremes Dao | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001330 | technique | C | 魂衍道 | Soul-Emanation Dao | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001334 | technique | C | 魂引归之术 | Soul-Guiding Return Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001336 | technique | C | 道衍魂 | Dao-Emanated Soul | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001352 | other | C | 天牛魂 | Tianniu Soul | FAM-M3-04-SPIRIT-SOUL-QI | yes |
| NOM-001356 | technique | C | 吞天道 | Heaven-Devouring Dao | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001361 | technique | C | 七彩三变 | Three Seven-Hued Transformations | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001362 | other | C | 绿魔蝎魂 | Green Demon-Scorpion Soul | FAM-M3-04-SPIRIT-SOUL-QI | no |
| NOM-001363 | technique | C | 残夜变 | Waning-Night Transformation | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001364 | technique | C | 信术 | Faith Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001367 | technique | C | 六指魔印 | Six-Finger Demon Seal | FAM-M3-08-RESTRICTIONS-SEALS | no |
| NOM-001375 | realm | C | 魂三劫 | Three Tribulations of the Soul | FAM-M3-02-REALM-LADDER | no |
| NOM-001377 | realm | C | 十息枯神劫 | Ten-Breath Spirit-Withering Tribulation | FAM-M3-02-REALM-LADDER | no |
| NOM-001382 | technique | C | 金刚道 | Vajra Dao | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001388 | technique | C | 速神诀 | Swift-Spirit Formula | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001389 | realm | C | 天尊涅 | Celestial-Exalted Nirvana | FAM-M3-02-REALM-LADDER | no |
| NOM-001402 | other | C | 木本源 | Wood Origin | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001405 | other | C | 金本源 | Metal Origin | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001414 | other | C | 默灭本源 | Silent-Annihilation Origin | FAM-M3-05-COSMIC-CAUSALITY | no |
| NOM-001420 | technique | C | 返祖大法 | Great Ancestral-Reversion Method | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001435 | technique | C | 紫临信术 | Zilin Faith Art | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
| NOM-001436 | technique | C | 诅术 | Curse Art | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001437 | other | C | 大天尊之阳 | Yang of the Great Celestial Exalted | FAM-M3-03-DAO-HONOR | no |
| NOM-001453 | technique | C | 古祖一指 | Ancient Ancestor's Finger | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001468 | realm | C | 踏天路 | Heaven-Treading Path | FAM-M3-02-REALM-LADDER | no |
| NOM-001469 | realm | C | 空灭道 | Dao of Void Annihilation | FAM-M3-02-REALM-LADDER | no |
| NOM-001472 | realm | C | 半步踏天境 | Half-Step Heaven-Treading Realm | FAM-M3-02-REALM-LADDER | yes |
| NOM-001473 | realm | C | 踏天境 | Heaven-Treading Realm | FAM-M3-02-REALM-LADDER | no |
| NOM-001476 | technique | C | 无量劫经 | Scripture of Immeasurable Calamities | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001478 | technique | C | 踏天一步 | One Step to Tread Heaven | FAM-M3-07-TECHNIQUES-ABILITIES | no |
| NOM-001479 | technique | C | 道天 | Dao-Heaven | FAM-M3-07-TECHNIQUES-ABILITIES | yes |
