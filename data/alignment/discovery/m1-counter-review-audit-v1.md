# M1 全文对齐 formal counter-review 独立审计（v1）

- 审计任务：`/root/m1_review_audit`
- 审计日期：2026-08-10
- 审计对象：`data/alignment/batches/*.counter-review.json` 及其锁定的 production、M1 producer receipts、当前 critical corpus、issues / issue-scopes / typo-candidates 与 M1 discovery 裁定档案
- 审计权限：只读全部既有项目材料；本档案是唯一新增物
- 结论：**accepted**。182 个 counter-review batch 全部通过；未发现需要返工的文件或 scope。

## 1. 覆盖与分区结论

| 分区 | 范围 | batches | scopes | approved | unresolvable | findings 唯一数 | rationale 唯一数 | 结论 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| A | PT、V01–V06 | 58 | 650 | 630 | 20 | 650 | 650 | accepted |
| B | V07–V09 | 70 | 827 | 807 | 20 | 827 | 827 | accepted |
| C | V10–V13 | 54 | 616 | 610 | 6 | 616 | 616 | accepted |
| 总计 | PT、V01–V13 | 182 | 2,093 | 2,047 | 46 | 2,093 | 2,093 | accepted |

文件集合与 deterministic batch contract 完全相等：182 份 production 与 182 份 counter-review 一一对应；2,093 个 scope 按批内顺序覆盖且全局唯一，从 `PT-000001`、`V01`、`SU-000001` 连续至 `SU-002079`。没有漏批、重批、漏 scope、重复 scope 或越序。

## 2. 锁定链与形式验证

逐批重新读取 JSON 和 receipt registry，并从当前 immutable baseline 经当前 approved patches 重建 critical corpus 后核验：

- root 与 child 均为 exact-key schema；182 个 root 常量、batch ID、subject SHA 全部正确；
- 每份 review 的 `producer_receipt_id` 均解析至本批已登记 producer；`producer_output_sha256` 同时等于 receipt 所载 SHA 与 production 文件实算 SHA；
- 182 个 production input-manifest SHA 与当前四项锁定输入重新计算值一致；182 个 batch subject SHA 由当前 scope payload 重算后也一致；
- 2,093 个 child 的 `scope_id`、`scope_subject_sha256`、`recommendation` 与其锁定 production 完全一致；
- 2,093 份 findings 与 2,093 份 rationale 均非空、UTF-8 可读，不含连续问号编码损失标记或 U+FFFD；最终不存在跨 scope 复制的 findings 或 rationale。

## 3. 文本性反审与高风险抽查

本审计没有采信 reviewer 自报统计，而是回读 current critical text、相邻章界、issue 原始记录及撤回补丁锚点。

### 3.1 46 个未决 scope

`issue-scopes.tsv` 中 48 条 `unresolved-source-condition` 关系归并为恰好 46 个唯一 scope；它们与 46 个 `unresolvable` recommendation 完全同集。其余 2,047 个 approved scope 不承载任何 active unresolved-source-condition。

逐项检查确认，每个未决 review 都给出本地行／题头／首尾语境，并说明为何现有内部证据只能锁定损坏或异常、不能排他恢复表层。重点包括：

- `PT-000001` 的两段前置简介近似但不等同，故不猜删；
- `SU-000052`、`SU-000055` 的范围章无可证内部章界，故不拆分；
- `SU-000103`、`SU-000104` 的章末／章首重复经原文等值复核成立，但无法裁定删去哪一份；
- 无题章、1373 重号、1389/1389/1390 边界链均按实际题头、首尾段与相邻单元反审，不补题、不级联改号、不猜并章；
- `PATCH-GLOBAL-0043`、`PATCH-GLOBAL-0069` 的旧恢复均被 reviewer 回到原句重新挑战，确认竞争恢复未消失；
- 候选未决词形（如“森白苍芒”“对于来说来说”“挣扎挣扎”“坐凝固点”）及 F/U/PABAI 未决项均保留了不止一种实质性读法，没有以常见度冒充排他证据。

### 3.2 结构、重复、补丁撤回与候选裁定

- S001、原子 S002+S003、S004/F071 与 V07 卷首拆合均在对应 scope 复核了原题、相邻题头、paragraph ownership 和实际 critical delta；review 没有借结构修复移动、补写或删改正文。
- 已确认的显示号重复保留为不同 source units；近邻正文重复仅在 `SU-000103/104` 标作未决。review 没有把“重复”自动等同“应删除”。
- 12 个 withdrawn patches 的来源字面都仍可在 current critical corpus 找到。所有命中 scope 的 review 至少明确检查该保留字面及其文学／句法可成立性；其中关键两项 0043/0069 还明确复核撤回补丁及竞争恢复。天之娇女、炫丽、漂落大地、爆增、侵透、爬在地上、一道门坎、留下眼泪、无以伦比及“一副奇异的景象”均与最终 preserve 裁定一致。
- typo-candidate 的 patched / preserve / unresolvable 路径与 review recommendation、critical delta 和 active issue linkage 相容；已修候选没有扩大为单字归一，preserve 候选没有被常用写法反向覆盖。

抽查中还直接核对题头、行号、首尾句、引号闭合、whole-book parallel 描述与当前文本；未发现 reviewer 所引锚点虚构、错配到相邻 scope，或 approved scope 掩盖 active 未决项。

## 4. Counter-review manifest

manifest payload 按 deterministic batch 顺序排列；每项只含：`batch_id`、`counter_review_path`、counter-review 文件实算 SHA-256、`producer_receipt_id`、`producer_output_sha256`、`subject_sha256`、`scope_count`。payload 以 UTF-8、JSON `sort_keys=true`、紧凑分隔符序列化后计算 SHA-256。

| 分区 | manifest SHA-256 |
|---|---|
| A | `9D464E3C18B6C74A1B3B75674432058AAC454268FF892780DD81EC1619AE7570` |
| B | `2B394C6325AA1D2B881CDDD4DA0B359261626AFCF6DC0F10E35210384A2B4E7E` |
| C | `F9D2909F344FDF086268574A4D01B6937B79D92C257E32A55D9CCF693E4D985A` |
| 全集 | `801B32B7ACB237BC3D43AAE577BDAD2500EB19B78ACDF4626CCC3132BDE0F44D` |

首项为 `M1-PT.counter-review.json`（SHA-256 `56499C110B0D9F6994D8AB70FB528EA8AD2BA0F0ED96F0B8559A5529CFEE85A4`）；末项为 `M1-V13-08.counter-review.json`（SHA-256 `15463BE55DBBBE0F92ABCDA3A9E0E6CA27144F8EB1DE9584D53CB57621054691`）。

## 5. Disposition

**accepted**：formal counter-review 层已形成完整、独立、hash-locked、逐 scope 可追溯的反审证据。可进入 M1 adjudication；本结论不替代 adjudicator 的独立裁定，也不授权启动 M2 或翻译。
