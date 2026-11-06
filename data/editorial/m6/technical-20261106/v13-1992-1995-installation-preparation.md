# V13 SU1992—1995 最终候选窄安装准备

## 1. 结论、职责与范围

本报告仅交付 SU-001992—SU-001995 四个 draft 单元的确定性安装准备；最终组合为 221 段中的 8 处 en 替换，213 段不变。对这一准确最终组合首次且仅一次运行现有 scoped validator，结果 valid=true、0 errors、0 warnings。准备时点的四个原文件与锁定基底身份相符；四个最终 payload 的 raw bytes/hash 同时等于局部 P 已锁定的四项 review_reconstruction 表。

根任务已承读最终 A；文学接受、旧联合条件与局部处分仍归真实 P/C/A，本报告不成为第四次文学终裁。五度量局部闭合不扩大为其他度量用例、旧包或全书源疑闭合。根任务是唯一正式组合、安装与 Git 出口。本辅助未安装、未写正式译文/台账/收据/ID/状态、未运行 Git、未派生或互投；唯一新增文件是本报告。没有候选整章镜像、新脚本、兼容映射、fragment receipt 或 fragment subject。

以下持久引用均为项目相对路径。表中 before 指本次准备时点已核字节，而不是要求根安装后仍等于 before。

## 2. 真实角色与本人冻结输出

以下域路径均接 `data/editorial/m6/v13/`。五个实际 task_id 两两不同；核对宿主 request、首条 thread.started、completed/exit 0 记录与本人输出冻结声明一致。五份宿主请求均为 gpt-6-astra / xhigh / default；这里只证明实际本地请求和运行记录相符，不把请求值说成独立服务端模型证明，也未读取私有思考或凭据。

| 角色 | 精确域目录 | 真实 task_id |
| --- | --- | --- |
| 原 P | read-1992-1995-20261106/job-01/ | 01a1aeda-b360-7f80-b4f3-b9f918ebf0b6 |
| 原 C | counter-1992-1995-20261106/job-01/ | 01a1aeec-8fa7-7d10-9ecb-ddfa84f5cceb |
| 局部 P | revision-1992-1993-measures-20261106/job-01/ | 01a1af02-009a-7ea1-9c18-7164f4a4d66f |
| 局部 C | revision-1992-1993-measures-counter-20261106/job-01/ | 01a1af13-d0f0-7a31-ade8-86e5839670f3 |
| 最终 A | adjudication-1992-1995-20261106/job-01/ | 01a1af2a-ec3d-7662-8ad7-24e26941d9f5 |

各域本人 `output-locks.json` 的实际 raw 身份如下。原 P 使用 outputs 数组，其余使用 frozen_outputs 数组；机械消费各自明确数组，未改原锁，也未泛扫近似字段。每角色三项输出共 15 项均用既有 `g.verify_handoff_files` 核准 bytes/hash，冻结声明与实际输出对应。

| 角色 | output-locks bytes | SHA256 |
| --- | ---: | --- |
| 原 P | 5382 | 791954D901AEF1B6AD23E844F4E51C9CD9D42B4C0DF31608CE6FEFE103F01D6D |
| 原 C | 5007 | 06C580588553894153565953B7E9534BF081D879EE7114FB8BD1787E2882F3B6 |
| 局部 P | 4933 | 43A02EB65C40BC7DF64E10B6F307B53BA4134EAB62822B129C7D6C643F81F0C5 |
| 局部 C | 4387 | C0357CD4CF6C40290B79BD5122EBC3AA965DE1455032FC7A8F1ACD90201E7D24 |
| 最终 A | 3517 | 14C75EB22514925EC5EC88E523BFE3E3A72823E44C97DD749008C81272515D6C |

最终 A 三项输出为：adjudication.md 17992 B / D33FC8F7B4E21882E4852C08A41153458249E9C0C6F8694FF009B8A3703C5BF1；reading-scope.md 9783 B / 043564BCB3FAAEE63A09C69904B25EB4D01D66F7C0B4CD226702C1BFCE273917；input-locks.json 12456 B / 5F722851E07AD46EB91DFBACD1E72549D510405854A13E9C7825FD84BC80F80B。技术核对接受范围为四单元全部 221 段、四题及全部适用 notes，8 改加 213 保留，无新 hold；不重做其文学判断。

## 3. 必要直接输入：实际 reader 与复用边界

各域 `input-locks.json` 身份：原 P 18348 B / 45AFD5C9A8771358DED2D9B24DC835951F7A8FB7F5D8ED8FC3260FB178AC1255；原 C 28530 B / 4DA02EFC86A0E66B62888C1B334CAD84416F367880643DAD352D4235DFB44C9E；局部 P 22197 B / 288B772C1A229E203C71597194BC9DE7B8DC8CE35F21899CC818F3C964A1B747；局部 C 11646 B / DF44D445206360F29782B416275E0F0B90FED7E2416A0191DEC8DD8CA8C5B881；最终 A 见上节。

按原件定义选取数组或精确引用表，不把说明对象当文件集合：

- 原 P 的 files 为 48 项；前六项共同规则/源记录复用 V11 相同 path/hash/bytes 的已核结果，新核索引 6—47 的 42 项，含四当前单元、四 production notes、选定旧领域判断及必要 MEASURES 材料。
- 原 C 的 files 为 53 项。前 48 项复用原 P 同一身份，索引 48—51 为原 P 四原件，索引 52 是新直接领域 reader，单独核一次。
- 局部 P 的 files 为 33 项；已核同一对象不重复，新直接边仅索引 26 的 package-inventory.json。
- 局部 C 的 new_producer_files 四项均为已核局部 P 原件；reused_exact_input_identity_table 明确指向上述局部 P input-locks.json#/files 的 33 项，按该表消费，无新鲜文件边。
- 最终 A 的 input_identity_table_reference 明确指向上述原 C input-locks.json#/files 的 53 项；additional_direct_inputs 十三项为原 C 四件、局部 P 四件、局部 C 四件及 inventory，均已在本次前序核定。合计 66 项直接引用，未复制或递归展开整链。

两条新鲜边的准确原件是：

| 原件 | bytes | SHA256 |
| --- | ---: | --- |
| data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-m2-20261015/complete-package-condition-carriers.jsonl | 998720 | F201626BAD551F07CD935015E04F5E37D1BCAAE1163A9FC858C8055BBE984C81 |
| data/nomenclature/batches/attempts/M3-PROJECT.final-revision-20261018/installation-evidence/source-delivery/two-scopes-sol-20261013-job-01/package-inventory.json | 213359 | 42C8104911C54442098A9D5B90913A14C6F61181E787C75A157C9920070B5D89 |

MEASURES 的实际选定 reader 是第一项 JSONL 的外层物理第 7 条记录（零基 6）中 current_content_utf8 的 L951—960，五项本片新增锚在 L951—955。原件的 source/disposition、no_record_association_inferred 及 current_effective_overlays 优先关系保留；旧 1567P29、1859P7、1969P3 overlay 不替代本片五锚。没有恢复退役 build 地址、全球按 hash 搜索、负向整族重审或建立新地址表。

本次没有调用 Git。四个当前基底的完整 raw 身份独立匹配原锁及重构表；历史 Git 与 reading-view 展开等价性检查继承有效 P/C/A 对同一精确版本的已有核定，不声称本辅助重新展开全部历史。已改变的其他片段不作为本片旧锁漂移。

## 4. 精确组合、源绑定与全字段保护

共同指定基底为 edb8cca217b424e02b647f79716cbddfaba9e7fc 的四单元，准备时点当前四文件均匹配其锁定 raw 身份。准确增量只取：

1. 原 P 域 changes.json，3897 B / 84A1EE6542B412A75402493328B87DE0D51D0523370F2AB024FBC4F71896264E，object#/changes 三项。
2. 局部 P 域 changes.json，6929 B / 10CBBCC64BA44D6B7A8DCFD107AF25774E04C1AFEC97646CCF5691BB92827BD2，object#/changes 五项。

八项均为 field=en，实际 JSON 指针如下；每项已核 exact before、after、target ID、source ID 和目标路径，八项互不重叠。不是仅凭段号替换或忽略 before 重放。

| 来自 | 文件 | 指针 | target / source |
| --- | --- | --- | --- |
| 原 P | SU-001994.json | /segments/28/en | SU-001994-T0029 / SU-001994-P0029 |
| 原 P | SU-001994.json | /segments/31/en | SU-001994-T0032 / SU-001994-P0032 |
| 原 P | SU-001995.json | /segments/39/en | SU-001995-T0040 / SU-001995-P0040 |
| 局部 P | SU-001992.json | /segments/3/en | SU-001992-T0004 / SU-001992-P0004 |
| 局部 P | SU-001992.json | /segments/7/en | SU-001992-T0008 / SU-001992-P0008 |
| 局部 P | SU-001993.json | /segments/3/en | SU-001993-T0004 / SU-001993-P0004 |
| 局部 P | SU-001993.json | /segments/5/en | SU-001993-T0006 / SU-001993-P0006 |
| 局部 P | SU-001993.json | /segments/19/en | SU-001993-T0020 / SU-001993-P0020 |

对四个最终对象撤回这八处 en 后，完整 JSON 对象逐字段等于各自基底；因此四题、单位 notes、segment IDs/source IDs、顺序、source hashes、patch 标识、draft 状态及所有其他非 en 字段不变。其余 213 个完整 segment 对象不变。局部五项 notes 键仍缺失，不增添 null 或制造新注。

四单元源段数依次 52、50、64、55，共 221；从保留源记录按稳定 ID 选择本片记录，核实际 critical hash、顺序、唯一完整 source map 与非空 en，没有把 source_line 当物理行号，也未重建源。既有 patch 标识保留：1992P21 PATCH-GLOBAL-0103、1993P31 PATCH-GLOBAL-0056、1995P7 PATCH-M1-FOR-F086。本次没有中文修源。

27 段旧联合的完整 en 与 11 条整注已在原 C 的 files 索引 19、22、25、28、31、33、35、37 明确选定的八份旧 A 领域原件中窄核精确值；最终组合再核其完整 segment 等于基底，不重新裁其条件。27 个保护段为：1992 T1/T20/T24/T38/T42；1993 T43；1994 T12/T14/T45/T47/T49/T61；1995 T5/T11/T13/T14/T20/T21/T22/T23/T24/T26/T28/T39/T42/T51/T54。

11 条完整 notes 原样保持在 1992 T1/T38/T42，1993 T43，1994 T12/T14/T49，1995 T5/T22/T39/T54；其余 210 段 notes 键保持缺失。不是摘录注中一条限制来替代整注。本片五度量的局部闭合只及已接受的五个 after；1969 与 1810 的既有有界状态、旧条件及全书三处源疑均不由本报告关闭或转成通过布尔。27 旧联合保留原真实责任、条件和未决竞争，不赋予本片新 P/C/A 对旧结论的重签身份。

## 5. 四个实际待写 payload 的 raw 身份

路径均为 `translation/en/units/` 下的对应文件。最终 raw bytes 按 `json.dumps(candidate, ensure_ascii=False, indent=2) + '\n'` 编码 UTF-8；不是 canonical logical digest。四个基底也能被同一格式逐字重现。内存精确替换所得 raw、解析后最终对象、再按该格式序列化所得 raw 三者一致，并全部等于局部 P input-locks.json#/review_reconstruction 四项已锁表；不生成另一份整章镜像。

| 文件 | 准备时 before bytes | before SHA256 | 最终 bytes | 最终 SHA256 |
| --- | ---: | --- | ---: | --- |
| SU-001992.json | 19888 | 87904951185E0C5828D047F3D5953DE5AFF766FA23E8E459C3EEFD4E019E42F3 | 19892 | 77F0F8829529E4D269C93B40348EF5DBC0F3ADC2BCA1187792E192AA9CD00948 |
| SU-001993.json | 19044 | 1B84F6411B10C2A7EACE158ABE18926F75C45F5CE3AFDCDD4AB36977DE9A452A | 19019 | 12C0EB1B325C77C354F16622E090394DF4496A10565652A61AEC2AEF5A18D4F8 |
| SU-001994.json | 21394 | CED04511833A5C7F5FD45767EB033D28A177AC766E6333F512BB8F4720773294 | 21392 | 2E002AAED6F5D4EFD04650994C9E5E2C1730FB51BB31D20EABD8D8B38337762F |
| SU-001995.json | 20349 | 029699D65AF458CAEC5A7770D86FFCAF895C209E2FC05F6862FF7C1331F90CA7 | 20351 | F5A7330AA7DAA5BA7B2FBB8776B610B178BC3CE239E4DA468B401DB98ABD94D8 |

四单元都有实际改动，没有片内整单元零写对象；实际写集合严格仅这四个文件。所有范围外单元和相邻接口均不在 payload 中。本报告没有授权覆盖四文件之外任何对象。

## 6. 首且仅一次最终 scoped QA

复用既有 `scripts/novel_pipeline.py`，只在内存投影四个最终对象、既有 status.tsv 表头加本片四条 draft 状态及本片实际源记录，调用一次：

`validate_translation_units(corpus, validation_only=True, pilot_entry_authorized=False, formal_entry_authorized=False)`

通过 `Path.glob`、本片 status 读取和 `load_json` 的有界内存适配给既有 validator 看见准确范围；未改代码、未向 translation 目录写候选、未写临时整章镜像，也未关闭源绑定或覆盖核验。结果：files=4、status_counts={draft:4}、valid=true、errors=[]、warnings=[]；52/52、50/50、64/64、55/55 全覆盖，共 221/221。

源 reader 复用 `data/source/history/source-units-8E0A7047DCB2.jsonl`（1370066 B / 8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141）与 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`（80836528 B / BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD）的相同已核身份，仅取本片 unit/paragraph 对象。既有 critical text 身份 20375184 B / B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0 保留。不重建源、不跑全书 QA、不重复同代码 tests，不为已相同的中间候选再跑同态检查。上述机械结果不替代或改写文学 A 的任何限制。

## 7. 现有原子接点、回滚与保护输入

仅只读调用既有 `_prepare_install_evidence_handoff(payloads, None)`，结果通过、返回 None；未调用 writer。根可沿既有 `_install_with_evidence_handoff(payloads, handoff=None, verify=...)` 对本节四 payload 统一安装，进入写入前再次断言实际 before raw 身份及保护对象，安装后核实际 raw bytes/hash 和未改字段/保护对象；不需再跑同态 221 段 QA。不要创建 fragment 链、收据或 subject，不把整卷状态升为 approved。

既有 helper 的异常回滚使用写入前捕获的原字节恢复本批实际对象；此处只称既有进程内原子验证/回滚接点，不声称跨进程崩溃事务。before 检查失败或安装验证异常时不得静默继续。根是唯一正式 writer，本辅助未改其接口或生成新包装。

准备时点保护输入如下；本片 payload 不包含这些对象，也不修改源文件、M5 冻结证据、所有文学锁、production notes、四题/完整段注或范围外单元。根应保留这些对象原字节；本片仅安装 draft 文本，不登记整卷接受。

| 保护文件 | bytes | SHA256 |
| --- | ---: | --- |
| data/alignment/status.tsv | 756146 | 045FCF5A0B05D9A4D499D25AF2A19E631226DFD3FFC293E1BACB6E90FB9C583D |
| data/editorial/translation-work-packages.json | 11964 | 21A632DA6AE84C53A91A2E8DA39C8A571185B2FADF4B41C899E73A0A9176B221 |
| data/editorial/m5-full-draft-snapshot.json | 602430 | 3E224D1F94F4E2829D60A7E3B89B1B3378C8A6580F4C880BEEC79BC65B33A794 |
| data/editorial/full-draft-approval.json | 1685 | E03297A258F28789DF65CA536D8B1C69DCE1279A496AE6315071668BFB313C36 |
| data/editorial/bilingual-edit-approval.json | 358 | 42973B6E5B7427E08090610B96D7266452C9DE5730C0C4F2250AF5D85537C278 |
| translation/en/metadata.json | 5425 | 2C1A10215BD1245D7D94BAF14DBD5E58503B0387DD6BA79114014F972D34226C |
| data/governance/task-receipts.tsv | 2068249 | 83AB7FDF74F099C1B8D0C6ADFE384236321EED0F24CF618B574B93A57C36B7F2 |
| data/editorial/patches.json | 200802 | CDF90672DFD571B45CC2343DF85C199446D38F3B8C7B49487DAFE507CA1FD08E |

本次技术准备的实查止于选定角色输出、实际必要直接 reader、四准确基底/最终组合、有限旧联合原件和上述一次 scoped QA。没有递归旧史、重核历史全部路径或重裁文学；保留原 A 的责任、条件、未知与处分。报告交根后本辅助停止，无自行追加队列。
