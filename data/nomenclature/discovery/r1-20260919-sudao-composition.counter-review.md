# R1 苏道显式合成：独立反审

日期：2026-09-19。counter-reviewer：`/root/r1_v06_rework_producer`；实际 `context_policy=full-context`。本任务不是本合成 producer `/root`，也不担任本合成 adjudicator。结论：`ready-for-adjudication`，没有发现须返工的新字段；这不是 accepted 收据或正式晋升。

## 受审对象与实际工作

仅审 NOM-001237／M2-N1-0062 的新完整 N1 行及受限 notes 后继：把两条已审但同字段冲突的提案显式合成。未重审整个苏道人物史、全部 terminal 范围或 NOM-003337 的完整条目。

完整阅读本合成 MD、JSON、最小修订反审及裁定、terminal 裁定；读取 terminal `/item_corrections/8` 的完整原提案、最小修订完整 payload、terminal amendment 完整 payload。后者不修改1237。对照当前 ledger 的1237完整行及 items 原行，而非只比较摘要或哈希。

本轮亲自重读当前 critical 对应的50段：SU-001585-P0001—P0004、SU-001588-P0030—P0038、SU-001737-P0036—P0052、SU-001738-P0040—P0050、SU-001740-P0017—P0025。来源 `SRC-LOCAL-CRITICAL`，访问2026-09-19。本次没有宣称重搜全部同名或全部雕像；producer 明示 search_scope 的全书定位说明继承旧方法，此限度如实保留。没有使用外部资料或既有英译。

## 反证与判断

### 1. 城市因果没有再次变成物件中介

1585-P0002 的因果主语是苏道的存在，并限定“近年来”“赵国”。1588-P0035 的城名与才子聚集、P0038 的声名使酒知名，均可与该句相容，不需要补出雕像、受拜或永久独占的文墨地位。新句正好采用这条正面证据；“他”紧承首分句的赵国大儒苏道，未跳指末尾的七彩原人。

机械差异也支持这个有界判断：新 novel_sense 等于 terminal 原全值在首个分号后唯一插入“他的存在，使得苏城近年来成为赵国文墨之都。”；插入一次，其余关系文字逐字不变。不存在用城市短改覆盖整段终末关系的情况。

### 2. 不能从同名分层滑向毫无因果，也不能反向抹平人格

1737-P0047—P0052 先明示第三魂轮回为赵国大儒苏道，随后保留王林对自己何以在梦道遇师的困惑。1738-P0044、P0047—P0049 才解释现实谢青为弟子、梦中苏道为师的因果循环。因此新稿同时保留“第三魂轮回的一世”与师生倒置，是对这些正证的分层说明，不是凭同名强并。

我以1740-P0021、P0024 的反证检查它是否又把自我差异消掉：谢青承认第三魂联系，同时坚持自己是谢青、不是七彩仙尊苏道。新 counterexamples 不把所有轮回自我无差别合一，也不把两苏道说成毫无因果的巧合；与 NOM-003337 按人格阶段分层的措辞可以容纳此处自我声明。保留1585大儒首锚、不以1740原人首锚替换它，亦符合索引对象边界。

这只是研究记忆的贯通。1585 的读者和叙述尚未获得1737—1740的揭示，不能因本条记录已知结局而提前给早期译文贴第三魂或七彩原人身份。producer 的可读边界已明确这一点，本反审保留它为后继使用限制。

### 3. 姓界、notes 与作者归属

苏城因苏道而名，不能单独证明“苏／道”姓—名切分；本轮也没有得到独立称姓证据。形态、构形理由仍是整体称名／姓界未定，uncertainty_confidence 继续保留未证成与修辞意图未明。合成没有新增姓名结构结论。

items.notes 逐字采用 terminal 已审值；最小修订本来没有 notes delta。notes 保留人物关系而不重复城市因果，不构成事实冲突，也不应为字段齐全再造一次修改。它不含“刻像受拜”。

新完整行 producer_task_id 为实际新 producer `/root`，status 为 proposed；old_ledger_record 保留旧作者 `/root/m2_178_200_close_read`。这区分了历史快照与新合成责任，没有把旧作者当作此次读源者。原链 producer、counter、adjudicator 的有效结论是依赖，不是本新稿可省掉独立链的理由。

## 精确锁与验证

以下 hash 均为 SHA-256 大写；canonical 使用 UTF-8、ensure_ascii=False、sort_keys=True、紧凑分隔符，与仓库 canonical_payload_sha256 一致。

| 对象 | 字节／投影 | SHA-256 |
| --- | --- | --- |
| sudao-composition.producer.md | 5440 bytes | `54795203449E2D896DEC6CC05293E6642BA39731315741A01560DF45CC26ED40` |
| sudao-composition.producer.json | 16572 bytes | `FE79F0E0A3D66ABB2D79061D8151482170E387E3B564847FADD7FEFDC25D5770` |
| payload | canonical | `41FB0D7A48DC9DDC6C13B6D927130D116FD8EF43017AEBCCE4016C448D8E5DD3` |
| input_manifest | canonical | `6A43337531F2945B64EF3C81F505C7B3739E349F573B35C8835496D620EFA19E` |
| 当前旧 N1 行 | canonical | `C93934218E63FF6F1E862A4FA402750B6F307EC6934732EB40DBC9845822D419` |
| 新完整 N1 行 | canonical | `01B7225D9317B7DDE172D2710495C608D3ED78910370B097D76982A8CAEAC799` |
| notes 原完整 items 行 | canonical | `31BE0E1DCEECFDBF1BA3EA0BA1B6765E8855426316AE9263E0F30132F28DC43E` |
| notes 后继完整 items 行 | canonical | `EF9602433CCE7BF16BAB03AEFB9C2B73C1C1CDC3B68F94DD1A5C7FF73F46E15E` |
| terminal 的1237 delta | canonical | `59ED4CE08E46344ED23951249E3736D3795F315EF02537D3E3692126C0B5582F` |
| 最小修订 payload | canonical | `3CA403BB29183E7B8D6D0AA3B50734777121DBCCDAEC85E2E71C9F0C36709FFB` |
| 本次50段阅读投影 | 按上述范围顺序，仅 paragraph_id、critical_sha256 | `662851E109A6702CA3E5813ADD52E5492DA6C4BEB83449F7F1F1C76A86FA0846` |

复算并逐一验证 producer input_manifest 内16个文件的路径、字节和哈希均匹配；13个关键源段文字与原段哈希匹配。50段阅读投影不是全文文字投影，字段如表中明确。新完整行相对 ledger 仅改变／增加 novel_sense、counterexamples、uncertainty_confidence、producer_task_id、status、search_scope；与声明字段集合一致。后三项文学值（counterexamples、uncertainty_confidence、search_scope）逐字等于 terminal，notes 也逐字相同；未列字段与旧行一致。

最小修订反审锁 `702DC85A5185F56954C3CEDD6711F65E8AB1EB68FBE41640AB505BB52C55090F`，其裁定锁 `3F5A8B31CCABF6F98E358D95E792DCCECB720A565146BA0CDBAC2D784656AF0C`；terminal 裁定锁 `93897E6C943309FA904ED6F0475B66F2CF716BD6D227507B3B475DC632799CDD`，terminal amendment JSON 锁 `9204A02B330BFF0B4237523A654980A861FE7A6BB06C8A2525224300B2092574`。这些精确依赖也在已复算的16输入清单中，不复制无关 terminal 成员。

## 交付边界

建议第三任务只对本新合成完整 N1 行及 notes 选择作显式裁定；若接受，受控装配应使用这一明确合成，不再以两个旧 novel_sense 值互相覆盖。其他 terminal 成员、NOM-003337、姓名形式、全批／PROJECT 均不在本次决定中。未修改上游、源文、补丁、正式表、ledger、receipt 或 gate；只新增本反审文件。
