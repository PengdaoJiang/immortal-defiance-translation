# M2 全局候选终态审计差异表（helper）

- helper task：`/root/m2_candidate_triage`
- 核对时点：2026-08-30T22:14:35.8878709+08:00
- 当前三件套状态：`provisional-helper-evidence`，不得交给正式 producer 当作 final。
- 当前 authority 快照：128 files / 1695 raw rows / 1664 raw candidate keys。
- 当前 disposition 审计账：1667 rows / 1667 raw candidate keys；其中 1664 个键见于当前 authority，3 个已被后续自然键替换的历史键仅供追溯。
- 本表只核对候选身份、首锚、批次拓扑与 correction 合并契约；没有新增 NOM ID，没有修改 `data/`，也没有重裁血阁或 NOM-000781。

## 总体差异

| 审计事项 | 当前 provisional manifest/summary 是否显式覆盖 | 核对结论 | final 前动作 |
|---|---|---|---|
| V08-21 / V09-01 main 重叠 | 部分覆盖，但范围与归属叙述不完整 | 当前 summary 只列 SU-001124..001126，并写作 V08-21 实读后不复制；实际两份 main 同时含 SU-001123..001126，正式 coverage 应由 V09-01 承担，V08-21 main 只保留 SU-001115..001122。四 scope 中由 V08-21 发现的候选仍按真实自然键保留去重。 | 上游 main 归属归一；final summary 明列四 scope 与候选保留规则，并以 V09-01 的许芸=孙芸纠错为准。 |
| 21 条 source_scope 错配 | 文学首锚均已前移；只有 6 条另有正确自然键并进入同锚去重图 | 15 条仍只有错误 scope 键；6 条已有错误发现键与正确自然键双记录。当前 raw-key `remaining=0` 不等于自然键已规范。 | 修正 post-candidate 的 `source_scope_id`；15 条作键迁移，6 条归并为单一自然身份，旧键只留审计追溯。 |
| 8 组精确自然键重复 | 已包含在 manifest 的 31 组 raw duplicate groups 中 | 八组本身已经被 disposition raw-key 去重，但 manifest 未把它们单列为“跨发出批重复发现”。 | final manifest 单列八组及两份来源文件；只投影一次。 |
| 15 条首锚位于发出批 main 外 | 8 条可从 duplicate groups 反推；7 条唯一发现键没有逐键来源映射 | 候选的真实 source scope 与 `first_scope_review_batch_id` 多数已写对，文学裁决无需重做；缺的是发出批→自然批的审计关系。 | final manifest 增加逐键 `emitting_batch_id`、`natural_first_scope_batch_id` 与去重结论。 |
| 3 个 heading 首锚 | 福佑仅在 `final_first_anchor` 已前移；另两项未前移 | 三个标题均在中文 critical 的 `heading_critical` 逐字成立。 | authority 键与 final 投影锚统一到 heading；旧正文键只追溯，不造第二 owner/form。 |
| 4 组 correction record_id 重复 | 未覆盖；manifest 只列 35 个文件的行数与 SHA | 三组可合并，NOM-000781 是实质冲突，必须留给正式 producer。 | 建立按 record_id 的合并/冲突表，统一状态契约后再投影。 |
| correction status | 未覆盖 | 163 条 correction 中 148 条为 `producer-reviewed-correction`，15 条仍为 `producer-reviewed`。 | 正式合并前统一到项目 correction 状态契约。 |
| 空 correction 文件 | 物理三账快照可见 rows=0，但未解释 | V08-21、V09-27 correction 文件各为单 LF、0 对象；这是空账，不是缺文件。 | final summary 区分“三账物理齐全”与“correction 有对象”。 |
| main `item_ids=[]` | 未覆盖；当前 QA 直接写 `natural_three_accounts_complete=true` | 420 条 main 中 143 条虽为 `inventoried`，但尚无正式 item ID；必须等候正式化回填重算。 | 将物理三账齐全与正式 inventory 完成拆成两个 QA 指标；正式化后重算。 |
| SU-000102 / NOM-000135 | 当前 main 已实际覆盖，但 summary 未单列 | V02-04 main 的 SU-000102 当前 `item_ids=[NOM-000135,NOM-000191]`，无需再补。 | 记作已解决，不重复修改。 |
| 血阁 kind | 当前两键分别为 artifact / place，目标根落在旧 artifact owner | 未解决，且 auditor 明令不得由 helper 擅裁。 | 标为 producer blocker；在裁定前不得由 global projection 固化 kind。 |

## 21 条 source_scope 差异

箭头均为“当前错误 source scope → 真实首锚 scope”。`first_anchor`/`final_first_anchor` 已经是右侧 scope 内的逐字锚；问题只在候选身份键尾部。

### 正确自然键尚未出现（15 条）

| surface | 错误键 scope → 正确 scope | 当前文学处置 | 差异 |
|---|---|---|---|
| 资格令牌 | SU-000093 → SU-000087 | new-item | 需迁移键 |
| 陈欢 | SU-000099 → SU-000083 | new-item | 需迁移此人物键；不影响另一个 SU-000267 同表层人物候选 |
| 黄泉一指 | SU-000665 → SU-000548 | form-of-new-item | 本键及 target `一指黄泉` 同步迁移 |
| 一指黄泉 | SU-000665 → SU-000548 | new-item | owner 键迁移后回接黄泉一指 |
| 帝王之魂 | SU-000706 → SU-000702 | new-item | 需迁移键 |
| 古神之体 | SU-000750 → SU-000186 | new-item | 需迁移键 |
| 血奴 | SU-000751 → SU-000693 | new-item | 需迁移键 |
| 王家祖宅 | SU-000879 → SU-000088 | new-item | 需迁移键 |
| 妖泉 | SU-000983 → SU-000597 | new-item | 需迁移键 |
| 仙府令牌 | SU-000985 → SU-000942 | existing-form → NOM-000844 | 只迁移候选身份，不重复 formal form |
| 仙府钥匙 | SU-000985 → SU-000965 | existing-form → NOM-000844 | 只迁移候选身份，不重复 formal form |
| 洞府钥匙 | SU-000985 → SU-000965 | existing-form → NOM-000844 | 只迁移候选身份，不重复 formal form |
| 花仙 | SU-000996 → SU-000991 | new-item | 首锚本已是 SU-000991#heading，只迁移 scope |
| 意境之道 | SU-001149 → SU-000812 | existing-form → NOM-000382 | 只迁移候选身份，不重复 formal form |
| 九宫 | SU-001291 → SU-001290 | new-item | 需迁移键 |

### 正确自然键已另行出现（6 条）

| surface | 错误键 scope → 正确 scope | 当前 manifest 状态 | final 前差异 |
|---|---|---|---|
| 禁眼 | SU-000741 → SU-000731 | 两键已在 `same_surface_anchor_deduplication` 同根 | 以 SU-000731 自然键承载投影；旧键追溯 |
| 血阁 | SU-000751 → SU-000580 | 两键同根，但 kind 为 artifact/place 冲突 | 先由 producer 裁 kind，再确定自然键 owner |
| 逆道 | SU-001075 → SU-000833 | 两键已同根 | 以 SU-000833 自然键承载投影；旧键追溯 |
| 八阶离魂丹 | SU-001147 → SU-001129 | 两键均回接离魂丹候选 | 以 SU-001129 自然键承载一次受限称形 |
| 剑狮兽 | SU-001158 → SU-001145 | 两键已同根 | 以 SU-001145 自然键承载投影；旧键追溯 |
| 末之规则 | SU-001292 → SU-001120 | 两键已同根 | 以 SU-001120 自然键承载投影；旧键追溯 |

若上游以真实 scope 原地修正上述 21 条，raw rows 仍为 1695；其中 6 条会撞合已有自然键，authority raw-key unique 预计由 1664 降为 1658。该数是键规范化推导值，不是新的文学裁决数。

## 跨发出批候选与精确重复

### 8 组精确重复（当前 manifest 已列在 31 组 raw duplicate 中）

| key | 两个发出批 |
|---|---|
| 南云子\|SU-001291-P0024\|SU-001291 | V09-15 / V10-04 |
| 太古追杀令\|SU-001422-P0045\|SU-001422 | V09-25 / V09-26 |
| 香火之民\|SU-001445-P0020\|SU-001445 | V09-27 / V10-04 |
| 周德\|SU-001498-P0054\|SU-001498 | V10-03 / V10-04 |
| 云锋子\|SU-001498-P0065\|SU-001498 | V10-03 / V10-04 |
| 云海荣耀\|SU-001500-P0028\|SU-001500 | V10-03 / V10-04；首锚还须前移 heading |
| 云烽子\|SU-001503-P0014\|SU-001503 | V10-03 / V10-04 |
| 太古星辰必杀榜\|SU-001510-P0057\|SU-001510 | V10-04 / V10-06 |

### 其余 7 条“发出批 main 外”唯一键

| surface | 发出批 | 真实自然批（由 first scope） | 当前处置是否可保留 |
|---|---|---|---|
| 虚火修士 | V09-26 | V09-23 | 可保留 |
| 虚化芥子 | V10-03 | V10-02 | 可保留 |
| 红杉子 | V10-04 | V09-15 | 可保留 |
| 云落大司 | V10-04 | V09-20 | 可保留 |
| 神宗宗主 | V10-04 | V09-14 | 可保留 |
| 封灭族封印之术 | V10-04 | V09-28 | 可保留 |
| 香火门徒 | V10-06 | V09-16 | 可保留 |

## heading 首锚

| surface | 当前键 / final_first_anchor | 中文 critical 核证 | 结论 |
|---|---|---|---|
| 福佑 | key 为 SU-001213-P0052；`final_first_anchor` 已写 SU-001213#heading | heading 为“第1227章 百年前的福佑” | 文学判断已前移，但身份键尚未迁移 |
| 云海荣耀 | key 与 `final_first_anchor` 均为 SU-001500-P0028 | heading 为“第1510章 云海荣耀！” | 两份重复 authority 行同步前移到 SU-001500#heading |
| 问天下，谁能掌缘生灭 | key 与 `final_first_anchor` 均为 SU-001539-P0039 | heading 为“第1549章 问天下，谁能掌缘生灭” | 前移到 SU-001539#heading |

## correction record_id 合并差异

| record_id | 当前记录 | 合并判断 | final producer 动作 |
|---|---|---|---|
| NOM-001590 | V07-15：闭目/闭耳/闭息；V07-16：闭神仙诀 | 互补，不冲突 | 合成一条 correction：保留三阶段受限称形与闭神仙诀完整称形 |
| NOM-000932 | V08-19、V09-05、V09-08 共三条 | 同向：artifact → technique；V09-08 另补“王林掌印形似但非真役灵印”边界 | 合成一条，以 V09-08 的排异补足前两条 |
| NOM-000781 | V07-16：保留 technique 两阶段链；V09-25：早期梦道改 concept/realm，后出术归 NOM-001169 | 实质冲突 | helper 不裁；producer 对照中文锚显式选择，并保留同形分义关系 |
| NOM-000921 | V08-17 与 V09-05 均建议九玄变短称 | 表层建议重叠；V08-17 给出的 SU-001072-P0009 早于 V09-05 的 SU-001077-P0043 | 合成一条，九玄变首锚采用 SU-001072-P0009；九玄神通另保留 SU-001072-P0007 |

仍为 `producer-reviewed` 的 15 条 correction：V09-02（NOM-000968）；V09-09（NOM-001035）；V09-25（NOM-000781、NOM-001171、NOM-001172）；V09-26（NOM-001178、NOM-001177）；V10-03（NOM-001200、NOM-001920、NOM-001204、NOM-001208、NOM-000897）；V10-04（NOM-000066、NOM-001219、NOM-000437）。

## 当前 provisional 三件套

| artifact | SHA256 | 说明 |
|---|---|---|
| `m2-candidate-dispositions-literary-helper-final-global.jsonl` | `2BD61C3452D9DE30AD2BC8D6F6DEBD677DC93B7FA57579446C8A7A8942DE5F09` | 1667 条锁账拼接；内容未因本次差异核对改写 |
| `m2-candidate-dispositions-literary-helper-final-global.manifest.json` | `CA73EDBF2DA349202C37CA635CE2E1352AD01BC74EEE814704685B6AA9C3FD91` | 已降为 provisional |
| `m2-candidate-dispositions-literary-helper-final-global.summary.json` | `2C50C5BC5A53E3E617C74FA2A5FCD22D5111C62AD65C5A81AC79CECBD37D79C6` | 已降为 provisional，并更新 manifest hash |

在上游自然键、main coverage 与 correction 合并完成前，不应恢复 `final-helper-evidence`，也不应删除审计所需临时构造脚本。真正 final 后再按既定要求删除 `_tmp_m2_1611_build.py` 与 `_tmp_m2_global_final_build.py`。
