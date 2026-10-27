# 旧资产D1独立C反审

结论：**modify；P不能按原“消费视图”方案直接实施或计作实际清退。** 133组notes折叠提案全部reject；61项来源前缀删除的文字本身可删，但落实方式须modify，当前旧行不改、实际精简数为0；三项历史decisions改为沿用现行已生效规则，不覆盖旧行、不追加解释段。保留四表证据的处置可承接，不等于重新接受其文学或来源结论。

本稿是独立C，待主任务另作A及正式处置；没有写正式表、receipt或gate，没有作文化事实考证或英语命名。P真实任务为 `01a10431-51d4-7c33-8d96-b7184ab00948`；本次C真实身份只由宿主的本次 `thread.started` 绑定，本稿不从owner或继承环境ID代签，也不自拟UUID。

## 受审锁与实际覆盖

已先完整读取仓库根AGENTS.md及固定instructions、scope；当前执行入口仅使用宿主摘入的现行全文，未重读该页或历史。D1输入仅取07:17:48冻结snapshot_root：

`build/cli-construction/legacy-assets-20261004-inputs`。

| 相对路径 | 行数 | SHA-256 |
|---|---:|---|
| data/nomenclature/chinese-origins.tsv | 3762 | 1C91EB38DD0B87D1913ADAC2D7B5EE3579BF0D680CCC1EF7390D361C188676A2 |
| data/research/sources.tsv | 74 | E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66 |
| data/research/claims.tsv | 5 | F8D6F336729CF4A002EA7EC2070D0237AFC9D8197A98528F87DB023A5FA48F47 |
| data/research/decisions.tsv | 9 | 26E58DDE3C0367FD69EA2665D3205814E481EFD6E5C86B28DED163CC99D2C6C1 |

P的两件锁稿均完整读到、哈希匹配：

- `build/cli-construction/legacy-assets-D1-screen-20261004-a/job-01/proposal.md`：`5E6AD59337828466A6CB27F0F88A2617D66A5ED67F3E24D44F18EDDEE3E5C55E`。
- 同目录 `edits.json`：`AF6B03D952563631A4577AF4D05424D81F0D1B7C3985A4BDA14A3652621AC64A`。

本C逐组读了拟变动的133种完整notes及其精确claim范围，逐项读了61个来源notes的old/new，并核看74行来源的资格、用途及限制；5条claims和9条decisions全文已读。机械核验覆盖四表3850行、所有拟变动的ID与old文本，不是抽样批准。独立意义审核的origin范围是拟操作的133种notes，**未独立逐一重读另外239种单行notes的文学含义，也未逐条复证3762项claim或372种保留语义**。P对372种的自述不转记为C已审。

精确处置见本job的 [corrected-edits.json](corrected-edits.json)，SHA-256：

`F33EBFE2F083585D9C501EDE7AFE93BDEC95E6C350C8A0D52986634BA3D587C0`。

该JSON是本次反审的可核对附件，不是新管线输入。每项保留P锁内JSON指针、完整old、P拟议new、C实际new及IDs；`production_file_edits`为空，`apply_now`均为false。C实际new等于old表示本次不得回写旧表；来源的`producer_proposed_new`另存已经核过的前缀删减文本。

## 133组notes：reject原执行方案，保留证据限定

组1—133精确映射3523个不同claim_id，无漏入、重复成员或跨组重叠，old与冻结行完全一致，P每组new原本也等于old。剩余239行是不同的单行notes，不在删减范围。3523行中2051条为supported、1472条为superseded；部分组混合状态，例如第5组29/1、第7组26/2，第67组239/20。同一notes不能成为合并claim、源资格或现行状态的依据。

重复内容有两种实际用途，均不能以重复为由丢失：

- 第2组只让上游承担修道／悟道义域；第131组ZHOR-001608、001610只支持“罗睺”共享构件，不混同人物、凶兽和佛典身份；第133组ZHOR-002425—002432区分传统词形／义项与小说具体机制、反转。这些限定须随实际采用的证据保留。
- 第64、67、128、132组等限制本地证据的证明范围；迁移、replacement及lifecycle文字则说明历史版本，不是现行继续回读全书、证明首创或穷尽考源的任务。尤其第129、130组ZHOR-000007、000008、000023、000024中的“研究义务”属于已经superseded的历史行，不再据此派工；其原典义域及不为“道”的每个实例预先定性这一限制仍有用。

否决的是“新建或假定一个只显示一次的视图就算清退”。已有标准消费点为：

1. `scripts/novel_pipeline.py::nomenclature_markdown` 的v2分支（核见9104—9116行）输出阶段汇总，没有逐行origin notes展示，因而没有P指称的重复显示可直接改。
2. `chinese_projection["chinese_origins"]`（8918—8923行）保留完整行参与证据投影；它不是共享notes读者界面。不能借清理改此投影、丢掉notes、另造查表层。
3. 旧origin迁移约束（15416—15446行）禁止同status行改notes，也禁止回写既有superseded行；只有真实修正链可按受控方式关闭旧claim、追加新claim。不得为去重制造替代claim、改状态或重签整表。

因此本批origin实际删减0行，旧行全部原样保留。现行工作按已裁v2处置、必要锚与锁定证据读到所需限定即可；无关历史工单不是默认重读入口。固定输入扫描和机器哈希仍可完整读取历史表，这是身份/完整性校验，不是把历史行恢复为文学研究配额。没有可落实目标的133组展示请求在本C按reject关闭，不转成新的待办。

## 61项sources：modify，文字删减认可，当前不写入

61个精确source_id、完整old和删前缀后的文本均在附件逐项列明；selector与冻结表所有匹配行完全一致。唯一删去内容是：

`Formal M3 normalization of discovery source vocabulary. `

含末尾一个空格，共56个字符。该句只叙述历史格式归一流程，移除本身不损害来源意义。61项的其余notes后缀逐字保留，全部其他字段不动。尤其保留：

- 原classification及枚举补充，不以此重新认证来源资格；
- 精确定位与“没有单个可用词条”等可用性限制；
- allowed_use中的非固定时长、非小说境界名、非身份等同、非提前披露等用途边界。

没有将既有《仙逆》英译禁源扩展为禁止合格古典译注、专业英语词典、研究论文或机构术语材料。它们是否真正足用须由适用阶段按具体证据处理；本C仅审元数据删减，不打开外部网页、不新增或批准英语候选，M2继续不以英语候选作判断依据。SRC-M3登记不等于每项必须复用、来源已受审或M3已通过。

实际落地受当前已有路径约束：`_validate_m2_repair_source_registry`（15764—15785行）要求候选 `research/sources.tsv` 完整、同序、逐字段保留正式旧行。当前v2报告又不输出这些notes，故原“consumer-view only”既没有目标，也不能通过把正式或候选61行改短来实现。此处P的“不要求管线改造，只由读视图落实”不成立。

C修正为：**当前61旧行保持，文字层删前缀判断可供已有的新写且未锁来源说明按需消费，未指认实际目标前不得计为清退**。不得因此启动M3、建新视图、改兼容层、让旧任务重签未来格式或新增必须完成的后续清理。附件有短文本供可审计复用，但本C不把它虚构为已落地成果；当前实际精简0行。这项边界同时适用于另批候选承接，不能由候选把旧表任意重写。

## 三条decisions：modify为已有规则消费，不增贴防御段

三条历史字段均完整保留；附件逐条给出P old/new及C的原文保留结果。现行入口已足以决定执行，无须用更长的新解释覆盖旧决策。

| decision_id／字段 | 旧义务的实际现行去向 | 处置 |
|---|---|---|
| DEC-SOURCE-0001／consequence | “删除既有外部来源记录”不再泛指所有外源；按AGENTS及宿主当前入口排除既有本书英译和平台目录，保留M2中文外源及阶段通过后的M3合格专业英语研究通道 | modify；不写历史行，不加入口段 |
| DEC-WORKFLOW-0001／decision | 旧2093范围N0复审／恢复和把N1限为纯书内工作的读法不再产生派工；现行v2全池去向、有限外研、独立审裁、接收和M3次序继续执行 | modify；不重审TP/N0，不将退休历史标完 |
| DEC-STRUCT-0004／consequence | 旧“阻止高严重度文本闸门关闭”不另启动M1恢复；具体来源条件已有unresolvable终态，保留不删、不并、不猜题及歧义 | modify；不把M1 accepted作为绕过其他真实闸门的理由 |

第二项的实际消费点已存在：当前`data/nomenclature/manifest.json`声明`zh-external-screening-v2`；其指向的`data/nomenclature/input-dispositions.json`是schema 2。当前`dispositions`仍为空，说明受控装配未完成，不意味着既有文学工作为零。标准v2报告已明确“历史N0台账保留，本报告不重验；旧2093范围N0复审/恢复义务已退役且未记为完成”，不需要再加第三套解释，也不因本清理放宽M2实际接收条件。

第三项作了具体而有限的依赖回查：`ISSUE-BOUNDARY-0001`在issues中仍是detected；issue-scopes把SU-001377、SU-001378、SU-001379列为`unresolved-source-condition`。当前zh-review三行均为`unresolvable`，指向同一既有M1链（producer `RCP-20261003-4120`、counter `RCP-20261003-5120`、adjudication `RCP-20261003-6120`），notes明确保留原貌。标准M1校验（5175—5203、5287—5305行）对这种状态核issue链接和限制；没有因decisions的该句再执行“重开M1”。只核此三行的现成处置与消费逻辑，未重研章界、未宣称根因已解，也未对上述M1链重新作文学接受。

`decisions.tsv`本身是来源结构政策、目标语言的门禁锁输入（1073—1084行），不是逐句命令解释器。对scripts的精确检索仅发现这两处文件锁引用，没有三个DEC ID的执行分支。保留旧正文与现行不再执行旧义务相容；现有锁无须为了新说明重签。

## 其他保留、依赖与交付边界

五条claims的原作者措辞、局部代际/星级/称谓、闯层记录和防止全局替换的限制保留。它们的verified是历史字段，本C没有从原文或清理日志重新复证，日志仍不是小说语料。其余六条decisions及13条非SRC-M3来源不作删改。

实现依据只局部回查了标准管线、当前manifest/input-dispositions，以及上述1389三处现成M1行和对应issue链接；没有打开P未涉及的文学链、扩查候选origins、读原著或重筛TP。这些活跃文件的读时哈希列于附件`implementation_dependency_observations`，只证明本C当时看到的消费行为，不将它们替换成D1冻结输入，也不冻结或改写其他线程的工作。标准管线读时SHA为`E2B331DC97B0E7DE24F71423D4031BFF76408B2E2EE81A61AB1A672215A07912`。

交付自查针对本job附件结构、全部精确成员、来源前缀差分、decisions原字段、P锁和四份快照哈希进行；未运行会重建主线的管线命令，因为本C没有生产修改。未派辅助、未外查，写入仅用apply_patch创建本job两份交稿。宿主维护的prompt/request/stdout/stderr/result未写入。

本C完成了受派范围的独立审查，**没有完成133组展示去重或61行来源清理的实际实施**；不应以3523或61作为已清退数量。主任务可据本C明确拒绝无目标视图、采用已有规则对旧义务的处置，并保留已核短文本的边界；无需为这些拒绝项创建补做任务或阻挡其他文学批次。三个真实任务的A及正式接收仍由主任务完成，本job在自查后交审冻结。
