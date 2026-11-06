# V09 SU1123–1130：已裁首片窄安装准备

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。准确单片ready及四payload已先交根。当前仅M6、无暂停，根唯一正式组合/安装出口。本件仅新增本文，不改正式单位、源、台账/收据/状态/ID、P/C/A原件、代码或Git；无派生/互投、远端、M7、全库QA或安装。根已完整读最终A及reading-scope，本件不作文学校验或第四次裁判。

## 1. 准确冻结与真实独立身份

P `01a1aed5-8f80-7171-bb29-9e91ea17e997`、C `01a1aee6-fc15-7b40-98cd-8458fcac3dae`、A `01a1aefc-e149-7832-80ca-5ee7b7a852ab` 三真实UUID彼此不同。各实际第一条thread.started与自己的request、输入/输出锁身份吻合；request均completed/exit0，明确请求gpt-6-astra/xhigh/default。只核宿主请求/事件，不伪称独立服务端模型证明或旧身份续起，不冻结可变整日志。

| 角色 | 首event bytes | 首event raw SHA256 |
|---|---:|---|
| P | 77 | 64CC13FA93C25F4FB7C325417174C761A5EC39558C1977F8DBC6D2B4A7BEAE94 |
| C | 77 | B7FF3B3D15C599F1C3A059872439FDCD38845A0B320918B46DB3093C601C824C |
| A | 77 | F19A8FC51708FF714727AA144E5CFC95ECCD410F7A6A7A4C880D9AD68465D3E1 |

P的producer-reading第74行本人明确确认完整候选、实际阅读范围和准确三输出；C/A author_confirmation也明确本人确认准确三输出。三self-lock与9输出均实际核hash/bytes，使用现有 `verify_handoff_files`。P self按C producer_outputs、C self按A locked_counter_chain的准确引用核合；A self为本次所选实际原件身份，不自循环嵌hash。

| 角色目录（前缀 data/editorial/m6/v09/，文件output-locks.json） | bytes | raw SHA256 |
|---|---:|---|
| read-1123-1130-20261106/job-01 | 5690 | 4898F4F2FB14EFE99EEA1BFB3AE63D65C25325105A7602AF9BAB15F400417E1C |
| counter-1123-1130-20261106/job-01 | 3680 | 50155B8349F7C90389415B1B0D4F3E65320A9077A50E71F709D41C846F086A88 |
| adjudication-1123-1130-20261106/job-01 | 4662 | 3402D5024061505FA45E711D5144B1211B976250C402DC8B38A294F553CB159B |

A三输出的准确身份如下；P/C其他输出直接保留各上述self-lock所列集合，不另复制整链：

| 文件（前缀 data/editorial/m6/v09/adjudication-1123-1130-20261106/job-01/） | bytes | raw SHA256 |
|---|---:|---|
| adjudication.md | 16325 | 0B8344DBAA44EDFA292E3C8245197C32BF359F249BD961C45707EE26E0360244 |
| reading-scope.md | 7054 | 2605C53F310443561C5724D2579B8CEEA0805B25B60A37AD274F507320E4F8CA |
| input-locks.json | 7331 | EDB4CA8BE19E8C052FD535F648948652676F6F4073B722EECBDBBDBC5B942A43 |

## 2. 必要直接边与现有表reader

P实际输入为26项`inputs`、4项`explicit_judgment_readers`、8项`english_bases`、2项`adjacent_inputs`，共40个准确直接引用。本次与本辅助已完成V07/V04/V02/V05原P、V01局部P、V03第二P所核相同path/bytes/SHA相比，P26项中14项复用，12项实际新核；4reader中3相同复用、1新核；10个target/neighbor raw均实际核同。不搜索全库hash、不读整entry/backlog、不恢复build。

12项新直接边准确选择器为冻结P `input-locks.json` `/inputs/4`—`/inputs/9`、`/inputs/13`、`/inputs/17`、`/inputs/21`—`/inputs/22`、`/inputs/24`—`/inputs/25`。其原件20568B/SHA `D27D03BBA634742C6CC75F819654FC69B5F9B691153517B8DBF4AF93AD521453`：包含本域M5 notes/卷责任、四界P/proposal/C/A、0080当前实际用例、OTHER A、allusion两原件及两现有reader代码。只核必要版本，whole-file hash不冒称全表文学阅读；所需实际scope仍归原P/C/A。

新reader为OTHER cultural producer.reading，953948B/SHA `7760A0FA631D7BF0C8EA58B9B59C40BEAE09907573B055393102D85A0FC7AC1B`。四reading文件及其`original` path/bytes/SHA、`source_git_commit`均与本片明确绑定相符，指向0080/81、MATERIALS/141、OTHER/14、ABILITIES/22，源commit均340d9c4e502b9ae3a60f0f9593f50b4d82941674。原blob等价检查继承有效锁定P/C/A实际核验；本辅助不重新执行四个Git原件展开，也不宣称新读取其整包原文。没有递归旧history树或假造地址。

C的4项producer_outputs＋25 inputs＋4 readers＋8 bases＋2 adjacent共43项，在P必要边/输出核入后均为同内容身份，无额外未知输入。A不用再抄整表：它的 `exact_input_table_reference` 精确指当前C `input-locks.json`，20101B/SHA `B80E07C178BE5BFC8AD7459120D977BF6F86EC9624DDBCD595B7CAFCE7C59071`，明确选择 `/producer_outputs`、`/inputs`、`/explicit_judgment_readers`、`/english_bases`、`/adjacent_inputs`，另直接锁四件C。该引用与实际已核C原件及五准确集合相符，A没有另外未知输入；不将A的小input格式误判缺全链或要求重签。

八current基底raw与P/C/A明确edb8身份独立核同，历史Git比较按实际P/C/A核验继承，本辅助无Git调用。邻1122P64–68及1131P1–3共8段只作接缝，排除于424；两邻unit raw身份核合，不授整邻章接受。

## 3. 准确四after及完整notes保护

范围8unit、424段（53/49/44/56/59/51/58/54）、8题、全部unit/segment notes。组合严格为八精确基底加 `data/editorial/m6/v09/read-1123-1130-20261106/job-01/changes.json` `/changes` 四en；3744B/SHA `230EC1C6B45D5C6BDCA2B57C03BE442D496583284EED9E9DC387A4CA15810D48`。每项完整before、唯一target/source IDs、field=en及指针均准确，只用本人完整after，不增第5改。

| 目标/源对应 | 实际en指针 |
|---|---|
| SU-001124-T0012 / P0012 | /segments/11/en |
| SU-001125-T0009 / P0009 | /segments/8/en |
| SU-001126-T0022 / P0022 | /segments/21/en |
| SU-001128-T0001 / P0001 | /segments/0/en |

反向恢复四en后八对象完全等于base；因此其余420 en、题、全部notes、段序、源hash、draft状态及所有非en字段不变。1123P30四界注连完整carrier及三项限制、1126P20许/孙、1127P41卢海/卢迪的完整segment均逐对象相等，不猜补中文、不删除限定。以下是三个**完整**notes字符串的UTF-8身份，不是节选替代原件：

| 完整joint target | note UTF-8 bytes | 完整note SHA256 |
|---|---:|---|
| SU-001123-T0030 | 448 | 40BA7A816C92A70F76FDD7CFF86FB9975E468188CAF9EFD96459AF582E49C157 |
| SU-001126-T0020 | 239 | 960FFC248978AB9FE60389203370254D9DA60C5A77BC4495B70090AFCBE0047F |
| SU-001127-T0041 | 227 | D03184B253057D9EDA75A3DCB258F0C6F040D5687D05D2F7454AB29C5E5ACCC2 |

1126-r2的T35 `she could detect`保留；1130-r2的T40/T49两处`Summon the Rain`保留，三个完整segment均与base相等。旧M5责任、四界原P/C/A、三处源未知、名称/身份/观察范围及全部实际条件保留，不由本辅助改判。

## 4. 424段首次且唯一一次最终scoped QA

仅从既有source-units/paragraphs领域原件按稳定IDs选8unit/424段，核每段critical hash、有序唯一源覆盖、单元critical绑定与非空英文，不重建源。内存候选仅上述八对象，status投影为当前header＋8条draft行。现有 `validate_translation_units(validation_only=True, pilot_entry_authorized=False, formal_entry_authorized=False)` 首次且只运行一次：valid true，8files，424/424完整覆盖，0errors/0warnings。

八个最终完整对象canonical hash逐一等于原P本人self-lock `/candidate_units` 声明；未把对象hash当安装raw格式hash，也不新造fragment subject。现有代码/接口测试继承既有结果，本次没有重跑测试、全库QA或同态424QA，validation-only不另授文学/施工权限。

## 5. 四实际payload及四不写unit

UTF-8严格 `json.dumps(candidate, ensure_ascii=False, indent=2)+'\n'`；before为本次准备核验时点，根随后合法安装后不再要求current仍等旧before。只写下表四件，精确原after与八题/全部notes没有额外排版字段值变动。

| translation/en/units/单元.json | before bytes | before raw SHA256 | expected after bytes | expected after raw SHA256 |
|---|---:|---|---:|---|
| SU-001124 | 17680 | BCAF0B0287147D9A9D5C937F1DA0239C68544B8C2B301E1B1F334323E7755B02 | 17684 | 0D630A74F8F098330274C65D546344F826943E59ACF69F4A4DDD26D5925F4DBC |
| SU-001125 | 16536 | 3A392F69CF411BB07825039B97482813469B915D0FDD71B3009CF5B5A5B37DE5 | 16550 | DD1DEE766D6AC4A050C1D8D73B4BC9AF26A6DDAE87AF25EEB335DFC389CDE9CC |
| SU-001126 | 19556 | DE028BA9304B454E184FE9F0CF1CC0037811A3C03C402691844FC24B021E6D8B | 19560 | BBCB9B597D0341A36AE499A1E9BCF1A20C74A19A08A0D02A75447F9F20ADB62B |
| SU-001128 | 18152 | 9BFC2260757944A31C39AF89C39544D3C3F9D0A0AA5C8EAB6B0EDD552CC5DD4A | 18162 | A5F0F09BB97726EAB1690EEA1DF4563C3890F0F31A0278C5D09D03058246180E |

| 完全不写unit | bytes | 保护raw SHA256 |
|---|---:|---|
| SU-001123 | 19301 | 0AE91006F2B382E4F24F0E981D2C19CEBB1C2056CFD2924CCA4ACFBDBD458521 |
| SU-001127 | 19867 | 62D96903755B08450737BAB32EEC8E6ED0ABFB96C889F180E7B574AF3FEDB327 |
| SU-001129 | 18935 | 99AD6108F0166D7E3862A8F0EFEEA1F5492AAC9BADD529C3822FF701BA112F21 |
| SU-001130 | 18876 | F10ADD1C6A518909C353FFFEA1110730C00AC69BBB22C994DBA035E47225B195 |

## 6. 保护输入与现有原子接点

M5仍继承676cd0d2361d45efea7d6967ba5e46fd247fc569。源身份沿既核相同版本：`data/source/history/source-units-8E0A7047DCB2.jsonl` 1370066B/SHA `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`；`paragraphs-BFB1F7BD9B4C.jsonl` 80836528B/SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；`zh-critical-B180D6461297.txt` 20375184B/SHA `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。不修改用户clean baseline，不重hash全源当新文学阅读。

本域完整M5 `data/editorial/m5/local-20261030/v09-1123-1130/production-notes.md` 实核23545B/SHA `86F568699B508A736200824BC4700647D5EE4D9920BB63CAE7740BED540507C8`；卷dossier实核38636B/SHA `CBC6B50B9A5FC84811865B0ED29FA0CCD1D7AF603174A98B06A8CD2C75844818`。四界四领域原件保持P inputs/6–9所锁版本，不因本次M6差分改写。

以下控制文件在准备时点只读记录供根保护，没有修改；只写四unit不应改变这些文件，若根另有合法正式变更由根协调，不冒称本文授额外权限：

| 文件 | bytes | 准备时raw SHA256 |
|---|---:|---|
| data/alignment/status.tsv | 756146 | 045FCF5A0B05D9A4D499D25AF2A19E631226DFD3FFC293E1BACB6E90FB9C583D |
| data/editorial/translation-work-packages.json | 11964 | 21A632DA6AE84C53A91A2E8DA39C8A571185B2FADF4B41C899E73A0A9176B221 |
| data/editorial/m5-full-draft-snapshot.json | 602430 | 3E224D1F94F4E2829D60A7E3B89B1B3378C8A6580F4C880BEEC79BC65B33A794 |
| data/editorial/full-draft-approval.json | 1685 | E03297A258F28789DF65CA536D8B1C69DCE1279A496AE6315071668BFB313C36 |
| data/editorial/bilingual-edit-approval.json | 358 | 42973B6E5B7427E08090610B96D7266452C9DE5730C0C4F2250AF5D85537C278 |
| translation/en/metadata.json | 5425 | 2C1A10215BD1245D7D94BAF14DBD5E58503B0387DD6BA79114014F972D34226C |
| data/governance/task-receipts.tsv | 2068249 | 83AB7FDF74F099C1B8D0C6ADFE384236321EED0F24CF618B574B93A57C36B7F2 |
| data/editorial/patches.json | 200802 | CDF90672DFD571B45CC2343DF85C199446D38F3B8C7B49487DAFE507CA1FD08E |

当前8unit/status均draft，TR-V09.m6实读仍not-started，三个卷级receipt指针仍null；不因分片A升级整卷，不新增fragment receipt/subject。

`_prepare_install_evidence_handoff(payloads, None)`只读通过；没有调用writer。根可核当前before、重放冻结P四after并核上述已过QA raw身份，沿现有 `_install_with_evidence_handoff(payloads, handoff=None, verify=...)` 原子写四件；已有原bytes捕获与进程内校验失败回滚保留，不夸称崩溃事务。postverify核实际payload bytes、未改字段/四不写unit/控制和M5源保护，不重跑同态424QA或整链。必要文学判断仍在准确P/C/A与M5领域原件，不新建证据镜像或framework。

本片技术准备无阻断，报告冻结后停止，仅此片，无新增队列。
