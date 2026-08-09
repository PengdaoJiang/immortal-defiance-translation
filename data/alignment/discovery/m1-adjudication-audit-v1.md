# M1 全文对齐 formal adjudication 独立审计（v1）

- 审计任务：`/root/m1_adjud_audit`
- 审计日期：2026-08-10
- 审计对象：`data/alignment/batches/*.adjudication.json`、其锁定的 production / counter-review、M1 上游 receipts、当前 critical corpus、issues / issue-scopes / patches / typo-candidates 与 M1 discovery 裁定档案
- 审计权限：只读全部既有项目材料；本档案是唯一新增物
- 结论：**accepted**。182 个 adjudication batch 全部通过；2,093 个 scope 的终态、理由与中文锚点均已独立核验。

本审计没有把初次落盘直接视为通过。全局截断扫描先后退回 `SU-001361`、`SU-001378`、`SU-001444` 三处可见的英文省截；三处均由原 V09 adjudicator 只改对应 rationale 后重新锁定。最终文件 SHA-256 分别为：

- `M1-V09-20.adjudication.json`：`0ACE1ECBDC06A5D5D1F0CD913BA86EBE3EB033C5323BEDA02A5DA76C7C0AEE2C`
- `M1-V09-22.adjudication.json`：`7C298713AA216AB1AEF568B91244C4E87B102C005E5FFEA4D512C85D7D20F3B2`
- `M1-V09-27.adjudication.json`：`E95EE9E2F5D5E6411BEEF6789747644B1D6DA6C53DD857EBF3BC3B309CBA98A6`

修订后重新对全集锁定、复算和复读，不以局部修复前的统计代替最终结论。

## 1. 覆盖与终态

| 分区 | 范围 | batches | scopes | approved | unresolvable | rationale 唯一数 | 结论 |
|---|---|---:|---:|---:|---:|---:|---|
| A | PT、V01–V06 | 58 | 650 | 630 | 20 | 650 | accepted |
| B | V07–V09 | 70 | 827 | 807 | 20 | 827 | accepted |
| C | V10–V13 | 54 | 616 | 610 | 6 | 616 | accepted |
| 总计 | PT、V01–V13 | 182 | 2,093 | 2,047 | 46 | 2,093 | accepted |

182 份 adjudication 与 deterministic batch contract 完全同集；2,093 个 scope 按批内顺序覆盖且全局唯一，从 `PT-000001`、`V01`、`SU-000001` 连续至 `SU-002079`，没有漏批、重批、漏 scope、重复 scope 或越序。48 条 active `unresolved-source-condition` 关系恰覆盖 46 个唯一 scope，与 46 个 `unresolvable` 终态完全同集；其余 2,047 个 scope 均为 `approved`，且不掩盖 active 未决关系。

## 2. 锁定链、形式与可读性

从 immutable baseline 应用当前 286 条 approved patches 后重建 critical corpus，实算 critical SHA-256 为 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`。逐批复核结果如下：

- 182 份 adjudication 的 root 与 2,093 个 child 均为 exact-key contract；schema、stage、batch ID、root disposition 与有序 scope 集合无误；
- `producer_receipt_id`、`review_receipt_id` 均解析到本批已登记且任务身份不同的上游工作；review 文件实算 SHA、receipt SHA 与 adjudication 所载 `review_output_sha256` 三者相等；
- 182 个 production input-manifest SHA 已对当前四项锁定输入逐批重算；182 个 batch subject SHA 与 2,093 个 scope subject SHA 均由当前 payload 重新计算且一致；
- 每个 child 的 disposition 同时等于锁定 production 终态、counter-review recommendation 及当前 active issue 映射所得终态；
- 2,093 条 rationale 全部非空、逐 scope 唯一；最终 adjudication 全集不含任何 ASCII `?`、`???`、U+FFFD、英文单词截断或省截后直接拼接新句的痕迹。

中文引语没有只做字符扫描。审计按每个 scope 的真实行界、题头、首尾段及相邻 scope 重建引用语境，并复核 rationale 中显式的稳定 scope—题头配对；截短显示的长句同时回到 baseline / critical 与锁定 production / counter-review 查证。最终未发现虚构中文、错引到相邻 scope、错误题头、错置行界或用省略掩盖异文的情形。

## 3. 46 个未决 scope 的逐项回读

46 个 `unresolvable` scope 已全部逐项回读，不是按计数抽样。每项均能说明：本地见证足以证明损坏、重贴、无题或边界异常，却不足以排除两个以上实质恢复，因此保持 source residue，而不是让后续翻译自行猜补。

重点结论包括：

- `PT-000001` 两段简介近似但修辞、细节与事件枚举不等同，没有唯一删本；
- `SU-000052`（52–61）与 `SU-000055`（64–70）在本地见证内没有可证明的内部题头或唯一切分点，保持单一物理单元；
- 十三处无题 scope 只保留实际数字题头，不补题；
- `SU-001360/1361` 的 1373 重号与 `SU-001377/1378/1379` 的 1389／1389／1390 边界链均保留本地顺序、题头和正文归属，不删除、不并章、不级联改号；
- `SU-000103/104` 两段章末／章首逐字重贴已证实，但单一见证不能决定删去哪一份，故两处都保留；
- 字词残损项逐一核对了竞争恢复，包括“人头怂恿”“旁位的石块”“森白苍芒”“对于来说来说”“坐凝固点”“挣扎挣扎”“走出中”及 `PABAI` 政治处分动词等；没有以高频、常用搭配或编辑偏好冒充排他证据；
- `SU-001876` 明确维持 `PATCH-GLOBAL-0043` 撤回后的残句，拒绝同时删字、补主语和改标点；`SU-000688` 同样拒绝把“再／在”竞争读法压成唯一恢复。

## 4. 结构、撤回补丁、重复与跨章引语

### 4.1 全部结构修复

结构修复已按实际题头和相邻正文重新回读：V03 合行卷题拆分、V07 卷题／659 合行拆分与 660 前重复卷题删除、九处显示号修复、两处题头空格修复、S001 的分部号、原子 S002+S003 的卷终标记迁移，以及 S004/F071 的“朱雀墓”两锚修复均与 current critical delta 完全一致。没有任何结构修复移动正文、另造章界、补写题名或触碰六组来源重号。

### 4.2 十二条 withdrawn patches

12 条 withdrawn patch 的 source wording 均仍存在于 current critical，撤回 replacement 没有作为补丁生效。命中 scope 的 producer / counter-review 已分别记录保留理由，本审计又直接回读其 adjudication 链：`天之娇女`、`炫丽`、`漂落大地`、`爆增`、`侵透`、`爬在地上`、`一道门坎`、`留下眼泪`、`无以伦比` 与“一副奇异的景象”均保持可成立的文学／异体／动作读法；`PATCH-GLOBAL-0043`、`PATCH-GLOBAL-0069` 则进入 active 未决链。没有撤回补丁被静默复活。

### 4.3 精确重复与跨章引语

按固定口径重新核对 43 组精确重复：41 组具有重访、复诵、回忆、术式、诗句或叙事回声功能而保留；G06/G07 是 `SU-000103/104` 的同一跨章连续重贴事件，维持未决并保留两份。重复检索没有被当作自动去重授权。

`SU-001082 → SU-001083`（1096／1097）的跨章连续引语另行回读：前章引号 25/24，后章 17/18，合读闭合；真实题头与两侧正文均独立成立。裁定正确地把引语连续性视为叙事证据，而不是并章或挪动正文的依据。

## 5. Adjudication manifest

manifest payload 按 deterministic batch 顺序排列；每项只含：`batch_id`、`adjudication_path`、adjudication 文件实算 SHA-256、`producer_receipt_id`、`review_receipt_id`、`review_output_sha256`、`subject_sha256`、`scope_count`。payload 以 UTF-8、JSON `sort_keys=true`、紧凑分隔符序列化后计算 SHA-256。

提交前按 `.gitattributes` 将 A 分区 58 份 JSON 的 CRLF 规范化为 LF；JSON 语义和文学文字未改。审计把规范化后的 LF 文件逐字节反向还原为 CRLF，所得旧 A manifest、旧全集 manifest 与旧首项文件 SHA 分别精确复现 `9ECCCE492FED162C5C7348A7A166CF242F10BE5E004D3B68F11979E64DDB3D37`、`1C57ABA51B4A9794BEDB74C0A9AE21BBC2CD4D212DAD15A72B7EAEF168347765`、`6E78DA95A037B53C5B42083988D7439D1890E2ACD27E8698E76AD6856528D7C0`，证明此次差异仅为 CRLF→LF。以下均为规范化后的最终字节哈希；B、C 分区未变。

| 分区 | manifest SHA-256 |
|---|---|
| A | `38AE708EB794B908E0CB4230D8DAC7D5D178FF59DAE9791383A9CE266C98A613` |
| B | `C34AF0B12B8E39EEDA7C885F1445723D4C1F958FBFCF4ADEF1AC85C30030D1C2` |
| C | `5A0FC61E123F267BCB4997B27FDD711BAE2175B80034A80BFE7CBD9019D43A2F` |
| 全集 | `B94DA76F8FF88232228E5E60D5EDD761FCA782A5FB450867B5B279814FF2A01B` |

首项为 `M1-PT.adjudication.json`（SHA-256 `F96C35CE0BE9599244ED58F71C164F64494B09D1E5DD0D3683F62F68E0C87EAE`）；末项为 `M1-V13-08.adjudication.json`（SHA-256 `FF166682D411E73B1BF31E69EAC16595A3111963B54F7AFBA7C982EB7FCEAC72`）。

## 6. Disposition

**accepted**：formal adjudication 层已形成 182 批、2,093 scope 的完整、逐项可读、上游 hash-locked 裁定证据。三处审计召回的可见截断已先返工再复验，最终没有遗留需要重开 producer / counter-review / adjudicator 链的实质问题。

本结论允许主线为这 182 个既成裁定登记 adjudicator receipts，并由标准管线原子组装 `zh-review.tsv`、运行 M1 QA 和关闭 M1 gate；它不单独宣告 M1 已关闭，也不授权启动 M2 或任何翻译。
