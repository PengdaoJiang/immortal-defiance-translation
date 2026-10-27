# M3 name and title rendering production v1

Status: producer proposal for isolated Codex counter-review; not formal approval and not a replacement for `name-analysis.tsv`, receipts, or the M3 gate.

## Scope and evidence boundary

This package covers all 334 accepted M2 name-analysis items. It reads the locked Chinese structure, relationship scope, disclosure constraint, literal elements, item notes, and first-use anchors. The source ledgers are `items.tsv` SHA-256 `A3FCA64CC7D96B4ECBF8B5D74B6B5EB295D9096E6E4B5A75E0EFF8F158587794` and `name-analysis.tsv` SHA-256 `01CB73F02C78612C3EA2179D3F356A668B6EF889BB5858D6C2C9691CA264FE6C`.

`pypinyin==0.55.0` was used only to recall possible syllables. Every output applies the M2 structure and an explicit literary decision; library defaults are never treated as evidence. No existing English edition, platform catalog, fan glossary, novel site, or provisional termbase English string was consulted. JSONL SHA-256: `BCF196A2B4746C4295B2AFD31F1DE55796AC414F815855F0BB88E4DABDB00B06`.

## Decision architecture

- The 117 ordinary and 8 compound surname-given names use standard no-tone pinyin, surname first; compound surnames and multisyllabic given names remain joined.
- Daoist names remain whole naming units. The pinyin proposal is tested against a semantic/hybrid control so that 子／夫子 is not mistaken for a surname boundary.
- Meaning names and nicknames are decided item by item: semantic English is used only where the social or literary force would otherwise disappear.
- Titles use readable English heads while retaining name-like modifiers as pinyin where translation would create false identity or etymology. The 尊 family uses the deliberately marked noun `Exalt` pending independent family counter-review.
- Every decision contains two or more candidates, six-dimensional tests, relationship/disclosure handling, early-middle-late N4 back-substitution, and residual risk.

## Cross-package N4 alignment v1

This audit compares the locked name, named-world-object, and residual producer snapshots. It normalizes only roots whose M2 owner/relationship evidence proves a shared family; same-character whole names, homographs, sense splits, and grammatical derivatives remain explicit rather than being flattened.

Aligned JSONL snapshots: name `BCF196A2B4746C4295B2AFD31F1DE55796AC414F815855F0BB88E4DABDB00B06`; world `2E71E5EC3D1E5F94710BDBE2A03907FDF30D92315BDA0B35BAF43F29130E5A06`; residual `23C0F6B0E734B3D90352CC0DC05EDEBB3F04B4BE6428907E1E2DD21AF7A7BDB1`.

### Corrected producer decisions

| Package | Item | Chinese | Previous | Aligned recommendation | M2/N4 reason |
|---|---|---|---|---|---|
| name | NOM-001458 | 道古国师 | State Preceptor of Dao Gu | State Preceptor of Daogu | M2 defines the office as the State Preceptor of the Daogu Lineage, so 道古 is the same closed ethnonym used by Daogu Lineage, Clan, Imperial City, Imperial Clan, Hall, and Envoy Mission. |
| name | NOM-001017 | 天逆之主 | Master of Tian Ni | Master of Heaven's Defiance | 天逆 is the controlled root already carried by the bead, gate, and chapter-title compound; it is not a second pinyin root Tian Ni and remains distinct from 仙逆, Immortal Defiance. |
| name | NOM-000763 | 地煞 | Earthly Fiend | Disha | M2 explicitly relates the bestowed rank 地煞 to the Seventy-Two Disha cohort, so the culturally paired Tiangang/Disha institutional roots must remain visible. |
| name | NOM-000778 | 五彩道人 | Five-Colored Daoist | Five-Hued Daoist | The recurring 彩 adjective is controlled as Hued in named objects; keeping that adjective stable prevents an unmotivated Colored/Hued split. |
| name | NOM-001188 | 七彩道人 | Seven-Colored Daoist | Seven-Hued Daoist | The title participates in the same 七彩 identity/world family as the Seven-Hued Immortal Exalt, Realm, Divine-Void Nail, Zhaohe Realm, and Glasslight. |
| name | NOM-001253 | 七彩仙尊 | Seven-Colored Immortal Exalt | Seven-Hued Immortal Exalt | M2 records an identity chain with the Seven-Hued Daoist, making a stable 七彩 adjective essential across the title and world-object family. |
| name | NOM-001063 | 远古仙皇 | Ancient Immortal Emperor | Primordial Immortal Emperor | The same disclosure sentence pairs the emperor with the Primordial Immortal Domain, so adjectival 远古 must remain Primordial here; poetic noun uses of 远古 may still render Antiquity. |
| name | NOM-001360 | 天牛侍仆 | Servant of the Heavenly Bull | Servant of Tianniu | The office serves the manifested Tianniu sacred soul within Tianniu Province; translating the root anew as Heavenly Bull would obscure the controlled mythonym/toponym. |
| world | NOM-000253 | 南斗城 | Southern Dipper City | Nandou City | SU-000130-P0090 states that the city is named for its lord Nandou; a Southern Dipper calque would erase the explicit eponym. |
| world | NOM-001121 | 颠落之地 | the Lands of the Fallen | the Dianluo Lands | The same polity is ruled by Dianluo the Great Emperor; keeping Dianluo exposes the place/title relation without merging the place and person owners. |
| world | NOM-001182 | 灵动族 | Spirit-Motion Clan | Lingdong Clan | The narrative identifies Venerable Lingdong as the Lingdong Clan ancestor, so Spirit-Motion would hide a repeatedly disclosed name/clan relation. |
| world | NOM-001455 | 古道山 | Ancient-Dao Mountain | Gudao Mountain | SU-002002 identifies the mountain as Gudao the Grand Heavenly Exalt's seat and says its sacred status derives from him; Ancient-Dao falsely severs that relation. |

### Family matrix

| Family | Controlled surface / disposition | Members | Packages | Result | Boundary evidence |
|---|---|---:|---:|---|---|
| ethnonym.daogu | Daogu | 7 | 3 | pass | NOM-001458's M2 boundary says ‘道古一脉国师’; the former Dao Gu spacing was a true split and is now corrected. |
| mythonym.luohou | Luohou | 3 | 3 | pass-owner-separated-homograph | Person, beast, and commandery retain one sound root but three owners; M2 forbids owner merger. |
| lexeme.vermilion-bird | Vermilion Bird | 12 | 3 | pass | Titles, state/planet/sect/lands, and succession all retain the same emblem root. |
| lexeme.cultivation | Cultivation | 16 | 3 | pass | Alliance, world, planet, sect, ranks, clan, inscription, and poetic compounds retain the controlled root. |
| toponym.cloudsea | Cloudsea | 4 | 2 | pass-false-overlap-excluded | Moyunhai (墨云海, NOM-000510) is a whole personal name and is not the lexical 云海 toponym family. |
| toponym.luotian | Luotian | 2 | 2 | pass | Star Domain and poetic title retain Luotian. |
| lexeme.kunxu | Kunxu | 5 | 2 | pass | Title and named-world objects retain Kunxu. |
| lexeme.donglin | Donglin | 7 | 2 | pass | Grand Heavenly Exalt, planet, clan/house/sect, pool, and compound planet retain Donglin. |
| lexeme.ancient-god | Ancient God | 7 | 2 | pass-derivational-hyphenation | Ancient God remains open in noun use and hyphenated only as an attributive compound; 太古神境 is excluded. |
| lexeme.green-demon | Green-Demon | 3 | 2 | pass | Envoy, province, and furnace retain Green-Demon. |
| lexeme.thunder-immortal | Thunder Immortal | 4 | 2 | pass-derivational-hyphenation | Open title use and hyphenated attributive world-object use are grammatical derivatives, not root drift. |
| artifact.heavens-defiance | Heaven's Defiance | 4 | 3 | pass | The title now joins the bead, gate, and poetic compound; the former Tian Ni re-pinyin is removed. |
| contrast.immortal-defiance-and-heavens-defiance | Immortal Defiance ≠ Heaven's Defiance | 5 | 3 | pass-distinct-roots | 仙逆 is the work title Immortal Defiance; 天逆 is the in-world Heaven's Defiance family. Character overlap does not license merger. |
| color.seven-hued | Seven-Hued | 6 | 3 | pass | Identity-linked titles and named objects now use one adjective. |
| color.five-hued | Five-Hued | 2 | 2 | pass | The adjective is normalized across the Daoist title and Phoenix Carriage without merging owners. |
| era.primordial-adjective | Primordial | 3 | 3 | pass-context-bounded | Adjectival world/title/species uses align as Primordial; poetic noun phrases may retain Antiquity. |
| toponym.tianniu | Tianniu | 3 | 2 | pass | Province, bead, and sacred-soul servant title retain the same mythonym/toponym. |
| institution.immortal-investiture.disha | Disha | 2 | 2 | pass | The bestowed rank and Seventy-Two cohort now expose the same paired Disha root. |
| eponym.nandou | Nandou | 2 | 2 | pass-eponym-locked | SU-000130-P0090 explicitly says the city was named for its lord Nandou. |
| toponym.dianluo | Dianluo | 2 | 2 | pass-owner-relation-locked | The Dianluo Lands and their Great Emperor retain one root while place/person owners stay distinct. |
| name-root.gudao | Gudao | 2 | 2 | pass-eponymic-seat-locked | M2/corpus disclosure identifies Gudao Mountain as Gudao the Grand Heavenly Exalt's seat and sacred place. |
| name-root.lingdong | Lingdong | 2 | 2 | pass-owner-relation-locked | The person repeatedly identifies himself as ancestor of the Lingdong Clan. |
| title-head.tongzi-context | Child (sobriquet) / acolyte (institution) | 4 | 2 | intentional-sense-split | M2 separates modifier+童子 personal sobriquets from the explicitly glossed servant-like institutional role; no false head normalization. |
| lexeme.heavens-fortune-context | Heaven's Fortune / Tianyunzi | 4 | 3 | intentional-whole-name-route | World/poetic roots translate semantically; Tianyunzi remains an indivisible Daoist name, with the resonance documented rather than erased. |
| lexeme.clearwater-context | Clearwater / Qingshui | 2 | 2 | explicit-no-merge | M2 for NOM-000744 explicitly forbids merging the person Qingshui with Clearwater State despite biographical association. |
| lexeme.immortal-sealing-context | Immortal-Sealing / Immortal Investiture | 3 | 2 | intentional-sense-split | Artifact compounds use sealing as formation; the institution uses investiture as bestowal. Same graphs, distinct M2 senses. |
| lexeme.sealed-realm | Sealed Realm / Realm-Sealing | 3 | 2 | pass-derivational-morphology | Title complements use Sealed Realm; attributive artifact morphology uses Realm-Sealing. |
| cosmology.xiangang | Xiangang | 2 | 2 | pass | Continent and volume-title compound retain Xiangang. |
| ethnonym.jigu | Jigu | 2 | 2 | pass | Grand Heavenly Exalt and lineage retain Jigu. |
| ethnonym.shigu | Shigu | 3 | 1 | pass | World-package Shigu lineage/places remain internally stable; no competing cross-package form was found. |
| cosmology.nichen | Nichen | 2 | 1 | pass | Nichen world objects remain internally stable; no competing name/residual form was found. |

### Title-head audit

State Preceptor, Master, Envoy, Elder, Ancestor, Immortal Lord, Venerable, the Perfected, Daoist, and Exalt are stable within the name/title package. `State Preceptor of Daogu` repairs the only State Preceptor modifier split; `Master of Heaven's Defiance` repairs the only Master-family root split. Modifier+童子 personal sobriquets retain `Child`, while the separately locked servant-like institution remains lowercase `acolyte`; M2 makes this a sense split, not a head inconsistency.

No existing English edition, platform catalogue, novel site, or fan glossary was read or used for this audit.

## Coverage summary

| Structure | Items |
| --- | ---: |
| compound-surname-given | 8 |
| daoist-name | 18 |
| han-surname-given | 117 |
| meaning-name | 12 |
| nickname | 5 |
| non-han-or-uncertain | 58 |
| title | 116 |

| Recommended strategy | Items |
| --- | ---: |
| established-term | 3 |
| hybrid | 48 |
| literary-neologism | 21 |
| pinyin | 210 |
| semantic-calque | 52 |

Focused Codex counter-review queue: 180 items. These flags identify polyphony, uncertain segmentation, title-family dependence, homographs, identity windows, or unusually high mistranslation risk; they do not delegate editorial work to the user.

## High-focus pronunciation and structure checks

| Item | Chinese | Producer decision | Focus |
| --- | --- | --- | --- |
| NOM-000142 | 藤化元 | Teng Huayuan | 化 in a personal given name must remain Hua, not Huo. |
| NOM-000158 | 木冗 | Mu-Rong | Joined Murong would be visually identical to the compound surname 慕容; Mu-Rong is a marked whole-name proposal, not a surname split. |
| NOM-000380 | 吕兴 | Lü Xing | 兴 is tonally polyphonic; no-tone Xing is stable, but oral reading must be fixed. |
| NOM-000436 | 周佚 | Zhou Yi | 佚 can be Yi or Die; producer proposes Yi and requires counter-check. |
| NOM-000463 | 乾风 | Qianfeng | 乾 can be Qian or Gan; this whole-name proposal uses Qian and needs oral counter-check. |
| NOM-000498 | 曹一斗 | Cao Yidou | 斗 is tonally polyphonic; no-tone Dou is stable, but oral reading must be fixed. |
| NOM-000529 | 赵星煞 | Zhao Xingsha | 煞 has sha/shai readings; the name route proposes Sha. |
| NOM-000606 | 周曲 | Zhou Qu | 曲 is tonally polyphonic; no-tone Qu is stable, but oral reading must be fixed. |
| NOM-000706 | 申公虎 | Shengong Hu | 申公 is a rare compound surname and must remain the single surname token Shengong. |
| NOM-000752 | 西子凤 | Xi Zifeng | 西 is an uncommon but M2-confirmed surname; do not reinterpret Xizi as a single given name. |
| NOM-000771 | 姚长东 | Yao Changdong | 长 in 长东 is proposed Chang, not the library default Zhang. |
| NOM-000915 | 木冰眉 | Mu Bingmei | 木 is an uncommon but M2-confirmed surname; keep Mu as its own token. |
| NOM-000924 | 任涛 | Ren Tao | 任 is a polyphonic surname character; M2 structure fixes surname Ren. |
| NOM-000954 | 卢云从 | Lu Yuncong | 从 is proposed Cong rather than Zong; oral reading needs counter-check. |
| NOM-000973 | 冯佩山 | Feng Peishan | 冯 is a polyphonic surname character; M2 structure fixes Feng. |
| NOM-001091 | 于非 | Yu Fei | 于 is a polyphonic graph; M2 structure fixes surname Yu. |
| NOM-001413 | 连云决 | Lian Yunjue | M2 prose explicitly says surname 连, given 云决 although structure_type remains conservative. |
| NOM-001481 | 王石 | Wang Shi | 石 is a polyphonic surname character; M2 structure fixes Shi. |

## Same-surface and identity hazards

- **吕子浩** — NOM-000955 (person-name), NOM-000956 (alias). Keep distinct owners/senses and forbid global replacement.
- **天尊** — NOM-000537 (title), NOM-001497 (title). Keep distinct owners/senses and forbid global replacement.
- **孙云** — NOM-000530 (person-name), NOM-000620 (person-name). Keep distinct owners/senses and forbid global replacement.
- **罗睺** — NOM-001464 (species), NOM-001499 (person-name). Keep distinct owners/senses and forbid global replacement.
- **许木** — NOM-000106 (person-name), NOM-000266 (person-name), NOM-000652 (alias). Keep distinct owners/senses and forbid global replacement.
- **黄龙** — NOM-000554 (person-name), NOM-001498 (person-name). Keep distinct owners/senses and forbid global replacement.

## No-tone English collision hazards

- **Bai Wei** — NOM-000525 白薇, NOM-000856 白巍. The English string is not a safe identity key.
- **Sun Yun** — NOM-000530 孙云, NOM-000620 孙云, NOM-000951 孙芸. The English string is not a safe identity key.
- **Ye Wuyou** — NOM-000514 叶无忧, NOM-000813 夜无忧. The English string is not a safe identity key.

## Identity and disclosure counter-review queue

| Item | Chinese | Recommendation | Locked identity hazard |
| --- | --- | --- | --- |
| NOM-000022 | 铁柱 | Iron Pillar | 不得提前泄露化名、本尊、分身、继承者或后期身份关系。 |
| NOM-000106 | 许木 | Xu Mu | 此人首见于SU-000049-P0031；不与另一同名人或王林化名合并。 |
| NOM-000224 | 婉儿 | Wan'er | 不得提前泄露化名、本尊、分身、继承者或后期身份关系。 |
| NOM-000266 | 许木 | Xu Mu | 此人首见于SU-000143-P0011；不与另一同名人或王林化名合并。 |
| NOM-000429 | 曾牛 | Zeng Niu | 不得提前泄露化名、本尊、分身、继承者或后期身份关系。 |
| NOM-000509 | 青木 | Qingmu | 后期身份关系不得倒写到本首见锚。 |
| NOM-000530 | 孙云 | Sun Yun | 后期身份关系不得倒写到本首见锚。 |
| NOM-000537 | 天尊 | Heavenly Exalt | 只记录首次披露时可知的身份，不提前泄露后续本名、化名、继承、分身或关系反转。 |
| NOM-000554 | 黄龙 | Huang Long | 不得提前泄露化名、本尊、分身、继承者或后期身份关系。 |
| NOM-000620 | 孙云 | Sun Yun | 后期身份关系不得倒写到本首见锚。 |
| NOM-000650 | 眉儿 | Mei'er | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000652 | 许木 | Xu Mu | 后期身份关系不得倒写到本首见锚。 |
| NOM-000732 | 血祖 | Blood Ancestor | 后期身份关系不得倒写到本首见锚。 |
| NOM-000733 | 血神子 | Blood-God Scion | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000774 | 魔道子 | Scion of the Demonic Dao | SU-000814-P0060明言‘这个称号’落在王林头上。 |
| NOM-000778 | 五彩道人 | Five-Hued Daoist | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000789 | 大头童子 | Big-Headed Child | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000814 | 道元天尊 | Daoyuan the Heavenly Exalt | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000815 | 黑煞魔尊 | Black-Bane Demon Exalt | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000819 | 云龙妖尊 | Yunlong, Yao Exalt | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000824 | 玄宝上人 | Venerable Xuanbao | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000843 | 孙狗子 | Dogboy Sun | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000845 | 剑尊 | Sword Exalt | 后期身份关系不得倒写到本首见锚。 |
| NOM-000852 | 一龙子 | Yilongzi | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000854 | 一星子 | Yixingzi | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000882 | 风妖 | Wind Yao | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000915 | 木冰眉 | Mu Bingmei | 本体真名；与柳眉分身／显化关系依叙事披露时点记录。 |
| NOM-000955 | 吕子浩 | Lü Zihao | SU-001132-P0027明言归元宗历史人物‘名为吕子浩’。 |
| NOM-000956 | 吕子浩 | Lü Zihao | 后期身份关系不得倒写到本首见锚。 |
| NOM-000992 | 迷失者 | The Lost One | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-000998 | 铭志者 | The Inscriber | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001023 | 蓝梦道尊 | Lanmeng the Dao Exalt | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001032 | 金彪子 | Jinbiaozi | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001036 | 五阶星域第一炉鼎 | Foremost Furnace Vessel of the Rank-Five Star Domain | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001046 | 妙音道尊 | Miaoyin the Dao Exalt | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001048 | 五阶星域第一美女 | Most Beautiful Woman of the Rank-Five Star Domain | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001052 | 多宝上人 | Venerable Duobao | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001071 | 紫血 | Violet Blood | 后期身份关系不得倒写到本首见锚。 |
| NOM-001080 | 司墨子 | Simozi | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001106 | 散灵上人 | Venerable Sanling | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001122 | 九天魔尊 | Demon Exalt of the Nine Heavens | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001153 | 大荒上人 | Venerable Dahuang | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001176 | 林殇子 | Linshangzi | 后期身份关系不得倒写到本首见锚。 |
| NOM-001180 | 灵动上人 | Venerable Lingdong | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001184 | 古奴子 | Gunuzi | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001188 | 七彩道人 | Seven-Hued Daoist | 只按本区已披露身份记录，不把后文关系倒写到首见。 |
| NOM-001204 | 封尊 | Seal Exalt | 不得从SU-001498-P0041倒写王林已经受封；须以其后明确称呼锚建立有效期。 |
| NOM-001407 | 金大仙 | Great Immortal Jin | 只记录首次披露时可知的身份，不提前泄露后续本名、化名、继承、分身或关系反转。 |
| NOM-001430 | 黑发王林 | Black-Haired Wang Lin | 叙述标签先于戮默自称，不能以揭示倒改前文。 |
| NOM-001449 | 东梅 | Dongmei | 文本只借印记与情感给出转世暗示，当前项不裁定同一身份。 |
| NOM-001466 | 刑罚 | Punishment | 有效期从SU-002037-P0048开始。 |
| NOM-001485 | 司南 | Sinan | SU-002061-P0049之后才由王林提出司徒南身份；早期仍写司南。 |
| NOM-001497 | 天尊 | Heavenly Exalt | 只记录首次披露时可知的身份，不提前泄露后续本名、化名、继承、分身或关系反转。 |
| NOM-001498 | 黄龙 | Huang Long | 不得提前泄露化名、本尊、分身、继承者或后期身份关系。 |
| NOM-001499 | 罗睺 | Luohou | 首次由本人自报为掌尊座下第七弟子罗睺；不得提前借后文凶兽义反向释名。 |

## N4 family counter-review order

1. Lock the 125 confirmed surname-given spellings and resolve the focused oral readings.
2. Review same-form people, aliases, manifestations, rebirths, and validity windows before any canonical owner promotion.
3. Review the 子／夫子, 真人, 上人, 道人, 童子, 仙君, 帝／皇, and 尊 title families as systems, not isolated strings.
4. Back-substitute every high- and critical-risk name at first use, a middle recurrence, and the exact late reveal point; keep the original M2 disclosure boundary.
5. Only after counter-review and adjudication may approved results populate formal M3 tables and the canonical termbase.

## Complete decision index

| Item | Chinese | Kind | Structure | Recommended English | Strategy | Focus |
| --- | --- | --- | --- | --- | --- | --- |
| NOM-000002 | 耳根 | person-name | meaning-name | Ergen | pinyin | yes |
| NOM-000005 | 王林 | person-name | han-surname-given | Wang Lin | pinyin | yes |
| NOM-000022 | 铁柱 | nickname | nickname | Iron Pillar | semantic-calque | yes |
| NOM-000027 | 王浩 | person-name | han-surname-given | Wang Hao | pinyin | no |
| NOM-000031 | 老怪 | title | title | Old Monster | semantic-calque | no |
| NOM-000040 | 长老 | title | title | Elder | established-term | no |
| NOM-000041 | 马长老 | title | title | Elder Ma | hybrid | no |
| NOM-000042 | 李长老 | title | title | Elder Li | hybrid | no |
| NOM-000043 | 张虎 | person-name | han-surname-given | Zhang Hu | pinyin | no |
| NOM-000081 | 秦古雷 | person-name | han-surname-given | Qin Gulei | pinyin | no |
| NOM-000082 | 道虚真人 | title | title | Daoxu the Perfected | hybrid | no |
| NOM-000085 | 柳眉 | person-name | han-surname-given | Liu Mei | pinyin | no |
| NOM-000086 | 黄龙真人 | title | title | Huanglong the Perfected | hybrid | no |
| NOM-000101 | 司徒南 | person-name | compound-surname-given | Situ Nan | pinyin | no |
| NOM-000106 | 许木 | person-name | han-surname-given | Xu Mu | pinyin | yes |
| NOM-000142 | 藤化元 | person-name | han-surname-given | Teng Huayuan | pinyin | yes |
| NOM-000154 | 吴宇 | person-name | han-surname-given | Wu Yu | pinyin | no |
| NOM-000156 | 阿呆 | person-name | non-han-or-uncertain | A-Dai | pinyin | yes |
| NOM-000158 | 木冗 | person-name | non-han-or-uncertain | Mu-Rong | pinyin | yes |
| NOM-000160 | 使者 | title | title | Envoy | semantic-calque | no |
| NOM-000184 | 虚眉真人 | title | title | Xumei the Perfected | hybrid | no |
| NOM-000192 | 马良 | person-name | han-surname-given | Ma Liang | pinyin | no |
| NOM-000199 | 周紫虹 | person-name | han-surname-given | Zhou Zihong | pinyin | no |
| NOM-000201 | 林涛 | person-name | han-surname-given | Lin Tao | pinyin | no |
| NOM-000220 | 许立国 | person-name | han-surname-given | Xu Liguo | pinyin | no |
| NOM-000224 | 婉儿 | nickname | nickname | Wan'er | hybrid | yes |
| NOM-000225 | 孙有财 | person-name | han-surname-given | Sun Youcai | pinyin | no |
| NOM-000226 | 李慕婉 | person-name | han-surname-given | Li Muwan | pinyin | no |
| NOM-000238 | 青玄 | person-name | non-han-or-uncertain | Qingxuan | pinyin | yes |
| NOM-000252 | 桑木崖 | person-name | han-surname-given | Sang Muya | pinyin | no |
| NOM-000256 | 南斗 | person-name | non-han-or-uncertain | Nandou | pinyin | yes |
| NOM-000258 | 卫三 | person-name | han-surname-given | Wei San | pinyin | no |
| NOM-000259 | 大长老 | title | title | Grand Elder | established-term | no |
| NOM-000260 | 木北 | person-name | non-han-or-uncertain | Mubei | pinyin | yes |
| NOM-000261 | 木南 | person-name | non-han-or-uncertain | Munan | pinyin | yes |
| NOM-000266 | 许木 | person-name | han-surname-given | Xu Mu | pinyin | yes |
| NOM-000280 | 古岚 | person-name | han-surname-given | Gu Lan | pinyin | no |
| NOM-000293 | 涂司 | person-name | non-han-or-uncertain | Tusi | pinyin | yes |
| NOM-000307 | 拓森 | person-name | non-han-or-uncertain | Tuosen | pinyin | yes |
| NOM-000315 | 老祖 | title | title | Ancestor | semantic-calque | no |
| NOM-000321 | 邱四平 | person-name | han-surname-given | Qiu Siping | pinyin | no |
| NOM-000323 | 孙癫 | person-name | han-surname-given | Sun Dian | pinyin | no |
| NOM-000334 | 程贤 | person-name | han-surname-given | Cheng Xian | pinyin | no |
| NOM-000336 | 罗月 | person-name | han-surname-given | Luo Yue | pinyin | no |
| NOM-000356 | 司马云南 | person-name | compound-surname-given | Sima Yunnan | pinyin | no |
| NOM-000362 | 周武德 | person-name | han-surname-given | Zhou Wude | pinyin | no |
| NOM-000371 | 王卓 | person-name | han-surname-given | Wang Zhuo | pinyin | no |
| NOM-000380 | 吕兴 | person-name | han-surname-given | Lü Xing | pinyin | yes |
| NOM-000384 | 南王 | title | title | King of the South | semantic-calque | yes |
| NOM-000389 | 周武泰 | person-name | han-surname-given | Zhou Wutai | pinyin | no |
| NOM-000392 | 天运子 | person-name | non-han-or-uncertain | Tianyunzi | pinyin | yes |
| NOM-000404 | 红蝶 | person-name | non-han-or-uncertain | Hongdie | pinyin | yes |
| NOM-000406 | 墨智 | person-name | non-han-or-uncertain | Mozhi | pinyin | yes |
| NOM-000427 | 孙雷 | person-name | han-surname-given | Sun Lei | pinyin | no |
| NOM-000429 | 曾牛 | alias | meaning-name | Zeng Niu | pinyin | yes |
| NOM-000431 | 天宝上人 | title | title | Venerable Tianbao | hybrid | no |
| NOM-000436 | 周佚 | person-name | han-surname-given | Zhou Yi | pinyin | yes |
| NOM-000442 | 少族长 | title | title | Young Clan Chief | semantic-calque | no |
| NOM-000447 | 凌天候 | person-name | title | Lingtian Hou | hybrid | no |
| NOM-000451 | 吕非 | person-name | han-surname-given | Lü Fei | pinyin | no |
| NOM-000452 | 周彦宏 | person-name | han-surname-given | Zhou Yanhong | pinyin | no |
| NOM-000454 | 周茹 | person-name | han-surname-given | Zhou Ru | pinyin | no |
| NOM-000456 | 胡老 | title | title | Elder Hu | hybrid | no |
| NOM-000463 | 乾风 | person-name | non-han-or-uncertain | Qianfeng | pinyin | yes |
| NOM-000464 | 李元封 | person-name | han-surname-given | Li Yuanfeng | pinyin | no |
| NOM-000467 | 朱雀老祖 | title | title | Vermilion Bird Ancestor | semantic-calque | no |
| NOM-000471 | 王震 | person-name | han-surname-given | Wang Zhen | pinyin | no |
| NOM-000472 | 遁天 | person-name | non-han-or-uncertain | Duntian | pinyin | yes |
| NOM-000473 | 郭东健 | person-name | han-surname-given | Guo Dongjian | pinyin | no |
| NOM-000474 | 朱雀子 | title | title | Vermilion Bird Scion | semantic-calque | no |
| NOM-000481 | 仙子 | title | title | Immortal Maiden | semantic-calque | no |
| NOM-000486 | 纳多 | person-name | non-han-or-uncertain | Naduo | pinyin | yes |
| NOM-000495 | 紫芯 | person-name | non-han-or-uncertain | Zixin | pinyin | yes |
| NOM-000498 | 曹一斗 | person-name | han-surname-given | Cao Yidou | pinyin | yes |
| NOM-000499 | 雷吉 | person-name | han-surname-given | Lei Ji | pinyin | no |
| NOM-000508 | 慕容云 | person-name | compound-surname-given | Murong Yun | pinyin | no |
| NOM-000509 | 青木 | alias | meaning-name | Qingmu | pinyin | yes |
| NOM-000510 | 墨云海 | person-name | non-han-or-uncertain | Moyunhai | pinyin | yes |
| NOM-000512 | 贪狼 | person-name | non-han-or-uncertain | Tanlang | pinyin | yes |
| NOM-000513 | 莫力海 | person-name | han-surname-given | Mo Lihai | pinyin | no |
| NOM-000514 | 叶无忧 | person-name | han-surname-given | Ye Wuyou | pinyin | yes |
| NOM-000516 | 修真联盟使者 | title | title | Cultivation Alliance Envoy | semantic-calque | no |
| NOM-000521 | 李丹南 | person-name | han-surname-given | Li Dannan | pinyin | no |
| NOM-000523 | 张化林 | person-name | han-surname-given | Zhang Hualin | pinyin | no |
| NOM-000525 | 白薇 | person-name | han-surname-given | Bai Wei | pinyin | yes |
| NOM-000529 | 赵星煞 | person-name | han-surname-given | Zhao Xingsha | pinyin | yes |
| NOM-000530 | 孙云 | person-name | han-surname-given | Sun Yun | pinyin | yes |
| NOM-000537 | 天尊 | title | title | Heavenly Exalt | literary-neologism | yes |
| NOM-000542 | 赵欣梦 | person-name | han-surname-given | Zhao Xinmeng | pinyin | no |
| NOM-000549 | 许云山 | person-name | han-surname-given | Xu Yunshan | pinyin | no |
| NOM-000554 | 黄龙 | person-name | han-surname-given | Huang Long | pinyin | yes |
| NOM-000561 | 欧阳华 | person-name | compound-surname-given | Ouyang Hua | pinyin | no |
| NOM-000563 | 虎咆 | person-name | non-han-or-uncertain | Hupao | pinyin | yes |
| NOM-000566 | 姚惜雪 | person-name | han-surname-given | Yao Xixue | pinyin | no |
| NOM-000569 | 徐幽 | person-name | han-surname-given | Xu You | pinyin | no |
| NOM-000571 | 青霖 | person-name | non-han-or-uncertain | Qinglin | pinyin | yes |
| NOM-000580 | 石萧 | person-name | han-surname-given | Shi Xiao | pinyin | no |
| NOM-000588 | 副帅 | title | title | Deputy Marshal | semantic-calque | no |
| NOM-000598 | 莫祖 | title | title | Ancestor Mo | hybrid | no |
| NOM-000606 | 周曲 | person-name | han-surname-given | Zhou Qu | pinyin | yes |
| NOM-000607 | 藤云 | person-name | non-han-or-uncertain | Tengyun | pinyin | yes |
| NOM-000608 | 亥猪 | person-name | non-han-or-uncertain | Haizhu | pinyin | yes |
| NOM-000616 | 黄玉 | person-name | han-surname-given | Huang Yu | pinyin | no |
| NOM-000617 | 青霜 | person-name | non-han-or-uncertain | Qingshuang | pinyin | yes |
| NOM-000620 | 孙云 | person-name | han-surname-given | Sun Yun | pinyin | yes |
| NOM-000624 | 杜建 | person-name | han-surname-given | Du Jian | pinyin | no |
| NOM-000625 | 徐飞 | person-name | han-surname-given | Xu Fei | pinyin | no |
| NOM-000628 | 王巍 | person-name | han-surname-given | Wang Wei | pinyin | no |
| NOM-000629 | 胡娟 | person-name | han-surname-given | Hu Juan | pinyin | no |
| NOM-000630 | 辰龙 | person-name | meaning-name | Chenlong | pinyin | yes |
| NOM-000644 | 冉月 | person-name | han-surname-given | Ran Yue | pinyin | no |
| NOM-000645 | 冉辰 | person-name | han-surname-given | Ran Chen | pinyin | no |
| NOM-000646 | 冉风 | person-name | han-surname-given | Ran Feng | pinyin | no |
| NOM-000647 | 孙雪山 | person-name | han-surname-given | Sun Xueshan | pinyin | no |
| NOM-000649 | 雷仙使者 | title | title | Thunder Immortal Envoy | semantic-calque | no |
| NOM-000650 | 眉儿 | nickname | nickname | Mei'er | hybrid | yes |
| NOM-000652 | 许木 | alias | meaning-name | Xu Mu | pinyin | yes |
| NOM-000661 | 孙析 | person-name | han-surname-given | Sun Xi | pinyin | no |
| NOM-000672 | 冉学风 | person-name | han-surname-given | Ran Xuefeng | pinyin | no |
| NOM-000676 | 王平 | person-name | han-surname-given | Wang Ping | pinyin | no |
| NOM-000677 | 千葵子 | person-name | non-han-or-uncertain | Qiankuizi | pinyin | yes |
| NOM-000684 | 青宜 | person-name | non-han-or-uncertain | Qingyi | pinyin | yes |
| NOM-000686 | 云无锋 | person-name | han-surname-given | Yun Wufeng | pinyin | no |
| NOM-000692 | 许念萍 | person-name | han-surname-given | Xu Nianping | pinyin | no |
| NOM-000693 | 地级使者 | title | title | Earth-Rank Envoy | semantic-calque | no |
| NOM-000695 | 天极使者 | title | title | Heavenly-Pole Envoy | semantic-calque | no |
| NOM-000705 | 二级使者 | title | title | Second-Rank Envoy | semantic-calque | no |
| NOM-000706 | 申公虎 | person-name | compound-surname-given | Shengong Hu | pinyin | yes |
| NOM-000709 | 战空烈 | person-name | han-surname-given | Zhan Konglie | pinyin | no |
| NOM-000711 | 尊主 | title | title | Exalted Lord | literary-neologism | yes |
| NOM-000715 | 张新海 | person-name | han-surname-given | Zhang Xinhai | pinyin | no |
| NOM-000721 | 重玄子 | person-name | daoist-name | Chongxuanzi | pinyin | yes |
| NOM-000725 | 李元 | person-name | han-surname-given | Li Yuan | pinyin | no |
| NOM-000732 | 血祖 | alias | meaning-name | Blood Ancestor | semantic-calque | yes |
| NOM-000733 | 血神子 | epithet | title | Blood-God Scion | semantic-calque | yes |
| NOM-000740 | 南域三杰 | title | title | Three Heroes of the Southern Domain | semantic-calque | no |
| NOM-000741 | 九品仙君 | title | title | Ninth-Rank Immortal Lord | semantic-calque | no |
| NOM-000744 | 清水 | person-name | non-han-or-uncertain | Qingshui | pinyin | yes |
| NOM-000747 | 炎雷子 | person-name | daoist-name | Yanleizi | pinyin | yes |
| NOM-000749 | 一品仙君 | title | title | First-Rank Immortal Lord | semantic-calque | no |
| NOM-000750 | 六品杀戮仙君 | title | title | Sixth-Rank Immortal Lord of Slaughter | semantic-calque | no |
| NOM-000752 | 西子凤 | person-name | han-surname-given | Xi Zifeng | pinyin | yes |
| NOM-000758 | 塔山 | person-name | non-han-or-uncertain | Tashan | pinyin | yes |
| NOM-000763 | 地煞 | title | title | Disha | pinyin | no |
| NOM-000767 | 一百零八仙 | title | title | One Hundred Eight Immortals | semantic-calque | no |
| NOM-000771 | 姚长东 | person-name | han-surname-given | Yao Changdong | pinyin | yes |
| NOM-000772 | 姚冰云 | person-name | han-surname-given | Yao Bingyun | pinyin | no |
| NOM-000773 | 三凤 | title | title | Three Phoenixes | semantic-calque | no |
| NOM-000774 | 魔道子 | epithet | title | Scion of the Demonic Dao | semantic-calque | yes |
| NOM-000777 | 烈云子 | person-name | daoist-name | Lieyunzi | pinyin | yes |
| NOM-000778 | 五彩道人 | epithet | title | Five-Hued Daoist | semantic-calque | yes |
| NOM-000789 | 大头童子 | epithet | title | Big-Headed Child | semantic-calque | yes |
| NOM-000792 | 赵逸道 | person-name | han-surname-given | Zhao Yidao | pinyin | no |
| NOM-000794 | 正品雷仙 | title | title | True-Rank Thunder Immortal | semantic-calque | no |
| NOM-000798 | 白雪 | person-name | non-han-or-uncertain | Baixue | pinyin | yes |
| NOM-000802 | 国师 | title | title | State Preceptor | established-term | no |
| NOM-000813 | 夜无忧 | person-name | han-surname-given | Ye Wuyou | pinyin | yes |
| NOM-000814 | 道元天尊 | epithet | title | Daoyuan the Heavenly Exalt | hybrid | yes |
| NOM-000815 | 黑煞魔尊 | epithet | title | Black-Bane Demon Exalt | literary-neologism | yes |
| NOM-000817 | 周天 | person-name | han-surname-given | Zhou Tian | pinyin | no |
| NOM-000818 | 极贤天 | person-name | non-han-or-uncertain | Jixiantian | pinyin | yes |
| NOM-000819 | 云龙妖尊 | epithet | title | Yunlong, Yao Exalt | hybrid | yes |
| NOM-000824 | 玄宝上人 | epithet | title | Venerable Xuanbao | hybrid | yes |
| NOM-000827 | 罗尘 | person-name | meaning-name | Luochen | pinyin | yes |
| NOM-000834 | 封界之尊 | title | title | Exalt of the Sealed Realm | literary-neologism | yes |
| NOM-000841 | 战星野 | person-name | han-surname-given | Zhan Xingye | pinyin | no |
| NOM-000843 | 孙狗子 | nickname | nickname | Dogboy Sun | semantic-calque | yes |
| NOM-000845 | 剑尊 | alias | meaning-name | Sword Exalt | semantic-calque | yes |
| NOM-000850 | 一尘子 | person-name | daoist-name | Yichenzi | pinyin | yes |
| NOM-000851 | 灵儿 | person-name | non-han-or-uncertain | Ling'er | pinyin | yes |
| NOM-000852 | 一龙子 | alias | daoist-name | Yilongzi | pinyin | yes |
| NOM-000853 | 柳月龙 | person-name | han-surname-given | Liu Yuelong | pinyin | no |
| NOM-000854 | 一星子 | alias | daoist-name | Yixingzi | pinyin | yes |
| NOM-000855 | 阵星寒 | person-name | non-han-or-uncertain | Zhenxinghan | pinyin | yes |
| NOM-000856 | 白巍 | person-name | han-surname-given | Bai Wei | pinyin | yes |
| NOM-000861 | 昆虚圣女 | title | title | Sacred Maiden of Kunxu | hybrid | no |
| NOM-000862 | 朱雀圣皇 | title | title | Vermilion Bird Sacred Emperor | semantic-calque | no |
| NOM-000865 | 浮风子 | person-name | daoist-name | Fufengzi | pinyin | yes |
| NOM-000870 | 青龙圣皇 | title | title | Azure Dragon Sacred Emperor | semantic-calque | no |
| NOM-000874 | 刘文 | person-name | han-surname-given | Liu Wen | pinyin | no |
| NOM-000879 | 虚空子 | person-name | daoist-name | Xukongzi | pinyin | yes |
| NOM-000882 | 风妖 | epithet | title | Wind Yao | hybrid | yes |
| NOM-000888 | 八妃 | title | title | Eighth Consort | semantic-calque | no |
| NOM-000891 | 冥海 | person-name | non-han-or-uncertain | Minghai | pinyin | yes |
| NOM-000902 | 秋瑶 | person-name | han-surname-given | Qiu Yao | pinyin | no |
| NOM-000905 | 掌尊 | title | title | Presiding Exalt | literary-neologism | yes |
| NOM-000915 | 木冰眉 | person-name | han-surname-given | Mu Bingmei | pinyin | yes |
| NOM-000924 | 任涛 | person-name | han-surname-given | Ren Tao | pinyin | yes |
| NOM-000925 | 无极子 | person-name | daoist-name | Wujizi | pinyin | yes |
| NOM-000927 | 皇尊 | title | title | Imperial Exalt | literary-neologism | yes |
| NOM-000940 | 圣尊 | title | title | Sacred Exalt | literary-neologism | yes |
| NOM-000941 | 上尊 | title | title | High Exalt | literary-neologism | yes |
| NOM-000942 | 鲁夫子 | person-name | daoist-name | Master Lu | hybrid | yes |
| NOM-000950 | 吕烟菲 | person-name | han-surname-given | Lü Yanfei | pinyin | no |
| NOM-000951 | 孙芸 | person-name | han-surname-given | Sun Yun | pinyin | yes |
| NOM-000954 | 卢云从 | person-name | han-surname-given | Lu Yuncong | pinyin | yes |
| NOM-000955 | 吕子浩 | person-name | han-surname-given | Lü Zihao | pinyin | yes |
| NOM-000956 | 吕子浩 | alias | meaning-name | Lü Zihao | pinyin | yes |
| NOM-000966 | 钱贵钟 | person-name | han-surname-given | Qian Guizhong | pinyin | no |
| NOM-000969 | 李倩梅 | person-name | han-surname-given | Li Qianmei | pinyin | no |
| NOM-000970 | 司马墨 | person-name | compound-surname-given | Sima Mo | pinyin | no |
| NOM-000972 | 赵宇 | person-name | han-surname-given | Zhao Yu | pinyin | no |
| NOM-000973 | 冯佩山 | person-name | han-surname-given | Feng Peishan | pinyin | yes |
| NOM-000981 | 欧阳隆 | person-name | compound-surname-given | Ouyang Long | pinyin | no |
| NOM-000982 | 唐厉海 | person-name | han-surname-given | Tang Lihai | pinyin | no |
| NOM-000983 | 吴青 | person-name | han-surname-given | Wu Qing | pinyin | no |
| NOM-000984 | 苍松子 | person-name | daoist-name | Cangsongzi | pinyin | yes |
| NOM-000987 | 云魂子 | person-name | daoist-name | Yunhunzi | pinyin | yes |
| NOM-000992 | 迷失者 | epithet | title | The Lost One | semantic-calque | yes |
| NOM-000998 | 铭志者 | epithet | title | The Inscriber | semantic-calque | yes |
| NOM-001007 | 水道子 | person-name | daoist-name | Shuidaozi | pinyin | yes |
| NOM-001017 | 天逆之主 | title | title | Master of Heaven's Defiance | semantic-calque | no |
| NOM-001018 | 封界之主 | title | title | Master of the Sealed Realm | semantic-calque | no |
| NOM-001023 | 蓝梦道尊 | epithet | title | Lanmeng the Dao Exalt | hybrid | yes |
| NOM-001024 | 道尊 | title | title | Dao Exalt | literary-neologism | yes |
| NOM-001026 | 刘金彪 | person-name | han-surname-given | Liu Jinbiao | pinyin | no |
| NOM-001032 | 金彪子 | alias | daoist-name | Jinbiaozi | pinyin | yes |
| NOM-001035 | 王珊珊 | person-name | han-surname-given | Wang Shanshan | pinyin | no |
| NOM-001036 | 五阶星域第一炉鼎 | epithet | title | Foremost Furnace Vessel of the Rank-Five Star Domain | semantic-calque | yes |
| NOM-001039 | 冯海 | person-name | han-surname-given | Feng Hai | pinyin | no |
| NOM-001044 | 袁飞 | person-name | han-surname-given | Yuan Fei | pinyin | no |
| NOM-001046 | 妙音道尊 | epithet | title | Miaoyin the Dao Exalt | hybrid | yes |
| NOM-001048 | 五阶星域第一美女 | epithet | title | Most Beautiful Woman of the Rank-Five Star Domain | semantic-calque | yes |
| NOM-001052 | 多宝上人 | epithet | title | Venerable Duobao | hybrid | yes |
| NOM-001063 | 远古仙皇 | title | title | Primordial Immortal Emperor | semantic-calque | no |
| NOM-001069 | 依月 | person-name | meaning-name | Yiyue | pinyin | yes |
| NOM-001071 | 紫血 | alias | meaning-name | Violet Blood | semantic-calque | yes |
| NOM-001080 | 司墨子 | alias | daoist-name | Simozi | pinyin | yes |
| NOM-001082 | 蓝月 | person-name | han-surname-given | Lan Yue | pinyin | no |
| NOM-001091 | 于非 | person-name | han-surname-given | Yu Fei | pinyin | yes |
| NOM-001095 | 云杉子 | person-name | daoist-name | Yunshanzi | pinyin | yes |
| NOM-001096 | 芙蓉 | person-name | non-han-or-uncertain | Furong | pinyin | yes |
| NOM-001098 | 钟大洪 | person-name | han-surname-given | Zhong Dahong | pinyin | no |
| NOM-001101 | 周天子 | person-name | daoist-name | Zhoutianzi | pinyin | yes |
| NOM-001105 | 鲁备 | person-name | han-surname-given | Lu Bei | pinyin | no |
| NOM-001106 | 散灵上人 | epithet | title | Venerable Sanling | hybrid | yes |
| NOM-001112 | 楚月萱 | person-name | han-surname-given | Chu Yuexuan | pinyin | no |
| NOM-001114 | 豫寰 | person-name | non-han-or-uncertain | Yuhuan | pinyin | yes |
| NOM-001118 | 雷图第八伴雷 | title | title | Eighth Companion Thunder of the Thunder Diagram | semantic-calque | no |
| NOM-001119 | 雷图第八灵 | title | title | Eighth Spirit of the Thunder Diagram | semantic-calque | no |
| NOM-001122 | 九天魔尊 | epithet | title | Demon Exalt of the Nine Heavens | literary-neologism | yes |
| NOM-001125 | 颠落大帝 | title | title | Dianluo the Great Emperor | hybrid | no |
| NOM-001131 | 少帝 | title | title | Young Emperor | semantic-calque | no |
| NOM-001143 | 六代朱雀 | title | title | Sixth-Generation Vermilion Bird | semantic-calque | no |
| NOM-001153 | 大荒上人 | epithet | title | Venerable Dahuang | hybrid | yes |
| NOM-001166 | 烨寞 | person-name | non-han-or-uncertain | Yemo | pinyin | yes |
| NOM-001176 | 林殇子 | alias | meaning-name | Linshangzi | pinyin | yes |
| NOM-001180 | 灵动上人 | epithet | title | Venerable Lingdong | hybrid | yes |
| NOM-001184 | 古奴子 | alias | daoist-name | Gunuzi | pinyin | yes |
| NOM-001188 | 七彩道人 | epithet | title | Seven-Hued Daoist | semantic-calque | yes |
| NOM-001196 | 神长老 | title | title | Divine Elder | semantic-calque | no |
| NOM-001204 | 封尊 | title | title | Seal Exalt | literary-neologism | yes |
| NOM-001212 | 南诏上人 | title | title | Venerable Nanzhao | hybrid | no |
| NOM-001218 | 血衫童子 | title | title | Blood-Robed Child | semantic-calque | no |
| NOM-001219 | 寒衣童子 | title | title | Cold-Robed Child | semantic-calque | no |
| NOM-001227 | 连道非 | person-name | non-han-or-uncertain | Liandaofei | pinyin | yes |
| NOM-001229 | 龙磐子 | person-name | non-han-or-uncertain | Longpanzi | pinyin | yes |
| NOM-001234 | 虚神天尊 | title | title | Xushen the Heavenly Exalt | hybrid | yes |
| NOM-001236 | 赤魂子 | person-name | non-han-or-uncertain | Chihunzi | pinyin | yes |
| NOM-001237 | 苏道 | person-name | non-han-or-uncertain | Sudao | pinyin | yes |
| NOM-001243 | 大尊 | title | title | Grand Exalt | literary-neologism | yes |
| NOM-001252 | 大天尊 | title | title | Grand Heavenly Exalt | literary-neologism | yes |
| NOM-001253 | 七彩仙尊 | title | title | Seven-Hued Immortal Exalt | literary-neologism | yes |
| NOM-001260 | 道非杉 | person-name | non-han-or-uncertain | Daofeishan | pinyin | yes |
| NOM-001267 | 矾珊梦 | person-name | non-han-or-uncertain | Fanshanmeng | pinyin | yes |
| NOM-001268 | 矾姗璐 | person-name | non-han-or-uncertain | Fanshanlu | pinyin | yes |
| NOM-001273 | 玄罗 | person-name | non-han-or-uncertain | Xuanluo | pinyin | yes |
| NOM-001274 | 道一 | person-name | non-han-or-uncertain | Daoyi | pinyin | yes |
| NOM-001275 | 道一大天尊 | title | title | Daoyi the Grand Heavenly Exalt | hybrid | yes |
| NOM-001298 | 云逸封 | person-name | non-han-or-uncertain | Yunyifeng | pinyin | yes |
| NOM-001308 | 秦梅 | person-name | han-surname-given | Qin Mei | pinyin | no |
| NOM-001309 | 昆鹏 | person-name | non-han-or-uncertain | Kunpeng | pinyin | yes |
| NOM-001319 | 杜青 | person-name | han-surname-given | Du Qing | pinyin | no |
| NOM-001323 | 青牛真人 | title | title | Qingniu the Perfected | hybrid | no |
| NOM-001325 | 炎栾 | person-name | non-han-or-uncertain | Yanluan | pinyin | yes |
| NOM-001332 | 青牛老祖 | title | title | Qingniu Ancestor | hybrid | no |
| NOM-001340 | 绿魔使者 | title | title | Green-Demon Envoy | semantic-calque | no |
| NOM-001342 | 孟梓海 | person-name | han-surname-given | Meng Zihai | pinyin | no |
| NOM-001343 | 欧阳慧 | person-name | compound-surname-given | Ouyang Hui | pinyin | no |
| NOM-001344 | 云空 | person-name | non-han-or-uncertain | Yunkong | pinyin | yes |
| NOM-001346 | 武封大天尊 | title | title | Wufeng the Grand Heavenly Exalt | hybrid | yes |
| NOM-001349 | 许东德 | person-name | han-surname-given | Xu Dongde | pinyin | no |
| NOM-001351 | 吕文冉 | person-name | han-surname-given | Lü Wenran | pinyin | no |
| NOM-001353 | 刘之源 | person-name | han-surname-given | Liu Zhiyuan | pinyin | no |
| NOM-001354 | 许薇 | person-name | han-surname-given | Xu Wei | pinyin | no |
| NOM-001355 | 许德才 | person-name | han-surname-given | Xu Decai | pinyin | no |
| NOM-001358 | 张道宗 | person-name | han-surname-given | Zhang Daozong | pinyin | no |
| NOM-001360 | 天牛侍仆 | title | title | Servant of Tianniu | hybrid | no |
| NOM-001365 | 唐佳 | person-name | han-surname-given | Tang Jia | pinyin | no |
| NOM-001366 | 边云 | person-name | han-surname-given | Bian Yun | pinyin | no |
| NOM-001370 | 道魔宗主 | title | title | Master of the Dao-Demon Sect | semantic-calque | no |
| NOM-001379 | 金尊 | title | title | Golden Exalt | literary-neologism | yes |
| NOM-001380 | 虚天尊 | title | title | Void Heavenly Exalt | literary-neologism | yes |
| NOM-001381 | 跃天尊 | title | title | Heaven-Leaping Exalt | literary-neologism | yes |
| NOM-001383 | 八极大天尊 | title | title | Baji the Grand Heavenly Exalt | hybrid | yes |
| NOM-001384 | 双子大天尊 | title | title | Shuangzi the Grand Heavenly Exalt | hybrid | yes |
| NOM-001385 | 久帝大天尊 | title | title | Jiudi the Grand Heavenly Exalt | hybrid | yes |
| NOM-001386 | 道魔宗天尊老祖 | title | title | Heavenly Exalt Ancestor of the Dao-Demon Sect | literary-neologism | yes |
| NOM-001398 | 赤峰天尊 | title | title | Chifeng the Heavenly Exalt | hybrid | yes |
| NOM-001400 | 海子 | person-name | non-han-or-uncertain | Haizi | pinyin | yes |
| NOM-001401 | 海子天尊 | title | title | Haizi the Heavenly Exalt | hybrid | yes |
| NOM-001403 | 竹林天尊 | title | title | Zhulin the Heavenly Exalt | hybrid | yes |
| NOM-001404 | 冥道尊 | title | title | Nether Dao Exalt | literary-neologism | yes |
| NOM-001407 | 金大仙 | nickname | nickname | Great Immortal Jin | hybrid | yes |
| NOM-001410 | 孤崖天尊 | title | title | Guya the Heavenly Exalt | hybrid | yes |
| NOM-001412 | 东临大天尊 | title | title | Donglin the Grand Heavenly Exalt | hybrid | yes |
| NOM-001413 | 连云决 | person-name | non-han-or-uncertain | Lian Yunjue | pinyin | yes |
| NOM-001415 | 雪雨跃天尊 | title | title | Xueyu the Heaven-Leaping Exalt | hybrid | yes |
| NOM-001416 | 子奀跃天尊 | title | title | Zi'en the Heaven-Leaping Exalt | hybrid | yes |
| NOM-001417 | 白发跃天尊 | title | title | White-Haired Heaven-Leaping Exalt | literary-neologism | yes |
| NOM-001419 | 古道大天尊 | title | title | Gudao the Grand Heavenly Exalt | hybrid | yes |
| NOM-001422 | 上道玄 | person-name | non-han-or-uncertain | Shangdaoxuan | pinyin | yes |
| NOM-001430 | 黑发王林 | epithet | title | Black-Haired Wang Lin | hybrid | yes |
| NOM-001431 | 戮默 | person-name | non-han-or-uncertain | Lumo | pinyin | yes |
| NOM-001444 | 计都 | person-name | non-han-or-uncertain | Jidu | pinyin | yes |
| NOM-001445 | 计都皇子 | title | title | Prince Jidu | hybrid | no |
| NOM-001447 | 宋致 | person-name | han-surname-given | Song Zhi | pinyin | no |
| NOM-001448 | 烨海 | person-name | non-han-or-uncertain | Yehai | pinyin | yes |
| NOM-001449 | 东梅 | person-name | non-han-or-uncertain | Dongmei | pinyin | yes |
| NOM-001451 | 宋天 | person-name | han-surname-given | Song Tian | pinyin | no |
| NOM-001452 | 宋天大天尊 | title | title | Song Tian, Grand Heavenly Exalt | hybrid | yes |
| NOM-001458 | 道古国师 | title | title | State Preceptor of Daogu | hybrid | no |
| NOM-001459 | 圣皇祖 | title | title | Sacred Imperial Ancestor | semantic-calque | no |
| NOM-001460 | 烨微 | person-name | non-han-or-uncertain | Yewei | pinyin | yes |
| NOM-001466 | 刑罚 | title | title | Punishment | semantic-calque | yes |
| NOM-001471 | 周洛久 | person-name | han-surname-given | Zhou Luojiu | pinyin | no |
| NOM-001474 | 极古大天尊 | title | title | Jigu the Grand Heavenly Exalt | hybrid | yes |
| NOM-001475 | 宋玉 | person-name | han-surname-given | Song Yu | pinyin | no |
| NOM-001481 | 王石 | person-name | han-surname-given | Wang Shi | pinyin | yes |
| NOM-001485 | 司南 | person-name | non-han-or-uncertain | Sinan | pinyin | yes |
| NOM-001488 | 青虹 | person-name | non-han-or-uncertain | Qinghong | pinyin | yes |
| NOM-001497 | 天尊 | title | title | Heavenly Exalt | literary-neologism | yes |
| NOM-001498 | 黄龙 | person-name | han-surname-given | Huang Long | pinyin | yes |
| NOM-001499 | 罗睺 | person-name | non-han-or-uncertain | Luohou | pinyin | yes |

The JSONL file is the substantive per-item producer artifact. This Markdown file is its human-readable routing and decision index; neither artifact records acceptance.
