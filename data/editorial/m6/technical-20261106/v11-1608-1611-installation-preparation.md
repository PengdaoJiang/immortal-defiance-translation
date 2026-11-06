# V11 SU1608—1611 最终候选窄安装准备

## 1. 结论与停止边界

准确最终候选为四个 edb8 基底对象加锁定 P 的全部八项完整 en after。223 段中八段改变、215 段完整保留；四题、四单位 notes、九条完整 segment.notes、214 个 notes 缺键态及其他非 en 字段保持。首次且仅一次运行本片准确最终组合的现有 scoped validator：valid=true，0 errors，0 warnings，59/49/60/55 全覆盖。

实际待写仅 SU1608、SU1610、SU1611 三文件，SU1609 原 raw 完整不写；没有格式-only 写入。三个 payload raw 身份已先交根，见第 5 节。根任务 01a0b8cd-4168-7bb2-a7fd-afa33b150d85 是唯一正式组合、安装、ID/收据及 Git 出口。根已全文承读文学 A，本报告仅确认机械对象与接口，不作第四文学裁判，不扩大原 A 的 scope、条件或接受。

本辅助只新增本报告；没有安装、写正式译文/表/收据/ID、运行 Git、源重建、入口检查、tests、全库 QA、派生/互投或远端动作，没有候选整章镜像、新脚本、新门禁、fragment receipt/subject。当前批报告完整回读冻结交根后即停止；遵守用户最新“停止新增范围，当前批安全收口后暂停”的边界，不接续其他范围。

下列 before 是本次准备时点的实核身份，不是根安装后仍须等于旧 before。所有持久原件引用为项目相对路径。

## 2. 三个真实责任及本人冻结

| 角色 | 准确域目录（前缀 data/editorial/m6/v11/） | 真实 task_id |
| --- | --- | --- |
| P | read-1608-1611-20261106/job-01/ | 01a1af3f-cd26-7dc1-b861-dd25c8937380 |
| C | counter-1608-1611-20261106/job-01/ | 01a1af56-39a1-7371-81c2-e4ba8e756e16 |
| 最终 native A | adjudication-1608-1611-20261106/ | /root/m6_v01_adjudicator_astra |

三身份确异。P 本人确认准确候选，C 本人确认并首次冻结其三个最终领域输出，A 本人独立接受准确候选并回读冻结；声明各自在原 output-locks.json，未由本辅助改写或补签。P/C 的 request.json 均 completed、exit_code=0；首条 thread.started 与 request.task_id、原锁责任相符，请求 gpt-6-astra / xhigh / default。首事件分别 77 B / ED7C4A0218A76093862E573390BC7BFF9A078E1A07551CE4AB41AF0A5B281938、77 B / 848A02F28D58BABB3873EFBBA33F28BC70637B4134271208B5EA10F5E179B1F0。仅窄核宿主请求与首事件，未锁整个可增长 host 流、未读私有思考或凭据；请求值不称独立服务端模型证明。native A 身份及配置继承根已核真实派工，不编造其 CLI UUID 或新 backend 遥测。

各域 output-locks.json 本人原件的 raw 身份：

| 角色 | bytes | SHA256 |
| --- | ---: | --- |
| P | 2416 | EE1E2C0F1AC8DDF4DB5A3287595141AAA62407D7537B15C8CEEB14A3081B8E57 |
| C | 2106 | 40BFFDE02679E7C3FF489AB79A9A07DD35FFA920D5A86634DB5C92A12DE751C2 |
| A | 4361 | 82A1C8A3F56D5FDE455FF7D357A313C492017326513C834945CC7A92C53FACA9 |

直接用现有 `g.verify_handoff_files(..., kind="outputs", workspace_root=root)` 核九项输出。P/A 成员键为 outputs，C 实际键为 output_files，现有 reader 原样支持，未更名或改旧锁。准确输出为：

| 角色/文件 | bytes | raw SHA256 |
| --- | ---: | --- |
| P producer-reading.md | 16009 | AFBC2CB7E63EAEE87BB38EE84C1B149FC30D94EE56925A53B7E432521351355B |
| P changes.json | 8193 | 140ABA7BF3C4F0AC83636E8A58E014D743E14572027573F79A66D46B89946A7A |
| P input-locks.json | 33549 | D53D31C581D3A1851D1EB672FA1E476655D8448E48A920474B1B1CECA559572D |
| C counter-review.md | 21616 | 9B9C90AE3184D518E27F8FF65017F00F55DE2C699D5FC3BBD949D20BBA8DE5B4 |
| C reading-scope.md | 8306 | 13B3710AD03B46897799EC41437454446D885500525B4B42C318F0DDDAB6A1F1 |
| C input-locks.json | 9318 | 8D50BCFCC686A3E7CFCFEA102E7A75425CCC148752F1BE10D8577A6BD0D4E7AE |
| A adjudication.md | 20654 | 521CE512641BD98319568956EDEAA7BC379660773D7E57E4433EB71AA9BDB15E |
| A reading-scope.md | 7567 | E1812E3CB1A9097AE476AC82B4A683AA03307DDC9C8BBC9993CB0002E669182E |
| A input-locks.json | 14609 | 8804A0E0176E60C5841CDFC910BAA4BB649BC42A42C047246A48E7C667F649DF |

## 3. 必要直接边、有效旧责任与 reader

P input-locks.json 的实际集合是 `/input_files` 共 64 项。已读清字段而非将说明对象当数组；只对必要直接对象消费，不递归其内部全部历史地址。复用本辅助既有 V11 SU1604—1607 同版记录的 path/bytes/hash 身份：索引 0—3（四规则）、9—10（两源记录）、16—17（卷 root successor/dossier）共八项。新核其余 50 项 current 文件 raw bytes/hash；六个带明确历史 git_revision 的原 P 单独按其已有 reader 处理，不强比今日同路径。

C `/producer_originals` 明确四项 P 原件，由现有 verify_handoff_files 有界核准；C `/retained_input_table` 指向上述准确 P input-locks.json#/input_files，索引 0—63，manifest hash 同。A `/effective_chain_files` 明确八项 P/C 原件同样核准；A `/retained_input_table` 引用同一准确 64 项，不复制整链或把 inherited reading 转署本辅助。没有新的 C/A 输入冲突。

本片五有效旧局部链与载体的直接原件准确位于 P 表索引 18—37，每链为 P/C/A/carriers.jsonl 四项；文化研究原件为索引 38。均已实核当前领域 raw 身份；完整载体只按其 source ID、整段 en/整条 notes、源 hash/line 联合核，不压为术语字符串许可。五根目录均接 `data/editorial/m5/local-20261031/v11-1604-1611/`：

- local-culture-01：1608-P35-P39-P.md、1608-P35-P39-C.md、1608-P35-P39-A.md，及 producer/carriers.jsonl。
- local-surfaces-05：1609-P17-P.md、1609-P17-C.md、1609-P17-A.md，及 producer/carriers.jsonl。
- local-surfaces-06：1610-four-surfaces-P.md、1610-four-surfaces-C.md、1610-four-surfaces-A.md，及 producer/carriers.jsonl。
- local-surfaces-07：1610-P47-P.md、1610-P47-C.md、1610-P47-A.md，及 producer/carriers.jsonl。
- local-names-02：1611-P36-dao-P.md、1611-P36-dao-C.md、1611-P36-dao-A.md，及 producer/carriers.jsonl。

各 P、C、A 实际分别在其 producer/、counter-review/、adjudication/ 子目录，准确全路径和旧责任保持在原 P 表；上述不是新别名表或收据链。索引 38 原件为 `data/research/m5/local-20261031/1608-five-thunders-juzi-P-sources.md`，2202 B / E922342E588539C43B12A1F13C56AD598E7BA0FFBC4A4274386AC96712713222。

六条明示 Git reader：P 表视图索引 39/43/47/51/55/59，分别对应原 P 索引 40/44/48/52/56/60；包为 OTHER、CULTURE、TITLES、PLACES.m5-three-existing、ABILITIES、0079。视图位于 `data/nomenclature/batches/attempts/` 下原表所列 `.producer.reading.json` 路径；均实核视图自身 raw hash，以及 original.path/bytes/sha256 和 source_git_commit 与表内原件及固定 `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 一致。历史 Git blob/视图展开等价性继承此次有效 P/C/A 已核准确版本，本辅助未调用 Git、未重新展开整包、未恢复 build 旧树。选定 item_record/read_scope 仍以原表为准；whole-file hash 不冒称新全文文学阅读。

四当前 production 原件为 P 表 11—14：`data/editorial/m5/local-20261031/v11-1604-1611/production-SU-001608.md`、`production-SU-001609.md`、`production-SU-001610.md`、`production-SU-001611.md`；shared 原件为索引 15 的 production-shared-inputs.md（有效阅读限制 1—90 行，不把历史行另造 hold）。卷 original-spirit root successor 及旧 dossier 继承相同版本，不能恢复 stale 原元神责任，也不把本片接受扩到卷外实际用途。

## 4. 八处差分、全部字段与完整 notes

四共同指定基底为 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 的同路径对象，身份在 P 表 4—7。准备时点四 current raw 独立核同该表；历史 Git 比较继承有效 P/C/A 已核 pin，未运行 Git。准确组合仅取 P changes.json 的 object#/changes/0—7；每项 field=en，保完整 before/after，而不是截句或查词替换。

| /changes 索引 | unit | 实际 pointer | target_segment_id / source_paragraph_id |
| ---: | --- | --- | --- |
| 0 | SU-001608 | /segments/33/en | SU-001608-T0034 / SU-001608-P0034 |
| 1 | SU-001608 | /segments/56/en | SU-001608-T0057 / SU-001608-P0057 |
| 2 | SU-001610 | /segments/11/en | SU-001610-T0012 / SU-001610-P0012 |
| 3 | SU-001610 | /segments/28/en | SU-001610-T0029 / SU-001610-P0029 |
| 4 | SU-001610 | /segments/30/en | SU-001610-T0031 / SU-001610-P0031 |
| 5 | SU-001610 | /segments/49/en | SU-001610-T0050 / SU-001610-P0050 |
| 6 | SU-001611 | /segments/10/en | SU-001611-T0011 / SU-001611-P0011 |
| 7 | SU-001611 | /segments/53/en | SU-001611-T0054 / SU-001611-P0054 |

八项路径、before、target、source 绑定及指针均准确，互不重叠。撤回这八项 en 后，四个完整 JSON 对象逐字段等于基底；不是“16”处差分。215 个完整 segment 不变，四题、四单位 notes、source/target IDs、source hashes、顺序、status 和所有其他非 en 字段保持。四基底能被约定 indent2＋单末 LF 序列化逐字重现。

九条现 segment.notes 按完整值保留，下表 bytes/hash 指完整注字符串 UTF-8，而不是 JSON 转义或片段：

| 锚 | bytes | notes SHA256 |
| --- | ---: | --- |
| 1608P35 | 216 | FE064F71730FFECDBDF3E1F884DF78F2712512F842887FF44CE74E4EC287C2BE |
| 1608P39 | 176 | 6C0DF9E4304839A753795C80670B7DAC16C90EF3DFBB5F48925600F48FCCB98F |
| 1609P17 | 205 | 7E3EDE4EADC326E3B8E7F44FB9412983EF3E751FF714EFAFF32BCF2E32F8CAD9 |
| 1610P1 | 287 | 43C2EC1D11CD276E208CD56F1003F4130FFE2A54939211A5E8DA3DE38E7D7542 |
| 1610P21 | 227 | 9587FA89FBDC9A83E018CCCB0FE8E9094CC8DCFB49E850498236425FD6E803C3 |
| 1610P32 | 224 | E29752BFACB855F35CD3AFE1E56D53B2F8B02C39D38681ABE14BB57B28B2B3EB |
| 1610P44 | 272 | 7B4EC30145AC5C1C7EBABB39798B6DAA4CDE30F5FDE0E993F2C8CF76682B3508 |
| 1610P47 | 203 | DF3D847400C32BC351BD877A76DCB166F1DC05D47E98E2BCEC4ACA07D44B38BF |
| 1611P14 | 215 | AE669C1471E745B4F5A168807101CFC32A0C2D71B7D7812E173EA32108362929 |

其余 214 段保持 notes 缺键。旧五链合计九条 carrier 是上表前八个带注锚加无注 1611P36，不与“九条现段注”混数；1611P14 是另有的现编号注。九条 carrier 的完整 en、notes 和源 hash/line 核同实际原件；均不在八改中。1611P36 原 carrier.notes 空串与 current 缺键兼容，保持当前缺键，不补空串/null；其完整现 en 为 301 B / 50ECF1E9F74CD7F70045AC4059AE782ED145C4848C511DEA8BCF16C4DF624AC8。

所有旧源疑、注中限制、竞争解释、损失、声源和披露条件按实际 A/reading-scope 原件继续有效，不被机械 QA 消除或改写。根已承读具体处置，本报告不另用缩略语义概述替代整注或新设文学门。

## 5. 准确 raw payload 与不写对象

正式目标均在 `translation/en/units/`。最终序列化为 `json.dumps(candidate, ensure_ascii=False, indent=2) + '\n'`，编码 UTF-8，单个末尾 LF；以下均为 actual raw bytes/SHA256，不是 canonical logical hash。

| 待写文件 | 准备时 before bytes | before SHA256 | 最终 bytes | 最终 SHA256 |
| --- | ---: | --- | ---: | --- |
| SU-001608.json | 20538 | FC6B2D703C8A2F81EE523938192025F099A51A7183C666008CD4939F2491215B | 20534 | A581841E619E11E89FE8BF574B9DEEF9C6BC0132D8DBBA939144637156B64010 |
| SU-001610.json | 20909 | C9EAD32B91A0FCBAC386558A8F32C6D6453CD2A52CB6A9A34F1342F32E222834 | 20932 | 604BE5E455249B9747C98F376BB61D3EED48442D8AE9E1B3786B345688D8FDFC |
| SU-001611.json | 19065 | B82ACDC2D55D39107393962678DA75DFD0EBEABDCF2D46A7F34855BDBC4D6533 | 19053 | 7BE9810D2139A74AD885FC1D7DDD2510618552C9C359FA2F3902C03B98CAE1CE |

SU-001609.json 无任何对象变化，完整 raw 18034 B / 4C7B2105A51F80825E35321271D0FCDF9E4F986C658E3DE7656E5A8042349229，严格不写。没有格式-only 变化，回滚仍保原 raw 而非重新序列化原对象。

前邻 SU-001607.json 当前 19503 B / 45E14F4BCB55CEA7E126B979371B2704BD347A148FBCCA7EB5BCECA14BA41E39，符合已装接口。文学 A 只读 P50—54 五接口，不能称整个1607接受；本片 payload 不包含该文件。后邻 SU-001612.json 仅保护 raw 身份：19496 B / 3F73665FA739CB130E298FEE3C878B6C5BF0EA130355C2781C63CC520DBFEEAC；不声称文学阅读，不新增后邻旧链依赖。上述保护对象及所有范围外单元不写。

## 6. 唯一最终 scoped QA 与源绑定

采用现有 `scripts/novel_pipeline.py`，仅在内存投影四最终对象、既有 status.tsv 表头和四条 draft 状态行、本片四源单元及 223 源段对象，调用一次：

`validate_translation_units(corpus, validation_only=True, pilot_entry_authorized=False, formal_entry_authorized=False)`

用 Path.glob、status 读取及 load_json 的有界内存适配提供准确范围，不改 validator、源或正式文件，不写临时整章候选。输出 translation_files=4、status_counts={draft:4}、valid=true、errors=[]、warnings=[]。覆盖分别 59/59、49/49、60/60、55/55，均 complete_source_coverage=true、英文非空；总计223/223。validation_only 的 entry_authorized=false/production_authorized=false 是本次明确参数，不是新增入口核验或文学不接受。

源记录从保留 `data/source/history/source-units-8E0A7047DCB2.jsonl` 和 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 按稳定 source_unit_id/paragraph_id 选择，不把 source_line 当文件行号。四 source critical hashes 同各 base；223 源段的实际 zh_critical SHA、顺序、完整唯一 source map 及八 changed_source_anchors 的 hash/line/patch_ids 均核同，223 段 patch_ids 全空。未修中文、未重建源、未运行全库 QA 或同代码 tests，未重复最终候选 QA。

两源文件同版身份继承：source-units 1370066 B / 8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141；paragraphs 80836528 B / BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD。critical corpus B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0 与 accepted M5 676cd0d2361d45efea7d6967ba5e46fd247fc569 继承，未重哈全源或 reopening M1—M5。

## 7. 九控制保护与既有原子接点

下列九对象在本次准备及唯一 QA 前后 raw 相同；没有写入，也不属于三 payload。九项明确列出，其中包括既有 translation-issues.tsv，未建立新表。

| 对象 | bytes | raw SHA256 |
| --- | ---: | --- |
| data/alignment/status.tsv | 756146 | 045FCF5A0B05D9A4D499D25AF2A19E631226DFD3FFC293E1BACB6E90FB9C583D |
| data/editorial/translation-work-packages.json | 11964 | 21A632DA6AE84C53A91A2E8DA39C8A571185B2FADF4B41C899E73A0A9176B221 |
| data/editorial/m5-full-draft-snapshot.json | 602430 | 3E224D1F94F4E2829D60A7E3B89B1B3378C8A6580F4C880BEEC79BC65B33A794 |
| data/editorial/full-draft-approval.json | 1685 | E03297A258F28789DF65CA536D8B1C69DCE1279A496AE6315071668BFB313C36 |
| data/editorial/bilingual-edit-approval.json | 358 | 42973B6E5B7427E08090610B96D7266452C9DE5730C0C4F2250AF5D85537C278 |
| translation/en/metadata.json | 5425 | 2C1A10215BD1245D7D94BAF14DBD5E58503B0387DD6BA79114014F972D34226C |
| data/governance/task-receipts.tsv | 2068249 | 83AB7FDF74F099C1B8D0C6ADFE384236321EED0F24CF618B574B93A57C36B7F2 |
| data/editorial/patches.json | 200802 | CDF90672DFD571B45CC2343DF85C199446D38F3B8C7B49487DAFE507CA1FD08E |
| data/editorial/translation-issues.tsv | 1128 | 201BA4C862A733126D292253E29820E32B14C471155D4BEF72E3B9D4BF8E4DD5 |

只读 `_prepare_install_evidence_handoff(payloads, None)` 已通过，返回 None；未调用 writer。根可核实际 before，重放冻结 P 八完整 after，核第5节已过唯一 QA 的三 raw 身份，沿既有 `_install_with_evidence_handoff(payloads, handoff=None, verify=...)` 安装。该 helper 保写前原 bytes 及进程内验证异常回滚，不声称跨进程崩溃事务。前置 before 或 postverify 不符时不得静默继续。

postverify 只需核三实际 payload raw、未改字段/完整 notes/缺键、SU1609与邻单元保护及源/M5/九控制对象；不重跑同态223段 QA 或旧链。四单元继续 draft，TR-V11.m6 not-started 不由本片升级；不新增 fragment receipt/subject，不改冻结 M5、文学原件或正式台账。本辅助无技术阻断需长链修复；本报告回读冻结交根后按最新暂停边界停止，不自行扩围。
