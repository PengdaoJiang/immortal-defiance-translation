# M2 post-N0 候选处置：producer 承接至 1610

## 输入与范围

- 基础承接账：`m2-post-n0-candidate-dispositions-literary-ledger-adopted-through-1571.jsonl`，1627 行，SHA256 `CB6404A5EBCAB4C8DACA7F6650DAA1DD31E31E79073FA3F0004A32180347784F`。
- 本次助理分片：`m2-candidate-dispositions-literary-helper-1572-1610.jsonl`，39 行，SHA256 `A88B4A45BE6C99BA766C3031580C53B8543C856D54E9DD85150F5DAF69992E34`。
- 助理摘要：`m2-candidate-dispositions-literary-helper-1572-1610.summary.json`，SHA256 `88D3A03B9A50943E139A17759F76AAD5F9878A390A770354FE2455EB0D334A20`。
- 承接顺序保持为连续候选 1–1610，随后才是既有 outside/drift 56 条；没有把 39 条简单追加到 outside/drift 之后。

## 独立复读结论

39 条分片逐条回读中文 critical 锚及所列复现证据后，承接分布为：`new-item` 31、`form-of-new-item` 6、`existing-form` 2。累计 1666 条分布为：`new-item` 1351、`form-of-new-item` 107、`existing-form` 193、`merge-existing` 2、`reject-generic` 13。

本次作两项实质调整：

1. `缩寸成空|SU-001118-P0028|SU-001118` 的竞争项编号由错误的 `NOM-000282` 改为 `NOM-000285`“缩地成寸”。前者不需融入天地，以所在之处为天地并令虚无收缩；后者是另一术名，机制证据不支持合并。
2. 根候选 `离魂丹|SU-001161-P0006|SU-001161` 的 `final_kind` 从 `material` 统一为 `artifact`。瓶盛、按粒计、品阶与交易用途均锁定可持有丹药器物；`八阶离魂丹`仍是同一 owner 的品阶长称。

其余 37 条处置、目标与类别均认可。`许芸`与 `NOM-000951`“孙芸”是同一位吕烟菲弟子在连续叙事中的异姓写法：二者同为修为最高、半步阴虚者，且承接师徒、药院和护宗行动，不另立人物。

## 历史键与正式化边界

- `逆道`、`末之规则`、`八阶离魂丹`各有旧发现键与真实自然 scope 键；两条历史处置均保留，但正式化只生成一个 owner，并把两键并入同一 `addition.candidate_keys`。相同表层不再生成 forms 行。
- `V08-21` 本次承接 7 条真实自然键，其中 `末之规则|SU-001120-P0006|SU-001120` 唯一；coverage 的 batch_id 只保留拓扑，不在 `V09-01` 复制 post 记录。
- `NOM-000952` 的规范表层仍为“一损两劫”。退役 `NOM-000968` 时，将“一损二劫”“第一损二劫”作为受限称形挂回 `NOM-000952`；不改规范表层，也不独立保留普通“二劫”。
- 既有退休关系继续锁定：`NOM-001052→NOM-000431`、`NOM-001082→NOM-000969`、`NOM-000968→NOM-000952`。

## 终检

- JSONL 1666/1666 可解析，候选复合键 1666/1666 唯一。
- 前 1571 条、增量 39 条、末尾 outside/drift 56 条的相对顺序分别与输入一致；旧账仅 4 行发生已列明的实质调整或历史说明增补。
- 1666 条均为 `producer_task_id=/root/m2_178_200_close_read`、`status=producer-reviewed`。
- 39 条增量的最终首锚均存在且逐字包含 surface；全部 evidence 锚存在。`雾中花`较早一次只是“仿若是雾中花”的感觉比拟，植物义首锚仍为 `SU-001133-P0022`。
- 所有 `target_item_id` 均命中正式 items；所有 `target_candidate_key` 均命中本承接账且无悬空、无环。
- 39 条增量的 `first_scope_review_batch_id` 全部与 coverage 一致；UTF-8 无 BOM、仅 LF、尾 LF 完整。
- 本账不分配 NOM ID、不生成 additions/forms、不写入 `data/`；1611“姚家祠堂”与 global manifest 留待尾合并。

