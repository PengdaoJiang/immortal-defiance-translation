# M2 末端新增项姓名结构与关系独立反审（2026-08-31）

## 审阅锁与边界

- counter-reviewer task：`/root/m2_m1_counter_refresh`
- producer task：`/root/m2_178_200_close_read`
- 锁定 producer：`data/nomenclature/discovery/m2-terminal-additions-relations-20260831.producer.md`
- producer SHA-256：`4D5C50C3580CD835BDA3B2071F5A695E9C466086930E03E42B4C5F2570226009`
- 对照 dossier：`data/nomenclature/discovery/m2-affected-batches-counter-review-20260831.md`
- 对照 dossier SHA-256：`CE3D8CF8623D4A07643CA966B5A4A416C1FD0C216A5676F886EFA06423FC9DC3`
- 审阅对象：两份 `name_analysis` 与三条 M2/N1 文学关系。
- 权限边界：本文件只作反审，不改 authority ledger、批件、正式 termbase、receipts 或任何 build 产物。

## 总处置

**ACCEPT FOR ADJUDICATION，五项均无需内容返工。**

producer 对称名结构、关系方向、证据锚与不可合并边界的处理均成立。三条关系名适合作为 M2/N1 dossier 的文学关系投影；但它们不能被当作三行现成数据直接写入 `data/termbase/relations.tsv`。正式 termbase 关系只接受 `ENT-*` 两端及当前封闭的实体关系枚举，若未来要晋升，须另经 owner 映射与 schema 路由。本限制是装配边界，不构成对本 producer 文学内容的 `REWORK`。

## 两份 name_analysis

### 1. NOM-003336「祭祀」

- 处置：`ACCEPT-AS-PROPOSED`。
- `structure_type: title` 正确。SU-001882-P0013 的「祭祀请看」把完整表层置于当面呼语位；SU-001889-P0007 的「以我族代代绿魔祭祀的身份」进一步把它锁成可由一人持有、承担念咒和献身奉请职责的身份，而非本句中的祭礼动作。
- 姓、名字段留空正确；`[祭祀]` 是礼仪名称转指主持者职分，不应伪造人名分节。
- `relationship_scope` 与 `disclosure_constraint` 守住了叙事顺序：首见只公开可呼叫的身份，后见才解释族内延续与职责。
- producer 的 notes 对「代代」作了必要限缩：它只证明职分跨代连续，不能推出父子血缘世袭、遴选规则或同一时期唯一在任者。后续不得把旧描述中的「世袭职衔」扩写成这些未见制度事实。

### 2. NOM-003337「苏道」

- 处置：`ACCEPT-AS-PROPOSED`。
- `structure_type: non-han-or-uncertain` 与姓、名字段留空正确。SU-001770-P0026 只由同门直呼完整二字姓名；正文没有独立称姓句。苏城得名与后来七道宗的「道」字都可形成回响，却不能反推「苏」必为姓、「道」必为名。
- `relationship_scope` 正确锁定东临宗弟子、被逐后创七道宗并成为七彩仙尊的连续原初人物。SU-001772-P0005 与 SU-001773-P0014 直接完成早年苏道到七彩仙尊的同一人物链。
- 对 NOM-001237 的分层准确：赵国大儒苏道不是无关同名，也不是可与原初人物合并的一条同时态 persona；他是七彩仙尊第三魂所历的一次轮回人物阶段。
- disclosure 约束成立。首见东临宗弟子时不得提前写入后来尊号、第三魂分离或赵国轮回经历。

## 三条关系逐项审核

| subject → object | producer relation | disposition | 方向与锚点判断 |
|---|---|---|---|
| NOM-003336 → NOM-000511 | `distinct-related-owner` | `ACCEPT-AS-PROPOSED` | 方向沿用项目惯例：后建的独立职衔 owner 指向相关但不可合并的既有礼仪行为 owner。SU-001882-P0013 是职衔首见主锚，SU-001889-P0007 是身份补强锚，SU-000434-P0054「我们一起祭祀」则以共同谓语锁定行为反例。 |
| NOM-001253 → NOM-003337 | `title-held-by` | `ACCEPT-AS-PROPOSED` | 项目惯例始终是「称号 owner → 持有人」。SU-001772-P0005 直接写苏道成为七彩仙尊，SU-001773-P0014 再次把早年苏道与日后尊号持有者连成一人。 |
| NOM-001237 → NOM-003337 | `third-soul-reincarnation-persona-of` | `ACCEPT-AS-PROPOSED` | `…-of` 的方向为「派生轮回 persona → 原初人物」。SU-001737-P0047—P0052 明写第三魂化为赵国大儒苏道、死后白芒续行；SU-001740-P0021、P0024 又用谢青的自我区分证明第三魂来源不取消每一世的人格边界。 |

### 关系一：职衔「祭祀」与祭礼行为「祭祀」

`distinct-related-owner` 比 `distinct-homograph` 更准确。两项不是偶然同形：职衔义正由礼仪名称转用于主持、奉请和献身者；但语法槽、所指类别与身份承载能力不同，不能合并。

主锚选择 SU-001882-P0013 可保留职衔表层的最早出现；该句单独看仍需 SU-001889-P0007 的身份句解歧，而 producer 已将后者列作补强锚。关系理由同时保留 NOM-000511 的行为锚，证据链完整，无须改换主锚。

不可合并边界：

- NOM-000511 仍覆盖「我们一起祭祀」这类多人共同举行的礼仪行为。
- NOM-003336 只覆盖绿魔蝎族语境中的职衔及持职者指称。
- 不得把老者的献身职责倒填到仙遗族祭礼，也不得把全书所有祭祀行为解释为某个职官。

### 关系二：七彩仙尊与原初苏道

`title-held-by` 的方向和名称均与既有关系惯例一致：尊号 NOM-001253 为 subject，持号人物 NOM-003337 为 object。SU-001772-P0005 的「苏道……最终自创七道宗，成为宗主的七彩仙尊」已直接同句证成；SU-001773-P0014 只是加强而非补救。

不可合并边界：

- 该边只说明原初人物持有尊号，不把「苏道」与「七彩仙尊」变成可在所有时期自由互换的表层。
- NOM-001237 赵国大儒以及谢青等第三魂轮回人物不继承这一尊号。SU-001740-P0024 的「我不是七彩仙尊苏道」是明确反证。

### 关系三：赵国大儒苏道与原初苏道

`third-soul-reincarnation-persona-of` 是新关系名，但不是无依据造类。M2/N1 文学关系词汇并非封闭枚举，项目也已使用 `splinter-consciousness-of`、`independent-second-spirit-of` 等高专属性关系名。这里若只写 `splinter-consciousness-of`，会把赵国大儒这一世等同于整道第三魂；若写 `distinct-homograph`，又会切断真实谱系。producer 的名称明确保留了两层中介：

`原初苏道／七彩仙尊 → 崩溃后第三魂 → 第三魂所历赵国大儒 persona`

方向也正确：NOM-001237 这一派生 persona 指向 NOM-003337 原初人物。SU-001737-P0052 是合适的主锚，因为它同时点名赵国大儒苏道及死后继续轮回的第三魂；原初来源再由 SU-001737-P0018、P0026 与 SU-001740-P0021、P0024 闭合。

不可合并边界：

- NOM-001237 只覆盖赵国大儒这一世；他的苏城、大儒身份、柳絮意象与梦道因果不得回填东临宗弟子。
- NOM-003337 覆盖东临宗弟子至七彩仙尊的原初人物连续链；其宗门、尊号和后期性格不得平移给赵国大儒。
- 同形「苏道」是谱系中的文学回响，不是 alias，也不是 unrelated homograph，更不是让两项共用一条 persona 记录的理由。

## 当前 critical 锚核验

下列关键段落均在当前 paragraph manifest 中存在，段落 critical 哈希与受审文字相符：

| paragraph | source line | critical SHA-256 | 核验作用 |
|---|---:|---|---|
| SU-000434-P0054 | 28056 | `4B3AB619CC5F49F43CAD7BA4D66FF32E020E925BFC8274620D67D8FAAA1A8980` | 「我们一起祭祀」行为义 |
| SU-001882-P0013 | 114942 | `9577EBAF87B47AE12E6142D7EE597EC8E2C6157B86CFCC8F17AB48CD5A14623E` | 「祭祀请看」职衔首见 |
| SU-001889-P0007 | 115292 | `65AAD1F8718E1FC649DD3E6515F8FE7E44BBBC23CA1388038451DEEDB2BDD5D2` | 代代身份、念咒与献身职责 |
| SU-001770-P0026 | 108367 | `8B2433506886ED9C11517B0E3054A118CCE0BBEED8500AE03586CBEA6D6437C2` | 东临宗同门直呼苏道 |
| SU-001772-P0005 | 108459 | `39034F351CC3DBB209F23D31315C4914AAE2FBEAB1DBE66621C926881DBA3289` | 苏道创宗并成为七彩仙尊 |
| SU-001773-P0014 | 108522 | `38AF037E009132BB7140E5AA99C1EBC79BCA50A015316B3DEE2819BC1E3655AC` | 早年苏道与日后尊号同一性 |
| SU-001737-P0047 | 106450 | `68A3DE82EFF6AEF381090A3508FEB2392F46D630BFBD122BEF236BC609AEB0B2` | 第三魂化作赵国大儒 |
| SU-001737-P0052 | 106455 | `163CBCA1F6533ABAAABDC71549E5FF5B64CA38BF4FEBD8BDACA6DE4E90911E91` | 大儒苏道死后第三魂续行 |
| SU-001740-P0021 | 106603 | `C5C2EA9B75387CFA2A138C20617CE8CBE36F768F097F0AB738BA137AC0CB1FB6` | 第三魂来源与谢青 persona 分离 |
| SU-001740-P0024 | 106606 | `15901CE57E0F95C12FBE44FAEA698376C385221143B1EA24F38938D765041242` | 谢青否认自己是七彩仙尊苏道 |

## 投影限制

本处接受的是 M2/N1 文学关系。正式 `data/termbase/relations.tsv` 要求两端均为 `ENT-*`，且当前 `ENTITY_RELATION_TYPES` 只含 `assumed_identity`、`second_true_body`、`manifestation_of`、`demonic_thought_of`。因此：

- 三条关系可保留在 dossier notes、`name_analysis.relationship_scope` 或同等中文研究投影中。
- 不得把 `NOM-*` 直接写进正式实体关系表。
- 不得为了通过现有枚举而把三条边粗暴改名成语义不符的正式 relation。
- 若 M3 后确需 canonical relation，须先确认两端 canonical owner，再经 schema 扩展与独立文学复审。

在此边界内，producer 的两份姓名分析与三条关系均可进入 adjudication；没有 required correction，剩余不确定性仅限绿魔祭祀的遴选制度、苏道的姓—名切分，以及第三魂各世之间不应被压平的人格哲学边界。
