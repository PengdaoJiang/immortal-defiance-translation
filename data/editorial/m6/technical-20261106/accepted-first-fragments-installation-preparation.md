# 已裁正文首片：窄安装准备

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。本文是主任务实际写入前的对象/接口准备，不是另一次文学裁定、正式安装或片段收据体系。根已完整读取两份 A 的处分；本辅助继承其真实最终文学判断及此前 P/C 接收，未要求整卷完成、重签或新 subject 才允许局部 draft 编辑。

## 1. V01/V02 首两片可以先安装

范围：V01 SU1–6（285段/6题）与 V02 SU57–63（255段/7题），共13单元/540段。最终组合是原 P 的6＋4个 exact en 替换；只有7个 unit 实际变化：SU1/3/5/6、SU57/58/60。其余6单元原 bytes 不写。

当前结果：唯一一次限定的现有 `validate_translation_units(..., validation_only=True)` 已通过，13文件/540段/13个当前 draft 状态行，0 errors、0 warnings。7个最终 payload 的 `_prepare_install_evidence_handoff(payloads, None)` 只读预检返回 `None`。没有调用 `_install_with_evidence_handoff` 或其他 writer；检查结束时13份正式目标仍为所锁 before bytes。

所有 unit 的 status 保持 draft；`data/alignment/status.tsv` 已同为 draft，不须变更。TR-V01/TR-V02 的 m6 仍 not-started；部分文学 A 被完整保存在领域原件，不因此提前登记卷级 in-review/approved，不为片段分配独立 receipt chain 或全卷 subject。TR-META 已 approved 的真实状态不变，M5 archive/snapshot/producer 原件不回写。

### 新 A 边的有限接收

- V01 A `/root/m6_v01_adjudicator_astra`，原 P `01a1ae56-dfee-7e10-8d06-f19e96340eaa`，C `/root/m6_v01_counter_astra`；三身份不同。A output-locks 8789B，SHA `F3CF109FEDF44368B95C9981F46C79307C6FCA19C54E1CB02B830E451FBAFAFE`。所列三输出逐一核 hash/bytes；另仅核其当前必要 P/C 八件＋本片六目标，共14条直接边，不重复46项完整输入或旧史。
- V02 A `01a1ae78-ac61-7ef2-9fb0-35634cc527f9`，原 P `01a1ae56-e00d-79f2-a392-086fd9f3c445`，C `01a1ae67-33d3-7300-a612-e813929995b4`；三身份不同。A output-locks 4087B，SHA `B1CACCA414452C42F97EAFC6B2215F2DCBA196B4309AFBF27C4738BFA8BE66AA`。所列三输出逐一核 hash/bytes；另仅核必要 P/C 八件＋七目标，共15条直接边，不重跑其62项完整输入/旧链。

原 P 两个 output-locks 仍为 `94E3BB09E7ADA479FFB8AA1BF18A19B8BA017CF17F306111A11DB77C0C122AE2` 与 `CD56CD7BCC2E23171EA7A0ED5A2B9C7B9F4A209C88251BBB106BB3103B39E1F6`，同先前接收。A 的 accepted 处分与候选引用吻合；不把主任务或本辅助变成第四次文学终裁。SU1T76、SU60T25 的完整 notes 字符串保留，A 的有限解释/源残损限制继续随其领域论证消费。

两份 A 的准确三输出：

| 路径（前缀 data/editorial/m6/） | bytes | SHA256 |
|---|---:|---|
| v01/adjudication-001-006-20261106/adjudication.md | 17772 | 1AC1DCBDCA877674DDF3A17037CA11D1465C73878251E87E1E50081C1584297F |
| v01/adjudication-001-006-20261106/reading-scope.md | 5974 | 84BE9B44F59D431448DB0E49EC83D11E8A06FAC6206FC7585158D8BE74394E12 |
| v01/adjudication-001-006-20261106/input-locks.json | 31966 | 66E851DC03FEC8AB937704E4CC4D2CC556DFF0B0BD63A856FFE25CE40E86D482 |
| v02/adjudication-057-063-20261106/job-01/adjudication.md | 16511 | 09519F4D6096862F94FBD0A52D7E10A12731CFFAC4A19B4DAED27D9993DE3982 |
| v02/adjudication-057-063-20261106/job-01/reading-scope.md | 5659 | 85AADBCA11FC371CFF11731F0A89ED63C9D684498E9012FC89F661232D427CC4 |
| v02/adjudication-057-063-20261106/job-01/input-locks.json | 29590 | 770DCB62DE0A630C4A4BB13AB6BC461E0B78C0238585B70E6DD8D15CC19C85AC |

## 2. 主任务实际写入的7个 bytes/hash

序列化方案固定：UTF-8，`json.dumps(candidate, ensure_ascii=False, indent=2) + '\n'`。从准确当前 JSON 保留原 dict/array 次序，只重放 P 原6＋4 exact before→after。部分旧文件格式不同，indent=2 会改变格式 bytes；全部非 en 字段值、题名、完整 notes、源 ID/hash、status 原样。以下 after raw bytes/hash 是本方案的准确写入身份，不与 content hash 混用。

| 单元（路径 translation/en/units/ID.json） | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000001 | 33510 | 08ECB9FA7DA64385083551D754C388B8678B52730C7B4B892ECE36729EAF13A2 | 33537 | CE0D189067025540D17F568676A6FF97D8B78748532D4B10F1978395FE3A30BB |
| SU-000003 | 12031 | 3074E1A8B238AE77F70517A52E614E493E9C0DF8B3DE2F3D0C5178642879F06C | 14093 | 67B428572959CBBB6E3A2C1E34BD5A416206F148C8065C081692CCE4FCA93344 |
| SU-000005 | 13060 | 5A6B6ECF2CFA594F7C67D248BB6F2DFD323A3698A61A68E63A6B7D6C05B8B7CC | 13059 | 7E18C6B1DB7E4403A43694BC30D2C43634A78147D24724289E1084BD34E48D84 |
| SU-000006 | 11636 | C1730BD7CA6EC6260968DFF01E5484BAD12C2C26DC8294B984F730F091FE9AB8 | 11628 | 27400570E45A7189DC08AD1DD175F576ED26BDE2424DB3CC7C85A688FDBF5A0E |
| SU-000057 | 13189 | 234B9AC87C07348713E2B7659C2B9DC34B96EEEBC26298C4379DA2586619D8DC | 13189 | 820FCAE81078A27199FF6AA893CE2F0499C03114F3E55C3C8E45CB74C30510C6 |
| SU-000058 | 12671 | 52E70DB1B0EDE9ADC0224E13FFB1D7B89A05FD54125F8F260A9E5C05BF74A781 | 13277 | 27B17EAEA70A942691903F2076EE2AF1317468B30AF829CEF3CB97FB801FCBB5 |
| SU-000060 | 12819 | 38511C98372B3F1FC85E07CD3501B6EBDA2A184E01E47C99DADE0230559246DC | 12815 | 713744194A9A7B5CE72E4BE2B20E7768500F99CF0269F79C4EBC904D96A7FE10 |

唯一一次 QA 通过的13对象 canonical content hash（`novel_pipeline.canonical_payload_sha256`，含完整文档值，不是新subject）：

| 单元 | canonical SHA256 |
|---|---|
| SU-000001 | 18A6AE6DCA64C722E045FAD3C9D382999FC988EDD86EE72B5C38E7D9004BDA3A |
| SU-000002 | 5679BF20F7DA9B48238DD4061379A067EDB275F9773D27401548AA41A2EBA091 |
| SU-000003 | 62DB4D256BE1D7CDB7C711FD49A5ABBAABBF9C52A4F8A0BBAF2EDC32EF17ED69 |
| SU-000004 | 4936377EE7F413837627839CC870DA34E4BC1FC35B01AAAD2E2B1F133F321D95 |
| SU-000005 | 23C0048D13F878FB3622135C1C56D2051FAD52FF87EEDBF16FB11D32ADAEE416 |
| SU-000006 | 27FE0B190BF7D089673DB848BEDA5D427D02E979E0DC37B827C897D4C181268C |
| SU-000057 | B8B692AA96F8EC5FB8B8149411251507D6B49D682541749431376AB572EA023A |
| SU-000058 | C98CB35514BD7E0B55D3FD928261E379E94F09D55B989916E57C20337C6CA713 |
| SU-000059 | 1F0DD430FCF4BEE8211B67725F463FA2E5A34B89C65F6EA8A96EE33BB40F6DF5 |
| SU-000060 | 21F825FFD81A1D711F8D766678D7F7EA4C48A35DC7F3EF7D9C6AD856FFE55551 |
| SU-000061 | 3B27701E65D10A0CAEADBE193D090C1F9422BCCE3862A0140815BEAACDA0FA67 |
| SU-000062 | F833D9A5541B4727C17EA4CBB29137A9215D9E371D46002ECA8F9F9B01547D60 |
| SU-000063 | 57A9CC2EA7F703ADAFE547A926F4E237CAA72C5D76978D9A75C440363E239DB3 |

## 3. 现成 QA 范围视图与原子接口

QA 没有新脚本、整章镜像或改 validator：从已有 source-units/paragraphs 原件只选这13单元/540段构成 `Corpus`；当前 status 只投影 header＋这13行。一次调用原 `validate_translation_units` 时，临时内存读适配只让目标目录的 `glob('*.json')` 返回13个准确现有路径、`load_json` 返回 exact base＋delta 候选、status.open 返回上述当前投影；其他读取仍交原函数。`validation_only=True` 防止写目录，两个 entry flags 为 False；其报告中的不授予 production/entry 标记不是否定用户既有施工授权。源hash/映射/段序/非空/标题/状态检查照原函数执行，无全阶段/全库重跑。

主任务实际写入沿既有函数：

1. 从上述 P exact before→after 重放并比较当前真实 before bytes；候选 canonical identity 对上本件一次 QA 的对象。无需再同态跑13单元完整 QA。
2. `handoff = _prepare_install_evidence_handoff(payloads, None)`；当前返回 None。**nonempty evidence_bindings 与非None handoff 已退役并会拒绝**，不要传别名表或引入新地址系统。该预检只比较新直接 path+SHA 地址，不递归冻结原件内部历史引用，也不把 unhashed notes 散文当锁。纯 en 修改无新证据地址；旧 notes 原样保留没有契约阻断。
3. `_install_with_evidence_handoff(payloads, handoff=handoff, verify=...)` 是既有唯一组写入口。内部 `_atomic_replace_file_set` 先保存原 bytes、在各文件所在目录临时写入并flush/fsync，再逐个replace；verify异常时按逆序恢复原件并清理临时文件。它提供进程内失败回滚，不声称多文件瞬时可见或断电事务，也没有代主任务解决并发前态漂移。
4. verify仅核实际最终 bytes/hash＝本表、未改字段/完整 notes/题/source/status和保护文件未变；失败抛出让既有writer回滚。不要以重复整链/全卷完成替代这项实际对象核验。

文学证据继续留在准确P/C/A领域原件（含 A 的540段全部判断、具体限制与异议处置）；主任务在现有 `data/editorial/m6/` 接收/安装说明中引用这些准确版本即可。已有 `metadata/installation-20261106.md` 展示同一领域接收记录用法；正文片段不同于其完整包，不复制其正式receipt/approved流转。unit schema 不允许新 P/C/A 字段，不能向 notes 塞新包装、改写旧notes或为每片造链。包级完整链在最终完整包责任收口时按已有合同处理。

当前没有必须代码改动或新的门禁；这两片不必等 V03 新 A 或整卷完成才按 draft 安装。本文前两片结果已单独先交根，后续 V03 准备不重跑上述540段QA。

## 4. V03 首片：新增 A 与3个写入对象已独立准备

本节在前两片先交后补，不阻挡其先安装。范围 SU126–131，6unit/428段/6题，最终仅原四差分＋SU128P35局部后继，共5个 en 替换；实际写入只含 SU128/129/130，126/127/131不写。正文及状态继续 draft，TR-V03.m6 仍 not-started，不新建片段 receipt/subject。

新 A 为真实 native `/root/m6_metadata_adjudicator_astra`。准确 `data/editorial/m6/v03/adjudication-126-131-20261106/output-locks.json` 为5787B、SHA `26E2E6A32E7BE141D377B383BAF3EB57F820FFE088D6CF61B0137CF3079C225C`，与根给定一致；frozen/本人确认及 final_disposition 的 exact-five accepted、无强制重写/新hold均明确。原P/C为 `01a1ae56-e00b-77e3-a242-62c34981b6f1` / `01a1ae67-33dd-7c41-9c6a-2b63c8169b39`，局部P/C为 `/root/m6_v01_counter_astra` / `/root/m6_metadata_counter_astra`，五身份均不同。根已经完整读最终论证，本辅助不再文学终裁或伪造CLI运行身份。

新 A 的51项有限输入与先前 original P、局部 P、根已核局部 C 的准确直接输入/输出身份比较：**50项相同 hash/bytes 直接复用，只新增1项必要边**，即 `data/editorial/m6/v03/revision-SU128-P35-counter-20261106/output-locks.json`，5481B、SHA `1F58B0A9E396E4FC082F1BC4CDF89681B59A6ECAC14C6F3F3DD4101D32F03E0A`。实际只核该新边及新 A 三输出，不重新哈希整51项或重放旧P/C附件。原6目标 before bytes 在构建最终候选时再次精确核同原锁。

| 新 A 输出（前缀 data/editorial/m6/） | bytes | SHA256 |
|---|---:|---|
| v03/adjudication-126-131-20261106/adjudication.md | 20581 | 4CCBDA0F1409EA2CF2AC55E033A8F2E7AF10A0ADB6A22CB29D478FDBB1B8DE19 |
| v03/adjudication-126-131-20261106/reading-scope.md | 7636 | 9105F5740D7837B732049B6B3ADAE60C20F4F84CED07BBD210260DA6ACE0F46F |
| v03/adjudication-126-131-20261106/input-locks.json | 21456 | 540BF03E090C821F43963B9D415702782B7F038C5D65F96AE5263542B2523353 |

只重放 A 明确接受的两个原文件：原四改 SHA `184356DF6985DE9074B04C9CB8F2005E4476A53F2104E81B1614BD461E8AFB7E`，局部一改 SHA `37F102A69D550C38E4264211BE5E50DBE66EA345BB9EA1342B92E180002DECE8`；五位置无交集，每个before/source IDs/target ID准确。完整 notes/题名/其他字段保留。A对M5冻结说明L43吞丹吐还及L47灰色眼睛误记的排除，是保留领域论证的实际限定，不改旧notes字节，也不制造第六个正文修改。

最终六对象428段/六行当前draft状态，仅另调用一次同一现有 scoped `validate_translation_units(validation_only=True)`：valid true，0 errors、0 warnings。没有重跑前两片540QA、原文学链或全库QA。3个 payload 的 `_prepare_install_evidence_handoff(payloads, None)` 返回None，仍未调用writer；检查结束时6份正式目标保持原before。序列化与首两片同为UTF-8 `json.dumps(ensure_ascii=False, indent=2)+'\n'`。

| 单元（路径 translation/en/units/ID.json） | before bytes | before raw SHA256 | after bytes | after raw SHA256 |
|---|---:|---|---:|---|
| SU-000128 | 18190 | 4A14AC54754BA5B44DAF4B0F1F8E618D406A992D642D82FCE8A001695C2004F2 | 18195 | 9C5DBD65863EB76996FB43078AEB8ABD13E34B1392528C739224CE9A80D67CF1 |
| SU-000129 | 35486 | 4311CE6870B31A10DE7FB02F669C5B928B60F8AF8AD685D3858CE3C72382D0CC | 35491 | CEB4CC29BF22DB1B5E15DED966B08F094CD44C2D66B95DF735B2E15ED8E653F8 |
| SU-000130 | 36420 | 92F3C925A4B0F1D9BD4845E6CFDDA729DEB5F5A61E6F6CEB712DB9652A3B421A | 36422 | 85765A4A1AD33F83FB109D41AEBC0A8C3A6F76A269CF373BB97A0AEB2FC4BB52 |

一次最终QA的六对象 canonical content hash：

| 单元 | canonical SHA256 |
|---|---|
| SU-000126 | 6E6BBA92B36CBD644FFFCA44AD83A25E5E3B6D0FBC99ADF917F078E69F0AD84D |
| SU-000127 | E063785A2BF73B40B0EBB3DF4BBA5F5246FC048D4A065214EED5BC510A0FA1CF |
| SU-000128 | C707984E4A0998DD34D38CAF2ECF70881A50E41AC1BD7581A38419222814219B |
| SU-000129 | B278BB11D4749864ED292577082A5C925878A0E0F37DD4C4E8C27C65ECAC25E1 |
| SU-000130 | A9EBC45550ACC1E38834A88C6304A6C9C5FFABFF2E486D36014A90B7E3A817C7 |
| SU-000131 | D8DE97CE6CBA33275AA1F1F86DD104A79F7D2218B0BD0598C865BEB1DA877F98 |

根可以据现有三文件原子入口只核最终真实bytes/未改字段和保护文件，不再同态重跑六对象完整QA。仍无新的代码/安装门禁需求。

## 5. 首两片已安装的后续边界（继承根实际返回）

根报告于 `2026-11-06T02:07:05Z` 已成功原子安装前述V01/V02七payload，raw bytes/hash全部与本表相等，实际10个 en 差分；13unit/540段按原A接收。postverify只核实际payload bytes及状态、registry、metadata、M5 snapshot/approval与6未改unit保护，未重跑540QA或旧链。status、整卷not-started与receipt未变。此为根执行并实际核验的返回，不是本辅助调用writer或第四次文学接受。

此后不能再要求已安装7unit的原P/C“当前路径 bytes”等于安装前锁；它们原基底仍由明确 `edb8cca217b424e02b647f79716cbddfaba9e7fc` Git bytes读取，原锁保持。后续片段的邻读若涉及SU6/SU63，根已明确相关末尾语句未变；必要局部旧输入通过其明确pin消费，不重新终裁。本文安装准备只在其准确前态时间点有效，未来安装仍由根核最终实际对象，不能按本文较早的before断言否定合法新稿。

本辅助本次完成窄准备并停止：未安装、配ID、改正式表或改任何文学冻件；未建新体系或自动化。
