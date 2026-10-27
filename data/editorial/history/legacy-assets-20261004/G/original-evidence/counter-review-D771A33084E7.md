# 旧资产G独立C：修改后可交主任务裁定

状态：本job自查后冻结的独立反审稿，**不是accepted，未正式写入**。P真实task_id为`01a1043c-dc6f-7151-989b-a199ad5f5988`；本C真实身份由宿主从本次`thread.started`绑定，不填owner或继承环境ID。主任务另作A及正式写入。本C没有派辅助。

结论：21组中18组accept、3组modify、0组reject。三组修改保留原notes中的中文词族提示，删除旧冻结义务。原提案的两张历史候选表退出活动消费方向可取，但实施说明须采用下文的限域差分，不能泛化为永久冻结旧英语或删除当前M3的输出QA。G19—G21的20格清空须与旧候选入口解除配套；也允许两张候选表保留原字节而不应用这20格。

## 受审版本、分母和边界

已完整读取根`AGENTS.md`、`data/cli-construction/legacy-assets-20261004.instructions.md`和`.scope.json`，使用宿主摘入的现行入口，未重读入口历史。输入为scope声明的冻结快照`build/cli-construction/legacy-assets-20261004-inputs/`内G七表：760＋743＋22＋5＋1＋100＋100＝1731行。七表SHA、字段头、行数与scope及P一致；自查时正式七表也仍与快照同字节。

P的`proposal.md`锁为`E0BA5BC771E87D93EA082B0F9326D08D75E794412FE6988B2933651A0EC36B72`，`edits.json`锁为`10AC86F9BD24DCA8E08352A5D0DEA07E923FD5128DE7B730EA82B8F409DB378B`，均已核实。精确七表锁、每组全部row_id、字段、old/new及判定见[corrected-edits.json](corrected-edits.json)。没有用范围摘要代替ID/原值逐格匹配。

全部1514个拟改单元格均与冻结输入逐字匹配，无重复目标，涉及1513个不同数据行。749条术语尾注与728条实体尾注分别完全同文，可合并阅读判断；未删去独有来源URL、文件路径或逐行ID。TERMVAR-0001的归属在保留的`term_id=TERM-0005`、`zh_variant=凝气期`、`relation_type=explicit-realm-form`及术语definition中仍有表达；CLINK-0011亦指向TERM-0005。

760条`definition_or_scope`均保留；实体description只有两个完全相同的泛标签拟清空，其余741行原样保留。741行的文本均各自唯一。这里的“保留/唯一”是字段比较结论，不是重新文学审核。全部owner本体、中文形式、category、关系和时间锚字段不变；五条relations完整保留。83项后出kind/owner裁差不重开，也不以旧表值阻挡其正式挂接。

本C未读取命名列`en_preferred/en_forbidden/en_alias/en_working/pinyin`的取值作命名判断，没有小说研究、外查、旧英译或平台检索。notes中作为待删对象出现的英语指令仅审其冗余和执行作用；没有批准其中的英文选择。非重复定义和身份说明不重写、不重新考据。

## 逐组判断

组号对应P edits数组原顺序。以下“清空”均是JSON中的精确`new=""`，不是删除行；完整old保留在JSON中。

|组|目标与格数|C判定|采用差分及理由|
|---|---|---|---|
|G01|terms.notes，TERM-0012—0760，749|accept|清空重复的Created only in the M3 candidate尾注。没有逐项ID/路径；不撤销N4中的具体文学限制，也不要求恢复整套旧N4。|
|G02|TERM-0001.notes，1|modify|old：`Freeze together with 修道 and 修仙.`；new：`相关词：修道、修仙。`。删除冻结义务，保留该行definition未表达的词族提示；不宣称三词同义。|
|G03|TERM-0002.notes，1|accept|清空流畅上下文的旧英语缩略指令；definition不动。|
|G04|TERM-0004.notes，1|accept|清空旧英语变体禁令；本C不为它重新命名。|
|G05|TERM-0005.notes，1|accept|清空与TERMVAR-0001结构和definition重复的归属说明；owner不变。|
|G06|TERM-0008.notes，1|accept|清空无具体证据的Genre-standard工作标签，不转为当前英文接受。|
|G07|TERM-0009.notes，1|modify|old：`Freeze only after joint review of 神、元神、神识.`；new：`相关词：神、元神、神识。`。保留原词族接口，删除旧冻结前置；不生成M2新研究配额。|
|G08|TERM-0010.notes，1|accept|清空泛化的默认值/句法指令；definition不动。|
|G09|TERM-0011.notes，1|accept|清空旧指定英语默认及例外记录规则；具体新M3用途由新链决定。|
|G10|entities.notes，ENT-0016—0743，728|accept|清空重复producer-dossier尾注。独特description、owner、原锁稿及身份/披露限制保留。|
|G11|ENT-0002.notes，1|accept|清空泛空格/标题校验指令，无新增身份结论。|
|G12|ENT-0005.notes，1|accept|清空旧拼写形式政策指令，不批准其英文形式。|
|G13|ENT-0006.notes，1|modify|old：`Freeze together with the title-level 逆/逆天 word family.`；new：`相关词族：逆、逆天（含书名层面）。`。保留原关联提示，不保留同步冻结义务，不新增外典或作者借用结论。|
|G14|ENT-0002/0003.description，2|accept|清空两个相同Major character泛标签，不改person类别及复姓说明。P edits.reason中的“其他742条”改正为741；P正文的741正确。|
|G15|ALIAS-0001.notes，1|accept|采用`Childhood nickname.`，保留童年昵称性质。|
|G16|ALIAS-0005.notes，1|accept|采用`Daoist sobriquet.`，保留道号性质；不等待旧title policy。|
|G17|ALIAS-0006.notes，1|accept|采用`Bestowed title.`，保留授予性质；不等待pilot。|
|G18|TERMVAR-0001.notes，1|accept|清空重复归属及继承canonical English指令；词形、owner、关系类型和首锚保留。|
|G19|CLINK-0001—0010.notes，10|accept|清空由candidate_id/canonical_id字段重复表达的泛说明；须先或同步解除候选消费入口。|
|G20|CLINK-0011.notes，1|accept|清空重复凝气/凝气期归属说明；TERMVAR-0001仍在。适用同一实施条件。|
|G21|CLINK-0012—0020.notes，9|accept|清空由字段重复表达的泛说明；适用同一实施条件。|

全部采用时仍为1514格/1513行，净减158398字符。若主任务选择两张候选表全字节留史，G19—G21作为“不再活动消费、无需物理清空”裁定，不得谎称这20格已实际清退；其余1494格/1493行可单独实施。

## 实际消费核查及最小可实施差分

下列位置绑定实读的`scripts/novel_pipeline.py` SHA `8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951`。主线在本次只读审查期间曾有并行更新，故不用P的旧行号推定当前版本；以下使用最后核实版本的行号和函数/语句双定位。代码未修改，本稿采用用户允许的精确位置/条件说明，不提供未经验证的整包补丁。

**A. 只解除两张召回候选表及其计数消费。**

1. `TERMBASE_TABLE_SCHEMAS` 523—598：从当前schema移除`candidates`（578—589）及`candidate-links`（590—597）两项，保留entities、terms、aliases、relations、term-variants五项原合同。物理两表留史即可，不必再造历史加载API、状态表或过滤设施。此变更直接作用于实际的fingerprint、validator、seed loader和M3写包循环，须与第2—5点同时落实，不能只删schema留下索引报错。

2. `validate_termbase` 1690—2305：保留五表的唯一ID、category/status、中文owner、alias/variant/relation外键、有效时间和相关锚点检查，尤其1885—2064。只撤销下列专供旧候选的片段：1717—1814的`corpus-manifest.json`/count_basis/candidate_count_rules读取审计；1862—1873的两表ID检查；1881—1883的candidate_by_id；2066—2200的candidate/link循环、promoted约束及旧英文相等约束；2203—2266的候选频次审计和promoted_count。2202的current critical text及其hash可继续供现行报告使用。基线验证仍由既有`read_and_validate_baseline`执行，不能借计数退役删掉源文件的独立基线锁。

   实际缺陷已核：2148行要求candidate-links.notes非空，所以P的20格若直接清空会报错；2196—2200明确比较旧`en_working`与canonical `en_preferred`，所以只贴“历史”说明仍会束缚新输出。这里撤掉的是整个历史候选约束，不是把所有notes或当前输出字段任意放空。

3. 同函数report 2272—2304：删除旧`count_basis`、`promoted_candidates`、`candidate_frequency`结果，改记`"legacy_candidate_audit": "retired-not-revalidated"`；不要制造0/0通过或100条已恢复。同步改三个已核真实调用点：`termbase_audit_markdown` 2308—2361删除候选计数/差值部分而保留五表QA结果与错误；`run_build`摘要13568的promoted_candidates改为上述退役状态；`command_doctor`18856—18860的候选数字摘要改为明确“旧候选计数未重验”。不用新说明覆盖仍在执行的计数循环。

4. `m3_item_promotion_projection` 5991—6058：删除6029—6040的历史candidates/links提取及6052—6057的两个返回字段。保留owner整行、matching_alias_rows、matching_variant_rows、entity_relation_rows，包括现行英语输出和notes。不能为了避免notes变化而把所有notes、身份或英语字段从新M3哈希剥离。该函数的实际消费者是6196—6200的M3 item subject，继而6541—6564的batch subject及9550起的PROJECT英语projection。

5. `build_input_fingerprint`：删除1435的TERMBASE_MANIFEST_PATH；1441的schema循环按第1点只走五表。`DECISION_REQUIRED_LOCK_PATHS['english_naming_system_approved']` 1095—1110仅移除三条历史路径：corpus-manifest.json、candidates.tsv、candidate-links.tsv，保留现行中文输入/英语输出的其他必需锁。`assemble_m3_naming_system`17394—17396删除旧count manifest的候选读入/正式覆盖；17402的循环按五表执行。新M3候选目录缺少这三份历史文件不应报错，原正式历史文件不用删除或重新序列化。

**B. M2 seed读取不能变成全局M3输出裁剪。**

P把7902附近泛称为“M2 seed”，但同一个`loaded_seed_tables`也传给M3哈希、当前英语promotion检查和PROJECT projection。最后观测版本该循环在8409—8414。最小条件是：

```python
for table_name in (
    ("entities", "terms")
    if external_route and v2_english_history
    else TERMBASE_TABLE_SCHEMAS
)
```

这里利用函数已有的`external_route`和`v2_english_history`，不新增策略层。M2中文视图使用现有owner ID/category；新M3分支仍读五张当前输出表，避免全局只留entities/terms后漏锁alias英文、词形和关系。读TSV结构不等于采用其中旧英语为新命名依据；不另建逐格“解冻”任务。

8083—8099已有v2历史英语隔离，其条件是`_chinese_only or not _m2_external_english_permission(...)`，并非永久禁止所有后续英语值。保留这一路线的M1/M2授权检查，不把它改成永远冻结；也不以字符串恰同旧值免除新M3文学链。这里不改F组英语表、不发起完整M3重构。

**C. 新M3必须继续锁完整新输入和输出。**

保留6567—6602的batch input manifest：当前正式M2 snapshot字节hash、中文projection及每个输入条目的M2 subject均绑定。保留6061—6201内M3的现行英文候选、姓名策略、来源、owner/alias/variant/relation输出hash，删除的只有第A4点两张旧召回候选。保留`validate_m3_n2n4_batch_artifacts`6605—7006、batch/PROJECT真实receipt链、输出锁和三ID要求（`pipeline_governance.py`371起，402行明确检查三个不同task_id）。保留9167起的canonical promotion核对，以及M3装配中current M2 snapshot、中文projection不变、全active覆盖和整包原子核验。

`require_m2_external_acceptance_for_m3`7804—7825仍实际验证当前M1/M2与锁；本次清退不替代它。不允许把旧status=approved、历史英文相等、单纯新hash或本C的技术自查当成M3接受。新链必须阅读并锁定完整的新中文输入及最终英语输出，即使最终字符串恰与历史值相同。

## 真正锁依赖及有限后继

已核的直接影响只有以下几类；未顺链展开旧案卷恢复。

- G文字差分会改变terms、entities、aliases、term-variants、candidate-links五份文件hash。`gate.json`的english_naming_system_approved组确实列有这五个原文件锁；但当前该决定为false，M3 snapshot为stale。`_validate_artifact_locks`11679—11813仍记录比对结果，状态分支11808—11810显示inactive。不能把这些旧hash改成新值并宣称旧M3复活；后续正式新M3在新链完成后锁新输出，历史锁与stale状态保留。
- 当前M3 item subject确实包含owner/alias/variant/相关关系的完整行，所以notes清理会改变对应M3 subject及汇总projection；这是新输出应被新链读取的正常变化，不是重审全部历史M3的理由。M2 item subject不纳入termbase行；四个合成输入实测也确认此边界。已核receipt状态计数中M3为234条stale、2条completed、1条rework-required，未发现accepted状态；本C未打开这些旧英语文学产物，也没有要求逐条恢复它们。
- `data/editorial/milestones.json`的M3 deliverables仍列这三份历史文件。现有`validate_milestone_contract`仅检查deliverables为非空字符串列表；这里不是独立读取/重算100候选的执行器。活动文件消费按A先解除；主任务对H/核心声明作配套最小清退时，应仅移除这三条交付义务，不改M1/M2依赖、M3质量要求。该文件属于M0核心锁，须承接正在使用的核心兼容路线，不由本C改锁或发起全仓恢复。保留历史文件时不因此阻塞任何无关M2文学批次。
- corpus-manifest仅作为旧计数证据留史；本稿没有改其中源hash、计数规则或旧候选count。后来M4 style-freeze的manifest hash引用不在本任务内，原字节保留也不需要本次重建该阶段。

确切剩余是主任务A对21组及上述消费差分作裁定，随后在现有函数中落实A1—A5/B的技术更改及对应当前声明；本job不修改主线，不以技术后继另造文学批次、常驻机制或M2新前置。五表notes的采用不必等待完整历史M3恢复；候选链接20格则需遵守前述局部实施条件。

## 自查、必要后续验证和冻结

已实际运行`python -B self-check.py`，输出见[self-check-report.json](self-check-report.json)：七表和P双锁匹配，21组全部old一致，1514格/1513行无越界或重复；内存应用后仅指定notes及两处泛description变化，其他字段完整相同。四个测试只从所锁主线AST取出既有纯hash函数，以合成字符串验证M2不受termbase notes影响、M3会锁owner notes、M3会锁当前owner英文、现有M3仍会锁旧候选英文。未导入执行整条管线，未读基线小说，未写TSV。

未生成代码候选补丁，未运行改后标准build/doctor或项目测试套件，**不声称技术解除已经完成或测试已经通过**。实施后的必要有限验证为：

1. 两历史表/count manifest缺失，或历史count/en_working/link notes被扰动，不再影响当前五表QA、M2中文去向和新M3候选装配；报告明确退役未重验。旧`test_termbase.py`41、52、79、96及154附近的100条计数/强制晋升断言按新行为替换，不保留旧负担假装回归。
2. 五表未知owner外键、非法关系时间、坏中文首锚仍拒绝；现有外键、同形多owner及critical anchor测试继续有效。当前M3输出任一英语值、owner/alias/variant/关系或必要notes改变，当前M3 subject/锁必须改变；不通过忽略差分来保绿。
3. 当前M1或M2未独立accepted时拒绝新M3；新中文输入或输出hash漂移、缺P/C/A、task_id重复、全active覆盖不足均拒绝。保留既有subject/source-metadata/owner promotion、batch合同及M3 snapshot漂移检查；不只验证一个英文字符串相等。
4. 用现有标准入口复验M0/M1既有接受与M2阶段状态，确认G清退未改变正式中文身份裁差、底本、patch或receipt。只在主任务授权的正式落地环境运行，所有本job检查均不替代这些标准验证。

本稿及JSON、自查脚本/报告由`freeze.sha256`锁定，冻结后不再改写。主任务负责独立A和正式采用，产物不自动accepted。
