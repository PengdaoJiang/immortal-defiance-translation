# V04 SU196–200：已裁八改安装准备

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。准确单片ready与四payload已先交根，不等其他片。当前仅M6、无暂停，完成M6止；根唯一正式组合/安装/Git出口。本件仅新增本文，无正式译文/源/状态/台账/收据/ID、旧锁、代码、Git或远端写入，无派生互投、全库QA或安装。根已全文读最终A及reading，本辅助不作第四次文学终裁。

## 1. 实际职责及冻结版本

原P `01a1aece-5dde-7f92-bff2-add001077b7e`；原C `01a1aee6-fc00-7363-99f2-a0df572ade98`；局部P `01a1af02-0084-7182-b141-fdb9c41bc7c7`；局部C `01a1af13-a92f-72e2-8c6e-c147f2556d11`；A `01a1af2a-c44a-7b11-abda-789f875995de`。五实际身份互异，两有效P/C/A链均独立。五份request均completed/exit0，实际首thread.started与请求及A所锁角色UUID核合，均请求gpt-6-astra/xhigh/default；仅证宿主请求/事件，不伪称独立后台路由证明。可变整日志不是冻结文学输入。

五本人confirmation均明确确认准确三输出。现有 `verify_handoff_files` 实核五self-lock及15输出；P使用其真实`files`数组，C/局部P/C/A使用真实`locked_outputs`数组，明确选择后交既有接口，不改字段、不新建parser或代作者包装。

| 目录（前缀 data/editorial/m6/v04/，文件output-locks.json） | bytes | raw SHA256 |
|---|---:|---|
| read-196-200-20261106/job-01 | 2972 | BD2E309CA9D37B5C1376693EA1325C606667722498DC81F996FDFF8E95989EF3 |
| counter-196-200-20261106/job-01 | 2766 | 1E58724E889B043B030E56E68D6BF92CF4236CDCF7A00EC086C4817FC78E0648 |
| revision-SU200-P101-20261106/job-01 | 3843 | D120D0551FAAD2D71B1B8CC4FDD19B18D582AEC496284CB556C5159363775880 |
| revision-SU200-P101-counter-20261106/job-01 | 3998 | 4CE898219826B712CDBB1DDD57717E782C31C277D097CB4048803AF75A8B8030 |
| adjudication-196-200-20261106/job-01 | 5130 | 828A5AB1E59D9F38D9FC29DE3A8D66A310506E006B1829EBA67F9F327EA038A9 |

| A输出（上述A目录） | bytes | raw SHA256 |
|---|---:|---|
| adjudication.md | 15666 | FB0CCB4788265788D0D6E34E4FDB15D3DC961635D4E37B74C1693F820EDE1A62 |
| reading-scope.md | 8068 | E185F0549CD7EFD05AE4A2FF6670D538A37444913B805AD1BEF2921A77718517 |
| input-locks.json | 7850 | D73A265E6D02F840C621DDCAC3C5B89CD289DC4E5A6A7AC03C49BED52E6C989E |

A接受全488段/五题/完整适用notes、准确八改及480保留，无新必修；200P101仅在本次局部P after经独立C/A后解除依赖，不倒改原C rework记录或接受漏译旧句。局部P/C各29段实际新读不转署为全488；未变旧责任和旧A条件保留。

## 2. 准确八改与非en还原

范围五unit，段数99/47/150/91/101＝488。五current raw准确匹配原P `/target_units`。组合是edb8五基底＋原P `/changes` 七项完整after＋局部P `/changes/0` 唯一完整after：

- 原件 `data/editorial/m6/v04/read-196-200-20261106/job-01/changes.json`，7373B/SHA `61A4108CFA1E1B2DF613EAB02D27C8EE86E27E3C29343485859CC225ABD28713`。
- 局部 `data/editorial/m6/v04/revision-SU200-P101-20261106/job-01/changes.json`，2071B/SHA `73348C93541BDF9755DF795880B9FB284B67B273C972595A5862B0BD4C9F2BB5`。

两原件均为object内`changes`数组；每项field=en。原七项按唯一target定位，核完整source ID数组及before；局部另有`json_pointer=/segments/100/en`，亦准确核合。实际指针如下，互不重叠，不是替代或追加成九改：

| target/source对应 | 实际en指针 |
|---|---|
| 196T47 / P47 | /segments/46/en |
| 198T80 / P80 | /segments/79/en |
| 198T90 / P90 | /segments/89/en |
| 199T1 / P1 | /segments/0/en |
| 200T1 / P1 | /segments/0/en |
| 200T72 / P72 | /segments/71/en |
| 200T92 / P92 | /segments/91/en |
| 200T101 / P101 | /segments/100/en |

完整after只来自本人冻件。P101源hash `83367B3CCADCBFA11C4E5C41185E4AE3DA399647E7003E209CF46BD87E3860B4`及空patch_ids与所选源记录相符。反向恢复八en后五对象完全等于base：480段、五题、完整unit notes及所有其他字段/顺序/源绑定不变；没有新增segment.notes或填null/空键。

## 3. 198P148完整必注、源疑与旧限制

198T148完整en与base相等，原segment.notes缺键继续缺失；当前unit `/notes`精确指 `data/editorial/m5/local-20261028/v04-196-204/production-notes.md`。完整mandatory source-conflict note实际在该原件L321–323及相邻限制段，通过unit notes联读，不在本文另造简写替代，也不未经授权迁入body。

该M5原件63364B/SHA `62A40515CCC15DED106CBF19334015621ABA8CFBC1320475E8FF577576FDE525`实核不变；完整accepted note去除Markdown引用前缀后的UTF-8为629B/SHA `3A27525D09252C0C2BB5017E516C70D876F9C83A33C482BCC8E1A0ECBDEE7721`。原注与后续限制均保留。

具体未决不压成“通过”：源末尾明标周林，连续场景却仍是王林与 Cheng Xian 谈周林，未有周林入场；英文“he said wistfully”是有方向的代词处理，不是中立再现显式标签，也未认证应属谁、不补周林入场或修中文。该源冲突仍未解决；P148脱离完整注不在旧A接受范围。“suspected typo”标签不能替代这段完整注。

十九处声源后继、原式Divine Way art、Heaven-Defiance Bead与独立PLACES267 Heaven-Defying Space、Luo Yue姓名/称呼及MATERIALS R2适用处置，继续以实际旧P/C/A的范围/竞争/限制继承，不重签、不作全局名称归并。三处全书源疑与其他具体旧未知亦不因本片技术QA关闭。

## 4. 必要直接边、195接口及201领域原件

准确P identity catalog为 `data/editorial/m6/v04/read-196-200-20261106/job-01/input-locks.json`，28410B/SHA `ED29456FABB11962CBC49517A2E1832F1061E8BDD5DAE807281D0FD1A9D41337`。本次选择它明确的五target、两源表、两seam、八authority/editorial、五条局部issue的27 files、四naming reader、三current A及18 necessary originals，共69个当前直接文件。与本辅助既核V04第二P/V07/V08/V03准确path/bytes/SHA相比18项复用，51新必要版本实际核合；whole-file hash不扩成全表文学阅读。

C、局部P/C及A都精确引用该同hash原件的声明表/pointers；局部P/C17项selection逐个解析，当前refs与已核69版本相符，明确pinned refs维持历史身份。四reader文件的原件path/bytes/SHA及340d9c4e502b9ae3a60f0f9593f50b4d82941674绑定核合。五个历史bindings（四naming原件及Luo Yue actual-use）沿有效P/C/A已核reader继承，本辅助未再次执行Git或全对象展开。

Luo Yue实际用例原件显式选 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013/actual-use-current.jsonl` 于340d9c4e502b9ae3a60f0f9593f50b4d82941674，3847177B/SHA `DA2E4D3D035B232EBCD906DA0D3374B0FBD05DB28902F70D6240ED57C2FD3E61`，只读43/44/530/531/1015/1016六行范围。当前同路径不存在不等于已选Git内容失效；不恢复旧址、搜全库hash或新建别名，也不冒称本辅助新读该blob。

当前195实际33340B/SHA `CFC96E60EEACBC50BFC8590DF7D4AC3136FA22CCB3FAACC9A740CC209A31C4FB`核合；195P92–96及201P1–6共11段仅接缝，排除488、不接受邻章。五assigned current基底亦独立核同准确锁；其edb8原字节比较继承实际P/C/A结果，本辅助无Git调用。

局部C新增两直接边实核：201 notes现领域原件 `data/editorial/m5/local-20261025/su200-202-draft/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU201.md`，4421B/SHA `A26DD07F371D4608239112093DF83F3431E755AD7FE06AD4DDA366D8B80E4D15`；schema.md11503B/SHA `A74DB9D32A986C969C61755EE8DCA4A578564ECF241E4F6FFFE6D93E36569CC4`。A additional_direct_input准确指同一201 notes，实际版本核同，无另外新边。

局部P旧build地址读取失败的bounded_input_gap照留，不改旧锁、不冒称它已读该旧地址。后续C/A实际读上述领域notes补足必要接口，未恢复build、未重签或审批201。没有递归27件内部历史附件、全量准入或其他角色backlog。

## 5. 唯一一次最终488段范围QA

只从既有 `data/source/history/source-units-8E0A7047DCB2.jsonl` 与 `paragraphs-BFB1F7BD9B4C.jsonl` 按稳定IDs选5unit/488段，核逐段critical hash、有序唯一覆盖、单元critical绑定和非空英文，不源重建。候选仅五个最终内存对象，status投影仅当前header＋5条draft行。

现有 `validate_translation_units(validation_only=True, pilot_entry_authorized=False, formal_entry_authorized=False)` 只调用一次：valid true，5files，488/488完整覆盖，0errors/0warnings。没有重复同代码tests、全库QA、入口、源重建或同态488QA；没有整章候选镜像/新脚本。validation-only不新授文学或施工权限，不能证明源疑被解决。

## 6. 四实际payload、197保护与原子接点

UTF-8严格 `json.dumps(candidate, ensure_ascii=False, indent=2)+'\n'`。before为准备核验时点，根随后合法安装后不再要求current仍等before。

| translation/en/units/单元.json | before bytes | before raw SHA256 | expected after bytes | expected after raw SHA256 |
|---|---:|---|---:|---|
| SU-000196 | 32878 | 739EAE15C6D33E14AE7D4014281962FADE5B35089E15397A9FEDEFFF49196C86 | 32871 | 6C93BA9144ED93840691AEC471B9EA520519DD04CFB6A90C1C168D8B1FD752E3 |
| SU-000198 | 49117 | AE71A3F6AB26D1CB6E8513C123A1E501FD5FB3BCC6C51A56CE278E2C4441374B | 49111 | 3DE72345C0C018CC734FDDFB42693FBD1E400FCDA92F2D78EC12B1E1DAE36DF1 |
| SU-000199 | 29461 | 3D4DDE36D4FD4D3D06A7206FEB2580D67CC1EAA0007DC47F1BDEA712E9BF4D2C | 29432 | B5B4AE4CD383618C7C954F6C5498879C31A04ADB63391383B2F3D73E4FBF9D1E |
| SU-000200 | 33144 | 14BA11240F2CD8253BA892333D78EF78C70B59731239C0DF2070EC5CA22837DC | 33155 | 1EB7225A9D61A12FA09A3997584F015493ADDAC26FDB6B78AE1295AB0243ECD4 |

197完全不写，保护16048B/SHA `A9700A2DCC32AEF75FE61E092432CE5F87D8D9E6BACF4B1F42CFE05713754781`。五unit/status保持draft，不升TR-V04整卷/M6、不增加fragment receipt/subject。

M5继承676cd0d2361d45efea7d6967ba5e46fd247fc569；源段表80836528B/BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD、源单元表1370066B/8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141及critical corpus B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0同版本继承，实际488源锚本次核合；不改用户clean baseline或补中文。

准备时点只读控制保护身份如下；本片四unit写入不应改变这些文件，其他合法正式变化由根协调：

| 文件 | bytes | raw SHA256 |
|---|---:|---|
| data/alignment/status.tsv | 756146 | 045FCF5A0B05D9A4D499D25AF2A19E631226DFD3FFC293E1BACB6E90FB9C583D |
| data/editorial/translation-work-packages.json | 11964 | 21A632DA6AE84C53A91A2E8DA39C8A571185B2FADF4B41C899E73A0A9176B221 |
| data/editorial/m5-full-draft-snapshot.json | 602430 | 3E224D1F94F4E2829D60A7E3B89B1B3378C8A6580F4C880BEEC79BC65B33A794 |
| data/editorial/full-draft-approval.json | 1685 | E03297A258F28789DF65CA536D8B1C69DCE1279A496AE6315071668BFB313C36 |
| data/editorial/bilingual-edit-approval.json | 358 | 42973B6E5B7427E08090610B96D7266452C9DE5730C0C4F2250AF5D85537C278 |
| translation/en/metadata.json | 5425 | 2C1A10215BD1245D7D94BAF14DBD5E58503B0387DD6BA79114014F972D34226C |
| data/governance/task-receipts.tsv | 2068249 | 83AB7FDF74F099C1B8D0C6ADFE384236321EED0F24CF618B574B93A57C36B7F2 |
| data/editorial/patches.json | 200802 | CDF90672DFD571B45CC2343DF85C199446D38F3B8C7B49487DAFE507CA1FD08E |

`_prepare_install_evidence_handoff(payloads, None)`只读通过，未调用writer。根可核当前before、从冻结原七项＋局部一项重放并核上述已过QA raw身份，沿现有 `_install_with_evidence_handoff(payloads, handoff=None, verify=...)` 原子写四件；原bytes捕获及进程内校验失败回滚保留，不夸称崩溃事务。postverify核实际rawbytes、未改字段/完整领域notes联读、197及源/M5/控制保护，不重跑同态488QA或旧链。

技术准备无阻断；本文完整回读后冻结，单份交根，再处理已另行明确授权的V13，不等两片齐备。
