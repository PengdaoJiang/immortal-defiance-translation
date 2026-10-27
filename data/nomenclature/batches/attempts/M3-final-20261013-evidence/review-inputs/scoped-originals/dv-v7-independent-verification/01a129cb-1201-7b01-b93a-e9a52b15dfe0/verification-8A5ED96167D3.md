# DV v7 独立机械核验

**结论：** DV v7 的冻结锁、输入输出和隔离复现相符；在本任务限定的机械范围内未发现锁损坏或非预期内容差异。它仍是分层的 job-local 候选，不能据此认定 3318 个 active 对象及全部真实用法已完成实际表装配或 QA，也不是 M3 接受、文学 C/A、正式收据或表合并。

## 核验对象与复现

对象为 `build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/candidate-delivery-v7`，不消费其后生成的 DZ、EA、EC 新稿。冻结摘要为：handoff `27DDCEE58CCDD93AC6FD94D23611F4D8132A7CEEB9467ACA0C1685403480AAE6`，delivery `495EEA3FC78515C3DF6DC46C7F25F2A40F8949DBD6ED81831FC0AC13C4183395`，input lock `4D9268B498C650E7D46BC47B833D3D913E1D9BCFCE51D9DDD2281F51B201FF34`，mechanical checks `FC9780F7C943348F55286E1CE182BF1DFC658808AC1BB303D7E56FA7C9F336C0`。原 `reproduce_candidate.py` SHA-256 为 `7637DED6CF7E805CFF6B0DA9147E4D5C02DFCD5217B4271871BAD8AB2DF29274`。

已逐项重算 DV 的 104 个输入锁、138 个输出锁和 DM 基底 200 个来源锁：全部存在且字节数、SHA-256 相符。DV 自带 29 项 mechanical checks 全部为 true。DO 独立核验记录与交付中引用的哈希相符。

在本 job 隔离复现，命令为 `python -B .\reproduce_candidate.py --label independent02`。它生成 `candidate-delivery-independent02`，自己的 104 输入、138 输出锁均通过；29 项 mechanical checks 再次全部通过。复现的 handoff SHA-256 为 `D69E61239C79C7F43C79E1A128E3EC073CC57ECCE07B637561F5551F21E014D9`。适配只改本 job 副本的 job/output 定位和 task 身份检查，细节及摘要见 [adapter-diff.md](adapter-diff.md)。`assemble_v_projection.py` 是锁定的 DM 脚本原字节副本（SHA-256 `B23D9FA45ED3480DCA129C93824E726D6EF714F57E4E11C991FF8470337BB174`）。未运行 `m3-assemble`、正式表写入或收据写入。

与 DV 138 个锁定输出逐文件比较：125 个原字节相同；另外 9 个在统一 job 根、候选标签、任务身份和冻结时间后相同。余下 4 个是输入锁、来源锁、机械检查和 DM 基底 handoff 锁；差别限于本次身份/路径/冻结时间、隔离重产物哈希及其引用。29 项检查值完全相同。两次 `independent01` 尝试分别触发原 DV 身份护栏、随后因当前 job 缺少本地 V assembler 而中止；未进入冻结交付。成功结果仅指 `independent02`，失败尝试没有被纳入本报告输出锁。

## DM/DO 基底

DM 基底 handoff 锁列出 100 个输出、1309 条候选字段操作、171 条 owner 记录（161 条 0080 新记录、10 条 0078 等值断言）、20 个退役对象及 30 条退役字段变更。100 个基底输出中 98 个仍逐字节匹配；两个有明确后续用途的差异是：`candidate/research/sources.tsv` 追加下列 5 个 0079 A 映射来源，`delivery.md` 被组合交付说明替换。DV 与 DM 的 1309 行变更记录逐行相同；859 行只因 `row_diff_source.path` 指向各自的 V 重放目录而有字面差异，统一该路径后全量相同。owner 与 retired application 文件逐字节相同。

12 张基础表中，11 张与 DM 候选逐字节相同。`candidate/research/sources.tsv` 从 DM 的 832 行增加到 837 行：原有 832 行均未改动或删除，另加以下 5 条 0079 A 映射来源：

- `SRC-M3-0079-DILA-KALPA`
- `SRC-M3-0079-DILA-NIRVANA`
- `SRC-M3-0079-KYUSHU-VANGOETHEM`
- `SRC-M3-0079-LEGGE-ZUO-XUAN3`
- `SRC-M3-0079-FGS-GLOSSARY-2015`

它们只进入 job-local 候选来源表。Durrant-Williams 保持未读并排除；未新增正面 ENPR。故“12 张表未变”不能按 12 张完全同字节理解：准确表述是 11 张同字节，sources 表只追加上述 5 行。

`literary-layer-index.jsonl` 有 60 条 A 文档引用（18 package、22 overlay、19 Chinese、1 mechanical）；60 个来源均能在 104 项输入锁中找到同哈希记录。它是 A 文档导航/引用索引，不是 3318 个 active 对象已逐项落表或真实用法 QA 的证明。DV 基础表锁含 3338 个 items 行和 20 个退役对象；行数本身也不能证明后续所有 A 层都已组合。

## 0079 侧车与精确边界

- 94 个 item 与 94 个 AP projection 对齐，当前形式涉及 14 个 FORM。9,666 行实际用法图与锁定原文件逐字节相同，SHA-256 为 `B4B8E6A4AD00C5BDE767A294FD97D5D24D791954373B1E0A249EFAEA093F415B`。继承路由 1,638 行；四条 R06 pending 精确限于 `R06-ORD-140—143` 的 `english_unit`、pending 状态和 held-value hash，source anchor、span、表层字串及段落 hash 保留。
- BA 的 17 项字段覆盖有 27 个 set、3 个 remove；17 项在当前 item projection 与 AP projection 中全部匹配锁定 BA 差分。三条现行 B571 source binding 仍是该侧车的明确版本。
- 三条已裁路由替换（`R06-ORD-001`、`U04-GRADE-57`、`U04-GRADE-62`）位于独立 `0079-three-route` overlay；底层 `inherited-use-routing.jsonl` 保留其锁定旧记录，overlay 明列三个完整 new 记录和 1635 条未改路由。`precise-delta.json` 的 `status` 是生产时 P 状态；同目录 manifest 标为 A-approved 并锁定对应 A 文档，A 明确采用该 delta 哈希及三个完整 new 记录。不能把 P 文件内旧的 “awaiting C/A” 状态当成当前未决，也不能把 sidecar 尚未折叠进底层 JSONL 说成它已写入正式表。
- 85 是 AP 历史 projection gap 数。当前侧车有 94 条 rendering decisions：84 个 job-local proposed keys、9 条保留 exact row、1 条修订既有 AP proposal。84 个新 key 中 `NOM-000952` 被明确留空且 `installable:false`；不应把它称为已给出英语表示。当前材料没有预留正式 REND/TERM ID。其余候选表示在 job-local sidecar 中可见，但这不等同于正式 REND 表已完成安装。
- source mapping projection 有 5 条 A 允许的来源行、0 条新增正面 ENPR；Durrant-Williams 明确为未读/排除。0079 的候选 rendering、source、owner 映射均没有正式 ID 分配。

## 中文后继

CX 的 37 个原始 payload 在候选 `organizations-additions-37.jsonl` 中逐条结构相同，保留原 P payload 内容并附 A 来源；七个有界项 `R004/R021/R036/R037/R042/R043/R044` 作为独立处分保留，没有混进这 37 个采用 payload。R040 的两条白虎实际用法附录与 CX 原 TSV 字节相同。

DG/job-01 的 `field-successors.json` 实有 **1 条** successor：`NOM-000544.notes`，不是七条字段变更。DV 的 `candidate-row-changes.jsonl` 含该精确单字段更新，候选 items 表的 notes 字符串与 East Sea C-reviewed/A 采用值一致（UTF-8 SHA-256 `A5F42B2FA8FD61A24B1F6B44998602481E4C99BE840F5D3A0BE1469F4D9AE195`）。DG 的七个 locked artifacts 是证据文件数，不是 successor 行数。它与 CX 的 R001—R041 局部键无键交叠；DG 字段是另一个已有对象的实际字段更新，不是 CX 原始 37 行的叠加。

器物层实际载荷与锁定 P/A 来源逐项匹配：6 条 adopted notes 的 new value 与 P 完全相同；7 条 local-use attachments 的 item、anchor、surface、scope、relation 对应原提案；2 条 held notes 的 withheld SHA 与原 P new-value 精确相同。两条 held 字段没有被写成可安装新值。

## 结论与限制

DV v7 的锁与有限重放可靠，侧车中上述精确差分可追溯。其输出明确仍是 DM 基底加有界侧车和 A 引用；它没有把 60 个 A 文档索引扩展成 3318 个对象的完整实际表装配，也没有完成全库真实用法 QA。本核验不重做文学判断，不消费在途稿，不产生 P/C/A 或正式收据，不接受新源版本。当前 B571 / 7A44 / D82B / F0CA 基线不因本复现改变；D9A4 仍是独立 pending source candidate。
