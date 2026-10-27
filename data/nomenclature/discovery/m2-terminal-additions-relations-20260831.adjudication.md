# M2 末端新增项姓名结构与关系根裁（2026-08-31）

## 裁决锁

- adjudicator task：`/root`
- producer task：`/root/m2_178_200_close_read`
- counter-reviewer task：`/root/m2_m1_counter_refresh`
- producer artifact：`data/nomenclature/discovery/m2-terminal-additions-relations-20260831.producer.md`
- producer SHA-256：`4D5C50C3580CD835BDA3B2071F5A695E9C466086930E03E42B4C5F2570226009`
- counter artifact：`data/nomenclature/discovery/m2-terminal-additions-relations-20260831.counter-review.md`
- counter SHA-256：`57F7FF687EE42E2D41A6FABD060341AB23ABC70AD1F5E66A1F7BA97EABBFE055`
- disposition：`ACCEPTED`

本裁决检查了锁定 producer 提案、独立反审、所列中文锚及 M2 现有关系惯例。两份 `name_analysis` 与三条文学关系全部按提案接受；无内容返工。接受范围只到 M2/N1 中文研究与 dossier 投影，不授权把 `NOM-*` 关系直接写入正式 `data/termbase/relations.tsv`。

## 姓名／称号结构裁决

### NOM-003336「祭祀」

- disposition：`ACCEPT-AS-PROPOSED`
- 接受 `structure_type: title`，姓、名字段留空。
- SU-001882-P0013「祭祀请看」把表层置于当面呼语位；SU-001889-P0007「以我族代代绿魔祭祀的身份」再以身份自陈、念咒与献身职责锁定职衔义。两锚共同排除 SU-000434-P0054「我们一起祭祀」的共同礼仪行为义。
- 接受 producer 的披露次序：首见只公开可被直接呼叫的身份，后文才揭示族内跨代延续与职责。
- 「代代」只证明职分连续；不得推定父子血缘世袭、遴选程序或同时在任人数。现有 `novel_sense` 中的「世袭职衔」在后续总装时应按这一限义读取，不得扩写为未见制度事实。

### NOM-003337「苏道」

- disposition：`ACCEPT-AS-PROPOSED`
- 接受 `structure_type: non-han-or-uncertain`，姓、名字段留空。SU-001770-P0026 只给出完整二字呼名；苏城、七道宗等后出回响不足以单独锁定姓—名边界。
- 接受其 owner 边界为东临宗弟子、被逐后创七道宗并成为七彩仙尊的原初人物连续链。SU-001772-P0005 与 SU-001773-P0014 已直接证成该连续性。
- NOM-001237 赵国大儒苏道是原初人物所分第三魂的一次轮回 persona：有真实谱系关系，但年代、人格位置和叙事身份均独立，不能合并为同一同时态 persona。
- 首见记录不得提前倒填后来尊号、第三魂分离或赵国轮回经历。

## 关系裁决

| subject → object | relation | disposition | 裁决理由 |
|---|---|---|---|
| NOM-003336 → NOM-000511 | `distinct-related-owner` | `ACCEPT-AS-PROPOSED` | 职衔义由祭礼名转用于主持者，语源与礼仪相连；但呼语／身份槽和共同谓语行为槽不可合并。方向沿用后建 owner 指向相关既有 owner 的项目惯例。 |
| NOM-001253 → NOM-003337 | `title-held-by` | `ACCEPT-AS-PROPOSED` | SU-001772-P0005 直接写苏道成为七彩仙尊；方向必须为尊号 owner 指向原初持有人，不能把尊号平移给第三魂各世。 |
| NOM-001237 → NOM-003337 | `third-soul-reincarnation-persona-of` | `ACCEPT-AS-PROPOSED` | SU-001737-P0047—P0052 锁定赵国大儒是第三魂所历的一世；专名关系保留「原人—第三魂—轮回 persona」两层中介，既不切断谱系，也不把一世等同整道第三魂。 |

### 行为—职衔边界

NOM-000511 继续覆盖「我们一起祭祀」等礼仪行为；NOM-003336 只覆盖绿魔蝎族语境中的职衔与持职者指称。不得把绿魔祭祀的献身职责倒填仙遗族祭礼，也不得把全书祭祀活动都解释为某个职官主持。

### 原人—尊号边界

`title-held-by` 只确认原初苏道持有七彩仙尊尊号，不把「苏道」与「七彩仙尊」登记为跨时期自由替换的表层。赵国大儒、谢青等第三魂轮回 persona 均不因此取得该尊号；SU-001740-P0024「我不是七彩仙尊苏道」构成明确排异证据。

### 原人—第三魂轮回 persona 边界

NOM-001237 只覆盖赵国大儒一世，其苏城、大儒身份、柳絮意象与梦道因果不得回填东临宗弟子。NOM-003337 覆盖原初人物从东临宗弟子到七彩仙尊的连续链，其宗门和尊号也不得平移给赵国大儒。同形「苏道」在此是谱系内的文学回响，不是 alias、无关同形或可压平的人格合并。

## 投影裁决

三条关系进入以下中文研究层：

1. `m2-post-n0-accepted-additions-literary-ledger.jsonl` 中对应新增项的 `relations`；
2. `m2-post-n0-existing-item-corrections-literary-ledger.jsonl` 中需要补充关系说明的既有 subject；
3. M2/N1 producer、counter 与 adjudication dossier 的可读关系说明；
4. 由已接受 authority ledger 生成的 recall projection。

它们不得原样进入正式 `data/termbase/relations.tsv`。该表要求 `ENT-*` 两端并使用封闭实体关系枚举；为了迁就枚举而粗暴改名会损害文学语义。若后续确需晋升为 canonical entity relation，必须先完成 owner 映射、schema 路由及新的独立文学复审。

## 最终处置

- 两份 `name_analysis`：接受。
- 三条 M2/N1 文学关系：接受。
- required corrections：无。
- authority application：授权 producer 按本裁决更新 M2 文学权威台账与其可重复生成投影。
- remaining uncertainty：绿魔祭祀的遴选制度与人数、苏道的姓—名切分、第三魂各世的人格哲学边界继续显式保留；这些不阻断 M2 中文内部研究收口。
