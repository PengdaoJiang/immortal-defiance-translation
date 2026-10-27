# R1 苏道 NOM-001237 单分句最小返工裁定

日期：2026-09-19。adjudicator：`/root/r1_n0_530_541_counter`；context_policy：`full-context`。

**Disposition：accepted，仅限 `R1-SUDAO-1237-MINIMAL` 的一次城市因果分句修订及明示的继承／装配边界，1/1。** 采纳本次新 producer 与 root counter 对这处修订的判断；原“刻像受拜”的无锚因果已由正面中文证据支持的新句替换。此处不是正式 M2 包、整条 N1 研究义务或 gate 的接受，也不把差异快照原样晋升为正式新记录。

## 1. 实际责任链与精确载荷

本次新 producer 为 `/root/r1_n1_seven_counter`，counter-reviewer 为 `/root`，adjudicator 为本任务。三者是不同的实际 canonical task_id。我保有旧十二条裁定及 terminal 反审背景，不声称隔离。旧十二条裁定是本次错误来源与继承范围的输入，不是用它替代新的反审；本次直接评估的是 root 的新 counter 及新 producer 的锁定修订。我不在这里裁定自己此前 terminal counter 的产物。

完整阅读了本次 producer MD、完整 JSON、counter MD、旧十二条 adjudication，以及 AGENTS、治理章程与修订路线。随后亲读第 2 节正文，不以链式哈希代替文学判断。

下列工件均位于 `data/nomenclature/discovery/`：

| 工件／对象 | SHA-256 |
| --- | --- |
| `r1-20260919-sudao-minimal-rework.producer.md` 文件 | `4C90AFB70F2010DCF58D8DB97F571A5BD2BAE12E180090F740EA7FD727B5CB49` |
| 同前缀 `.producer.json` 文件 | `92876058A96C66A0A2DB97C1243B6647CB76A5331018324890FA34FF18B88F64` |
| `r1-20260919-sudao-minimal-rework.counter-review.md` 文件 | `702DC85A5185F56954C3CEDD6711F65E8AB1EB68FBE41640AB505BB52C55090F` |
| `r1-20260919-legacy-twelve.adjudication.md` 历史文件 | `E55B684EF08761548D94D91B5F01DAFA9401129E16097272824D2D47D7B3D56E` |
| `m2-n1-final-producer-literary-ledger.jsonl` 原账文件 | `E64BF1F2423844B1D038F3DC4167D4D2675EEDB7DC5A0E44C4478BA118DF1E98` |
| 本次 JSON `payload` canonical | `3CA403BB29183E7B8D6D0AA3B50734777121DBCCDAEC85E2E71C9F0C36709FFB` |
| 本次 JSON `input_manifest` canonical | `F5206AA33CD69B2EEA257BEB63DBBFA5611457A929744AC0E8C65B28835F715D` |
| 旧完整文学行 canonical | `C93934218E63FF6F1E862A4FA402750B6F307EC6934732EB40DBC9845822D419` |
| 新完整差异快照 canonical | `3C99C11EC4B63584CFED7F22188745C5FCB5F7C9A9B29E17CF62E363BDF5B11F` |
| 旧新去除 `novel_sense` 后的共同对象 canonical | `CE73A13EE5DE4E556D42843B62314AC70A4C308F2F1DA5827B2E840DF22FF1A0` |

受裁对象不是整条记录的无条件重新生产，而是在 NOM-001237／M2-N1-0062 的上述旧行上，将 `/novel_sense` 内唯一一次：

> 他的刻像受拜，使苏城成为文墨之都

替换为：

> 他的存在，使得苏城近年来成为赵国文墨之都

其余字段和该字段其余字句保持原样。JSON 内标作 `subject_sha256` 的值仅为本地提案 payload 锁，不是正式 M2 stage subject。

## 2. 亲读范围与中文证据

本次独立显示并读完 **34 个完整正文段及 2 个题名**：`SU-001585-P0001–P0004`、`SU-001588-P0030–P0059`，以及两单元的 heading。不是对这两章全文、苏道全线或全书像类表达的新通读。来源 `SRC-LOCAL-CRITICAL`，访问日期 2026-09-19；没有使用英语资料或外部材料。

| 当前生成源 | 文件 SHA-256 |
| --- | --- |
| `build/zh-critical.txt` | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| `build/manifests/paragraphs.jsonl` | `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C` |
| `build/manifests/source-units.jsonl` | `49FD153FA8C0647812DC5FE9B2306990DAD344F9F32B5DA8DAD8A2C6831455AE` |

34 条完整 paragraph 记录按 manifest 顺序的 canonical 集合锁为 `71068F1FA78CD6A3870E2C05C91C471E85838EA44EFB9B36490FC8721AB673BC`；两个完整题名单元记录集合锁为 `7E84088C1C68681243BCE39C49E099E68EFA14DEF046400F5E25E33190E778AF`。

关键主证是 **SU-001585-P0002**：“苏城得名，源于一人，此人名为苏道，赵国大儒，他的存在，使得苏城近年来成为赵国文墨之都。”当前 critical 文本 SHA 为 `85892013EB0090821462C463E25C319274E930E3CEBFBA69937AA0C79E0BC6CE`。任务交接里出现的“1588P31”不是这个因果句的锚：SU-001588-P0031 写二人行路及王林神态变化。生产稿和 counter 均已正确引用 1585P2，所以这只是交接定位纠正，不要求重写无误的受审稿。

1585:P1、P3 将苏城置于科考路径中；它们支持当前文化场景，却没有说明建立刻像或礼拜活动。1588:P35 重申城因苏道得名与才子聚集；P38 明确的另一条因果是苏道名声使桂花酒更为人知。P34–38、P45–52 的城市、画舫、学子描写，也不能据以补出刻像受拜。P54 的梦中等人则是另一叙事线，不使城市因果取得额外的礼祀含义。

因此采纳 counter 的实质理由：新句直接采用原文积极陈述，保留“近年来”“赵国”两个限制，既不把删去无据中间环节变成新的想象机制，也没有扩成自古、唯一或世界性的文化中心。本次不以窗口内未见像类描写推导“全书绝无苏道像”；那个全称否定并非接受新句所需的前提。

## 3. 作者、继承与装配分别裁定

### 3.1 单分句修订：accepted

采纳 producer 的最小范围和 root 的 ready-for-adjudication 结论。旧裁定要求删除或有据重写刻像／受拜因果；新稿以 1585:P2 正面文字完成了这一返工，不需要再追索一个正文没有要求存在的立像环节。旧稿当时的 rework-required 历史不被回溯改成 accepted。

### 3.2 历史快照责任边界：接受其明示约束，不接受错署

新完整快照仍含 `producer_task_id=/root/m2_178_200_close_read` 和 `status=producer-reviewed`。它们在这里仅为“其余字段未改”的历史差异材料；本次新分句的实际 producer 是外层 `/root/r1_n1_seven_counter`。**不得把旧作者签为新作者，不得把快照中的历史状态当作这条新链的接受收据。** 后续受控装配须显式映射实际新修订责任和本次 producer→counter→adjudicator 输出，保留旧作者历史。

姓—名边界、第三魂人物阶段、原人／轮回身份及同名修辞问题，本次没有新生产或增加确定性。它们可沿旧裁定所明确认可的有据部分继承，不能把本轮 34 段阅读说成这些关系的重新全量审查。尤其“苏城得名源于苏道”不自动证明苏是姓；新分句也不应被下游拿作补足姓界的证据。

### 3.3 terminal 同字段 delta：unresolved，限装配选择

本次读取并校验 `r1-20260919-terminal-rework.producer.json` 的 `/item_corrections/8` 完整 delta，只为确认冲突，不重新裁它的文学链。文件 SHA `DDF65867B7A608219265E41F43388FB59B4ABDCC6E30B627A0D1F1DF1B6AF08B`，该 delta canonical SHA `59ED4CE08E46344ED23951249E3736D3795F315EF02537D3E3692126C0B5582F`。

terminal 的 `n1_field_updates.novel_sense` 以师生因果和第三魂阶段重写整字段，此外还涉及 notes、counterexamples、uncertainty_confidence、search_scope。本案只纠正旧文学账的一处分句。两个字段值确实不同，而且其输入锁分别落在旧包记录与旧文学账行上；共享 NOM-001237 并不使它们成为同一个载荷。

**本次 accepted 不为这两个提案决定覆盖顺序。** 不能先套最小修订再由 terminal 整字段覆盖而不作说明，也不能用最小修订倒盖 terminal 的其他已审内容。将来必须显式选择，或提出并审查一个兼容的新载荷，记录保留／舍弃哪些判断及各自原链。此项是仍未解决的装配冲突，不是本次城市因果修订的文学证据不足，也不转交用户作编辑工作。

## 4. 确定性结果与交付边界

按标准 `scripts.novel_pipeline.canonical_payload_sha256` 重算 payload、输入清单、旧新完整行、未改字段对象及 terminal delta，均匹配。九个输入文件的 bytes／SHA 全部匹配；原账第 1218 行连原换行的 1274 bytes 锁 `2CEF39A023FAF7008BDF1D0D55358856AF1810CC4279FA79CC6AB06667F17187` 也匹配。一次 substring 替换在内存回放得到精确新快照；唯一变化字段为 `novel_sense`。34 段、2 个题名单元及 3 处关键证据的文本／记录锁均匹配。这些只验证版本身份和差异范围，接受理由仍是第 2 节的对源判断。

裁定汇总：本次最小分句修订 **accepted 1/1**，无须返工；与 terminal 的最终装配选择仍 **unresolved 1 项**。没有因此批准整个 NOM-001237 N1 生命周期、M2-N1-0062 全包、任何英语阶段或 PROJECT gate。正式 subject 与受控责任映射尚待后续装配及相应 QA，本文件不登记 receipt。

仅新增本 adjudication；未修改生产稿、counter、旧裁定、旧文学账、terminal 工件、正式记录、receipts、gate、中文补丁或 `仙逆.txt`。锁定后不覆盖；若出现新问题，另立继任工件。
