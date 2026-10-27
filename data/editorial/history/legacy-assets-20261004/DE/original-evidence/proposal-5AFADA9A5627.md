# D 组旧候选 `chinese-origins.tsv` 去冗余提案

状态：旧资产去冗余 P 草稿，待独立反审；不是正式裁定或 accepted。

## 输入与覆盖

- 实际输入：scope snapshot 根目录下 `build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv`
- SHA-256：`A90018740A2E475041C18C6D2AC60E1844398900F3E587443DF4CF5829EA9000`，与 scope 清单一致。
- 共 7,198 行、11 列；主键是 `claim_id`，不是 `row_id`。7,198 个 ID 唯一、连续覆盖 `ZHOR-000001`—`ZHOR-007198`。
- 全池去向：提议改 `claim_text` 的 94 行；提议改 `notes` 的 5,516 行；两者行号集合重合，合并后 5,516 个不同 claim_id 有局部改动，另 1,682 行逐字段保留。无行删除、无 ID 改动。`edits.json` 锁定输入路径与哈希，逐个 old/new 分组列出全部匹配 claim_id；其余 claim_id 显式列在保留集合。

本轮对 7,198 行作完整字段级粗筛，按完全相同的重复句段共用判断；这是旧说明和执行备注的筛查，不是对 7,198 个文化结论逐项重研或逐项文学反审。未重查来源真假，不改 `supported`／`superseded`，不把行数当研究进度。原样保留 `item_id`、claim 类型、lineage、源 ID、locator、证据摘录、访问日期、receipt ID、状态及其余未命中的 claim 内容。本输入记录原有状态数为 supported 3,678、superseded 3,520；提案不改变其任何验收含义。

## 提议的局部删改

1. 94 个 `claim_text` 行删除尾句“词界与异义排除以本次M2修复producer档案为准”。这些行已有逐项的小说义和 critical 精确锚；尾句本身不给出词界或排除义，只把读者导向旧 producer 档案，形成逐条查档默认债务。保留前面的本地判断及全部来源定位字段。移除该指令不裁定档案中任何旧判断为假，也不把档案义务计作完成。
2. `notes` 清理重复或无当前解释作用的限定与历史流程句：
   - 删除 2,054 次重复的“本 claim 只证明本书实际用法／词界，不主张最早出现或作者首创”防御句。`claim_type=novel-sense`、`SRC-LOCAL-CRITICAL`、locator 和逐行 claim 已限定其证据角色；不含外部源流结论的本地行无需重复此免责声明。
   - 删除 1,291 次 `this claim remains readable history only.` 以及 1,291 次 `2026-08-28 M2 merge/owner repair lifecycle-closes ...`；这些命中行的 `status` 均已是 `superseded`，重复说明不产生新的文学或证据限制。
   - 删除 772 次无可解析 ID／路径的“上游裁定另见 producer record”。同一 `item_id` 是本表内关联依据；保留其前句“只证明中文 critical 的小说义与词界”，不撤去这条本地 claim 的范围限制。
   - 删除 2026-08-26 N1 等义迁移、批次替换及“原 ID／producer 指针只作历史”的重复流程句（分别 338、271、271 次）。保留原行、状态和 receipt 字段。
   - 删除 2026-08-28 M2-N1 replacement draft 的流程标签 2,332 次，但保留每行的限制句“不扩张原 claim 的来源角色或文学结论”；删除 final-chain refresh 1,803 次及 successor 1,812 次的治理链流水备注。相关来源、locator、claim、receipt 与状态字段均不变，锁定历史仍留在其原输入及治理材料中。
   - 删除 65 次仅称“成品工单态叙述已由新的 active successor 取代”的闭单说明。保留指明具体历史 predecessor claim_id 的 relock 记录，不把历史索引一并删掉。

这些改动只影响所列句段。混合备注中的有效边界句保留；例如 final producer relock 中指出旧反向锚结论作废的提示仍保留，producer 补证中“外部证据不替代 critical 小说义”仍保留。没有清除独特文化事实、来源资格、声源、条件、歧义或限制，也没有据此新挂接 10/03—04 研究。

## 现行消费点与最小解除

候选文件是 `build/staging/m2-repair-20260828-candidate/` 下的暂存表，不是正式 canonical 表。直接代码读点是 `scripts/novel_pipeline.py::_validate_m2_repair_source_registry`（约 15820 行）：在候选 source registry 有新增项时，函数读取同一候选包的 `nomenclature/chinese-origins.tsv`，只用 `status == supported` 生成被引用的 source ID 集合；它不解析 claim 或 notes 中的批次文字。正式表校验从约 8299 行读取 `data/nomenclature/chinese-origins.tsv`，按结构化 claim、source、receipt 和 status 字段验证。因而这批旧流程句段是人工读取时的冗余说明，不是代码执行条件。

最小解除是在后续候选装配中，仅按 `edits.json` 删除／替换这些精确句段；不需改管线，也不需为它们逐条读取旧 producer 档案。快照和锁定研究／审裁历史保持原样供追溯。若后续实际命中某个具体词界冲突，再按该冲突局部回查；本提案不宣布旧档案内容已复核，也不替代 M2 外源结论的独立审核与正式接受。

## 明确保留与未决边界

- `final producer relock` 中能阻止过时反向锚复活的实质提示、带具体 predecessor claim_id 的历史链接、外部证据与小说义分层等非重复限制保留。
- 本轮不重审 D 组正式 `origins`、`sources`、`claims`、`decisions`，不判断任何来源是否可靠或适用于小说，不改名称／身份，不读全原著或 TP，不外查。
- 若 Astra 发现被删句段含有未在当前行或其他结构字段表达、且会改变具体词义或源流判断的限制，只扩展该确切命中组；其余行不因此转为逐项重审。
