# 后续三份已 A 片段：窄安装准备

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。按 V01 → V04 → V05 顺序逐份准备并先交；不等全部完成才放行主任务的独立实际写入。本文不代根读取/重裁完整文学处分，不是正式安装、片段 receipt 或新 subject。

范围仍只 M6。此前 V03 SU128/129/130 已由根报告于02:10:14Z原子安装，等于前稿的三payload，保护通过且没有重跑428QA；本辅助不回跑、也不改前安装准备稿历史字节。已合法安装的旧 P/C 输入若 wholeunit bytes 变化，不能拿当前路径当原字节否认原锁；必要旧版本只走明确edb8 Git或实际未变接缝。

各片使用已有 `validate_translation_units(validation_only=True)` 一次最终候选限定 QA：现有源记录构成 assigned Corpus，目标glob/load_json只在内存选择准确base＋delta，status只投影当前assigned draft行。没有重建源、全库QA、新脚本、新代码或候选镜像。实际序列化统一UTF-8 `json.dumps(candidate, ensure_ascii=False, indent=2)+'\n'`；下表 after 是准确 raw bytes/hash，不是 content hash。旧格式不同的文件可能重新排版，全部非en字段值、源锚/状态、章题和完整notes仍不变。

原子入口仍为已读过的 `_prepare_install_evidence_handoff(payloads, None)`（只读，返回None）及根专用的 `_install_with_evidence_handoff(..., handoff=None, verify=...)`。本辅助从未调用writer、改正式表/ID/Git/远端或派生。根重放exact delta、核真实before及已过QA对象后，只须postverify最终raw bytes/未改字段/保护文件；不再同态重跑范围QA或全链。包和status不升级，不创建fragment receipts/subject。

## 1. V01 SU7–14：单片已就绪先交

范围8unit/256段/8题，exact P 七改。三真实角色：

- P：`01a1ae69-228b-7113-9450-760fd72952f1`
- C：`/root/m6_v01_counter_astra`（真实native canonical身份，不虚构CLI运行/续起）
- A：`01a1ae91-4f3d-7740-bf59-fcc4c02fe055`

三者不同。新 A output-locks 为 `data/editorial/m6/v01/adjudication-007-014-20261106/job-01/output-locks.json`，6021B、SHA `7510F4C7596E4FDF8F29D68BA0BA5724FA28B94350237D481535D61F26C08F1D`，与根指定一致。实际唯一 thread.started/turn.completed 与host completed request吻合，requested与args均Astra/xhigh；不是服务端不可见路由证明。本人最终确认及无mandatory/hold的精确处分已核到表示层；文学理由由根实际读取，本文不作第四次A。

A31输入与已有P/C有限清单/输出版本比较，29项同hash/bytes复用，只新增并验证2项：

- `data/editorial/m6/v01/counter-007-014-20261106/output-locks.json`，4193B、SHA `491AEFD82EBF1167C4E144ACEB7B82E51D187FA6C065987E1EEE0B1667557EF7`。
- `data/editorial/m6/technical-20261106/next-v01-v03-producer-reception.md`，10276B、SHA `B2079D8FDF88C2E45D6F073C16DF60A8544D466795ADF75A5CE06B8D54EFBBD9`，只消费原V01机械接收范围。

新A三输出均当前hash/bytes核合：

| 路径（前缀 data/editorial/m6/） | bytes | SHA256 |
|---|---:|---|
| v01/adjudication-007-014-20261106/job-01/adjudication.md | 19523 | 367F6268A5B3E1961C4AA89EEF376029760406B91A8EB82B3299209B72823461 |
| v01/adjudication-007-014-20261106/job-01/reading-scope.md | 6792 | C8E8BA8B82BE40BBB015AF47FB7EBDB3FAF4D24ADD802D87267A12DD1A36263B |
| v01/adjudication-007-014-20261106/job-01/input-locks.json | 18184 | 2D56844ABE6F22705EE8F794DF5FD5202C157BCD2CCED251A549A9B9A6016176 |

assigned八目标before均核同P明确edb8基底锁。SU6 wholeunit已因前片合法安装变化，**未要求它等于旧wholeunit hash**；仅将本A实际边界SU6P23–26与明确edb8原件对应完整segment比较，接缝值相同。没有改旧锁或重审接缝文学。

最终候选只重放原P七exact before/pointer/target/source-ID后的en替换。其八个 canonical content hash仍完全匹配已冻 `v01/read-007-014-20261106/job-01/input-locks.json#/validation/candidates`（该文件SHA `7CA0871312A8624354419AF1D6E764779131CEB5DB40277C75B5AF0F24B97DC5`）；不另造候选hash体系。一遍现有scoped QA：8unit/256源段/8draft行，valid true，0errors/0warnings。完整notes/题与全部非en值不变。预检后八份目标仍是before；实际写入仅5unit，7/10/11不写，TR-V01.m6仍not-started。

| 单元（translation/en/units/ID.json） | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000008 | 10398 | D79684E65AD0BB1A416458B0BBE3413C7B02184066D0E7FBCC7BBFC1046C5889 | 11777 | B940E26B92D6DA381C920473A2629EE395F30BC28F84B1D0253643BB2541D2DA |
| SU-000009 | 12203 | F1B578696F584C729DF010824B0A1451E6751470FDDC88BA4D33F0F9E0C6F3B6 | 12200 | 6E7ECE6AF5111B7002C8B5D469EE18FF582175C8C226C2187F37B230FCA0AFAD |
| SU-000012 | 11513 | DBD8688F8F88F7D0B915807C32296EAB953B85621BDA9CB529B8B53646AB8654 | 13217 | 95D6A5DA99F63AB8BDFC6755D369594438AECF3B92C8E38E65BC6DE569E827C1 |
| SU-000013 | 10915 | 90A8B32A9F72E750DEBA1BC11A2F718E0BA41ABAEA43D210DCDD95EE3638A4B2 | 12445 | 00740EF31ADDEC3ED81663F9DC8926D9C3494252FE89CD04C668306EB1017BE7 |
| SU-000014 | 10495 | C13C1D0A807310B181C12C1127188394C16D78A0415C494CAF0BE07740F7A83D | 11973 | AACD3926356F5AAC5AA5595B7C6980981E0F780FDE07F8B15362A0857B8F4313 |

本片已单独交根可先安装，不等待后两片；下续各片只新增自身必要A边及最终QA，不重复本片。

## 2. V04 SU186–191：单片已就绪先交

范围6unit/537段/6题，exact P十一改。真实P `01a1ae5a-ea2f-7f33-bc75-04f417840f64`、C `01a1ae73-0a29-70d1-a73f-3827bacd287a`、A `01a1ae91-4f33-7cb2-b2c6-9545c949cf70` 三者不同。A output-locks 为 `data/editorial/m6/v04/adjudication-186-191-20261106/job-01/output-locks.json`，3901B、SHA `01C6FA0CE58FFB2908B4CCC5BE28F12AC551A0036261F91378C6122CEEB8C67A`，与根指定相同。本人最终确认、accepted indices 0–10及无mandatory/new hold在冻结原件中明确；根另读实际文学理由。

实际唯一thread.started/turn.completed与completed request一致；requested/args为Astra/xhigh。新A第一身份行77B、含LF，SHA `D88A55389B37A03DED0CC08282BC7CD886D1FDF2E808D33971B42512F6FA262E`，已核，不重新要求旧P/C运行。A47条直接输入中46项同已核P/C准确身份，只有C output-locks为新增直接边：`data/editorial/m6/v04/counter-186-191-20261106/job-01/output-locks.json`，3082B、SHA `CB5136A67914DE7DE17CD2A03B2DF0FC3842504C3199C9FE1E8590EB94D1B75A`，已核。无全树重放。

| 新 A 输出（前缀 data/editorial/m6/） | bytes | SHA256 |
|---|---:|---|
| v04/adjudication-186-191-20261106/job-01/adjudication.md | 18534 | 9241FEA3663ED4FB33FAD224BC30301A83CAE4AAAEAEA159CE98017EE176E69E |
| v04/adjudication-186-191-20261106/job-01/reading-scope.md | 6442 | BDDFBB912BF59057EC447D679DEAFDCF8CAA72CA9A4625525F8AA38BE9A75516 |
| v04/adjudication-186-191-20261106/job-01/input-locks.json | 22683 | 95F1161BE6EE779C5A560BD58EE65D789D43253A7032655AD8D4F268DC264657 |

六份assigned当前目标核同原P锁，重放十一项path/target_pointer/target ID/source IDs及exact before，所有非en值、题/完整notes/源绑定/status保留。一遍现有scoped QA：6unit/537段/6draft行，valid true，0errors/0warnings；不重跑P/C全链或其他片QA。实际只写188/190/191三unit，186/187/189不写；prepare(None)返回None，未调用writer，检查结束时目标仍before、TR-V04.m6仍not-started。

| 单元（translation/en/units/ID.json） | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000188 | 18250 | 1B1794D6BDFEC42AE07F6C4C6C6B292D6C9AC5BAB144A11C17E771A37A9639C0 | 18261 | DBFA8EB7BF42DC697F6EB8F53617B83602EA9129562548D7568DFC3B604887A1 |
| SU-000190 | 33705 | C9C521A5925BCAC069E1C02B62B52C2594240276FF1698A769C596B7E5CB3DBC | 33740 | CCE7EDDA6240482AF46FC370D35C5102E45E5F138E2C6A5F805D4500B8C544EF |
| SU-000191 | 51926 | E70F03C257BAB24A02AABBC8FA602D3FA45EAB507687BF65C5A32F63A58B1273 | 52003 | 5AB5704B0F918C8360CBA33DEA5210C8CE21F5C5155492BA9DE75C9717003CA6 |

一次最终QA的完整六对象 canonical content hash（不是fragment subject）：

| 单元 | canonical SHA256 |
|---|---|
| SU-000186 | B13AA002A58A82DE8C299B84FE84FC3A45603FD5E51F415D28DB49FAABDCE749 |
| SU-000187 | 3E14A934F59EBFED239A1885EC4DC1A49ADDDC8838404C30D8FCD2773BF772FA |
| SU-000188 | DD055124735DA776125AB0D3C257E987B15D07776CC2985901BCC16368A7436C |
| SU-000189 | C851002D78C307B8B1DA4E2AE06CA3977969489D3D81A366F46FA49BCC8BD0BF |
| SU-000190 | DC27BF0F49A9989C5F45CCC9F2B3978742571818474E20550B7455E6613A3205 |
| SU-000191 | 1F4FFB51C9E24B4322B9DCD79FAAECAF3F890180C02DDD772D7DE8CDC516F328 |

本片已单独先交根，不等V05。所有before/未安装陈述均指本辅助准备完成的时点；根合法安装后只以其实际postverify为准，不反向要求当前文件仍等before。

## 3. V05 SU391–396：单片已就绪先交

范围6unit/441段/6题，exact P五改。真实P `01a1ae5a-ea30-7e80-a53a-e5d26bf5e7df`、C `01a1ae73-3235-77a2-babf-5cedf453f5c9`、A `01a1ae91-4d6a-7912-bb24-c7ffff2f6984` 三者不同。A output-locks 为 `data/editorial/m6/v05/adjudication-391-396-20261106/job-01/output-locks.json`，4975B、SHA `95D2BE2F2F0A2AE4A0DCE47BAA36C1D9B9BB8BB299248362F7AEDC47A9A41F81`，与根指定一致。真实唯一thread.started/turn.completed、completed request与Astra/xhigh args均核合，不推断服务端不可见路由。

本人冻结确认及final disposition接受五原改/保留其他436段、无mandatory/new hold明确；**C的SU394P32建议已由实际A明确不采**。组合仍只有原P五差分，SU394T0032完整segment与baseline相同，没有新增第六改或把建议当已准正文。理由及其解析限制保留在原A可读论证，由根读取；本辅助只核一致性，不另作文学A。

A44条直接输入中43项同已核P/C版本，只新增并核C output-locks：`data/editorial/m6/v05/counter-391-396-20261106/job-01/output-locks.json`，4004B、SHA `D45100701AD2CE7B543FBDEC3A7B47E2CF8B2D9B6A39E7EE36D89D5F910264FE`。既有TITLES/旧P/C边按准确原件版本继承，不复演全树。新A三输出核合：

| 路径（前缀 data/editorial/m6/） | bytes | SHA256 |
|---|---:|---|
| v05/adjudication-391-396-20261106/job-01/adjudication.md | 16737 | 76EF115805313E0A2B820548728E0EEB6B22623CF1AACA93401D6547CFD3CC9E |
| v05/adjudication-391-396-20261106/job-01/reading-scope.md | 8650 | FBD006DEBE2D1CD85E3A42FC4B6CA53F4F59AE8996ADFE480CB570D4ED96925F |
| v05/adjudication-391-396-20261106/job-01/input-locks.json | 15982 | 80B7484FA0FF48F25A38B2A0682E27330358B283C1EDDD4405DE450D90FDD7F4 |

六份assigned当前before均同原P锁；五个target/source ID及exact before一致，内存只替en，全部其他字段/完整题注与draft状态不变。一遍现有scoped QA：6unit/441段/6draft行，valid true，0errors/0warnings。实际写入只391/392/394三unit，393/395/396不写；prepare(None)返回None、没有writer调用；检查结束时目标仍before、TR-V05.m6仍not-started。

| 单元（translation/en/units/ID.json） | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000391 | 20183 | 0762CB1FDE1015636BE6777AB0C9779A5C9971B81133C87E595E9D2F9FBFC1CF | 20198 | 2F91E3AE21BFFCA75E630348721E328403309834CADCA4C675DEF569B3CE089D |
| SU-000392 | 21084 | AB1977CCFDD5F43C5182B52C2EB7CFABE92F3E398F570CB0B557DA2719870F85 | 21090 | E70523C615EE10C8FA73D172CD4625030BF0BE07FBBE9A2E28298ED9A4523B56 |
| SU-000394 | 20595 | 307464810340D94F277F62D7104A5149AE6CA0976D663767DC94F1E9BBBF8D41 | 20587 | 0D913BA562B3A6634FD6A397AB004DA71E2903AC78F0FD3D17FC8432B113D8E5 |

一次最终QA的六对象 canonical content hash（不是fragment subject）：

| 单元 | canonical SHA256 |
|---|---|
| SU-000391 | 808D4E54050C3D68A9DC11465740787F910E6E0822FCE18A5030C4F975C3A6B4 |
| SU-000392 | 93D18DCD2C7927036D9F2EFCB733FB49A9554C68A4963295AD5B7CE4204A778F |
| SU-000393 | 1DA1D6726C565737B8C163B0ED06D6682F744D10D66B8596A97E7DCA159AC234 |
| SU-000394 | 4295A0E7485FC07B78BB0C724C6F0E2D6B5BD8B1E4E1760BFB1156269ECCEBB5 |
| SU-000395 | 1A7C663B161329A8161F09020B849D71FF3AB55AC56A64D7D1A33929F0AF1699 |
| SU-000396 | 245BF3CD8100E1E2B6A54411903E9CA2390820E14EDCAF1E96429AD4BB32680B |

## 4. 完成与停止

三片均按既有接口准备，分别只做一次最终范围QA；共20unit/1234段、23个en差分，实际payload仅11unit。上述三A的9个新输出和4条输入差异边都核合；其余已核同版本按本职范围复用，不把累计文件数当新文学阅读量。

根仍唯一实际写入/正式接收出口：本报告供核最终对象，不授权包/status升级，不制造片段链/subject/ID，不改变已冻结判断或强制说明。若根已按单份交接完成安装，其实际返回与保护检查承接本准备时点，旧before不再冒充当前。前安装准备稿保持历史字节不变。此辅助停止；无正式安装、表/收据/Git/远端写入、全库QA、新代码/脚本或派生。
