# 813→514 必要 M2 身份及表行投影：独立反审

2026-10-04。状态：冻结交审，建议限改采用；不是 accepted，不是正式收据或装配结果。

本次 C 的真实任务 UUID 为 `01a103ca-6735-7e72-b1a0-9ccd835daf72`，取自本 job 的 `stdout.jsonl` 首条 `thread.started.thread_id`。受审 P 为宿主声明的 `01a103bb-e58e-7281-95b3-d110661336b4`。第三裁交根主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`，不代其裁定或签名。本次为知悉上游锁稿的独立 C，不声称盲审。

建议接受“813 所指归入 514、813 退休、没有独立的当前夜无忧称形”的有限身份结论，但不能原样采用 P 的全部字段提议。须修正 813 的已解决源状态，补闭正式表遗漏的 DOS-004056，明确旧 candidate 的内容继承与当前接受有别，并把旧 owner 清理变成第三裁可明确决定的单项差分。下列修正足以交第三裁，不要求新人物史、外源研究、M1 重审或整份 514 重做。

## 受审锁与实际检查

所有相对路径均从 `./` 解析；本次访问日期均为 2026-10-04。

| 完整阅读的受审 P | SHA256 |
| --- | --- |
| `data/nomenclature/discovery/r1-20261004-yewuyou-identity.producer.md` | `56291C433E09CD1A26175539DB04ACFCCB0399C75644FA0A8CFDC6BF1FB71699` |
| `data/nomenclature/discovery/r1-20261004-yewuyou-identity.producer.json` | `4E8D7D29C283BF8D94E6F6B1AA62855D2317694456BDB22E044B38926B71983D` |

两份 P 已完整显示、阅读并复算字节锁。JSON 的 `input_locks` 全部 17 项逐文件复算相符；以下所称正式表、旧 candidate 和 schema，均指该精确清单中的版本。整文件核 hash 不等于整库文学重读。

| 实读上游（均在 `data/nomenclature/discovery/`） | SHA256／实读范围 |
| --- | --- |
| `r1-20260919-yewuyou-m1-repair.producer.md` | `8DADDCFABFE449F19261188B1CF0BDB59A172F2275CE951CE3C13E282330298A`；全文 |
| `r1-20260919-yewuyou-m1-repair.counter-review.md` | `E332C0E07A3433E7950685C205AEF59D13AFB4FB18FF746F34594046EA4EC6FF`；全文 |
| `r1-20260919-yewuyou-m1-repair.adjudication.md` | `3C1C4EF176F6CE28B328835498BE4F08D12949A5D3E56164613BA1B580C5A1CD`；全文 |
| `r1-20260919-night-and-two-lords-rework.adjudication.md` | `8F8B3DEBEB7D931B4AE68244F78832CE1C2CCBC0E9CCC2EA1B5629390F1C9C9A`；813、514 相关论证、组件裁定及共通边界 |
| `r1-20261004-bounded-exclusions.adjudication.md` | `80DF839E555D2A01B01CF68F47EF5AA9D3BAEB53135379A99B20A87A4D5AA519`；813 承接范围及接受边界 |
| `r1-20261004-bounded-exclusions.counter-review.md` | `CB43D47E864333A0632F14BFB0A37137EC070E022CCF1CB5624F1B5062CEC7DD`；链丙、813 行、具体缺口与正确改字窗口 |

实际逐行读取正式与旧 candidate 的 `items.tsv`、`forms.tsv`、`chinese-origins.tsv`、`name-analysis.tsv`、`dossiers.tsv` 中 813／514 的全部对应行。未读取这些行指向的整批旧 M3 文学档案，也不据表中的状态字样重审或恢复 M3。schema 只读与首锚、源状态、历史证据、owner、受控修复有关的规则。

为决定 source_status 和 owner 的具体处置，补读现存 issue 的一行、相应 scope links、四条 patch、两条 termbase entity 行及现行管线的相关验证／v2 分支。读取旧最终文学 ledger 的 813 行，确认它仍载“姓夜”的旧解释；在该旧退休 ledger 和旧事故清理文件中作 813／ENT-0348 定点检索，未命中，不宣称已找到可直接继承的 813 清理授权。不对其他条目作处置。

| 本 C 补核输入 | SHA256 |
| --- | --- |
| `build/zh-critical.txt` | `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00` |
| `build/manifests/paragraphs.jsonl` | `86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB` |
| `data/editorial/issues.tsv` | `228E3085D6F340F65FC3AF4F412FA18E9F32F57DBE2D62D8C6DBFED9806AB585` |
| `data/editorial/issue-scopes.tsv` | `6FEFD756E1158BBAE64D18A0A0DCCC6A5DCCDF76C8B6BA05E15E937AC9ED722C` |
| `data/editorial/patches.json` | `CCF4550029DC1DA158FC13C296035D728D94B4C7A119D321596EF99F6D19B5ED` |
| `data/termbase/entities.tsv` | `A8AF362868122E57ECC730BA86B153C88165E37DE2A2A4A71654E4B40CCE1E5B` |
| `scripts/novel_pipeline.py` | `13AE7CC18E87EC71032CD7EA63A1E88F2C40DBD7B07A9E0ACF5D77E116778B3E` |
| `data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl` | `E64BF1F2423844B1D038F3DC4167D4D2675EEDB7DC5A0E44C4478BA118DF1E98` |
| `data/nomenclature/discovery/m2-final-producer-retirement-literary-ledger.jsonl` | `69052F0C9793D992B0659C122CE825895B8AD613CDAD67D9F33832D46E3C9293` |
| `data/nomenclature/m2-seed-obligations.tsv` | `0E94F394990F73016A37874B207883A52E945E5C9762A0AA31B85DAA1964D0F8`；仅查本对条目／owner，无对应命中 |
| `data/governance/incidents/M2-ACCIDENTAL-PREWRITE-20260828.json` | `BDE455BFF0834BC5A4A02A3F49B35542063EEDD59D003AF677B8323C20650FDF`；仅作上述定点检索 |
| `data/governance/incidents/M2-ACCIDENTAL-PREWRITE-20260828-M1-CONTINUATION-20260831.json` | `15F01C1F259A60FE2E7A1312680F3153C6291163ED00712AFFC805662595705F`；仅作上述定点检索 |

本次新实读当前定本 **19 个唯一正文段**：409P43—49、425P25、899P35—45。相邻窗口分别用于核 P44 声源／P48 知名范围、回忆主体／“似乎”／神智模糊，均直接影响本次限制措辞。其余 424、447、448、449、452、655、1391 的旧证据只继承 M1 P/C/A 的判断，没有本次再读或新增覆盖。19 段 `zh_critical` 的逐段 SHA 均与 manifest 相符；源序 `[{paragraph_id,critical_sha256}]` 按 UTF-8、排序键、紧凑 JSON、无尾换行所得 SHA 为 `0E3B46CF483E7FC911A7B21D4F6E2D773DECCE8C5EDCA633C3AEB22AD3AE0DD9`。

## 身份、文字与历史的裁断建议

813→514 有充分的有限依据。早期 night-and-two-lords A 接受的是强同指源疑，明确未接受 alias／merge；后来的 M1 A 则已接受具体同指关系和四行七字修复目标。当前 D758 的 899P39／40／41／43 分别带 `PATCH-M1-R1-L56849/L56850/L56851/L56853`，名字首字已按 2／1／3／1 变为叶，其余回忆措辞仍在。四段当前 SHA 与 M1 A 接受的新行 SHA 逐一相符。旧稿“实施0”的历史不回写，当前实施也不能倒填成旧 N1 或 M3 接受。

因此，本轮可独立建议把原 813 对应的人归入现有 514，而不是用“文字相同”自动合人：同指推理来自已接受的开国领袖、司徒、仙遗族战争及赠地报恩的独特关系；改字实施使它得到当前源形支持。没有依据另立夜姓持有人、秘密真名／公开假名或当前夜字别称。bounded-exclusions A 留出的正是这个窄 M2 后继，不能把本轮结论倒署给它。

支持将退休行的 `zh_form` 改为“叶无忧”。当前通用锚验证仍检查退休行，899P39 已不证“夜无忧”；以旧字继续占当前表的 zh_form 会把历史见证和当前定本混用。夜字必须在不可变底本、旧 claim、旧 name、旧锁稿及退休说明中保存。813 的 899 首锚只保留原条目来源槽位和本次校字定位，不承担合并后人物的最早称名；活动 514 的首锚仍是 409P44，不移到 899，也不把 813 的首锚挪去冒作 514 的新发现。

必须随投影保留下列实质限制：409P44 是借王林身体发出的声音，不能据引文标签说成通常王林的亲历证词；409P48—49 的旁白定名另有证据地位。899 是雷吉回忆，“似乎”修饰其所记司徒南姓名，P44 的神智模糊既不证明夜字是有意失记，也不被校字消除。409P48“外人绝不会知道”与雷吉知名的张力仍在，不臆造双名制度解决它。425P25 保留为“一代朱雀叶无忧”的明确身份佐证，不据该句附带术法叙述接受全部功法、人物史或关系。历史错误成因及作者命名动机均未证。

## 可直接消费的 items 差分

以下“后继”须在本轮第三裁明确采用后，由主任务受控形成；不是要求改写任何已锁 P、旧 candidate 或本次正式表。

| 字段 | 813 当前正式及旧 candidate | 本 C 建议的 813 后继 | 514 处置 |
| --- | --- | --- | --- |
| `item_id` | `NOM-000813` | 原值；不删除、不回收 | `NOM-000514` 原值 |
| `zh_form` | 夜无忧 | **叶无忧** | 叶无忧不变 |
| `kind` | `person-name` | 原值 | `person-name` 不变 |
| `first_source_unit` | `SU-000899` | 原值，仅退休来源定位 | `SU-000409` 不变 |
| `context_anchor` | `SU-000899-P0039` | 原值，当前已证叶形 | `SU-000409-P0044` 不变 |
| `depth` | `C` | 原值，不重新定深度 | `C` 不变 |
| `cultural_density` | `low` | 原值 | `low` 不变 |
| `recurrence_scope` | `chapter` | 原值，随退休历史保留 | `cross-volume` 不变 |
| `mistranslation_risk` | `medium` | 原值，随退休历史保留 | `high` 不变 |
| `source_status` | `clean` | **resolved**，修正 P 的维持 clean | `clean` 不变 |
| `alignment_issue_ids` | 空 | **ISSUE-M1-R1-NTL3-813-M1** | 空，不因同指机械加 issue |
| `research_status` | `rendering-review` | **deprecated** | 本次不改其 `rendering-review`，不借本 C 晋升 M2/M3 状态 |
| `canonical_owner_id` | `ENT-0348` | **建议清为空；须 A 明定，见下文** | `ENT-0199` 不变，不重签该 owner 的有效 M3 接受 |
| `notes` | 两版正文不同 | 保留各版原文，追加下述退休／已解决说明；旧“姓夜”等不再作活动断言 | 保留正式行现有本地义及首锚说明；旧 candidate 扩展传记文字不由本 C 覆盖正式行 |

`source_status=resolved` 不是新增未决问题。现存 `ISSUE-M1-R1-NTL3-813-M1` 的 status 为 `approved`，四条 patch 均 approved 且当前 manifest 已应用；`issue-scopes.tsv` 有它与 `SU-000899` 的 `repair-applied` 关系。schema 允许 resolved 绑定真实 issue，现行验证接受 repair-applied／review-context。P 用“已经修复”推出 clean／空外键，遗漏了本行直接由已登记校字产生的来源责任；应把这条责任显式保留。不得恢复旧 source-question／空 issue，也不得因剩余知名范围张力重开姓名校字。514 原首锚未改字，本轮保持其 clean；同一问题的 review-context 链接不强制把所有上下文条目都改成 resolved。

建议给 813 原 notes 追加下列完整文字，旧说明保留但由此明确降为历史：

> 本轮 M2 后继：NOM-000813 退休并指向 NOM-000514，后者为活动身份。原行及旧证据中的“夜无忧”、姓夜分析与原首见说明均为校前历史，不是当前别名、异体或另一人物。ISSUE-M1-R1-NTL3-813-M1 已在 SU-000899-P0039/P0040/P0041/P0043 以 PATCH-M1-R1-L56849/L56850/L56851/L56853 实施七处夜→叶；本行 source_status=resolved。保留 SU-000899-P0039 作为退休来源定位，人物活动首锚仍为 NOM-000514 的 SU-000409-P0044。899 雷吉回忆及其知识限制不变，409 知名范围张力仍保留；本次不接受完整人物史、外源或英语命名。旧 ENT-0348 不得作为当前第二身份的证据。

813 退出的是活动对象集合，**不从既有输入分母删除**。现行 input-dispositions／PROJECT 应仍保留此输入及 813→514 的明确退出挂接，按实质身份变化纳入本次完整独立审裁范围；不能混进无需追加外查的未逐项复审池。

## claims、forms、name 的处置

| 表／记录 | 准确现状 | 建议后继 |
| --- | --- | --- |
| 正式 `ZHOR-003605`（813） | `supported`，P39 校前夜形引文 | `superseded`；只作生命周期与 notes 补记 |
| 旧 candidate `ZHOR-007079`（813） | `supported`；正式表无此行 | 若后继承接该候选历史，转 `superseded`，不能当正式已有行或当前证据 |
| `ZHOR-000922`、`ZHOR-001719`（813） | 两版均 `superseded` | 原样保留 |
| 旧 candidate `ZHOR-003605`（813） | 已 `superseded` | 原样保留，不再替换引文 |
| 正式 `ZHOR-002994`（514） | `supported`；P44 为 locator，claim_text 引 P25 | 保留现有有据本地义、归属和这两种证据角色；不由本 C 验收旧 receipt 链 |
| 旧 candidate `ZHOR-006545`（514） | `supported`；正式表无此行 | 仅继承同样内容，不据旧 candidate 状态或指针取得当前接受 |
| 旧 candidate `ZHOR-002994`、两版 `ZHOR-000604`（514） | `superseded` | 原样保留，不复活以替代后继链 |
| 813／514 的 `forms.tsv` | 正式和旧 candidate 均 0 行 | 保持 0 行；不新建夜形 alias-surface、orthographic-variant 或其他当前形式 |
| 813 的 `NAME-000157`、`NAME-000353`；514 的 `NAME-000081` | 两版均 `superseded` | 全部原样保留；不将旧姓夜、旧外语字段或策略转成当前结构／命名批准 |

对于本次由 supported 转 superseded 的夜形 claim，必须保存 ID、item_id、claim_type、lineage、claim_text、source_id、locator、**`evidence_excerpt_or_fact`**、accessed_at 和 evidence_receipt_id。后者是实际表的引文列名，不能把 P 的概括性 `captured_excerpt` 当成正式新增列。notes 可追加：“本行仅保留校前 critical 的夜形历史；已实施 M1 修复后不再证明当前 D758 称形或活动别名，813 的身份后继归 514。”不把历史引文改成叶，不倒改访问日或 receipt。

514 的本地义可继承，不等于其旧证据链当前有效。若正式装配须为所继承的中文内容建立当前证据后继，应另保留旧行、使用真正承担后继的现行链；本 C 不分配 ID、不把旧任务改签为读过未来包装，也不要求重做整个 514 研究。

## dossier 差分：正式表与旧 candidate 必须分开

P 正确识别 DOS-001570／002596 已 superseded，但漏列正式表仍标 accepted 的 DOS-004056；“DOS-004056 已 superseded”只对旧 candidate 成立。两版均未构成本轮身份投影的接受。

| 对象 | 正式表 | 旧 candidate | 本 C 建议 |
| --- | --- | --- | --- |
| 813 `DOS-000812`、`DOS-001570`（M2） | `superseded` | 同 | 保留全部历史 |
| 813 `DOS-002596`（M3） | `superseded` | 同 | 保留；M1 结案不复活 M3 |
| 813 `DOS-004056`（M2） | **accepted** | `superseded` | **正式后继必须 accepted→superseded**；候选历史已闭状态保持 |
| 813 `DOS-007322`（M2） | 无该行 | **accepted** | 若后继携带该候选历史，accepted→superseded；不得当 deprecated 813 的活动 dossier |
| 514 `DOS-000513`（M2）、`DOS-002297`（M3） | `superseded` | 同 | 保留 |
| 514 `DOS-003819`（M2） | **accepted** | `superseded` | 正式旧标签不证明当前接受；以现行链形成替代接受时须闭旧行，不能直接照旧签收 |
| 514 `DOS-007105`（M2） | 无该行 | **accepted** | 撤销 P 中可理解为“当前活动 accepted dossier 照留”的提议；旧 candidate 原件冻结，内容可继承。若将该行携入当前后继，置为历史 superseded，并由现行链承担当前接受 |

所有上述 lifecycle 只改必要 status 和追加 notes；保留原 dossier_path、批次、ID 和三条 receipt 指针。813 关闭说明应明确“身份退休，旧链不再承担活动 813，内容历史保留”；514 的说明应明确“旧 candidate／旧 subject 的接受标签不作为当前 D758 及本次身份后继的接受证据”。本次没有查完整 receipt registry，也不指挥拆改旧批的某一个签名：装配涉及失效链时按现有合同整链处置，原身份、时间和输出锁均不动。该规则不把其他条目的旧结论连带宣布为错误。

## owner 的明确单项建议及当前路线

本次读到实体表 ENT-0199、ENT-0348 都残留旧 `approved` 标签，分别写叶／夜、关联 514／813；这与旧 M3 dossier 已 superseded、当前 M3 blocked 不能混为有效命名接受。清掉条目指针也不等于删除或重新批准实体表中的历史对象。

建议第三裁对这一确切后继差分单独明定：

> `items[NOM-000813].canonical_owner_id: ENT-0348 → 空字符串`。理由仅为本次 813 退休且无独立当前夜形，避免旧 M3 指针继续被消费成活动第二身份。`items[NOM-000514].canonical_owner_id` 保持 `ENT-0199`。不将 813 改指 ENT-0199，不分配新 owner，不删除或改写 ENT-0348 实体历史及旧 M3 工件。

这是本 C 将 P 的条件性建议具体化后交 A 的决定项，**不是声称旧清理名单已经涵盖 813，也不是本 C 的执行授权**。所读旧退休 ledger／事故文件没有该项，不能借旧事故清单填补授权。当前 `m2-repair-assemble` 对 v2 进入 `_assemble_m2_external_repair`，并明确拒绝把旧 `accidental_prewrite_recovery_manifest` 当作 v2 权限来源；旧 v1 的 owner-clear 分类器不能被误称为当前 813 已获许可。

根主任务应以本次锁定 P、C 及其第三裁的明确单项处置，将该清空与身份退出一起绑定到现行 v2 的受控装配／PROJECT 证据。若 A 不接受此单项清理，须明记不采并限定保留指针仅属 deprecated 历史，不能报告 ENT-0348 已清理或允许它参与 active 身份／M3 完成度；不得无授权重定向来消除冲突。本 C 未运行或放行正式装配，未修改 pipeline 或 owner 表。

## 交第三裁的范围

建议 A 采用身份退休、当前叶形、无夜字别形及 514 首锚／本地义保留；同时明确采用本 C 的 resolved＋真实 issue、DOS-004056 正式闭链遗漏修正、514 旧 dossier 不冒充当前接受、回忆及知识张力限制，并对精确 owner 清空单独给出 disposition。差分采用后，未冲突 P 内容可继续使用；原 P 两份锁稿不回写。

本件只交一份中文 C。无网页检索、外部来源、新英语候选、派生任务、正式 ID 分配或正式写入。底本、patch、receipt、gate、其他稿件和宿主维护文件均未修改。哈希和字段核验只证明所审版本及投影事实，不证明整个 M2 通过；本稿冻结后等待第三任务裁定。
