# M1 全批次生产档案独立反审（v1）

## 1. 结论与反审身份

- `stage`: `M1`
- `artifact_type`: `m1-batch-production-counter-review`
- `counter_reviewer_task_id`: `/root/m1_production_audit`
- `final_disposition`: **accepted after rework**
- `baseline_sha256`: `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`
- `critical_sha256`: `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- `structure_signature_sha256`: `3737E5097E6FC8F0DC0A88CBB16F9B378F55E742155B4BD8BF4C42EF894C39CE`
- `topology_signature_sha256`: `4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA`
- `production_dossier_manifest_sha256`: `8C7446F5DC422C92569A95C6C492FD08B25832D41FE82AA2A7733B7FEC63A603`

最后一项是按确定性 batch 顺序排列的 `[{path, sha256}]` canonical JSON 载荷摘要，覆盖当前 182 份 `*.production.json`；它是本反审所接受的生产 dossier 集合身份，不是单个文件的散列。

本任务没有采信生产任务的自报统计，而是从不可变底本、当前补丁层、问题／关系／候选账本重新分段、重新计算批次、证据与全部摘要。初审发现 21 个 batch 的问题关系表达不完整，退回精确返工；返工落盘后又从零全量重算，最终无剩余错误，因此结论为 **accepted after rework**，而非无条件接受初稿。

## 2. 全量覆盖与 A／B／C 结果

| 分区 | 范围 | batches | scopes | approved | unresolvable | dossier manifest SHA-256 | 终态 |
|---|---|---:|---:|---:|---:|---|---|
| A | `M1-PT`、V01–V06 | 58 | 650 | 630 | 20 | `8D6048AF253FB9CC2B0D69B49D128E918990C1F40FE8815C1957D5F2FFF1F193` | accepted |
| B | V07–V09 | 70 | 827 | 807 | 20 | `91A7FE1FACC55E7CDBB37142B715ACED94B062F2BAC81EA2E817009CD6B95483` | accepted |
| C | V10–V13 | 54 | 616 | 610 | 6 | `D4CA032E00791E98CEEC025783AF226EBA143968BF7D5FB86229C6B0889F5EAE` | accepted |
| 合计 | PT + 13 卷 + 2,079 SU | 182 | 2,093 | 2,047 | 46 | `8C7446F5DC422C92569A95C6C492FD08B25832D41FE82AA2A7733B7FEC63A603` | accepted |

182 个现行确定性 batch 与 182 个生产文件一一对应；2,093 个 scope 按 `PT-000001 → V01 → SU-000001 … V13 → SU-002079` 顺序恰好出现一次，没有缺失、重叠、重复或重排。

## 3. 机器可重算契约

逐文件、逐 scope 重新验证结果如下：

1. 生产根对象、scope record 与四项 `checks` 均为 exact-key 契约；无缺键、附加键或非 literal `true`。
2. 每个 `input_manifest_sha256` 均由现行 corpus 与四份锁定账本重新生成并相符；四份锁定输入为：
   - `patches.json`: `B8EFBD0437C6BB1FCF9E53DD82ABF07E2F2479FE5AC19DECB9E037CB068CA26B`
   - `issues.tsv`: `0F1F5ABC3A0F067D70F35E7A40B5F2A15C8FBAE0E61CF9F8F4968CEF90C643DF`
   - `issue-scopes.tsv`: `1B996DD8F5496DD5E8C267C2A8C9AA46238C695DE78DCE639468F6AE13415C8D`
   - `typo-candidates.tsv`: `F141003D6ED2999CB58BA0DE817C4EAF4BC471F2E6C5D33F21391E5EA4E87FA3`
3. 2,093 个 `source_critical_sha256`、段落数、源行首尾和 `patch_ids` 均从当前 critical corpus 独立重算相符；286 个 approved patch 恰好全部应用，12 个 withdrawn patch 均未进入 critical 或任何 scope 的 `patch_ids`。
4. 每个 `scope_subject_sha256` 以及 182 个 `subject_sha256` 均从最终治理载荷重新计算相符。
5. 当前 `build/zh-critical.txt` 的 126,984 个物理行逐行等于由不可变底本加 approved patches 现场生成的文本，其字节摘要即页首 `critical_sha256`。
6. 全部可读字段无 `???`、U+FFFD、空字符串或编码损失。2,093 条 `findings` 逐条唯一；每条均实际包含当前题头／前置文本标签、源行区间、正文首末锚点及前后相邻 scope 锚点，不能仅靠同一空泛句替换 scope 身份。所有实际携带的 patch 与 issue 也在该 scope 的可读文字中明确出现。

## 4. 初审返工及闭环

初稿的 source、patch、状态和 active unresolved 判断没有错；问题是三个生产分区对 `issue_ids` 与关系文字采用了不一致口径。反审按以下语义退回：

- approved scope 的全部 `repair-applied` 关系必须进入 `issue_ids`；
- approved scope 的 `review-context` 至少必须在 `findings/notes` 明确引用，可进入 `issue_ids`，但不得称为 repair；
- unresolvable scope 的 `issue_ids` 只列全部 active `unresolved-source-condition`，同 scope 的 repair/context 另在 `findings` 明确引用，不能混入 active 未决集合。

返工覆盖 28 条关系、26 个 scope、21 个 batch：

### 4.1 approved scope 缧漏的 21 条 repair-applied

| batch | scope | 必须补入的 issue |
|---|---|---|
| `M1-V10-09` | `SU-001565`, `SU-001570` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V10-10` | `SU-001576`, `SU-001580` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V11-06` | `SU-001666` | `ISSUE-M1-FOR-STRUCT-ACCEPTED` |
| `M1-V11-07` | `SU-001682` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V11-10` | `SU-001720` | `ISSUE-M1-CAND-0034`; `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V11-14` | `SU-001760` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-02` | `SU-001797` | `ISSUE-M1-CAND-0026`; `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-03` | `SU-001819` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-06` | `SU-001852` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-08` | `SU-001875` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-09` | `SU-001890` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-11` | `SU-001905`, `SU-001912` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-14` | `SU-001942` | `ISSUE-M1-FOR-PUNCT-ACCEPTED` |
| `M1-V13-01` | `SU-001995` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V13-02` | `SU-002007` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V13-05` | `SU-002042` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |

### 4.2 unresolvable scope 中必须另行明记的 4 条 repair 上下文

| batch | scope | active issue_ids 保持 | findings 中补明 |
|---|---|---|---|
| `M1-V02-04` | `SU-000094` | `ISSUE-TITLE-0001` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V05-04` | `SU-000435` | `ISSUE-M1-FOR-F036` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V10-01` | `SU-001473` | `ISSUE-M1-FOR-U014B` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |
| `M1-V12-09` | `SU-001882` | `ISSUE-M1-FOR-F082` | `ISSUE-M1-FOR-TEXT-ACCEPTED` |

### 4.3 必须明确引用的 3 条 review-context

| batch | scope | review-context |
|---|---|---|
| `M1-V04-12` | `SU-000323` | `ISSUE-M1-CAND-0030`：旧补丁撤回，来源“一副奇异的景象”保留；不得写成 repair |
| `M1-V07-01` | `SU-000644`, `SU-000645` | `ISSUE-STRUCT-0002`：L41655 重复卷题删除的两侧边界证据；不移动正文 |

上述 21 个 batch 已重写受影响 record 并重算 scope/batch subject；最终全量检查对 28 条关系均通过，未决集合仍严格为 48 links / 46 scopes。

## 5. 关系语义与高风险未决

现行 `issue-scopes.tsv` 共 152 条：`repair-applied` 101、`review-context` 3、`unresolved-source-condition` 48。全部 issue/scope/relation 三元组有效；48 条 active 未决正向要求 46 个 scope 为 `unresolvable`，反向也没有任何无 active 未决却误标 `unresolvable` 的 scope。

29 个 active 未决 issue 全部忠实保留来源字面，没有在生产档案中偷选竞争恢复：

- 结构／前置文本：`ISSUE-RANGE-0001/0002`、`ISSUE-DUPNUM-0002`、`ISSUE-BOUNDARY-0001`、`ISSUE-TITLE-0001`、`ISSUE-DUPTEXT-0001`、`ISSUE-FRONT-0001`；
- 候选阶段：`ISSUE-M1-CAND-0021/0022/0024/0031`；
- 撤回旧补丁：`ISSUE-M1-FOR-W0043/W0069`；
- 全文取证：`ISSUE-M1-FOR-F001/F002/F013C/F014/F027/F036/F037C/F050/F052/F059/F066/F082/U001/U002/U013/U014B/PABAI`。

逐项复读相应原行与邻文后，损坏成立但表层恢复不唯一的论证仍成立；producer 均列出 active issue、保留 critical/diplomatic 字面并禁止后续阶段静默补字。不存在把频率优势、现代规范偏好或顺读感冒充唯一修复证据的情况。

## 6. 结构、重复、候选与撤回补丁

### 6.1 全书结构

- 13 卷、2,079 个物理 SU、120,697 个正文段落和 10 个前置文本段落全部进入生产覆盖。
- 两个范围题 `SU-000052`（52–61）与 `SU-000055`（64–70）维持单一物理单元并标为未决；没有臆造内部章界。
- 六组来源重号 717、1362、1373、1389、1455、1740 均被保留。1373 与 1389 的相关 scope 按 active issue 未决，其余四组正文与题名相互独立，未机械重编号。
- 13 个无题物理章头全部绑定 `ISSUE-TITLE-0001`，没有生造标题。
- S001–S004 均与最终裁定一致：584 分题改为（2）；657/658 的（1）／（2）（此卷终）作为原子结构修复；`朱雀幕→朱雀墓` 的题头与正文两处规则均受精确计数保护。
- V07 的卷题拆分、`名震罗天` 专名修复与 L41655 重复卷题删除均闭合；`V07 → SU-000644 → SU-000645` 的三层关系明确证明没有正文迁移。

### 6.2 精确重复

按既定“保留两个全角缩进后不少于 20 字”口径，当前 critical 仍为 43 组、44 个额外副本；先剥缩进则为 40/41，差异只是阈值口径。43 组逐组复核：R006/R007 是 `SU-000103 → SU-000104` 相邻边界的同一两段重贴，继续由 `ISSUE-DUPTEXT-0001` 双向覆盖且不删任一副本；其余 41 组均有重访、复诵、回忆、公式、诗句或叙事回声功能。所有受影响 producer scope 都明记完成重复检索，未提出自动去重。

### 6.3 候选账本

54 条候选的 pattern、`baseline_count` 与全部 sample line 已直接回查不可变底本：45 `preserve`、5 `patched`、4 `unresolvable`，无任何 `needs-*`。patched 项都能解析到 approved patch，unresolvable 项都能解析到 active issue；preserve 项没有被低频、惯用搭配或现代字形偏好重新改写。高频 preserve 候选由完整候选账本及 batch input manifest 整体锁定，不要求在每个出现 scope 重复抄写同一 candidate ID。

### 6.4 withdrawn 补丁

12 个 withdrawn patch 均未应用：`PATCH-GLOBAL-0043`、`PATCH-GLOBAL-0069`、`PATCH-GLOBAL-0105`、`PATCH-GLOBAL-0115`、`PATCH-GLOBAL-0116`、`PATCH-GLOBAL-0121`、`PATCH-GLOBAL-0157`、`PATCH-GLOBAL-0159`、`PATCH-GLOBAL-0171`、`PATCH-GLOBAL-0176`、`PATCH-GLOBAL-0185`、`PATCH-M1-CAND-0030`。逐字计数确认它们的 expected 来源形态在 critical 中恢复，replacement 没有因撤回 patch 被新增；其中 0043/0069 转为 active 未决，其余十项为可成立来源形态或 review context。

## 7. 最终反审裁定

在关系引用返工后，A、B、C 三分区均满足当前 M1 producer 契约及文学证据要求。生产集合可交给独立的 batch counter-review 收据任务继续建立正式治理链；本裁定只接受当前页首哈希锁定的 182 份 producer dossier，任一 locked input、critical 文本或 producer 文件变化都会使本结论失效并要求重审。
