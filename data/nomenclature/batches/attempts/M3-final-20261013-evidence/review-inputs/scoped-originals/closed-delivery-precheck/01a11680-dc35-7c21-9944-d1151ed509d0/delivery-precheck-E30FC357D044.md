# M3 有界交付预检

**状态：** 机械预检完成，未安装、未接受、未签收据。范围只含有明确根 A 的 0078 表示与独立复现、0080 已裁表示、171 项 owner 提升、20 个退役对象去向。整 M3 仍须覆盖 3318 个 active 对象、全部真实用法并通过原正式事务。

## 版本与锁核

当前定本为 `build/zh-critical.txt`，SHA-256 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`；M2 快照 `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`，接受的中文 projection `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`。既有正式表/契约 15 个锁与当前文件全符。本次未改正式路径。

锁核结果：`m3-reviewed-formal-projection-20261007-v/job-01/handoff-locks.json` 所列 24 个输出当前全符；退役组合结果所列 22 个输入与 7 个输出全符。以下裁定文件的哈希已直接记录，P/C 及负载的完整路径/哈希见本文件配套 `handoff-locks.json`。

| 根 A 裁定 | SHA-256 |
| --- | --- |
| `data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md` | `272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501` |
| `data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-reproduction-final/adjudication.md` | `23A5082C304A63FC6466C2641E4E926EA3EBCF9085266D54FE1990DC092157AC` |
| `data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md` | `F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211` |
| `data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-local-final/adjudication.md` | `DC0B6C04291D7D8ABC4117405247F8314FF0431D2C28A671AE0B4CAF13F17A41` |
| `data/nomenclature/batches/attempts/M3-initial-owners-20261007/adjudication.md` | `D9443666C7E47912CF58A9F7874F149A7FD25C3CFDB5D77D977D093D68193E46` |
| `data/nomenclature/discovery/m3-retired-entities-consumption-20261007.adjudication.md` | `1F30D25EF68F4C141DA9ADA9BBA9C7C636F54C1D25276A8478771E18CCAD6819` |
| `data/nomenclature/discovery/m3-retired-terms-consumption-20261007.adjudication.md` | `4C364DF8A88DE2268931940238EE6883A2D8309B46F4A6A9D8BB7F9690D70F9B` |

## 可承接的锁定负载

- **0078 完整表示与复现：** 根 A 采用 18 项、2041 条实际用法（2040 主项＋NOM-001080 单一接口）、115 条处置、8 个题名适配及 4 个保留未决题名。机械 A 采纳 BK 当前复现候选 `build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/packages/0078/producer-candidate.json`（`3B9B9304BF8DB2E126177CC4710D208BD3159C9AE9494BA22B15FBB760BEA4E8`）；行差分 `E4F88F3F…`、2041 行用法 `4A15326C…`、6 行差分 `A9F4A618…` 与受审字节一致。候选仅有 19 个 job 路径改变，归一路径后内容逐字节相等。该 A 关闭现存内容的复现缺口，但旧运行源码仍缺存档；不恢复旧源码事实、不重开研究。ENPR-001725—001729 的五条英语行由后续 P/C/A 明确确认，源限度只支持有界称呼构件，不声称现实道教身份、直接文献原句或稳定别名。
- **0080 表示：** 根 A 采用 280 项、487 条选定用法及 553 条覆盖观察（含 67 条嵌套观察）；F01—F05 局部差分另有 P/C/A。新的 `REND-004264`（`Great Heavenly Venerable Song Tian`）在 `m3-projected-producer-confirmation-20261007-ao/job-02/precise-delta.json`（`59DA73D0…`）内，根 A 采用完整行；来源只支持称号构件，不认证现实神格、阶梯或直接借用。
- **171 项 owner：** 根 A 采用全部 171 个精确指针：0078 的 10 项复用 ENT-0744—0753；0080 的 161 项新增 ENT-0851—1011。唯一 P 载荷 `m3-initial-owner-promotion-producer-20261007-be/job-01/owner-promotion.json`（`11B39B6D…`）；不加 alias/TERM/relation/variant，不作新英语选择。v 候选中 0078 的十个指针及实体行与该载荷相符；0080 的 161 项及实体行尚未投影，不能把旧 v 候选视为 owner 合并候选。新实体保持 P/A 所定状态，不由本预检改状态。
- **20 个退役对象：** 根 A 采用 6 个退役 entity owner、14 个退役 TERM 的去向。组合脚本现存结果 `build/cli-construction/root-m3-retired-consumption-candidate-20261007-am/combination-result.json`（`D4D3E62D…`）锁定确切差分：5 个 ENT 只改 `status/description` 为历史退役说明；14 个 TERM 只改 `status`；ENPR-000358/359/360/752/948/1229 六行只改为 `deprecated`。历史原字段保留，不删行、不转授旧英语；aliases、relations、term-variants 保持原字节。六个旧 owner 路由为 NOM-000620→000530/ENT-0206、000683→000682/ENT-0271、000813→000514/ENT-0199、001052→000431/ENT-0166、001082→000969/ENT-0442、001729→000878/ENT-0391（最后一项无新 ENT）。14 个 TERM 的逐项去向见同一根 A 及 P 负载；包括 000277/000289 不强造归并、000227 保留弱式/版本边界、000746/001240 限于 001062 属性类。现存组合实测为 strict termbase `valid=true`、错误 0、历史 canonical 19、canonical owners 1503、ENPR schema 错误 0；这不是全库 M3 QA。

## 旧投影不可直接安装与具体未闭依赖

`m3-reviewed-formal-projection-20261007-v/job-01` 是完整锁定的旧机械候选，不是本轮最终组合：

- 0078 的旧表投影仍有 ENPR-001725—001729 五个 CJK 英语字段缺口；后续 A 已确认英语行，但该候选未更新。
- 0080 的旧候选缺 `REND-004264`，且 row-diff 没有 161 个 owner item 更新或对应 161 个 ENT；三项须按当前锁 P/C/A 重新投影。
- 0078 保留 4 个未决题名；NOM-001080 只按单一接口消费，不补成全名选择。0080 的 1594P35（Ping'er）保持有界未决。1132P27/1144P29 的原名/借名交叉接口仍待完整人物 P 明确处置；171 owner A 不替它作文学判断。
- 0079 总体、206 项文化范围及未完大包 A 不在本次闭合范围；v 候选本身尚缺 85 个 selected REND 行，不能纳入“已闭合”。
- v 的 `source-version-impact.json` 明列从 D758 到当前 B571 要重绑的三个段落：SU-000169-P0097、SU-000289-P0026、SU-000298-P0025。新组合须保留该版本影响，并按实际最终字节重算 package subject；旧 CE3B/388BE、v 的 7F4D/DCD8 或局部 NOM-000289 subject 均不预签最终值。现有明确 ID 范围未见 OWNER/TERM/REND/ENPR 冲突；若最终候选出现冲突，只报告受影响行，不擅自重号或改名。

## 现成命令与交接边界

没有安全的现成命令把上述旧全表候选、精确差分和 171 owner 载荷组合成**本 job 输出**的完整候选根：`assemble_projection.py` 将输出目录固定为自身 job 目录；退役 staging 脚本固定写 `root-m3-retired-consumption-candidate-20261007-am` 且因目录已存在会拒绝重跑。两者均未运行。标准 `python scripts/novel_pipeline.py m3-assemble --candidate-root <完整候选根>` 接收完整表候选，但会在校验后原子写正式表/收据路径；没有仅改变输出目录的安全 dry-run，本任务未调用。

因此本 job 只交本预检和锁清单，不复制/改造转换器，也不生成或验证一个拼接表。主任务后续须从以上冻结负载新建完整受控候选（包含全部正式 nomenclature、termbase、sources、manifest、coverage 与适用 receipts），重算最终 subjects/挂接，然后执行既有完整 M3 QA 与治理。当前不代表安装、PROJECT 接受、全量 M3 完成、M4/TP5、试译或翻译授权。