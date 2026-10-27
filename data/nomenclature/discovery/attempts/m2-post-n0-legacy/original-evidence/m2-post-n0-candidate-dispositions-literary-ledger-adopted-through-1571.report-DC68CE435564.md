# M2 post-N0 候选文学处置 producer 承接报告（through 1571）

本报告锁定连续候选位置 1–1571，以及按冻结先后排列的 outside-batch-scopes、drift-1、drift-2、drift-3 四账共 56 条。`m2-candidate-dispositions-literary-helper-1572-1610.jsonl` 在本次承接期间新出现，严格留待下一次增量承接，不进入本账。

## 输入与顺序

- 连续分片：23 份，1571 行。早期文件名 `1-20` 实际冻结 32 行，下一分片从 33 起；按内容连续位置而非文件名字面误拆。
- outside/drift：25＋3＋21＋7＝56 行，依各 summary 的冻结顺序附后。
- 总行数：1627。
- 原始候选键 `(surface, first_anchor, source_scope_id)`：1627 个，全部唯一。
- 20 份带 summary 的输入账，其 summary 记录的 artifact SHA256 与当前文件逐一相等；无冻结后暗改。
- 原始候选栏目、`producer_helper_task_id`、`helper_task_id` 全部保留；承接后统一加入 `producer_task_id=/root/m2_178_200_close_read`，`status=producer-reviewed`。

## 处置与目标图

| disposition | 行数 |
|---|---:|
| new-item | 1320 |
| form-of-new-item | 101 |
| existing-form | 191 |
| merge-existing | 2 |
| reject-generic | 13 |

101 条 `form-of-new-item` 全部解析到本账中的 `new-item` 根，无悬空 target 或环。191 条 `existing-form` 与 2 条 `merge-existing` 的正式 target 全部存在。未分配任何 NOM ID，也未生成 additions 或 forms。

动态自然批校验结果：1062 行带 `first_scope_review_batch_id`，覆盖 99 个 review batch；逐行与 `data/nomenclature/n0-inventory-coverage.tsv` 比对为 0 差异。`requires_batch_reopen=true` 共 932 行，`requires_new_natural_batch_reopen=true` 共 472 行。

## 历史键与正式化去重

下列 13 组是同一候选 owner 的旧发现键／自然首见键双录：八阶宗派大比、大漠孤烟图、第二分身、二阶墓台、魂丹、吉、剑狮兽、禁眼、戾气、魔火、逆行者、数字标示、血阁。另有七彩钉子两条历史 `existing-form` 同指 NOM-001001。

这 14 组共 28 行全部保留，并逐行写入 `formalization_history_note`。正式化规则锁定如下：

- 同表层的 `form-of-new-item` 不产生 forms 行；两个 candidate key 只并入同一 addition 的 `candidate_keys`，只生成一个 owner。
- 七彩钉子只向 NOM-001001 登记一次表层；两条 candidate key 只保留追溯。
- 真正异形的 88 条 `form-of-new-item` 才具备后续 forms 投影资格；仍须等正式 producer 汇编统一生成。

同形异主继续分立：两名陈欢分别属于合欢宗与水墨门；两个张家分别位于青灵星与圣坛星；两名赵龙分别属于恒岳派与寻栾宗；SU-000259 的五行水灵与 NOM-000851 所指女子水灵亦非同一 owner。

## 实质修正

1. `血星|SU-000500-P0042|SU-000500`：删除不存在的证据锚 `SU-000903-P0054`，改为逐字存在并完整定义星球位置的 `SU-000751-P0001`。
2. `妖幕|SU-000613-P0044|SU-000613`：删除越过该 source unit 末段的不存在锚 `SU-000613-P0047`，改为连续场景中百万杀戮之气冲击妖幕的 `SU-000614-P0006`；`reject-generic` 结论不变。
3. `魂丹|SU-001364-P0037|SU-001364`：三粒、炼制、持有与交换证据锁定可持有丹药器物，`final_kind` 由 `material` 统一为 `artifact`；与更早自然键 `魂丹|SU-001359-P0005|SU-001359` 共用一个 owner。
4. `血阁|SU-000580-P0012|SU-000580`：空间用途不能抹去其可连地拔出、封印缩小并携走的物性，`final_kind` 由 `place` 统一为目标根的 `artifact`，并补全边界理由。

除以上 9 个具体栏目差异外，adopted 账与冻结输入逐字段一致；统一 status、producer task ID 和历史去重说明不计文学改写。

## 已知退休增量

- NOM-001052 多宝上人 → NOM-000431 天宝上人：`疯仙` 行裁 `merge-existing`，射神车制作者、生平与炼器执念连续；保留 NOM-000431，把多宝上人与疯仙作为受限称形／称号，退役重复 owner NOM-001052。
- NOM-001082 蓝月 → NOM-000969 李倩梅：`月儿` 行裁 `merge-existing`；失忆、自报蓝月与父母呼月儿没有换人节点，退役 NOM-001082，把蓝月、月儿挂回李倩梅并保留时序边界。
- NOM-000968 二劫 → NOM-000952 一损两劫：本组没有可伪造的候选行。中文首锚只有完整构式“一损二劫／第一损二劫”，不可截出独立 owner；正式化须退役 NOM-000968，把两种受限称形挂入 NOM-000952，并保留骨劫、肉劫为下位分项。

## QA

- JSONL：1627/1627 可解析；候选键唯一 1627/1627。
- 冻结顺序、原始字段、helper task ID：全通过。
- `final_first_anchor`（缺省时用 `first_anchor`）逐字含 surface：1627/1627。
- 全部 `evidence_anchors` 存在：通过。
- candidate target、正式 target、动态 batch：无悬空、无错批。
- 历史正式化说明：28/28 行。
- 占位语：0。
- 编码：UTF-8、无 BOM、LF、尾 LF。
- 新 NOM ID、accepted additions、accepted forms：均未生成。

