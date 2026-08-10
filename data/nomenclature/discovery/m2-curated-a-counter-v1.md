# M2 A区发现层独立反审（counter v1）

本档案只反审PT及V01–V06 producer产物；不改producer、正式TSV、pipeline、tests、receipts或gate。accept只表示发现层候选成立，不表示N1溯源完成或允许启动翻译。

## 覆盖与结论

- producer items：613/613逐项读取真实first_anchor及相邻上下文；counter：{'accept': 235, 'merge': 21, 'reject': 35, 'rework': 322}。
- scope：650/650逐scope挑战；producer no-new scopes：314/314显式挑战。
- raw处置：16,155/16,155载入并核对计数；48种reason_code各取首/中/末分层样本，合计138条（含定向推翻项）。
- 漏项建议：79条，分布于66个scope；均附精确anchor、原文和raw队列关系（如有）。
- seed counter：A区命中80个producer item，全部内嵌既有findings、required_locators与M1 check。
- UTF-8：输出已用严格UTF-8回读1265条JSON对象；JSONL SHA-256：`1924571B834B249409609B8DE4FA014D16A029FFABBC29FB9C5E7E15E9511760`。

## 核心反审裁定

- 章题不自动成项。叙事摘要、普通成语、地点/时间加事件的题名已积极reject；题头中的真专名、文化负载语或全文稳定术语则回到正文生态重定首见与kind。
- producer把scope级M1 issue批量传播给同表面串，造成‘道、山门、禁制、剑气、凌天候、定身术、东临星’等假性unresolvable。counter只让与精确锚点读法有因果关系的issue改变source_status；‘黑色谭布长衫’则确实保留未决。
- 同形与跨词边界是最大风险：耳根（署名/器官）、元神（藤化元+神识）、李元（李元封）、阴风阵/风雷阵（阵阵）、贝罗派（派来）、佛（仿佛）、儒（儒雅）均已拆解。
- 身份链不得按表面串合并：朱雀子是可继承尊号/office并须另挂持号者；许木至少三条身份链；天尊早期个人尊号与后期位阶分义；清水人物后移至SU-000772/780。
- 错类已逐项要求修正，例如巨富/青峰/悼韵为器物名，朱雀印/妖燃为技术，雷蛙为物种，雨之仙门/天妖门为门户，仙卫为构造存在类，多个‘大阵/剑阵’归formation。

## Producer文件与审计锁

- items：`74B02B967297ED883D38C8D51F88B618B7C612455A28D67A34574B16A5287038`
- scopes：`678828BC93D5724EECAD551525D0DB0A34D72B287C0F0B9437D02586FD30DE09`
- raw dispositions：`C61DDA587397A2A835BAA4443B3DEA370D058534ECBFF78B476EFCC69BDB75BC`
- seed counter：`3DB967A0B504C47DB69ACA6144E7A3A9442A7E66BF66F4F3996583BDB528F066`

## 跨卷后移与同形分义

| 表面串 | A区结论 | 后移/同形边界 | 动作 |
|---|---|---|---|
| 耳根 | PT作者署名 | 正文人体部位 | split-sense |
| 道 | 宇宙/规范之道与个人所修之道 | 道路、量词一道、术名组件等 | split-and-tag-syntax |
| 清水 | 普通清水；清水国另项 | 清水仙君SU-000772起、身份SU-000780 | move-person-out-of-A |
| 许木 | SU-000049玄道宗人物；SU-000143另一自报名人物 | 王林化名SU-000646-P0016 | three-identity-chains |
| 天尊 | 姜天尊/道元天尊/虚神天尊等个人尊号 | SU-001900附近明确位阶 | split-title-and-level |
| 朱雀子 | 可继承title/office及当代持号者 | 历代与未来持号者 | title-holder-temporal-relations |
| 天罡 | 天罡宗/木/国构词组件 | SU-000806后天罡三十六独立系统 | reject-A-standalone-and-move |
| 儒 | 儒雅构词伪命中 | SU-000719后儒士/大儒 | reject-A-standalone-and-move |
| 佛 | 仿佛构词伪命中 | SU-000198-P0106典故及寺庙神像义 | reset-semantic-first-anchor |
| 八卦 | 闲谈/流言 | SU-000553-P0007方位结构义 | split-colloquial-and-cosmological |
| 元神 | 藤化元+神识跨边界伪命中 | SU-000113-P0032魂体/修炼实体 | reset-first-anchor |
| 李元 | 李元封姓名前缀 | 无独立人物证据 | repair-form-to-李元封 |
| 阴风阵/风雷阵 | 阴风阵阵/风雷阵阵叠词边界 | 无具名阵法 | reject-boundary-artifacts |
| 贝罗派 | 贝罗派来某人，派为动词 | 无组织证据 | reject-grammatical-split |
| 射神 | 射神车器名组件 | 无人物证据 | merge-artifact |

## Raw反向审计

Producer disposition计数与源文件一致：accept=598；merge=2065；reject=13490；split=2。窗口型拒绝多数可维持，但不是完备性证明；定向反查已把仙法、剑灵阁及若干带名真人/长老等规则漏项写回对应scope。完整分reason样本、原文和raw_id见JSONL的`m2-curated-a-raw-counter-summary`。

## 随机分kind复核（固定种子20260810）

每个producer kind随机抽2项（不足2项全取），复核锚点可读、disposition与建议kind；完整逐项理由在JSONL。

| producer kind | ID | 中文 | disposition | 建议kind | 锚点 |
|---|---|---|---|---|---|
| ability | M2A-ITEM-00270 | 灵魂 | rework | cultural-concept | SU-000070-P0029 |
| ability | M2A-ITEM-00176 | 仙术 | rework | ability | SU-000003-P0028 |
| alias | M2A-ITEM-00492 | 曾牛 | rework | alias | SU-000290-P0038 |
| alias | M2A-ITEM-00242 | 许木 | rework | person-name | SU-000049-P0031 |
| allusion | M2A-ITEM-00010 | 相忘于江湖 | accept | allusion | PT-000001-P0006 |
| artifact | M2A-ITEM-00078 | 夺天七鼎 | rework | artifact | SU-000207#heading |
| artifact | M2A-ITEM-00574 | 血魂丹 | accept | artifact | SU-000535-P0043 |
| cultural-concept | M2A-ITEM-00514 | 天命 | accept | cultural-concept | SU-000356-P0043 |
| cultural-concept | M2A-ITEM-00336 | 天罡 | reject | N/A（拒绝） | SU-000113-P0031 |
| formation | M2A-ITEM-00055 | 锁国大阵 | rework | formation | SU-000122#heading |
| formation | M2A-ITEM-00567 | 破阵 | reject | N/A（拒绝） | SU-000507-P0035 |
| institution | M2A-ITEM-00420 | 外宗 | accept | institution | SU-000198-P0051 |
| institution | M2A-ITEM-00174 | 山门 | rework | institution | SU-000002-P0034 |
| material | M2A-ITEM-00196 | 化灵草 | accept | material | SU-000019-P0023 |
| material | M2A-ITEM-00501 | 问鼎之晶 | accept | material | SU-000303-P0038 |
| measure | M2A-ITEM-00214 | 尺 | accept | measure | SU-000039-P0022 |
| measure | M2A-ITEM-00169 | 里 | accept | measure | SU-000001-P0051 |
| nickname | M2A-ITEM-00340 | 婉儿 | rework | nickname | SU-000115-P0029 |
| nickname | M2A-ITEM-00166 | 铁柱 | rework | nickname | SU-000001-P0001 |
| organization | M2A-ITEM-00292 | 寂灭宗 | accept | organization | SU-000083-P0005 |
| organization | M2A-ITEM-00362 | 炼器宗 | accept | organization | SU-000128-P0010 |
| other | M2A-ITEM-00258 | 丹宝 | rework | artifact | SU-000062-P0022 |
| other | M2A-ITEM-00447 | 紫云 | rework | organization | SU-000219-P0032 |
| person-name | M2A-ITEM-00139 | 黄龙 | rework | person-name | SU-000509#heading |
| person-name | M2A-ITEM-00380 | 古岚 | rework | person-name | SU-000152-P0041 |
| place | M2A-ITEM-00329 | 修魔海 | rework | place | SU-000111-P0004 |
| place | M2A-ITEM-00484 | 武文国 | accept | place | SU-000277-P0027 |
| poetic-compound | M2A-ITEM-00156 | 第二元神 | rework | ability | SU-000597#heading |
| poetic-compound | M2A-ITEM-00155 | 凝化泉魂 | rework | technique | SU-000592#heading |
| realm | M2A-ITEM-00079 | 结婴 | rework | cultural-concept | SU-000209#heading |
| realm | M2A-ITEM-00262 | 筑基中期 | accept | realm | SU-000066-P0032 |
| scripture-or-text | M2A-ITEM-00001 | 仙逆 | rework | scripture-or-text | PT-000001-P0001 |
| species | M2A-ITEM-00264 | 凶兽 | accept | species | SU-000067-P0040 |
| species | M2A-ITEM-00495 | 曾氏家族 | rework | institution | SU-000294-P0043 |
| technique | M2A-ITEM-00015 | 道法 | rework | technique | PT-000001-P0007 |
| technique | M2A-ITEM-00390 | 禁制之术 | accept | technique | SU-000165-P0034 |
| title | M2A-ITEM-00516 | 朱雀老祖 | rework | title | SU-000360-P0066 |
| title | M2A-ITEM-00365 | 大长老 | rework | title | SU-000133-P0011 |

## Gate含义

本反审不批准M2。producer需按每条`rework/merge/reject`和scope漏项建议形成锁定修订版，再由独立adjudicator检查修订链、同形边界、跨区后移及seed locator落实情况。
