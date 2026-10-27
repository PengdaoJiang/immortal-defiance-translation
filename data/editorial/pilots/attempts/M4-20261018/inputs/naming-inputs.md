# 旧试译命名与当前 M3 依赖盘点（管理用，不发旧译给消费者）

身份：`/root/m3_final_delivery_verification_sol`。仅七样本中历史P明确列出的命名对象及源文定位，不重审英文选择，不重开M3。相同字符串不是完整许可；current owner、approved REND与原P条件可能不同。

当前P/C/A的准确路径/hash、item pointer、完整当前接口/继承链/actual_uses/包limits在`naming-seven-current-records.json`；按明确source_key解析并含七个中文单位显式源定位的完整载荷在`naming-seven-current-use-records.jsonl`。不复制王林／道等全书级载荷，不把未导出记录说成non-use；其余仍按正式P路径及结构化key查阅。旧表只用于本次差异盘点，不能发给两组消费者作为答案。

## PILOT-001

### 旧P实际声明的对象

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | person |
| TERM-0051 | 飞剑 | flying sword | artifact class |
| ENT-0038 | 恒岳峰 | Hengyue Peak | place |
| ENT-0019 | 赵国 | Zhao State | state |
| ENT-0040 | 天水城 | Skywater City | city |
| TERM-0028 | 里 | li | unchanged measure |
| ENT-0016 | 修真界 | the Cultivation World | realm-place |

The later phrase “northern Zhao” is a grammatical abbreviation of Zhao State, not a second owner. `li` is not converted to miles.


### 当前正式对象与候选

| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |
| --- | --- | --- | --- | --- |
| NOM-000005／ENT-0001 | 王林 | Wang Lin | REND-000010: Wang Lin | `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json#/item_records/0` |
| NOM-000064／TERM-0051 | 飞剑 | flying sword | REND-000161: flying sword | `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-m2-20261015.producer.json#/item_records/4` |
| NOM-000107／ENT-0038 | 恒岳峰 | Hengyue Peak | REND-000272: Hengyue Peak | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json#/item_records/6` |
| NOM-000032／ENT-0019 | 赵国 | Zhao State | REND-004368: Zhao | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json#/item_records/1` |
| NOM-000119／ENT-0040 | 天水城 | Tianshui City | REND-004419: Tianshui City | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json#/item_records/8` |
| NOM-000026／TERM-0028 | 里 | li | REND-000063: li | `data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-m2-promotion-20261018.producer.json#/item_records/0` |
| NOM-000017／ENT-0016 | 修真界 | the world of cultivation | REND-004361: the world of cultivation | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json#/item_records/0` |

## PILOT-002

### 旧P实际声明的对象

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | person |
| TERM-0045 | 结丹期 | Elixir Formation Stage | attacker realm |
| TERM-0054 | 筑基期 | Foundation Establishment Stage | victims in the attacker's inference |
| TERM-0048 | 法宝 | arcane treasure | artifact class |
| ENT-0064 | 火焚国 | Fire-Scourged State | state |
| TERM-0092 | 丹宝 | pill treasure | issued artifact class |
| TERM-0059 | 阵法 | Formation Arts | destination system at `P0032`; controlled local realization “formation site” |

At `P0032`, `布置阵法之处` means the place where the Formation Arts had been laid out. “Formation site” is a reversible, context-controlled grammatical and local realization of the registered owner TERM-0059 inside that destination phrase: it does not create a new nomenclature candidate, and it is not an unregistered term. The golden awl, silver fist, and palm print remain lowercase source-bounded descriptions; those descriptions are not registered or presented as new canonical owners.


### 当前正式对象与候选

| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |
| --- | --- | --- | --- | --- |
| NOM-000005／ENT-0001 | 王林 | Wang Lin | REND-000010: Wang Lin | `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json#/item_records/0` |
| NOM-000056／TERM-0045 | 结丹期 | Elixir Formation Stage | REND-006980: Elixir Formation Stage | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/5` |
| NOM-000067／TERM-0054 | 筑基期 | Foundation Establishment Stage | REND-006982: Foundation Establishment Stage | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/7` |
| NOM-000060／TERM-0048 | 法宝 | magical treasure | REND-004380: magical treasure | `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-m2-20261015.producer.json#/item_records/3` |
| NOM-000202／ENT-0064 | 火焚国 | Fireburn | REND-004470: Fireburn | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json#/item_records/16` |
| NOM-000125／TERM-0092 | 丹宝 | Core-Forged Treasure | REND-004423: Core-Forged Treasure | `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-m2-20261015.producer.json#/item_records/12` |
| NOM-000075／TERM-0059 | 阵法 | formation | REND-004388: formation | `data/nomenclature/batches/attempts/M3-N2N4-20261011-FORMATIONS.final-m2-promotion-20261018.producer.json#/item_records/0` |

## PILOT-003

### 旧P实际声明的对象

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | person |
| ENT-0003 | 司徒南 | Situ Nan | compound-surname personal name |
| TERM-0228 | 问鼎 | Ascendant Stage | prior realm |
| TERM-0308 | 碎涅三境 | Three Nirvana Realms | collective realm sequence |
| ENT-0199 | 叶无忧 | Ye Wuyou | person |
| ENT-0035 | 修真联盟 | Cultivation Alliance | organization |
| TERM-0310 | 窥涅 | Nirvana Scrying | first realm |
| TERM-0309 | 净涅 | Nirvana Purification | second realm |
| TERM-0307 | 碎涅 | Nirvana Shattering | third realm |
| TERM-0003 | 道 | Dao | metaphysical path/principle |
| TERM-0002 | 修仙 | Cultivation of Immortality | contextually shortened to “cultivation” under its approved fluency note |

“First-generation Vermilion Bird,” “second step,” and “grand completion” are relational descriptions in this source, not substitute canonical realm owners.


### 当前正式对象与候选

| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |
| --- | --- | --- | --- | --- |
| NOM-000005／ENT-0001 | 王林 | Wang Lin | REND-000010: Wang Lin | `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json#/item_records/0` |
| NOM-000101／ENT-0003 | 司徒南 | Situ Nan | REND-000259: Situ Nan | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0078.final-m2-20261015.producer.json#/item_records/0` |
| NOM-000355／TERM-0228 | 问鼎 | Tripod-Questioning Stage | REND-004284: Tripod-Questioning Stage | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/28` |
| NOM-000503／TERM-0308 | 碎涅三境 | Three Nie Realms | REND-004290: Three Nie Realms | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/34` |
| NOM-000514／ENT-0199 | 叶无忧 | Ye Wuyou | REND-001231: Ye Wuyou | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-m2-20261015.producer.json#/item_records/36` |
| NOM-000098／ENT-0035 | 修真联盟 | Cultivation Alliance | REND-000252: Cultivation Alliance | `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-m2-20261015.producer.json#/item_records/5` |
| NOM-000505／TERM-0310 | 窥涅 | Glimpse-Nie | REND-004292: Glimpse-Nie | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/36` |
| NOM-000504／TERM-0309 | 净涅 | Pure Nie | REND-004291: Pure Nie | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/35` |
| NOM-000502／TERM-0307 | 碎涅 | Shattered Nie | REND-004289: Shattered Nie | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/33` |
| NOM-000006／TERM-0003 | 道 | Dao | REND-000012: Dao | `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-m2-20261015.producer.json#/item_records/0` |
| NOM-000012／TERM-0002 | 修仙 | cultivation toward immortality | REND-004356: cultivation toward immortality / cultivate immortality | `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-m2-20261015.producer.json#/item_records/2` |

## PILOT-004

### 旧P实际声明的对象

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0157 | 墨智 | Mozhi | person; whole stable name, not split as a Han surname-given name |
| TERM-0067 | 轮回 | Reincarnation | philosophical/cultivation concept |
| ENT-0001 | 王林 | Wang Lin | person |

`无根水` is rendered transparently as “rootless water” because the source immediately defines it through falling rain and loss of flow; the rendering does not promote a new canonical owner or import an external allusion.


### 当前正式对象与候选

| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |
| --- | --- | --- | --- | --- |
| NOM-000406／ENT-0157 | 墨智 | Mozhi | REND-000980: Mozhi | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-m2-20261015.producer.json#/item_records/11` |
| NOM-000093／TERM-0067 | 轮回 | the cycle of rebirth | REND-004403: the cycle of rebirth | `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-m2-20261015.producer.json#/item_records/9` |
| NOM-000005／ENT-0001 | 王林 | Wang Lin | REND-000010: Wang Lin | `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json#/item_records/0` |

## PILOT-005

### 旧P实际声明的对象

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | maker and speaker |
| ENT-0319 | 封仙印 | Immortal-Sealing Seal | newly bestowed artifact name |
| TERM-0437 | 封纹 | Sealing Pattern | repeated inscribed technique unit |
| TERM-0084 | 寸 | cun | small-scale measure |
| TERM-0032 | 丈 | zhang | large-scale measure |
| TERM-0157 | 元神 | Original Spirit | cultivated soul-concept |
| TERM-0275 | 仙力 | Immortal Force | energy |
| TERM-0011 | 神通 | Supernormal Power | contained power |

The small seal before its naming, flesh, sealing aura, golden radiance, and fragment are lowercase descriptions. They do not create extra canonical owners. The source's `天地之间` is ordinary spatial “between heaven and earth,” not an invocation of an unrelated longer technique owner.


### 当前正式对象与候选

| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |
| --- | --- | --- | --- | --- |
| NOM-000005／ENT-0001 | 王林 | Wang Lin | REND-000010: Wang Lin | `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json#/item_records/0` |
| NOM-000760／ENT-0319 | 封仙印 | Immortal-Sealing Seal | REND-001768: Immortal-Sealing Seal | `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-m2-20261015.producer.json#/item_records/66` |
| NOM-000761／TERM-1344 | 封纹 | sealing glyph | REND-004829: sealing glyph | `data/nomenclature/batches/attempts/M3-N2N4-20261011-OTHER.final-m2-20261015.producer.json#/item_records/12` |
| NOM-000116／TERM-0084 | 寸 | cun | REND-000295: cun | `data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-m2-promotion-20261018.producer.json#/item_records/7` |
| NOM-000034／TERM-0032 | 丈 | zhang | REND-000086: zhang | `data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-m2-promotion-20261018.producer.json#/item_records/2` |
| NOM-000221／TERM-0157 | 元神 | Original Spirit | REND-004483: original spirit | `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-m2-20261015.producer.json#/item_records/25` |
| NOM-000448／TERM-0275 | 仙力 | immortal power | REND-004640: immortal power | `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-m2-20261015.producer.json#/item_records/51` |
| NOM-000014／TERM-0011 | 神通 | supernatural power(s) | REND-004358: supernatural power(s) | `data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-m2-20261015.producer.json#/item_records/1` |

## PILOT-006

### 旧P实际声明的对象

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | person |
| ENT-0017 | 王浩 | Wang Hao | person recalled through the carving |
| ENT-0142 | 蛟龙木雕 | Flood-Dragon Woodcarving | complete artifact owner; not a material named “flood-dragon wood” |

`叔叔` and `小哥` are relational forms of address rather than new personal-name owners. They are rendered by scene function as “mister” and “young man.” The ironware shop is a low-salience descriptive institution; the complete carving name obeys ENT-0142.


### 当前正式对象与候选

| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |
| --- | --- | --- | --- | --- |
| NOM-000005／ENT-0001 | 王林 | Wang Lin | REND-000010: Wang Lin | `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json#/item_records/0` |
| NOM-000027／ENT-0017 | 王浩 | Wang Hao | REND-000066: Wang Hao | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-m2-20261015.producer.json#/item_records/0` |
| NOM-000385／ENT-0142 | 蛟龙木雕 | wooden jiao-dragon carving | REND-004594: wooden jiao-dragon carving | `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-m2-20261015.producer.json#/item_records/44` |

## PILOT-007

### 旧P实际声明的对象

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0372 | 一尘子 | Yichenzi | stable whole person-name form |
| ENT-0375 | 柳月龙 | Liu Yuelong | Han surname-given personal name |
| ENT-0374 | 一龙子 | Yilongzi | whole Daoist name/alias owner |
| ENT-0377 | 阵星寒 | Zhenxinghan | stable whole name; M2 rejected an unsupported surname split |
| ENT-0376 | 一星子 | Yixingzi | whole Daoist name/alias owner |
| TERM-0310 | 窥涅 | Nirvana Scrying | realm, contextually modified by “middle” |
| ENT-0016 | 修真界 | the Cultivation World | realm-place |
| ENT-0008 | 罗天星域 | Luotian Star Domain | star domain |
| ENT-0001 / ALIAS-0005 | 王林 / 魔道子 | Wang Lin / Scion of the Demonic Dao | person and source-bounded title |

“Brother Wang” is a relational address, not a personal-name reversal. `道号` is expressed consistently as “Daoist name.”


### 当前正式对象与候选

| item／owner | 中文 | owner 英文 | approved REND | 当前P记录 |
| --- | --- | --- | --- | --- |
| NOM-000850／ENT-0372 | 一尘子 | Yichenzi | REND-001960: Yichenzi | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-m2-20261015.producer.json#/item_records/45` |
| NOM-000853／ENT-0375 | 柳月龙 | Liu Yuelong | REND-001966: Liu Yuelong | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-m2-20261015.producer.json#/item_records/74` |
| NOM-000852／ENT-0374 | 一龙子 | Yilongzi | REND-001964: Yilongzi | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-m2-20261015.producer.json#/item_records/47` |
| NOM-000855／ENT-0377 | 阵星寒 | Zhenxinghan | REND-001970: Zhenxinghan | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-m2-20261015.producer.json#/item_records/49` |
| NOM-000854／ENT-0376 | 一星子 | Yixingzi | REND-001968: Yixingzi | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-m2-20261015.producer.json#/item_records/48` |
| NOM-000505／TERM-0310 | 窥涅 | Glimpse-Nie | REND-004292: Glimpse-Nie | `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015.producer.json#/item_records/36` |
| NOM-000017／ENT-0016 | 修真界 | the world of cultivation | REND-004361: the world of cultivation | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json#/item_records/0` |
| NOM-000634／ENT-0008 | 罗天星域 | Luotian Star Domain | REND-004748: the Luotian Star Domain | `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json#/item_records/70` |
| NOM-000774／ENT-0001 | 魔道子 | Wang Lin | REND-004837: Demonic Adept | `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json#/item_records/5` |

## 边界与实际未完成事项

- 本盘点读完当前49段中文及旧七P的命名表／实际旧英文；没有把旧译文发给新消费者。当前源段另有普通称呼、描写、境界阶段与典故等；`source-surface-locators-not-permissions.json`只是检索位置，不能把子串命中转成owner归属或统一译名。
- 旧003中一代朱雀、第二步、大圆满等原P曾作关系／阶段表达；007中道号、王兄及神通也须依当前有效M3与场景，不能因旧表没有独立条目就推为无命名约束。
- 旧道的TERM-0003定位到NOM-000006，但现有NOM-000015另管同形道；此清单不替消费者判定该句归属。
- 封纹的当前owner是TERM-1344，不得继承旧TERM-0437旧表作当前canonical；元神的owner与approvedREND大小写不同，完整当前接口已原样保留，不自动casefold；蛟龙木雕按完整artifact而不是材质或物种字符串处理。
- 所有列明结构化source_key只做机械解析定位；仅含七单位显式源锚的完整记录导出。本助手不声称重新进行逐条文学审理。共享记录／包级约束不因无直接item key而消失；消费者仍可按P原件现有附件完整读取必要限制。
