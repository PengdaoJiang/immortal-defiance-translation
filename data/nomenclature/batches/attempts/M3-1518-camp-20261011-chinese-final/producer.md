# 1518P10 阵营称名冲突：限定中文 P

2026-10-07。Producer task ID：**01a1169f-da04-7db3-885f-ad43b617566f**，唯一身份来源为本 job 的 stdout.jsonl 首条 thread.started 记录。本稿只作该处中文内证生产；不签 C、A、accepted 或 M3 通过。当前正式中文仍为既有版本。

## 受审范围与绑定

本次针对 M3-places-20261007-local-issues/adjudication.md 指出的单一冲突。直接争议输入为：

- P 01a1166a-4659-7120-8321-cb54a2c61412，handoff-locks SHA-256：4FA66BADF9CF4283B42ECF680EECFFBF8ABE8D2649E3F3C8CE49A1356886358D。
- C 01a11680-b490-7ff2-9863-daed76149243，handoff-locks SHA-256：E4C936DA0DD7C234CECBC3135637B854F0384EB6F1D723887E106C102E558869。
- 旧范围裁定：data/nomenclature/batches/attempts/M3-places-20261007-local-issues/adjudication.md，SHA-256：92D97FC28B840D817DFB9DDA507478D7A647C5A5D97AC8548C4DD5ACA75EC440。

我读取了指定 P/C 的锁定交接及其1518争议段，不以其中英语候选反推中文字。决定依据是不可变底本及其中文前后段。

读取时核定的绑定：

- 仙逆.txt immutable baseline：SHA-256 0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3。
- build/zh-critical.txt：SHA-256 B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0。
- build/manifests/paragraphs.jsonl：SHA-256 4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD。
- data/editorial/m2-chinese-nomenclature-snapshot.json：SHA-256 D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA。
- 中文 projection：SHA-256 F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C；该值由两份直接输入锁定声明，本次未独立重算 projection。

此处的“1518P10”是稳定段 ID SU-001518-P0010，不按显示章号猜测。底本在物理行93491的实际章题为“第1528章 召河女修”。另一个显示为“第1518章”的标题不属于本段，本稿不改章题或章序。

## 中文内证与决定

目标锚为 immutable 仙逆.txt 物理行93501，稳定段 SU-001518-P0010：

> 　　在这一刻，他们不是召河修士，不是罗天修士，他们只有一个名字，那就是界外之修！

前文SU-001517-P0048–P0053（底本行93483–93488）写王林面对界外入侵修士、罗天援军与召河援军接连到来。目标段前，SU-001518-P0001–P0007（行93492–93498）集中写召河援军及其领头人物；P0008–P0009（行93499–93500）转写罗天援军、各家族修士万众一心及鲁夫子。P0010的“他们”承接这两支来援力量。“只有一个名字”是叙述者给出的共同阵营称名，不是共同目标的转述，也不是群众齐声喊出的口号；文字没有引语或喊号动作。

最强的保字读法，是把“界外”临时解释为“云海以外”：召河和罗天对云海而言都是外来援军，因此保留“界外之修”。但本段及紧邻文字没有给出这种局部地理尺度切换。“界外”在紧邻前段SU-001517-P0048已与“入侵修士”连用；SU-001518-P0011随即把罗天、召河两方称为援修，并说明他们使云海守方更振；P0012以“反观”转入“界外入侵之修”，P0013又称“这些界外之修”并写其抵抗崩溃。后续P0015–P0023继续写召河、罗天人物投入守方战局并攻击界外修士。若保留外字，就会让同一叙述中的来援守方与被“反观”指出的侵略方同名；要使其成立，必须额外假设文本没有提示的观察尺度切换。

故决定只校此锚“外”为“内”：召河与罗天援军在此刻的共同称名为“界内之修”。这保住“不是召河修士，不是罗天修士”之后的名字高潮，也维持援军—云海守方—界外入侵者的敌我关系。这里的共同名字只限当前援军汇合语境，不新造永久组织，不把“同名”削成目标一致，也不扩写成所有界内人士都在场。P0011–P0013的叙述声源、援军与守方关系、反观对照及对界外入侵者的披露均应保留。

这是一个影响阵营名字意义的具体局部冲突，支持单字窄修；不改其他“界内／界外”用例、不改1537P30、不重开369地名或M1全量，不借邻文改写P10其余字句。

## 精确补丁载荷与限制

单独候选载荷见 patch-candidate.json。该候选以完整immutable底本哈希和完整原锚定位，目标片段“界外之修”仅一处变为“界内之修”。当前patch ledger没有本行、目标片段或候选ID的既有冲突，但对应新 issue ID 尚未登记在正式 issues.tsv；本 job 不写该表。只有独立中文 C、适格 A 明确裁定并由主任务受控安装时，才可登记 issue 与 patch、生成新 critical text，再对新字节重新绑定。当前载荷不是已批准 patch，也不预签未来版本。

## 有限只读 QA

- 重新计算了 immutable baseline、critical text、段清单、M2快照及patches.json的SHA-256；baseline、B571 critical、段清单4D6960、D82B快照均与本次读取版本吻合。F0CA projection仅按两份上游输入锁核对声明值。
- 目标段在段清单中为 SU-001518-P0010，critical文本与底本锚一致，当前段记录 patch_ids 为空。底本原锚位于物理行93501；以稳定段ID读取critical文本，没有把应用过行增删的critical物理行号误当底本行号。
- 当前 patches.json 的 baseline_sha256 与完整 immutable hash 相同。只读查得 source_line 93501、原字串“界外之修”、拟用候选ID均无既有冲突；所有现存 replace_global 的 expected 均不与完整原锚重叠；锚内旧片段恰一处。
- 未改底本、正式patch/issue表、critical text、快照、projection、handoff旧锁或收据；未运行生成或改写流程。

本稿与载荷冻结为限定中文P，交真实独立中文C及适格A审理。其余M3不在本稿范围。
