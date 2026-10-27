# R1 苏道 NOM-001237：单分句最小返工生产

日期：2026-09-19。实际 producer task_id：`/root/r1_n1_seven_counter`；context_policy：`full-context`。本任务保有此前terminal24生产和其他范围反审／裁定背景，本轮没有创建或假称新的canonical任务，也不是隔离生产。此处只生产新提案，不反审或裁定自己的新稿。

## 唯一变化

根据已锁 `r1-20260919-legacy-twelve.adjudication.md` 的 NOM-001237返工争点，只替换当前文学账该行 `novel_sense` 内的一处因果分句：

- 原分句：**他的刻像受拜，使苏城成为文墨之都**
- 新分句：**他的存在，使得苏城近年来成为赵国文墨之都**

完整旧字段：

> 王林梦道／轮回叙事中赵国苏城的大儒苏道，是第三魂所历人生阶段中的文人身份；他的刻像受拜，使苏城成为文墨之都。该阶段人物链与东临宗早年弟子、后来成为七彩仙尊的另一位苏道分层记录。

完整新字段：

> 王林梦道／轮回叙事中赵国苏城的大儒苏道，是第三魂所历人生阶段中的文人身份；他的存在，使得苏城近年来成为赵国文墨之都。该阶段人物链与东临宗早年弟子、后来成为七彩仙尊的另一位苏道分层记录。

仅一次substring替换，唯一changed_path为 `/novel_sense`。前后其余文字、其余所有字段均保持字面不变；不加写人物关系，不迁首锚，不改“另一位苏道”等其他现有措辞。配套JSON包含完整original_record、完整revised_record、精确old_value/new_value、保留字段清单及装配冲突，能从旧行复算出新版行。它不是拿terminal重写覆盖旧行。

## 对源理由及反证

本轮亲自显示并读完当前 `zh_critical`：SU-001585-P0001—P0004、SU-001588-P0030—P0059，共34个完整正文段；另读这两个单元的当前章题。不声称全章、全书苏道或像类表达已穷尽，亦不把上游裁定者的全书召回改署为自己的工作。

决定性正证 SU-001585-P0002：

> 苏城得名，源于一人，此人名为苏道，赵国大儒，他的存在，使得苏城近年来成为赵国文墨之都。

该段直接给出“他的存在”的因果主体，并限定“近年来”“赵国”；本次新分句保存这些限定，没有自行换成特定立像活动、受祭方式或永久世界级文化中心。

SU-001588-P0035再次明说“苏城得名，源于苏道”，并写几乎赵国所有才子聚集。P0034—P0038的城市描写包括溪流、画舫、才子佳人、酒铺及苏道喜爱桂花酒、声名促使酒更为人知；这里的明确传播因果是名声与酒，并没有以刻像受拜解释文墨地位。P0045—P0052所写雄城外观、学子行人和画舫也没有补出该中间因果。

因此采纳上游裁定提出的返工问题：旧分句的刻像／受拜因果没有本行证据锚支持。新的积极表述已由1585-P0002充分支持，不需要把“未查到”夸大成“全书绝无任何苏道像”。本次不制造一项必须另外证明的刻像谜题，也不改中文底本。

关键原段文本锁（包含原始行首全角空格的 `zh_critical` UTF-8 SHA-256）：

| 原文锚 | critical text SHA-256 |
| --- | --- |
| SU-001585-P0002 | `85892013EB0090821462C463E25C319274E930E3CEBFBA69937AA0C79E0BC6CE` |
| SU-001588-P0035 | `176B5141358928C7E800C05902DE59CBA76B5215614296F781DA00DBD985DA5E` |
| SU-001588-P0038 | `AB5B69ACC8A56A7CD53B22750A67559203D25A62AE6B0614FB28B1181CFDDB15` |

34条原paragraph完整记录按manifest顺序canonical集合锁：`71068F1FA78CD6A3870E2C05C91C471E85838EA44EFB9B36490FC8721AB673BC`；两条heading完整记录集合锁：`7E84088C1C68681243BCE39C49E099E68EFA14DEF046400F5E25E33190E778AF`。JSON保存实读区间、三个关键完整原句及文本／记录双锁。source_id：SRC-LOCAL-CRITICAL；访问日期：2026-09-19；无外部来源新增主张，无英语资料。

## 旧新载荷锁与作者边界

- 返工裁定：`data/nomenclature/discovery/r1-20260919-legacy-twelve.adjudication.md`，16470 bytes，SHA `E55B684EF08761548D94D91B5F01DAFA9401129E16097272824D2D47D7B3D56E`；本轮已完整阅读。
- 原文学账：`data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl`，3891292 bytes，SHA `E64BF1F2423844B1D038F3DC4167D4D2675EEDB7DC5A0E44C4478BA118DF1E98`。唯一NOM-001237在第1218行；原始行含原换行共1274 bytes，字节SHA `2CEF39A023FAF7008BDF1D0D55358856AF1810CC4279FA79CC6AB06667F17187`。
- 原完整行canonical SHA：`C93934218E63FF6F1E862A4FA402750B6F307EC6934732EB40DBC9845822D419`。
- 新完整行canonical SHA：`3C99C11EC4B63584CFED7F22188745C5FCB5F7C9A9B29E17CF62E363BDF5B11F`。
- 旧新去掉novel_sense后的对象canonical SHA一致：`CE73A13EE5DE4E556D42843B62314AC70A4C308F2F1DA5827B2E840DF22FF1A0`。
- 本提案payload canonical SHA：`3CA403BB29183E7B8D6D0AA3B50734777121DBCCDAEC85E2E71C9F0C36709FFB`；input_manifest canonical SHA：`F5206AA33CD69B2EEA257BEB63DBBFA5611457A929744AC0E8C65B28835F715D`。

所有canonical值使用 `scripts.novel_pipeline.canonical_payload_sha256`，UTF-8 JSON、ensure_ascii=False、sort_keys=True、紧凑分隔符；不是正式M2 stage subject。源critical、paragraph和unit manifest以及治理文件的精确字节锁完整列入JSON。

完整新版快照中的 `producer_task_id=/root/m2_178_200_close_read` 和 `status=producer-reviewed` **按任务要求原样保留为旧行历史元数据**，不是声称旧任务写了这次新分句，也不是本稿的新责任凭据或accepted状态。实际新修订由本稿和JSON外层的真实producer承担。该快照用于证明“仅一字段变化”，不得连同历史责任字段无声当成已经晋升的正式新行；后续新责任登记须由受控装配显式映射本次真实任务和新链，不能改写历史作者。

## 与terminal提案的可见冲突

本任务先前生产过另一条NOM-001237 delta，此事实不能用来自动满足本次返工：

| 独立提案 | 精确载荷／区别 |
| --- | --- |
| 本最小返工 | 在旧文学账完整行上仅换一处分句；保留原人物分层等全部其他字段。 |
| terminal较广重写 | `data/nomenclature/discovery/r1-20260919-terminal-rework.producer.json` 的 `/item_corrections/8`；整条delta canonical SHA `59ED4CE08E46344ED23951249E3736D3795F315EF02537D3E3692126C0B5582F`。重写items.notes、n1.novel_sense、counterexamples、uncertainty_confidence、search_scope，重点为师生因果及人格阶段。 |

terminal JSON字节锁仍为 `DDF65867B7A608219265E41F43388FB59B4ABDCC6E30B627A0D1F1DF1B6AF08B`（353025 bytes）。本次只读取其1237完整delta以确认冲突范围，没有重新认可全包。其独立novel_sense值是：

> 赵国大儒苏道在王林梦道中为师；1737证为七彩第三魂轮回的一世，1738解释谢青在现实为王林弟子而梦中苏道为其师的因果循环。与七彩原人 NOM-003337 按人格阶段分层。

两个提案的novel_sense不是同一值，且锁定的原始对象类型不同（旧文学账完整行／旧package关联delta）。此处保留它们为两个可追踪提案，不选择、合并、覆盖或按文件先后自动应用。即使较广重写也未含“刻像受拜”，它仍不是本次完整旧行的自动修正。未来装配必须显式选择或提出新的兼容载荷，并保留相应审链；本稿不裁定terminal案。

## 状态与剩余边界

本稿为 `proposed-for-independent-counter-review`；需root独立counter，再由第三个不同实际任务裁定。没有写accepted、receipt、正式表或gate，未修改旧稿、ledger、生产包、补丁或 `仙逆.txt`。

本次只纠正有正面原文证据的城市因果分句。姓—名边界、第三魂阶段及作者同名回响等原有余疑不变，也不由本轮34段近读重新背书整条N1义务。装配冲突保留为显式待处理范围，不转嫁给用户作文学劳动。

