# M2 post-N0 候选处置：producer 承接至 1611

## 输入与范围

- 至 1610 承接账：`m2-post-n0-candidate-dispositions-literary-ledger-adopted-through-1610.jsonl`，1666 行，SHA256 `B30F0E49C2127E3DA003BCC60AF5422685D5CDDBC2A9B1E82F5AB66F390ABF98`。
- 第 1611 条助理稿：`m2-candidate-dispositions-literary-helper-1611-1611.jsonl`，SHA256 `B5122939E7F2C83560DE735B493A8C88694BA65FBE2C080780C4D66DF3AEB7CF`。
- 助理摘要：`m2-candidate-dispositions-literary-helper-1611-1611.summary.json`，SHA256 `907A5B8B2134BD4408DACA329ADE27BBA03D4426F9C8E8EF5B5D35BF5A14251B`。
- 排列保持连续候选 1–1611，随后才是 outside/drift 56 条。累计共 1667 行。

## 第 1611 条独立尾裁

自然键 `姚家祠堂|SU-000821-P0038|SU-000821` 承接为 `form-of-new-item` 历史关系，但正式投影 authority 只认该自然键。

中文内证闭合：

- `SU-000821-P0038`先在罗天东域血红星球上以“姚家祠堂内”切入血神子与令牌碎裂场景，是首个独立逐字锚。
- `SU-000834-P0050`写姚云在“姚家祠堂外”被逼出虚空，锁定可进入、可退出的家族建筑空间。
- `SU-000835-P0057`由姚冰云回忆“当年我在姚家祠堂”所闻，继续回指同一地点及古灯吞魂旧事。
- `NOM-000724`“姚家”是组织 owner，不能吸收祠堂这一具名建筑地点；普通姚姓祠堂亦不并入。

历史错 scope 键 `姚家祠堂|SU-000821-P0038|SU-000834` 仍保留原处置以供审计，但正式化时只并入同一 `addition.candidate_keys`；不生成第二 owner，也不为完全相同的 surface 与 first_anchor 生成 forms 行。两条历史记录均已写入相同的 `formalization_history_note`。

## 累计实质调整与正式化边界

- `缩寸成空`的竞争项编号已从误指“火海”的 `NOM-000282`改为 `NOM-000285`“缩地成寸”，两术按是否融入天地及空间收缩机制分立。
- 根候选 `离魂丹`的最终类别已从 `material`统一为 `artifact`；`八阶离魂丹`仍作为品阶长称回接同一 owner。
- `逆道`、`末之规则`、`八阶离魂丹`及`姚家祠堂`的旧键/自然键均遵循“一 owner、同表层不造 form”规则。
- `V08-21` 的 coverage batch_id 只保留拓扑，不在 `V09-01`重复 post。
- `NOM-000952`规范表层保持“一损两劫”；退役`NOM-000968`时，将“一损二劫”“第一损二劫”作受限称形挂回，不保留普通“二劫”。
- 既有退休关系继续锁定：`NOM-001052→NOM-000431`、`NOM-001082→NOM-000969`、`NOM-000968→NOM-000952`。

## 终检

- JSONL 1667/1667 可解析，复合键 1667/1667 唯一；顺序为原连续 1610 条、第 1611 条、outside/drift 56 条。
- 累积分布：`new-item` 1351、`form-of-new-item` 108、`existing-form` 193、`merge-existing` 2、`reject-generic` 13。
- 全部行均为 `producer_task_id=/root/m2_178_200_close_read`、`status=producer-reviewed`。
- 所有最终首锚存在并逐字包含 surface；全部 evidence 锚存在；所有正式 item 与候选目标均解析，无悬空、无环。
- 第 1611 条的 `first_scope_review_batch_id=M2-N0-V07-15` 与 coverage 一致，`NOM-000724`确为正式“姚家”组织项。
- UTF-8 无 BOM、仅 LF、尾 LF 完整。
- 本账不分配 NOM ID、不生成 additions/forms、不写 `data/`；global manifest 到齐后再正式化。

