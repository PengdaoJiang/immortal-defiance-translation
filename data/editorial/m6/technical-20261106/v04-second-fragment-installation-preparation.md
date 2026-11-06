# V04 SU192–195：已裁第二片窄安装准备

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。单片结果已先交根，不等待V05。本件只新增本文；无正式译文/状态/收据/ID、旧锁、代码、Git、远端、派生或writer动作。主任务已完整阅读A处分，本件不作第四次文学终裁。

## 1. 最终组合与责任边界

最终范围4unit、529段（211/167/55/96）、4题、全部notes。组合是原 `v04/read-192-195-20261106/job-01/changes.json` 的7项加 `v04/revision-SU195-P33-20261106/changes.json` 的1项；两者没有交集，共8改、521段不变，不是9改。两路径均接 `data/editorial/m6/`。

原7项SHA `F7CBBAF4EECA0927CE438FBCC1F8008D9060D16677B2B13186F1E4627E78D8A1`；局部1项SHA `E3986BBB4902906F3AA306DB6EB22D4AE70065A01C47EC903E61D28D3C7C9C8D`。每项唯一target/source IDs、field=en及完整before均与当前准备基底准确相符；局部195T33第二句逐字不变。实际变动位置为192T70、193T62/T125、195T5/T33/T70/T72/T74。

实际责任：原P `01a1ae78-ac5f-74d0-a24e-53da4ffd5067`；原C `01a1ae91-4f71-7391-bd8c-60ef4a71059b`；局部P `/root/m6_v01_counter_astra`；局部C `/root/m6_v03_counter_next_astra`；最终A `01a1aeb2-9f59-76c0-9497-12d7731eba5c`。五实际身份均不同，两条有效P→C→A均独立。native canonical身份依实际派发及冻件继承，不编造CLI UUID或续起运行。CLI P/C/A各只有一个thread.started与一个turn.completed，request均completed/exit0，明确请求gpt-6-astra/xhigh/default；只证明宿主请求与事件，不冒充独立服务端模型证明。

A接受完整529/4题notes与准确8改，关闭195P33旧hold，无新mandatory/hold。A原有3处历史notes概述排除及新增192P61“force而非resolve”、193P22“几千而非3000”的资格限制由其领域论证承载；正文正确，不添第9改，不改冻notes字节。旧源未知、命名、voice/disclosure及全部有效限制保留。

## 2. 新增职责原件与直接边

原P同版本检查复用 `next-v02-v04-v05-and-first-c-reception.md`，并实核其当前self-lock仍5492B、SHA `0003EE88F84F0BCB781CDDC00049B011E8841CE6A064ECFF26162181EBB95776`，没有重复其32输入/源全表/上游文学链。

现有 `pipeline_governance.verify_handoff_files` 核新增C、局部P、局部C、A各3输出，并核A明确引用的3个新增角色self-lock。输入只消费真实 `files` 数组；说明型 `inputs` 不冒充引用集合，不改原锁。逐角色将直接输入与已接收的精确path/bytes/SHA集合比较；0表示没有额外未知输入，不表示未检查新角色输出。

| 角色目录（前缀 data/editorial/m6/v04/） | self-lock bytes | self-lock SHA256 | files数/新未知直接边 |
|---|---:|---|---|
| counter-192-195-20261106/job-01 | 6301 | 7F9F203567EF59029BAECD70F8D418B3F9F305C5F53BB70678C4C05875265FB9 | 36/0；1既有pinned边继承 |
| revision-SU195-P33-20261106 | 4865 | B9CB5BB833BDC570939571B78350945D7E50C1D2A5A5EDA7519125CA9CAFCCFC | 16/0 |
| revision-SU195-P33-counter-20261106 | 5734 | 3A78DB2F4D8DB7DEBC5EFDCFD782C55FDF2ADE31C584C7AA2C3613D5143157E3 | 20/0 |
| adjudication-192-195-20261106/job-01 | 10190 | 153C131B7AFA29A8D3DC37A3E6C41FCF0908779122A9970370B83A1EDF23F97F | 49/2；6既有pinned边继承 |

A两条新直接边实际核过：`data/editorial/m6/v04/installation-186-191-20261106.md`，2449B/SHA `84B733FC315127AFC2CA3D5FCA9A5F384CEB9F7C787A90DF138461D6855AF052`；当前已装 `translation/en/units/SU-000191.json`，52003B/SHA `5AB5704B0F918C8360CBA33DEA5210C8CE21F5C5155492BA9DE75C9717003CA6`。旧191 wholeunit的51926B/E70F03…通过A明确edb8 reader承载既有身份，不拿当前稿冒充旧稿，也不判合法安装为漂移。

6条准确pinned身份为edb8的191–195及340d9c4e502b9ae3a60f0f9593f50b4d82941674的0080原producer；其内容身份均与已接收版本一致，沿现有reading reader继承，不重复展开、checkout旧树、全局搜hash或复活build路径。三first-event prefix记录均按原始首行bytes/SHA核合；不哈希可变整日志作冻结证明。

A三输出如下，均由本人确认冻结，hash/bytes实核：

| 文件（前缀 data/editorial/m6/v04/adjudication-192-195-20261106/job-01/） | bytes | SHA256 |
|---|---:|---|
| adjudication.md | 17209 | DCA3568EC0965DC527E9C81506ED60E4D14728A555EB2BBCEEB0CE10FD6369B9 |
| reading-scope.md | 7298 | 9648E1B3003EC9142649CECAE2C952323617C7CC44E8CD0BEC93AE45E9F7AEB0 |
| input-locks.json | 30485 | 0C2EA42DF4AC4A2E5701745DE5CCF202EE7094BEA3B98E15A3203975573E5579 |

## 3. 最终候选一次范围QA与保护

从既有 `data/source/history/source-units-8E0A7047DCB2.jsonl` 和 `paragraphs-BFB1F7BD9B4C.jsonl` 只选择4unit/529个已有稳定源ID，核有序唯一覆盖、非空英文、源段hash及源单元hash；无源重建。内存加载最终4对象，status投影仅当前header＋这4条draft行，调用现有 `validate_translation_units(validation_only=True, pilot_entry_authorized=False, formal_entry_authorized=False)` 一次：valid true，4files、529/529完整覆盖、0errors/0warnings。validation-only不独立授施工或文学权限。

原7改候选canonical与原C锁相等；加局部1改后的4对象canonical与新A锁逐个相等。反向恢复全部en后对象完全等于原base，因而题、完整notes、状态、所有其他字段和顺序均不变。195T70/T72/T74合计4个`Xu Liguo` token精确核合。13个完整已准carrier对象与base全部相等：192P182、194P4、195P52、193P28、192P92/P94/P95/P98/P99/P100、193P89/P102、192P202。没有把13对象当新文学门禁或重裁其内容。

| 单元 | 最终完整对象canonical SHA256 |
|---|---|
| SU-000192 | 9015201E5A9AE2CBC32EE9F0A30BBD955C282EAF1DD0F31553AFB14CFF408736 |
| SU-000193 | C017E5097DFD6D9B82FE13D572B7ABC7AD3B975EB0BD90174FD20636F4F11B6E |
| SU-000194 | 1F8980067833816E3F6407FCF6F0806831D6D85D5533CB3451F433D23BB62E19 |
| SU-000195 | CE73A4AA972D3A9EC363EEBCA523419C096701EF9171E1A1C633E398210BA12B |

## 4. 实际3个raw payload

UTF-8序列化严格为 `json.dumps(candidate, ensure_ascii=False, indent=2)+'\n'`。以下before指本次准备核验时点；根随后合法安装后不再要求当前仍等before。SU194不写，保持17778B、SHA `B7C3F84D55BC47CFEE486A1651DEC2A1FD8F0E70DDA3D0ACF430E1F70874DBD4`。

| translation/en/units/单元.json | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000192 | 67912 | 1B77952B6F876846F255B4FD1C59F9C0AFAC3A68F6DAC8800F60CE4BDA98762D | 67924 | 4429A5F80FEB01B05ECDD7F97005A52AE992ECA224634A80DE89B8AC47814F81 |
| SU-000193 | 52399 | 3324F556F0B017119FE2236F68B8A187B67138162C4A01B5D7EB7F2EBE501656 | 52389 | EB298030137BC06BAFED21EFAAA8F2D22B9D8B3413A80C35F7F9AE2A92F62DE8 |
| SU-000195 | 33299 | 4CD8845CA05DA1D7DCD81BC653929BF425236D43391D63BFC25CD01F6F50DFAA | 33340 | CFC96E60EEACBC50BFC8590DF7D4AC3136FA22CCB3FAACC9A740CC209A31C4FB |

`_prepare_install_evidence_handoff(payloads, None)`只读预检通过，未调用writer。根可沿现有atomic writer重放准确8改、核before及上述已过QA对象后写3件；postverify只核实际raw bytes/未变字段与保护文件，不同态重跑529QA。所有unit及status保持draft，TR-V04.m6仍not-started；不因分片A升级整卷，不增fragment receipt/subject，不改M5、metadata或正式收据。

本片技术准备无阻断。报告之外没有新增helper、脚本、候选镜像或其他系统；下一已授权任务另作独立报告，不改本文历史字节。
