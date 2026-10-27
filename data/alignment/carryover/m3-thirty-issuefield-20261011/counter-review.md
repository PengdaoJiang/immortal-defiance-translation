# M1-V08-20 issue_ids 表示后继独立中文反审

2026-10-11。实际 C：`01a129ea-43a3-7b31-b685-e912d494e109`，取本 job `stdout.jsonl` 首条 `thread.started.thread_id`；直接 P：`01a129e0-09df-7372-bcd4-245b735bda10`，已核其首事件。两任务互异，采用 full-context。本 C 支持准确新表示及本批未变部分的继承，未发现需返修项；SU-001103 继续建议 **unresolvable**。这是 counter-reviewer/completed，不是 A 的 accepted，也不代表正式安装。

受审工件是 P job `build/cli-construction/m1-one-batch-issuefield-successor-20261011-eh/job-01` 内的 `data/alignment/batches/M1-V08-20.m3-thirty-issuefield-20261011.production.json`，SHA-256 `50ADB6AC2479FC15C3FDA7A98F806983476A0E6CB0AE84B12DF86CF9B34EB72E`。已完整读其 12 条记录、producer.md、freeze-confirmation、exact-old-new、inheritance、preserved-relations，以及实际原批 P/C/A 的有限依赖。P 确认冻结的是这份准确 JSON；其 output-locks `B23CC2C0296B895608412573C16AD32746F49C5969E66C8B91F6E5695564573E` 与全部24项输出相符。

## 唯一变化及独立意见

SU-001103.issue_ids 从 `ISSUE-TITLE-0001;ISSUE-M3-PERSONS-ZH-20261007-BT-06;ISSUE-M3-PERSONS-ZH-20261007-BT-07` 收窄为 `ISSUE-TITLE-0001`。这只改变未决行的字段表示。原标准 validator 对 unresolvable 行要求每个所列问题既有 unresolved-source-condition 关系，又处于 detected/accepted/open 状态，并反向禁止遗漏关联的活动未决问题。当前三项实际关系为：

| 问题 | 实际状态／关系 | 本 C 意见 |
|---|---|---|
| ISSUE-TITLE-0001 | detected／unresolved-source-condition | 本地第1117章题头仍无题，继续列入 issue_ids，保持 unresolvable。没有新见证，不造题、不改编号、章界或正文。 |
| BT-06 | approved／repair-applied | 从未决字段移出正确。完整 issue、patch、修补关系、notes 和原 P/C/A 仍在，不能理解为撤销校字。 |
| BT-07 | approved／repair-applied | 同意移出未决字段；不能为通过检查改成未决状态，也不能删掉修补追溯。 |

我将 preserved-relations 的三条 issue、三条关系、两条完整 patch 和两条完整 lineage 同实际 DX 候选四表及归档 lineage 逐记录核同，而非仅凭 P 的保留声明。两处修改仍准确为：P0001／底本68937只“霖→霜”，改后是青霜的莫名痛楚、主动压下与不再看周佚，未添记忆机制；P0026／底本68962只首个发令者“青霜→青霖”，名单中的第二个青霜保持。首处的0起码点11、后处的码点14各只一字，整行其余文字相同。两项直接源修 P/C/A 的身份与准确文件锁完整保留；本 C 判断的是此次表示及其准确继承，不重新生产或重裁这两项校字。

## 本批12项完整继承意见

下表逐项对应新 P，不把对一个字段的支持冒充全批新全文阅读。每条完整源 hash、旧新 scope subject、逐字段结果在 verification.counter.json；标准 counter-review.json 也逐项绑定新 scope subject。

| scope | 本 C 建议 | 核读后的理由 |
|---|---|---|
| SU-001103 | unresolvable | 只收窄 issue_ids；notes、源 hash、状态和两处窄修全部保留，无题仍未解。新 scope subject 是 DA2DB991…；原两项校字意见按 DX→EB→EE 及更早直接源修链继承。 |
| SU-001104 | approved | 完整记录不变；PATCH-GLOBAL-0001 说明保留。DX 阶段原是邻接输入变化，本次连邻接 manifest 也不变，不能再宣称新改正文或新全文审读。 |
| SU-001105 | approved | 完整记录不变，保 PATCH-GLOBAL-0001 及原接受责任。 |
| SU-001106 | approved | 完整记录不变，保 PATCH-GLOBAL-0101 及原接受责任。 |
| SU-001107 | approved | 完整记录及无活动未决问题的原判断不变；旧 Full alignment reading 仍归原任务。 |
| SU-001108 | approved | 完整记录不变，保 PATCH-GLOBAL-0100 及原接受责任。 |
| SU-001109 | approved | 完整记录及原无活动未决结论不变，继承原阅读责任。 |
| SU-001110 | approved | 完整记录及原无活动未决结论不变，继承原阅读责任。 |
| SU-001111 | approved | 完整记录不变；PATCH-GLOBAL-0001 与 Preserved variants TYPO-CAND-0005 两项 notes 都保留，未把保留异文改作校正。 |
| SU-001112 | approved | 完整记录及原无活动未决结论不变，继承原阅读责任。 |
| SU-001113 | approved | 完整记录及原无活动未决结论不变，继承原阅读责任。 |
| SU-001114 | approved | 完整记录不变，保 PATCH-NUM-0006 及原接受责任；本次不改题号。 |

新批 subject 为 `E719EA6E67EB4AD53B3F414D7A8FD8403709FCD0D406142715BDABD5C2045FC7`，SU-001103 新 scope subject 为 `DA2DB99156BABD4EC13053265EDD09454E5E7FC0A41F15B3736B63E3F55FFFEE`。标准 manifest 仍 `data/alignment/carryover/m3-thirty-20261011/manifests/M1-V08-20.candidate.json`，SHA-256 `C345A5178F6D0A80ACEFC6F841F7C1C86D6E2470300672A38CFEF37D19DB0EE7`。我调用未改标准函数复算两版 scope/batch subject 和完整本批 manifest，全部相符；其余11条 scope-record 的原始文本字节也相同。没有用工作输入清单代替标准 manifest。

原批链为 DX `01a129a8-9256-7811-967e-c3102c924add` → EB `01a129bc-51d6-7152-88eb-afe2c47d9e57` → EE `01a129cd-cb95-7b72-9d4e-39f8ebed86ad`。本批原 P/C/A 全件已读，共同 A `F0EDEA9AF128656B7980A9217FF680BDCFA6B6B24671DBFDAA964AEDDEE08C7B` 全文已读。原1098/2098/3098候选收据与实际归档工件、对应job字节及首事件一致。原 C2098仍只反审原P1098；本 C4002只反审新P4001，不分叉旧链。更早2026-10-06本批链及其全文责任按准确映射继承，不改署旧 Read、日期或文学责任，其余181批不重签。

DX完整四表及生成读本保原锁：patches `EDEE72D5AE94D31E4DEF6242BD83AC677088E9AA59F22135D3B976ED4B653586`，critical `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`。原182份候选批manifest仅做保护性核锁，DX生成manifest也按原输出锁核同；不是182批文学重审。本案以四表、原批链及实际有限差分保全其它未决；59条原 unresolved-source-condition 关系逐记录相同。原57个未决终态的文学判断继续沿已裁链继承，没有逐项重开研究，也不借字段修复宣告无讹。

## QA 限度与交付

标准脚本锁保持 `B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`。本人独立调用原函数，使用 P 已冻结两文件验证镜像作为只读寻址，并只读其单行 before/after 临时表；没有执行 P 的任何写入器。两份完整 validator 结果与 P 原报告逐对象相等：before 共5错，其中4条为两个人名问题各自的关系／状态错误；after 仅留同一 batch-atomic 不完整错误。两边 valid 和 complete_for_translation 均为 false。其余11项没有放入这个单行探针，因此这个结果只证明字段问题消除，不证明全批或完整M1通过。

初次错误路径记录 initial-attempt.json 原样保留：before3789、after3785，含3784条寻址问题及同一批次不完整问题。该初次记录是摘要与错误样本，不能冒称本 C 阅读或恢复了3784条原始逐条日志。本 C 核其锁与如实披露，并实际复现修正寻址后的完整报告；没有筛掉错误伪称通过。根 dry-run-failure.md 的四条实质失败也仍保史。

本 C 的 JSON 与仅一行本人候选收据 `RCP-20261011-4002` 对应；review_of 为4001，input严格为新 P JSON hash，status=completed。P/C联合收据验证中的P行只作原字节输入复用，未重新发行P；没有4003、A身份或A工件。完整 M1接受及正式装配未运行，A仍须读取锁定有效 P/C 并独立裁定，根唯一正式合并。正式 critical/patches/M2 仍是 B571／7A44／D82B。本job只写自己的反审、核验、候选收据及锁；冻结即停，不进入M4/TP5、试译、全文翻译或外发。
