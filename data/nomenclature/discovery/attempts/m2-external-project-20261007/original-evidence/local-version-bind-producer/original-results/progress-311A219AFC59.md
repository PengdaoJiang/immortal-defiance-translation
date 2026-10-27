# 阅读记录与已完成判断

本job生产者身份只取自宿主 stdout.jsonl 第1行 `thread.started.thread_id=01a11408-846e-70b1-9e08-ac3888f8768a`。

## 已读并判断

- `SU-000145-P0047`：八极魔君第一人称自称；作为 FORM-000201 首锚。
- `SU-000151-P0006`：明示“八极魔君端木极”；保留作同位证据。
- `SU-000136-P0032`：第一人称称“我黑衣魔君”；新增 FORM-000552，归 NOM-001836。
- `SU-000136-P0037`：黑衣魔君与上官墨同现，作该称号与人物的局部连接证据。
- `SU-000289-P0026`：完整段落在当前 critical 已为“从化神中期”；确认后仅更新 ZHOR-006643 的同段引用及 NOM-000604 的段落锁。

限定：不建立“上官老魔”稳定形式；不读、引用或选择英语候选。

## 继承范围与未读位置

3765输入、2118组的既有有效去向和独立审裁按旧锁定链继承；没有重做TP、旧N0或旧负向全面复核。1458个未逐项重审排除仍保持原边界。未读全体 M2 输入、外部来源或全书；没有待本P续读的本地锚点。后续 C 应按本次锁定候选及完整 subject 独立检查实际差分，并保留上述继承限度。

## 第二步：定本与继承链重绑

- ZHOR-006643 仅将两个被引用文本中的“从化身中期”改为当前定本的“从化神中期”；其 claim_type、lineage、source_id、locator、状态、日期、证据收据与其余限制不动。
- M2-SCREEN-F388-0203 保留 item:NOM-000604、selected ZHOR-007524 和全部既有判断，仅把 SU-000289-P0026 local_anchor 及其成员投影锁更新至当前段 hash。
- TP migration 从 AF047… 到 B571…，保留原4项证据并附当前三字影响批次的真实M1 P/C/A收据锁及正式安装凭证。
- 精确 stale 前件绑定 history/135F…；不使用 104BB… 或 E32D…替代。
- 候选完整registry仅把旧M2 PROJECT三行 status/notes 置 stale；其余历史收据不变。本候选不含新C/A收据。

## 标准契约要求的整体文件锁更新

第一次 `validate_nomenclature` 只读调用显示，dispositions 中443项既有证据将整个 `build/zh-critical.txt` 锁在旧 D758。按 `_m2_locked_reference` 的现行规则，文件本身现为 B571，这443项必须刷新全文件 SHA；该操作没有改变组文字、成员、外部结论、处置或任何新增 local_anchor。candidate manifest 的 screening_evidence.sha256 同步更新。

管线接续检查发现同443组的 `build/manifests/paragraphs.jsonl` 整文件引用仍锁旧哈希8657…；同步更新到安装结果所锁4D696…，只改sha字段，未增加local_anchor或改组判断。

现行schema另要求13条被选TP supported claim在确切PROJECT P完成后挂P receipt。已在候选表仅填 `ZHOR-019252–019263` 与 `ZHOR-019266` 的 `evidence_receipt_id=RCP-20261007-4001`；claim正文、状态和来源不变。此P receipt仍是本job候选，正式路径需主任务归档后才可通过registry输出文件核验。106项中文称名review receipt留空待真实C，不造C/A。

## 最终生产步：锁定完整候选并交接（2026-10-07T02:31:37Z）

- 输入manifest：`data/nomenclature/discovery/m2-local-version-bind-20261007.inputs.json`，SHA `3A0331BDB5082DA93D6B8B43A0847583453C840D0744B81ABCDD944DB3D26128`；锁当前critical、段落manifest、schema/pipeline、旧M2真实PROJECT链、M1三字安装链、0078指定中文判断及两个已点名修复输入。
- PROJECT P：真实task `01a11408-846e-70b1-9e08-ac3888f8768a`；`producer.json` SHA `0B6C7FE4DFB8ABF63FC4791704AA97A6020D245E914058D5A48F162CC124CFAB`，`producer.md` SHA `C0CAF4858BBA21005925CEBEBA593B34A2940E12104FAF6B18931C1580C5C9C9`。subject `4A1F772882D4D5C5844B26DF26FD3839AB34AD23051476BD87528C8D11EB297B`，projection `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`，screening `83ACC5C2193ED3A6F25DF305BA013CA8EBEB9FEBE67AAF61BA3EF12B07CC53D4`。
- 候选P收据 `RCP-20261007-4001` 已指向正式拟归档路径，hash `0B6C7FE4DFB8ABF63FC4791704AA97A6020D245E914058D5A48F162CC124CFAB`；候选完整task registry加入P行，hash `82426094CB0AA4A5C19EB67747F55C265AC7D45F7D5E0018AFCF2B3553957302`。C/A仅保留 `RCP-20261007-4002` / `RCP-20261007-4003` 号码，不造任务身份、文件或收据。
- 最终候选表、研究源、输入锁和差分SHA均冻结在 `build/handoff-locks.json`。旧M2三行的候选生命周期只改 status/notes；其他历史行在追加新P前逐字段与正式registry比对一致。
- 标准只读检查原报告先于13个P receipt字段更新：screening valid/complete；当时报119项错误=13个缺P receipt＋106个缺真实姓名C review receipt。13项现已绑P候选，106项仍待真实C。无真实C/A，未运行正式接受QA或 `m2-repair-assemble --dry-run`；不伪称通过或接受。
