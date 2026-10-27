# F2 旧英语资产独立反审

结论：**modify**。建议根A关闭P的新读视图方案，保留完整英语历史，退出旧配额和重复流程的默认执行义务。本批四表实际改字 **0**；有条件采用的文本改字也是 **0**。没有需要等待的新载荷、共享视图、288条追加研究或新N2批次。另有一个确切仍在消费的旧precedent计数依赖，提交五处最小代码差分，尚未实施，须根A裁定。此C不是正式accepted，也不批准任何英文名，不进入M3生产。

P真实任务：`01a10450-bd42-7e61-b100-923f2da80c5f`。C真实任务：`01a10479-afd8-7ff0-abbb-f0087ffd1938`，来自本job宿主`stdout.jsonl`的`thread.started`，没有采用owner或继承环境身份。A身份未填写，由实际根裁定任务负责。

## 输入、实际检查与计数

已完整读取根`AGENTS.md`、任务提供的现行入口、`data/cli-construction/legacy-assets-20261004.instructions.md`及`.scope.json`；没有重读continuation全文或历史。P两锁均匹配：

- `proposal.md`：`9B9D9E8EFF17CEE51ADF1D453E43A1557DC3B32E82ACBBDDCFA47A293F4E0B6E`。
- `edits.json`：`941F18EB955CFA6C9AAF010C39909431D22B982C1CEEB281162DF4687C0A9CB8`。

输入只取scope冻结根`build/cli-construction/legacy-assets-20261004-inputs/`中的F2四路径，实际英语历史表也作只读哈希比对：

| 独立内容 | 两个逻辑路径 | 每份行数 | SHA-256 |
| --- | --- | ---: | --- |
| precedents | `data/nomenclature/english-precedents.tsv`；`build/staging/m2-repair-20260828-candidate/nomenclature/english-precedents.tsv` | 1711 | `B66591E90649C03F2C84DC4CFB71D2BE6BE654D16989A7A172FD982DD846B424` |
| renderings | `data/nomenclature/rendering-candidates.tsv`；`build/staging/m2-repair-20260828-candidate/nomenclature/rendering-candidates.tsv` | 3451 | `8985BB0B40B2CA38FA0DED49E22AF106DE4513D964E7B9EA0F11B55CABB0FF00` |

四路径、两独立内容，独立表记录5162，按路径重复出现10324；均不是独立名物数。四个快照及当前对应文件均匹配上述锁。本任务未把G的termbase变动算作F2输入漂移。

全部P拟改精确原值、成员集合、列名和数量均与冻结表核对，不仅依靠P摘要。P写的是**1169**，不是1179：542条`verified`且有source_id，1169条`excluded`且source_id空，合计1711。542内395条analytical-equivalent、147条attested；这是旧表标签计数，不是本次来源认证。1169条分属1169个item，逐条与同item、同英文词形的唯一REND匹配，全部目标为旧shortlisted。

风险栏完整分为67种原值：52种在P中保留非空新值，共288行；另15种拟清空，共881行。已阅读全部67种旧/新文字，并逐条检查288行所属item、旧义域、精确候选目标及相应风险模板；同内容共用判断，未以抽样代表其余成员。881行也全核原值及成员。`corrected-edits.json`列出67组逐组处置、1169对明确ID绑定以及288条完整ID清单；这只是本C审查证据，不是新的研究待办或消费层。

3451条候选覆盖1526个item，候选数分布为2条1161项、3条332项、4条32项、5条1项；1526条shortlisted、1925条rejected，每item一条shortlisted和一条非空旧receipt，非空receipt独立值77。P列库存中的78个receipt distinct value包含空字符串，不与77矛盾。七列逐item完全相同，1526×7＝10682个组列检查无例外。这只能证明复制相同，不能证明每个候选实际接受过独立文学或声音测试。

## 各组处置

下表与JSON的`group_dispositions`逐组对应；`accept`仅接受所述历史保留，`modify/reject`均不能直接当作实施指令。各组跨列重叠，不得把数量相加称为实际清退行数。

| 组 | 量 | C | 作用目标及结论 |
| --- | ---: | --- | --- |
| F2-E01 来源标签记录 | 542 | modify | 留原历史、定位和日期；不把verified重新认证为有效专业来源或英文批准。当前无改写目标。 |
| F2-E02 无来源本地行 | 1169 | modify | 不作当前N2完成/阴性检索证明；不搬表、不造视图。真正行数依赖由T01处理。 |
| F2-E03 负控占位词 | 50 | reject | 拒绝置空并改述为本次“所引来源范围内无精确对应”；完整旧行保留。 |
| F2-E04 strengths套话 | 176 | modify | 通用比较自证可退出默认义务；没有实际新写载荷，不实施删除。 |
| F2-E05 风险重写 | 1169＝288＋881 | reject | 整体新视图无目标；52种非空新值并非288条均有新翻译价值，15种拟清空也并非全无历史信息。67组详见JSON。 |
| F2-R01 全候选与旧状态 | 3451 | accept | 保原词形、策略、有用反例及历史receipt；不继承旧批准，不恢复77批或2—5候选配额。 |
| F2-R02 七列共享/声音挂接 | 3451／1526组 | reject | 不建立共享层，不重新指定1526个声音审查归属；旧文字原位保存。 |
| F2-R03.1—3 误联想模板 | 1090／957／536 | modify | 2583处确为三种通用话术，可退出默认执行义务；不为删套话另造载荷，非模板具体风险保留。 |
| F2-R04 派生许可尾注 | 662 | modify | 本句没有实际派生列表，许可/额外审查义务可退役；其余742种文字和具体形态条件不删。 |
| F2-R05.1 审计控制notes | 477 | reject | 原比较保历史；拒绝无目标的改写/共享，不能转成本C新作的比较结论。 |
| F2-R05.2—3 自证notes | 434／238 | modify | “符合锁M2/综合最佳”及重复审裁话术不作当前权威；没有可删的新写载荷，实际0。 |
| F2-HISTORY 其余文字 | 全5162记录 | modify | 原来源、语义、声源、条件、歧义和具体反例不变；拒绝附带创建全表重复文本显示层。 |
| F2-T01 旧行数依赖 | 1个代码目标／5处差分 | modify | 确认仍在使用，提交最小未实施补丁；不改G的termbase代码。 |

“保历史”不表示全表成为默认M3阅读义务，也不把历史内容列成必须逐条重审的欠账。当前没有本任务声明的新写未锁英语载荷，故不预批假想未来文本删改。可用的旧证据和反例原位存在；实际M3依法消费时由当时的真实文学链决定适用性。

## 不能照P采用的具体差异

1. **50负控不能变成新阴性研究。** 它们涵盖30个旧对象、15个source_id，notes统一指向2026-08-26的discovery记录。16行locator只是60,000-entry词典的出版说明，明写没有具体词条；还有组件、篇章或专业传统定位。ID及全部旧字段见`audit-evidence.json`的`sentinel_rows`。有source_id、locator和verified，不证明本C确认了原搜索方法、覆盖或今天仍无对应。ENPR-000836还含历史“conditionally approved”和旧M1 issue状态；本次既不认证该译名，也不重开那个历史问题。P清空english_form的方案也没有真实接收视图；若误写回verified原表，还会触发现行非空字段要求。
2. **部分288新值仍在延续旧定名权威。** ENPR-001345保留族名“now controlled”；001511保留“controlled Tianniu owner string”；001362保留“root is no longer in doubt”；001521保留受控词族。加一层“unverified lead”说明并不能消除句内现行确定口吻。ENPR-000080等仍是“每次用法”命令；模板30的56行仍是通用大小写/owner核查命令。它们不应为本次清理派生新研究。
3. **881“只剩无用流程”不是全部成立。** 模板9、10、53包含历史稀少证据/单例观察，不能把当次证据限制也归为空话。ENPR-001078（NOM-000937→REND-002147）的四族碰撞风险有对应旧生态栏列出的四个FAM；即使不维持旧数量义务，风险说明仍有历史内容。模板47的ENPR-001629删除了“direct Chinese-source lineage”这一来源性质声称；本C不判断其真伪，也不能把删该声称当成只删流程。保留旧字节即可避免误丢，不要求再研究这些对象。
4. **有些改写丢限制或仍留任务。** 模板11、54删稀少/单例限制，留下旧selected-route评价；模板13、20、21、24仍保留N4或family-level审查命令。模板55的ENPR-001343还生成了不完整的“Check whether the Luotian family binding and the cadence...”句子。本C拒绝此无目标转写，不另造英文新读法。
5. **历史词形未决不能当当前未决。** 模板39、46涉及ENPR-000963及000335。其历史“unresolved”原值可追溯，但本次没有依据将它们重新设为M1/M2缺口，也没有依据声称旧问题已经解决。

这些差异足以拒绝P视图整体落地。它们是全部逐组检查中需明确指出的反例，不是用这些反例代替其他288行的检查。没有外查、重认证文化/英文来源、重审TP/N0或补读小说。

## 确切代码消费依赖

首次读取主线SHA与任务指定一致：`8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951`。审查期间主线被其他任务更新；本C未写主线。后续只读版本为`AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E`，代码候选绑定这一实际字节版本。此变化不改变F2四输入锁；不在本C认证并行G实现。

- 在最初锁，`validate_nomenclature`第9009行建`precedent_decisions`，9037及9076—9077累计verified/excluded，9332以每active至少1行作完整性条件。AF88后继中的对应位置为9049、9077、9116—9117、9372。P的8502等旧行号已过时，但**计数事实仍在**。
- 无source的excluded行能满足这个**子条件**，不能独自使M3通过；approved状态、canonical owner、唯一approved rendering及accepted M3 dossier都还必须成立。不将这个问题夸称为旧表能自动批准M3。
- v2分支在M1/M2正式通过前以`v2_english_history`隔离英语两表及M3 dossiers；`_assemble_m2_external_repair`还要求英语历史原字节不变。此计数不是当前M2阻塞点，不能因查到它提前研究英文。
- `validate_m3_n2n4_batch_artifacts`读取M2-bound input manifest、逐项M2/M3 subjects和锁定P/C/A；`validate_receipt_chain`及后续包接受才产生`accepted_english_dossiers`。全active归属、来源/候选链接、selected rendering、canonical晋升和完整阶段判定均仍在。
- **P称“现有逐项N2处置”须准确限定义。** `n2_correspondence`和其`disposition`在当前JSON校验中是可选字段。`data/nomenclature/schema.md`第93—99行及`docs/workflow/nomenclature-research.md`第112—130行明确要求真实N2—N4文学判断，同时不强制逐项固定文本槽。不能假定已有机器强制的N2字段可直接替换计数，也不应为此新增固定槽或一套新M3。

建议采用P的“移除原始行数条件”方向，限定为已锁定的`pipeline-f2-candidate.patch`：删计数声明、verified增量、excluded纯增量分支和完整性表达式中的行数条件，并修正对应报错句，共五处差分、六行删除一行新增。N2专业对应/不适用理由仍由既有可读P/C/A判断；其文学责任不会因机器不数ENPR行而消失。补丁不创建N2条目，不改任何英语历史字节，不动G的termbase旧候选计数/相等约束。

候选仅存本job。`technical-check.py`在AF88字节基础上构造候选并编译，通过实际`english_rows_complete`表达式的108种组合，加空active及漏一个active dossier，共110例。唯一变化是：已有批准状态、owner、恰一approved rendering及恰一accepted dossier，但precedent行数为0时，该额外行数阻塞解除。无批准、无owner、0/2个rendering、0/2个dossier或漏active仍不满足。所有其他函数AST不变。`technical-checks.json`列明原/新确值、基础哈希、候选哈希及测试边界。这不是全build、正式装配或文学充分性认证，未伪造任何真实审裁链。

## 交付与关闭边界

主交付为本稿及`corrected-edits.json`。辅助证据是`audit-evidence.json`，必要技术候选为`pipeline-f2-candidate.patch`及`technical-checks.json`；三个本地脚本只用于复现本C查核/打包，不是生产管线、服务或协调系统。

实际正式文件变更0、历史表行/字符变更0、主线代码变更0、条件采用文本量0、新英文名0、新N2批次0、新读视图0。条件提交的只有上述1份、5处的技术补丁，根A读取并裁定后才可实施。根任务如不采用，应对这个确切代码依赖明确处置；不能把本C已检查或候选测试通过报成依赖已经解除。无益文本投影方案本身建议直接关闭，不挂等待未来载荷的清理待办。

底本、patch、receipt、gate、正式表、冻结输入、他人稿及宿主管理文件均未改写。M2仍未因本C正式接受，M3仍须等M1/M2分别正式通过。
