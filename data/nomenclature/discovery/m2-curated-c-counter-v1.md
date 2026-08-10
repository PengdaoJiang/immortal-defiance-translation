# M2 C区发现层独立反审 v1

> 范围：V10–V13生产层336项、9,947条raw处置所形成的语义结果、616个scope（其中419个producer no-new scope）。本文件只反审发现层，不改正式TSV、pipeline、tests、receipts或gate。

## 覆盖与净结论

- item覆盖：336/336；处置：`{'accept': 241, 'merge': 50, 'reject': 8, 'rework': 37}`。
- scope覆盖：616/616；producer no-new scope挑战：419/419；结果：`{'item-linkage-rework': 35, 'missed-item': 23, 'no-miss-after-counter-read': 553, 'source-interface-only': 5}`。
- scope漏召回建议：30项，分布于23个scope。
- 自定义kind均映射到正式宽类；分布：`{'allusion': 10, 'artifact': 24, 'cultural-concept': 6, 'epithet': 1, 'formation': 10, 'institution': 3, 'material': 3, 'nickname': 1, 'organization': 40, 'other': 32, 'person-name': 33, 'place': 55, 'poetic-compound': 7, 'realm': 23, 'scripture-or-text': 1, 'species': 6, 'technique': 41, 'time-expression': 1, 'title': 39}`。映射是建议，不改producer。
- 判定坚持语义首见：普通同形、长词子串、跨词边界和后期复现均不能冒充首锚。

## 高影响纠偏

- 子串/同形污染：道非←力道非常，云门←水云门，天门←青天门，边云←天边云，云空←普通云空，道果←暗道果然，战印←一战印证，计都←算计都会，金刚←金刚道，极天草←极天草原。
- 边界/类型：连云决为姓连名云决；天门为宗门；古道三分神是二劫环节；踏天一步为神通；仙祖八极应归仙祖八极道；因果阵应归生死真假因果阵。
- 伪拆分：天牛死魂→天牛魂；地火主/子脉龙魂→火龙魂；赤峰→赤峰天尊；十阳→仙罡第十阳；刑罚戮默→戮默+刑罚。
- 普通描述拒绝：碎石大陆、破界、魔掌乾坤、赤红山、魂衍道雷、闪电符、死宗、禁锢封印。
- 跨区：向家在SU-1是‘向家中’方向结构，语义首见为SU-642；C区后期复现必须并入全书同概念。其余跨区复现亦以`merge`标明。

## 专项链复核

- 三损/二劫：三损是上位体系；二劫是其中阶段；古道三分神文本明确属于第二劫，不得当作化身术。
- 天尊链：金尊为接近空劫圆满的层级；天尊/虚天尊为其上解释关系；跃天尊居天尊与大天尊之间；大天尊为九阳最高层。虚神天尊等专号不得与等级名混并。
- 身份有效期：黑发王林是叙事状态标签；戮默是第二真身自取之名；刑罚是SU-2037以后获授称号。三者不得倒推同一时期。
- 封尊有效期：SU-1498信物证明制度/职位先存在，不证明王林当时已任；后文‘代封尊’才标记持有人身份生效。
- 古族/仙族：两个顶层族群分立；古族内部古神/古妖/古魔与道古/始古/极古分别是种属、政治血脉关系，不能压成一个组织。
- 本源家族：因果、生死、禁制、虚、杀戮、雷、太初、五行、木、金、默灭等各自成原则；修饰成分只在文本确立时建项，不为每个关系包装再造伪实体。

## 13个seed纠偏复核

| seed | 反审结论 |
|---|---|
| 封尊 | 制度先于持有人；代封尊有效期后起。 |
| 召河星域 | place；保持全书同地理实体。 |
| 仙罡大陆 | cosmological world→正式place，不是境界。 |
| 洞府界 | cosmological world→正式place，不是境界。 |
| 大天尊 | 等级链最高层之一；与个人专号分开。 |
| 大魂门 | organization；不因‘门’误判门槛。 |
| 玄罗 | 非姓氏式整体名；N1需说明构形。 |
| 道魔宗 | organization。 |
| 金砖/金尊纠偏 | 原书设定项是金尊，不是金砖；金尊位于天尊以下。 |
| 跃天尊 | 天尊与大天尊之间的等级。 |
| 戮默 | 第二真身自命，正式建议person-name。 |
| 踏天境 | 首见嵌于半步踏天境，两个层级要分立但关联。 |
| 定界罗盘 | artifact；请求/提及不自动证明取得或持有。 |

## 六个M1未决接口

| scope | issue | 反审处置 |
|---|---|---|
| SU-001473 | `ISSUE-M1-FOR-U014B` | ‘轰隆隆之之卷在了’有竞争修复，保持M1未决；本scope不得据名词反推补字。 |
| SU-001876 | `ISSUE-M1-FOR-W0043` | ‘最终，让走进了那七道宗’主语/删字未决；唐佳等不因同scope自动继承。 |
| SU-001882 | `ISSUE-M1-FOR-F082` | ‘走出中’未决，但不触及雷帝珠/雷帝洲锚。 |
| SU-001924 | `ISSUE-M1-CAND-0024` | ‘似挣扎挣扎’修复未决；不据术语表反向改正文。 |
| SU-001975 | `ISSUE-M1-FOR-F082` | ‘走出中’未决，但不触及龙鬼P0048锚。 |
| SU-001994 | `ISSUE-M1-FOR-PABAI` | ‘罢劾古皇’政治谓语未决；只保留scope接口，不污染五个命名项。 |

## 非accept item逐项索引

| item | 词形 | 建议 | 正式kind | 修正锚/并入 | 理由 |
|---|---|---|---|---|---|
| M2C-ITEM-0001 | 向家 | merge | organization | GLOBAL-CONCEPT:向家 | C区召回的是全书同概念“向家”的复现，不是C区新项；语义首锚应按SU-000642-P0021归入全局canonical。 |
| M2C-ITEM-0002 | 造化 | merge | cultural-concept | M2A-ITEM-00203 | C区召回的是全书同概念“造化”的复现，不是C区新项；语义首锚应按SU-000031-P0006归入全局canonical。 |
| M2C-ITEM-0003 | 道非 | rework | person-name | SU-001534-P0003 | 首锚是‘力道非常’中的跨词边界子串；后文又把道非杉误拆进同项。SU-1534自称‘本王连道非’，故全名是连道非，不能把道非同时包装成两个不同人物。 |
| M2C-ITEM-0004 | 周紫虹 | merge | person-name | GLOBAL-CONCEPT:周紫虹 | C区召回的是全书同概念“周紫虹”的复现，不是C区新项；语义首锚应按SU-000106-P0054归入全局canonical。 |
| M2C-ITEM-0005 | 乾坤 | merge | cultural-concept | GLOBAL-CONCEPT:乾坤 | C区召回的是全书同概念“乾坤”的复现，不是C区新项；语义首锚应按SU-000181-P0008归入全局canonical。 |
| M2C-ITEM-0006 | 五花八门 | rework | cultural-concept | SU-001757-P0021 | SU-145只是普通成语；到东临宗叙述中才出现作为术法门类繁复性的设定用法。普通同形不能充当技术义首见。 |
| M2C-ITEM-0007 | 缩地成寸 | merge | technique | GLOBAL-CONCEPT:缩地成寸 | C区召回的是全书同概念“缩地成寸”的复现，不是C区新项；语义首锚应按SU-000159-P0028归入全局canonical。 |
| M2C-ITEM-0008 | 五行星 | merge | place | M2A-ITEM-00589 | C区召回的是全书同概念“五行星”的复现，不是C区新项；语义首锚应按SU-000596-P0014归入全局canonical。 |
| M2C-ITEM-0009 | 远古凶兽 | merge | species | M2A-ITEM-00460 | C区召回的是全书同概念“远古凶兽”的复现，不是C区新项；语义首锚应按SU-000240-P0015归入全局canonical。 |
| M2C-ITEM-0010 | 天运子 | merge | person-name | M2A-ITEM-00466 | C区召回的是全书同概念“天运子”的复现，不是C区新项；语义首锚应按SU-000249-P0052归入全局canonical。 |
| M2C-ITEM-0011 | 墨智 | merge | person-name | GLOBAL-CONCEPT:墨智 | C区召回的是全书同概念“墨智”的复现，不是C区新项；语义首锚应按SU-000267-P0065归入全局canonical。 |
| M2C-ITEM-0012 | 三损 | merge | realm | GLOBAL-CONCEPT:三损 | C区召回的是全书同概念“三损”的复现，不是C区新项；语义首锚应按SU-000270-P0033归入全局canonical。 |
| M2C-ITEM-0013 | 开天斧 | merge | artifact | GLOBAL-CONCEPT:开天斧 | C区召回的是全书同概念“开天斧”的复现，不是C区新项；语义首锚应按SU-000300-P0026归入全局canonical。 |
| M2C-ITEM-0014 | 第三魂 | rework | other | SU-001685-P0012 | SU-301的孙泰第三魂与七彩仙尊魂分化不是同一对象；生产记录把普通序数同形误当设定首见。 |
| M2C-ITEM-0015 | 天门 | rework | organization | SU-001916-P0011 | SU-313只命中‘青天门’子串；C区‘有一宗名为天门’明确定义的是宗门，不是修炼门槛。 |
| M2C-ITEM-0016 | 道果 | merge | artifact | GLOBAL-CONCEPT:道果 | C区召回的是全书同概念“道果”的复现，不是C区新项；语义首锚应按SU-000479-P0031归入全局canonical。 |
| M2C-ITEM-0017 | 云门 | rework | organization | SU-001932-P0046 | SU-477只命中‘水云门’长词子串；独立宗门云门在大圣洲情节才成立。 |
| M2C-ITEM-0018 | 边云 | rework | person-name | SU-001873-P0030 | SU-477是‘天边云涌’跨词边界；SU-1873以‘散修，边云’自报姓名才是人物义首见。 |
| M2C-ITEM-0019 | 云空 | rework | person-name | SU-001836-P0026 | SU-509的‘穿透了云空’是普通景物语；SU-1836以‘云空大师兄/这个名字’引入人物。 |
| M2C-ITEM-0020 | 灯火阑珊 | merge | allusion | GLOBAL-CONCEPT:灯火阑珊 | C区召回的是全书同概念“灯火阑珊”的复现，不是C区新项；语义首锚应按SU-000556-P0003归入全局canonical。 |
| M2C-ITEM-0021 | 灵神 | rework | other | SU-001510-P0017 | SU-571命中‘剑灵神通’跨边界；SU-1510才把灵神作为可凝聚、可生死的修炼实体。 |
| M2C-ITEM-0022 | 一鸣惊人 | merge | allusion | GLOBAL-CONCEPT:一鸣惊人 | C区召回的是全书同概念“一鸣惊人”的复现，不是C区新项；语义首锚应按SU-000573-P0010归入全局canonical。 |
| M2C-ITEM-0023 | 圣旨 | merge | scripture-or-text | GLOBAL-CONCEPT:圣旨 | C区召回的是全书同概念“圣旨”的复现，不是C区新项；语义首锚应按SU-000625-P0020归入全局canonical。 |
| M2C-ITEM-0024 | 远古仙域 | merge | place | M2A-ITEM-00612 | C区召回的是全书同概念“远古仙域”的复现，不是C区新项；语义首锚应按SU-000642-P0012归入全局canonical。 |
| M2C-ITEM-0025 | 古族 | merge | organization | GLOBAL-CONCEPT:古族 | C区召回的是全书同概念“古族”的复现，不是C区新项；语义首锚应按SU-000671-P0039归入全局canonical。 |
| M2C-ITEM-0026 | 帝山 | merge | place | GLOBAL-CONCEPT:帝山 | C区召回的是全书同概念“帝山”的复现，不是C区新项；语义首锚应按SU-000681-P0061归入全局canonical。 |
| M2C-ITEM-0027 | 重玄子 | merge | person-name | GLOBAL-CONCEPT:重玄子 | C区召回的是全书同概念“重玄子”的复现，不是C区新项；语义首锚应按SU-000724-P0052归入全局canonical。 |
| M2C-ITEM-0028 | 祖城 | merge | place | GLOBAL-CONCEPT:祖城 | C区召回的是全书同概念“祖城”的复现，不是C区新项；语义首锚应按SU-000878-P0028归入全局canonical。 |
| M2C-ITEM-0029 | 仙族 | merge | organization | GLOBAL-CONCEPT:仙族 | C区召回的是全书同概念“仙族”的复现，不是C区新项；语义首锚应按SU-000930-P0026归入全局canonical。 |
| M2C-ITEM-0030 | 天逆大门 | merge | artifact | GLOBAL-CONCEPT:天逆大门 | C区召回的是全书同概念“天逆大门”的复现，不是C区新项；语义首锚应按SU-000963-P0041归入全局canonical。 |
| M2C-ITEM-0031 | 八妃 | merge | title | GLOBAL-CONCEPT:八妃 | C区召回的是全书同概念“八妃”的复现，不是C区新项；语义首锚应按SU-000996-P0034归入全局canonical。 |
| M2C-ITEM-0032 | 掌尊 | merge | title | GLOBAL-CONCEPT:掌尊 | C区召回的是全书同概念“掌尊”的复现，不是C区新项；语义首锚应按SU-001015-P0008归入全局canonical。 |
| M2C-ITEM-0033 | 古之三族 | merge | organization | GLOBAL-CONCEPT:古之三族 | C区召回的是全书同概念“古之三族”的复现，不是C区新项；语义首锚应按SU-001051#heading归入全局canonical。 |
| M2C-ITEM-0034 | 皇尊 | merge | title | GLOBAL-CONCEPT:皇尊 | C区召回的是全书同概念“皇尊”的复现，不是C区新项；语义首锚应按SU-001082-P0001归入全局canonical。 |
| M2C-ITEM-0035 | 神宗 | merge | organization | GLOBAL-CONCEPT:神宗 | C区召回的是全书同概念“神宗”的复现，不是C区新项；语义首锚应按SU-001093-P0023归入全局canonical。 |
| M2C-ITEM-0036 | 二劫 | merge | realm | GLOBAL-CONCEPT:二劫 | C区召回的是全书同概念“二劫”的复现，不是C区新项；语义首锚应按SU-001145-P0012归入全局canonical。 |
| M2C-ITEM-0037 | 封灭 | merge | organization | GLOBAL-CONCEPT:封灭族 | ‘封灭’仅是章题/语境中的族名短形，不足以另立lineage-name；并入封灭族并保留表层变体。 |
| M2C-ITEM-0038 | 封灭族 | merge | organization | GLOBAL-CONCEPT:封灭族 | C区召回的是全书同概念“封灭族”的复现，不是C区新项；语义首锚应按SU-001198#heading归入全局canonical。 |
| M2C-ITEM-0039 | 封界大阵 | merge | formation | GLOBAL-CONCEPT:封界大阵 | C区召回的是全书同概念“封界大阵”的复现，不是C区新项；语义首锚应按SU-001202-P0041归入全局canonical。 |
| M2C-ITEM-0040 | 仙龙 | merge | species | GLOBAL-CONCEPT:仙龙 | C区召回的是全书同概念“仙龙”的复现，不是C区新项；语义首锚应按SU-001211-P0015归入全局canonical。 |
| M2C-ITEM-0041 | 战印 | rework | artifact | SU-001662-P0042 | SU-1236的‘一战印证’跨越词界；后文作为战纹/战印的制度性印记才成立。 |
| M2C-ITEM-0042 | 师尊如父 | merge | cultural-concept | GLOBAL-CONCEPT:师尊如父 | C区召回的是全书同概念“师尊如父”的复现，不是C区新项；语义首锚应按SU-001255-P0036归入全局canonical。 |
| M2C-ITEM-0043 | 因果本源 | merge | other | GLOBAL-CONCEPT:因果本源 | C区召回的是全书同概念“因果本源”的复现，不是C区新项；语义首锚应按SU-001267-P0004归入全局canonical。 |
| M2C-ITEM-0044 | 生死本源 | merge | other | GLOBAL-CONCEPT:生死本源 | C区召回的是全书同概念“生死本源”的复现，不是C区新项；语义首锚应按SU-001267-P0004归入全局canonical。 |
| M2C-ITEM-0045 | 太古神境 | merge | place | GLOBAL-CONCEPT:太古神境 | C区召回的是全书同概念“太古神境”的复现，不是C区新项；语义首锚应按SU-001270-P0033归入全局canonical。 |
| M2C-ITEM-0046 | 空灭 | rework | cultural-concept | SU-001740-P0046 | SU-1348只在‘叛空灭道’长词中命中；后文‘空灭之气/空灭之宝’显示它是空灭性质或层级概念，文本不足以立为境界。 |
| M2C-ITEM-0047 | 空灭道 | rework | realm | SU-002038-P0040 | 早期‘叛空灭道’不足以证明独立道路名；终卷回述踏天路时空灭道才取得清晰层级语境。 |
| M2C-ITEM-0048 | 空门 | merge | realm | GLOBAL-CONCEPT:空门 | C区召回的是全书同概念“空门”的复现，不是C区新项；语义首锚应按SU-001357-P0004归入全局canonical。 |
| M2C-ITEM-0049 | 禁制本源 | merge | other | GLOBAL-CONCEPT:禁制本源 | C区召回的是全书同概念“禁制本源”的复现，不是C区新项；语义首锚应按SU-001389-P0003归入全局canonical。 |
| M2C-ITEM-0050 | 虚之本源 | merge | other | GLOBAL-CONCEPT:虚之本源 | C区召回的是全书同概念“虚之本源”的复现，不是C区新项；语义首锚应按SU-001392-P0036归入全局canonical。 |
| M2C-ITEM-0051 | 烨寞 | merge | person-name | GLOBAL-CONCEPT:烨寞 | C区召回的是全书同概念“烨寞”的复现，不是C区新项；语义首锚应按SU-001407-P0004归入全局canonical。 |
| M2C-ITEM-0052 | 三命 | merge | technique | GLOBAL-CONCEPT:三命 | 三命是全书既有概念/术法簇的短形，不能因C区召回再包装为独立technique-alias。 |
| M2C-ITEM-0053 | 封灭族祭坛 | merge | place | GLOBAL-CONCEPT:封灭族祭坛 | C区召回的是全书同概念“封灭族祭坛”的复现，不是C区新项；语义首锚应按SU-001450-P0040归入全局canonical。 |
| M2C-ITEM-0060 | 碎石大陆 | reject | place | SU-001476-P0058 | ‘碎石大陆’只是被击碎大陆碎块的描述，未获命名证据。 |
| M2C-ITEM-0084 | 仙族不灭体 | rework | other | SU-001527#heading | 正文呈现的是仙族不灭体的身体/状态设定，未证明它是可施展的独立术法。 |
| M2C-ITEM-0090 | 破界 | reject | technique | SU-001538-P0019 | ‘破界’在该处是普通破开界面动作，未被命名为独立术法。 |
| M2C-ITEM-0099 | 生死印 | rework | technique | SU-001606-P0032 | SU-1599先命中‘生死印记’长词；SU-1606才出现作为印法的完整命名。 |
| M2C-ITEM-0116 | 因果阵 | rework | formation | SU-001639-P0010 | 正文完整名称是‘生死真假因果阵’；‘因果阵’只是后续省称，不应另立伪独立阵法。 |
| M2C-ITEM-0138 | 古道三分神 | rework | realm | SU-001696-P0043 | 原文明确说‘第二劫为古道三分神’，这是三损/二劫链上的劫阶，不是施展出的化身术。 |
| M2C-ITEM-0149 | 计都 | rework | person-name | SU-001994-P0061 | SU-1711只命中‘算计都会’跨词边界；SU-1994的计都皇子才是名字/称号组合的真实人物锚。 |
| M2C-ITEM-0150 | 天运本尊 | merge | other | M2C-ITEM-0010 | 天运本尊是天运子的本尊/形态关系，不是独立命名实体；并入天运子身份档案。 |
| M2C-ITEM-0153 | 九转心轮 | rework | formation | SU-001726-P0018 | 正文称九转心轮为‘五行星最强大阵’，其制度归属是阵法，不是器物—术法混合包装。 |
| M2C-ITEM-0163 | 魔掌乾坤 | reject | technique | SU-001773#heading | ‘魔掌乾坤第一关’仅为章题修辞，正文没有名为魔掌乾坤的术法。 |
| M2C-ITEM-0178 | 火龙魂 | rework | other | SU-001801-P0034 | 首个候选落在‘地火龙魂’长复合词内；独立火龙魂称谓在后文才出现。 |
| M2C-ITEM-0179 | 地火子脉龙魂 | merge | other | M2C-ITEM-0178 | 地火子脉只是火龙魂的来源/关系修饰，不另拆实体。 |
| M2C-ITEM-0181 | 赤红山 | reject | place | SU-001811-P0021 | 原文只有‘赤红山峰’，是颜色加普通山体描述，并非地名赤红山。 |
| M2C-ITEM-0182 | 解魂 | rework | material | SU-001812-P0013 | SU-1811先命中‘解魂果’长词；SU-1812明确说‘名为解魂的仙果’，完整实体应以解魂果为canonical。 |
| M2C-ITEM-0185 | 地火主脉龙魂 | merge | other | M2C-ITEM-0178 | 地火主脉只是火龙魂的来源/关系修饰，不另拆实体。 |
| M2C-ITEM-0187 | 仙祖八极 | rework | technique | SU-001816#heading | 章题省作仙祖八极，正文稳定全称为仙祖八极道；短形不应另成系统项。 |
| M2C-ITEM-0189 | 天牛死魂 | merge | other | M2C-ITEM-0210 | 天牛死魂仅见章题，正文稳定使用天牛魂；死是状态说明，不建立第二实体。 |
| M2C-ITEM-0192 | 天峰 | rework | place | SU-001916-P0018 | SU-1821只命中青天峰子串；天门宗内的独立天峰在SU-1916才成立。 |
| M2C-ITEM-0194 | 魂衍道雷 | reject | technique | SU-001822#heading | 魂衍道雷只见章题拼合，正文没有将其命名为独立术法/雷法。 |
| M2C-ITEM-0198 | 国师 | rework | title | SU-000880-P0011 | 国师是跨政权、跨持有人的通用官职；以SU-1828作全书首见会抹去早期同职。正式化须按政权/持有人分义或作为通用官职合并。 |
| M2C-ITEM-0200 | 极天草 | rework | place | SU-001831-P0026 | 语料只有地名‘极天草原’，不存在名为极天草的材料。 |
| M2C-ITEM-0202 | 绿魔使 | rework | title | SU-001833-P0015 | 文本完整称谓是‘绿魔使者’，绿魔使仅为被截断的前缀。 |
| M2C-ITEM-0218 | 蝎魂 | rework | other | SU-001867-P0006 | 实体完整称作绿魔蝎魂；蝎魂只是语境内省称，不应脱离族属另立。 |
| M2C-ITEM-0227 | 闪电符 | reject | artifact | SU-001883-P0016 | 文本是闪电符号/闪电符文的普通描述，不存在名为闪电符的器物。 |
| M2C-ITEM-0235 | 天尊 | merge | realm | M2A-ITEM-00559 | C区召回的是全书同概念“天尊”的复现，不是C区新项；语义首锚应按SU-000477-P0008归入全局canonical。 |
| M2C-ITEM-0236 | 虚天尊 | rework | realm | SU-001900-P0004 | 虚天尊的等级说明在本scope第4段已出现，生产记录错后到第9段；它与天尊同级称谓需合并处理。 |
| M2C-ITEM-0238 | 金刚 | rework | technique | SU-001902-P0030 | 原文呼喊的完整术名是‘金刚道’，金刚本身只在长词中出现；且金刚负有佛教上游义，N1必须单独溯源。 |
| M2C-ITEM-0249 | 赤峰 | merge | place | M2C-ITEM-0250 | 赤峰只出现在赤峰天尊称号中，不能拆成一个未经命名的地名。 |
| M2C-ITEM-0260 | 大圣洲 | rework | place | SU-001809-P0006 | 大圣洲在SU-1809已作为地理单位出现，非SU-1930首见。 |
| M2C-ITEM-0263 | 梦障轮回 | rework | poetic-compound | SU-001935#heading | 只见于章题，正文没有把梦障轮回定义为可施展术法；可保留为文学复合语，不能虚构technique身份。 |
| M2C-ITEM-0264 | 死宗 | reject | organization | SU-001935-P0052 | ‘东临宗却是一个死宗’是在说宗门死寂，不是组织名称死宗。 |
| M2C-ITEM-0266 | 连云决 | rework | person-name | SU-001939-P0037 | 文本明确推断‘姓连’，后续又说仙祖名为连云决；它是姓连名云决的人名，不是术法。 |
| M2C-ITEM-0280 | 禁锢封印 | reject | technique | SU-001969-P0025 | ‘禁锢封印’是两个普通动作/状态的搭配，未形成命名印法。 |
| M2C-ITEM-0281 | 黑发王林 | rework | epithet | SU-001972#heading | 黑发王林是叙事区分王林状态/形态的标签，不是另一个人名；可作为有时间边界的epithet收录。 |
| M2C-ITEM-0282 | 戮默 | rework | person-name | SU-001973-P0002 | 戮默由第二本尊自取为名，是独立真身之名，不只是一般manifestation类标签；与此前黑发王林、后授刑罚称号必须分期。 |
| M2C-ITEM-0306 | 十阳 | merge | title | M2C-ITEM-0310 | 十阳与仙罡第十阳是同一预言性称号的短形/全形，需单项管理。 |
| M2C-ITEM-0313 | 刑罚戮默 | merge | poetic-compound | M2C-ITEM-0282 | 刑罚戮默是刑罚称号与戮默之名的组合章题，不能再造第三实体；刑罚本身由M2C-ITEM-0314记录。 |
| M2C-ITEM-0317 | 一百零八灵 | rework | poetic-compound | SU-002039#heading | 完整词形只见章题；正文分别点明仙族七十二洲之灵与古族三十六郡之灵，并未使用‘一百零八灵’作为稳定种族名。 |
| M2C-ITEM-0321 | 原始山 | rework | place | SU-002033-P0023 | 原始山在SU-2033已出现，SU-2036才明确‘此山有名，叫做原始山’；生产锚SU-2044明显过晚。 |
| M2C-ITEM-0324 | 踏天一步 | rework | technique | SU-002055#heading | 王林自命‘踏天一步’，后文明确称神通；它是术法名，不是泛化修炼过程。 |
| M2C-ITEM-0328 | 南王 | rework | title | SU-000238-P0031 | 南王官称早在朱雀星政权语境出现；终章南王可能是不同持有人/政权，不能把SU-2060当全书同职首见。 |
| M2C-ITEM-0333 | 东梅 | rework | person-name | SU-001997-P0015 | 东梅在SU-1997已作为人名出现，生产锚SU-2075是后期复现。 |

## scope漏召回建议

| scope | 建议 |
|---|---|
| SU-001515 | 开天→alias（SU-001515-P0031：正文以开天指称开天斧，需作为器物别称并入，不可漏掉别称关系。） |
| SU-001534 | 连道非→person-name（SU-001534-P0003：人物自报全名，纠正道非子串项。） |
| SU-001554 | 昆虚一灵→place（SU-001554-P0037：明确命名的修真星，producer raw误拒。） |
| SU-001617 | 我意雷劫→realm（SU-001617-P0018：完整劫名；我意劫只是缩称。） |
| SU-001644 | 道非杉→person-name（SU-001644-P0019：‘名为道非杉’明确命名，不能拆进道非。）；道非族→organization（SU-001644-P0019：同句明确族群及族长关系。） |
| SU-001682 | 矾姗璐→person-name（SU-001682-P0043：人物明确说‘我的名字’，与矾珊梦不能混并。） |
| SU-001835 | 欧阳慧→person-name（SU-001835-P0027：绿魔洲人物全名。）；孟梓海→person-name（SU-001835-P0027：同一场景的另一人物全名。） |
| SU-001843 | 许东德→person-name（SU-001843-P0024：正文人物全名，不能只依标题召回主角项。） |
| SU-001848 | 许薇→person-name（SU-001848-P0018：稳定人物姓名。） |
| SU-001862 | 天牛侍仆→title（SU-001862-P0038：明确制度身份，关系有效期影响译名。） |
| SU-001882 | 雷帝洲→place（SU-001882-P0042：雷帝珠所在州名，producer漏收地理实体。） |
| SU-001908 | 乾坤道→technique（SU-001908-P0049：与速神诀同场的命名道法，不应因乾坤同形而漏。） |
| SU-001917 | 山凌洲→place（SU-001917-P0009：与海洛洲并列的州名。）；道德门→organization（SU-001917-P0009：山凌洲所属宗门名。） |
| SU-001961 | 道门→organization（SU-001961-P0037：道古皇城内明确宗门。）；上道玄→person-name（SU-001961-P0037：与道门关联的完整人物名。） |
| SU-001966 | 天狮洲→place（SU-001966-P0037：天狮兽相关州名。） |
| SU-002025 | 烨微→person-name（SU-002025-P0008：圣皇祖持有人的本名。） |
| SU-002036 | 罗睺→species（SU-002036-P0054：罗睺郡命名上游及实体指称，需与地名分层。） |
| SU-002039 | 周洛久→person-name（SU-002039-P0046：久帝相关完整人物名，关系链不可只存称号。） |
| SU-002045 | 宋玉→person-name（SU-002045-P0030：终局叙事明确人物名。） |
| SU-002058 | 王石→person-name（SU-002058-P0037：炉金宗场景人物全名。） |
| SU-002060 | 天蜡洲→place（SU-002060-P0008：终章明确州名。）；周临国→place（SU-002060-P0008：终章明确国名。） |
| SU-002062 | 天方洲→place（SU-002062-P0042：日月宗所在州名。）；青虹→person-name（SU-002062-P0042：日月宗场景人物名。） |
| SU-002070 | 王平→person-name（SU-002070-P0028：尾声人物关系所需的稳定姓名；应并入全书同一人物。）；青宜→person-name（SU-002070-P0028：尾声人物姓名，不能因仅出现于关系叙事而漏。） |

## 分kind确定性抽检

- person-name：连道非、边云、云空、计都、连云决、戮默均回读命名句；重点排除普通同形与错误姓—名分析。
- title/realm：封尊、金尊—天尊—跃天尊—大天尊、半步踏天境—踏天境均核对身份/等级有效期。
- place/organization：天门、云门、极天草原、大圣洲、原始山均核对完整边界和明确命名句。
- technique/formation：生死印、生死真假因果阵、九转心轮、仙祖八极道、踏天一步均核对正文定义，章题不单独制造术法。
- artifact/material/species/other：闪电符、解魂果、火龙魂/天牛魂、绿魔蝎魂均检查长词子串和关系包装。
- allusion/cultural/poetic：普通成语义与本书技术义分开；仅章题成立者保留为poetic-compound而非设定术法。

## 机器可核验约束

- JSONL共952行：前336行为item反审，后616行为scope反审。
- UTF-8、LF；item ID和scope ID各自唯一；每scope都含`missed_suggestions`，包括全部no-new scope。
- 所有item都有四值recommendation、具体counter_reason、建议正式kind与M1接口说明。
