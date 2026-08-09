# M1 全文内部取证：独立裁定 v1

- task_id: `/root/m1_forensics_adjud`
- role: `adjudicator`
- stage: `M1`
- disposition: `accepted-with-changes`
- immutable_baseline: `仙逆.txt`
- baseline_sha256: `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`
- examined_critical_sha256: `DB8287B5156B6D3331DC56A1B143720CE627B268716B651BFA5976C2F0C9EC04`
- examined_paragraph_manifest_sha256: `7627D59E7ACCF32BDE5A41C5BA3CA7A453BD014A8C5D88FF56FBA5FE6A67C224`
- producer_sha256: `5D864F86552910176A0AE78507961ACB61B8CA8B002D016DDD77EF73B4F4572B`
- counter_review_sha256: `38213D6FA7C26C1B74FBF500F9F75982CC3ED0B54EA7BBACC267E6201D0E0257`
- candidate_resolution_sha256: `0256442C152D1477B1E0CDDD137DE6E7C0AF6DC8D00D07F25A9F058BEF36669B`
- evidence_boundary: 只使用不可变底本、上述本地 critical／paragraph 快照及全书内部平行证据；未使用外部中文版本、平台目录或英译。

## 1. 裁定口径

`accepted` 只表示精确字面恢复由局部结构、最小讹变路径和本书内部平行式共同锁定；“更常见”“更规范”或“读起来更顺”均不足以批准补丁。`rejected-preserve` 表示现形本身可成立或修复主张没有证明错误。`unresolvable` 表示可疑／损坏成立，但 exact replacement 仍有两个以上实质竞争解；critical 保留 diplomatic 字面并登记或复用 issue。

下文以反审文件第 2 节的逐项表作为精确锚点与 expected/replacement 基表；其 SHA-256 已锁定在页首。未偏离反审的接受项不重复长论证。凡本裁定改写反审结论者，以下逐项给出最终 exact 载荷，且本文件优先。

## 2. F001–F093 最终 disposition

### 2.1 无变更接受组

以下 ID 按反审表列出的 exact 锚点与载荷 `accepted`：

`F003–F008`、`F010–F012`、`F015–F019`、`F021–F026`、`F029`、`F032–F035`、`F038–F039`、`F041–F049`、`F051`、`F053–F058`、`F060–F065`、`F067–F081`、`F083–F092`。

其中必须遵守以下实施限定：

- F074、F078、F092 分别只承认既有 `PATCH-M1-CAND-0034`、`PATCH-M1-CAND-0026`、`PATCH-M1-CAND-0007`，不得重复建补丁。
- F077 与既有同行补丁不相交，只改 `抬头右手→抬起右手`。
- F083 接受 `额头弭除汗水→额头泌出汗水`：本书有 24 个精确“额头泌出汗水”用例及大量同构扩展；两个错字分别与 `泌／出` 同音，证据不是单纯流畅度。
- F085 接受且只改量词 `一幢凡事→一桩凡事`；`桩／幢`同音、`桩`可量事项，后文“凡事”不得顺手改成“凡尘／尘缘”。
- F088 的唯一载荷是 L124570 `整个原始上上所有→整个原始山上所有`；紧邻 L124569 已明写“原始山上”，不得采用生产档案错误的“原始阵上”。

### 2.2 分锚接受

| ID | exact 锚点 | 最终 disposition | implementation-ready 载荷 |
|---|---|---|---|
| F013-a | L6480 / SU-000134-P0039 | accepted | `来自灵魂的颤涑→来自灵魂的颤抖` |
| F013-b | L26424 / SU-000409-P0027 | accepted | `令他颤涑的气息→令他颤抖的气息` |
| F031-a | L7846 / SU-000157-P0065 | accepted | `似得→似的`，仅此锚点 |
| F031-b | L13328 / SU-000219-P0090 | accepted | `似得→似的`，仅此锚点 |
| F031-c | L14651 / SU-000236-P0069 | accepted | `似得→似的`，仅此锚点 |
| F031-d | L36860 / SU-000570-P0020 | accepted | `似得→似的`，仅此锚点 |

F013 不得建立 occurrence=3 的全局 `颤涑→颤栗`。尤其 L6480 的 `来自灵魂的颤涑`，本书另有至少八个 `来自灵魂的颤抖` 精确平行；生产与反审所称只能恢复为“颤栗”不成立。

### 2.3 rejected-preserve

| ID / 锚点 | 最终结论 | 理由／动作 |
|---|---|---|
| F009 / L3887 | rejected-preserve | `未冕之王`可直读为“尚未加冕之王”；熟语偏好不能证明必须改为“无冕之王”。 |
| F020 / 三锚 | rejected-preserve | `徒然`是全书反复出现的作者性突发用法；不以局部补丁现代化。 |
| F028 / L8866 | rejected-preserve | `准备第三关的人选后`本身是“准备……之后”的完整结构，不缺“好／了”。 |
| F030 / 两锚 | rejected-preserve | 两处 `韬光隐晦`语义完整；不得以熟语规范化代替取证。 |
| F031 / L4790、L26314、L39600、L74418 | rejected-preserve | 均是合法动词 `似得到／似得到了`；禁止命中。 |
| F037 / L32884、L32888 | rejected-preserve | 同一场景两次 `濡慕`稳定复现，现形可成立。 |
| F040 / L35810 | rejected-preserve | `内杠`可透明表达内部冲突，不以“内讧”归一。 |
| F093 / L20340 | rejected-preserve + withdraw | `一副奇异的景象`可成立；L7312 的“一幅”只是竞争用法。撤回 `PATCH-M1-CAND-0030`，恢复 baseline 字面，并把候选状态改为 preserve；不得新建反向补丁掩盖撤回。 |

### 2.4 unresolvable

| ID / exact 锚点 | 保留字面 | 未被排除的竞争恢复 |
|---|---|---|
| F001 / L264 | `人头怂恿` | `人头攒动`与`人头涌动`均闭合人群描写；本书无同句平行排他。 |
| F002 / L394 | `旁位的石块` | `旁边／旁侧／旁的一块`等空间结构均成立。 |
| F013-c / L4966 | `颤涑感` | `颤抖感`与`颤栗感`均成立；另两锚的“颤抖”平行不能越权覆盖此名词槽。 |
| F014 / L89687、L89697 | `颤憟` | `颤抖`与`颤栗`均符合恐惧场景；同场 L89695 直接使用“颤抖”，反证“颤栗”唯一。 |
| F027 / L9060 | `不会对法展开攻击` | 受事可恢复为`他／其`；语义指称唯一不等于字面唯一。 |
| F036 / L28088 | `笼罩再来` | `笼罩起来`与`笼罩在内`均成立。 |
| F037 / L45726 | `襦慕` | `孺慕／濡慕`均有本书内部根据。 |
| F050 / L57882 | `向前前方` | 删除一“前”成`向前方`，或改为`向着前方`，均可闭合。 |
| F052 / L60473 | `之前前所未闻` | `前所未闻`与`之前所未闻`均可；频次不能排他。 |
| F059 / L67291、L87119 | `一出出` | `一处处／一株株`，第二处另有`一丛丛`等；不得成组盲改“一处处”。 |
| F066 / L80787 | `俄寒冷的大地` | 删除`俄`、改`那／这`均成立；所谓“前两次那……”并不存在。 |
| F082 / L114939、L120613 | `走出中` | `走动中／行走中／走出时（后）`不能逐锚排他。 |

## 3. 其余补丁候选

- 十二处 `凝行→凝形`全部 `accepted`，可使用反审第 3 节列出的十二个 exact 锚点并以 `expected_occurrences=12` 保护。
- P001、P002、P003、W001 `accepted`，载荷沿用反审第 4 节。
- L6164 单破折号 `要求—黄泉`为 `rejected-preserve`。
- S001–S003 仅作**临时 accepted 倾向**：S001 可独立，S002+S003 必须原子成对；在 structure counter-report 与独立结构裁定完成前，不进入本裁定的可执行净表，也不授权修改数据。

## 4. U 项、候选账本与重复组

### 4.1 U001–U014

| ID | 最终 disposition | 动作 |
|---|---|---|
| U001、U002、U006、U007、U009、U010、U013 | unresolvable | 保留字面并建立或复用反审所指 issue。 |
| U003、U004、U005、U008、U011、U012 | rejected-preserve | 保留现形；分别是双解、实写动作、层递、拈连或作者性构词。 |
| U014-a / L90614 | accepted | 由 L90541、L90616、L90631 同一对象复现锁定：`东临星上外那几个是小星内→东临星外那几十个小星上`。反审遗留的句末“内”也必须改为“上”。 |
| U014-b / L90614 | unresolvable | `轰隆隆之之卷在了东临星的禁制之上`保留；`轰隆隆之中撞在了／之中卷在了／地卷在了`等不能排他。 |

L121700 `罢劾古皇`另列 `unresolvable`：`罢免／弹劾／罢黜`及作者性压合均可能，暂不修字。

### 4.2 `typo-candidates.tsv` 最终映射

- accepted-existing：`TYPO-CAND-0007`、`0026`、`0034`；维持各自既有补丁，不重复创建。
- rejected-preserve：`TYPO-CAND-0002`、`0003`、`0004`、`0005`、`0006`、`0015`、`0019`、`0020`、`0023`、`0025`、`0033`、`0035`。
- unresolvable：`TYPO-CAND-0021`、`0022`、`0024`、`0031`。
- rejected-withdraw：`TYPO-CAND-0030`；撤回 `PATCH-M1-CAND-0030`并恢复`一副奇异的景象`。
- `KNOWN-SENTENCE-GO` 与 `KNOWN-SENTENCE-PINGTIAN`：accepted-existing，维持既有补丁。

### 4.3 精确重复 R001–R043

- `R006`、`R007`：`unresolvable`，共同复用既有 `ISSUE-DUPTEXT-0001`；不得新增同义 `U-REPEAT-0001`，也不得选择删除任一副本。
- `R001–R005`、`R008–R043`：全部 `rejected-delete / preserve`。它们分别具有重访、复诵、回忆、法术公式或叙事回声功能；保持各自独立 paragraph ID。
- 因此重复扫描的最终总量仍为 43 组、44 个额外副本；自动去重一律禁止。

## 5. implementation-ready 净表约束

实施任务应以“反审精确表 + 本裁定覆盖表”作一次有序 join：

1. 只落实第 2.1、2.2、3、4.1 中明确 `accepted` 且非结构临时项的载荷。
2. 对第 2.4、4.1 的 unresolvable 项建／复用 issue 与 scope 链，不生成补丁。
3. 对 rejected-preserve 项不改 critical；F093 是唯一必须撤回的既有冲突补丁。
4. 每条新补丁断言 baseline SHA-256、精确 expected、replacement、锚点与 occurrence；多锚规则不得越过本表列出的锚点。
5. 当前 `build/zh-critical.txt` 是页首所列快照；实施后必须从补丁表重建，旧 critical hash、paragraph hash 与下游 scope subject hash全部失效，不得沿用。

本裁定没有编辑 baseline、patches、issues、gate、script 或 receipts；它只给最终文字判断与可执行边界。
