**结论：需修正；发现一处中等严重度的输入拒绝边界缺口。固定427条的实际锚映射、224条机械投影及指定56测试均核验通过。**

2026-10-04。本稿是独立技术反审，不是文学研究、PROJECT签署或M2接受。生产任务真实UUID为`01a0b8cd-4168-7bb2-a7fd-afa33b150d85`；本C身份仅由宿主本次`thread.started`绑定，不借用owner或继承环境ID。已读根AGENTS.md；使用宿主摘入的现行入口，未重读接续历史。未派生任务，未访问网页，未引入英文候选。

**必须修正R1：显式null被当成字段缺失，违反本次“损坏已声明值不偷偷fallback”的要求。**

位置为`scripts/novel_pipeline.py:7099—7108`，尤其`entry.get("first_anchor")`及`entry.get("explicit_su_anchors")`后的`is None`判断。字段不存在与字段已声明为JSON null均得到Python None，后者会跳过拒绝而采用后备锚。独立探针得到：

| 实际输入 | 当前返回 | 应有结果 |
| --- | --- | --- |
| `{"first_anchor": null, "body": "SU-000001-P0001"}` | `SU-000001-P0001` | 拒绝损坏的已声明首锚 |
| `{"first_anchor": null, "explicit_su_anchors": ["SU-000002-P0001"]}` | `SU-000002-P0001` | 拒绝，不能回退到列表 |
| `{"explicit_su_anchors": null, "body": "SU-000001-P0001"}` | `SU-000001-P0001` | 拒绝损坏的已声明列表 |

建议仅按键是否存在区分包装：有`first_anchor`即验证其值；该键不存在才检查`explicit_su_anchors`，列表键存在即验证类型／非空／所选首项；两键都不存在才读正文。为上述三种null输入补拒绝测试，并继续保留“键缺失可回退”的正例。无需改变门禁、固定TP输入、文学裁定或源文。

此缺口当前没有污染427条：逐项检查未见这两个字段的显式null。现有8测试覆盖空字符串、非字符串、坏格式、空列表、错类型、无锚、顺序与不变性，但不覆盖null，因此56项全过不足以证明P的拒绝边界声称完全成立。本C未改受审代码或测试，修正留根主任务办理。

**确切受审版本。** 下表路径相对`.`；全部实算吻合P所列锁。P稿自身另行实锁如下。

| 文件 | SHA256 |
| --- | --- |
| `data/governance/incidents/m2-tp-anchor-compatibility-20261004.producer.md` | `E83D29771990B2BB9EDEC8EDD0ED9ECB17EDB74D61A2D39D094998970A1E0251` |
| `build/cli-construction/resume-m2-bounded-review-technical-20261004-a/job-02/candidate/scripts/novel_pipeline.py` | `13AE7CC18E87EC71032CD7EA63A1E88F2C40DBD7B07A9E0ACF5D77E116778B3E` |
| `scripts/novel_pipeline.py` | `3BFD0F4FB437AE15C6852B574D1AA9272B8EE33C4B2C8F17F7BA3E9D54859310` |
| `tests/test_m2_tp_anchor_compatibility.py` | `21E3578FDCFBB77C9D28A5E44ED022BD2395D63AE5F4F9CABCA05BEB75B8BA06` |
| `scripts/research/translation-preparation/project_tp_no_extra.py` | `4C926BF77636949BDA7A86AF69FCB0EB4D000915D1ECE85C32F89C1609333A4E` |
| `build/cli-construction/root-m2-tp-no-extra-projection-20261004-b/projection.json` | `0961AD64B10F85F2EF1A38C98B68FD4975A57273EA0FEB9141371388E64E869A` |

主脚本与旧candidate逐字节分行比较只有两段差分：旧7089行附近插入函数、旧7114行调用换为当前7139行；新增区涉及换行字节，其他区段字节相同。没有扩大重构、变更政策或修改M0/M1核心payload的代码。`m2_external_tp_anchor`只读取已给包装；未排序、搜索小说、改变TP记录或产生首见判断。

独立执行旧census函数与新函数，对同一固定池得到相同3744个输入ID；仅`TP-383`至`TP-427`共45条的`anchor`从None变为标准SU段ID。全部record hash及其他字段不变，前382条锚逐一等于原`first_anchor`。427个选取锚全在当前120697段清单中，382／33／12包装计数吻合；原序显式列表与完整正文均保留。TP-393仍选`SU-001930-P0018`，TP-416仍选`SU-002019-P0039`。实际原记录深比较不变，固定JSON和可读TP的前后文件锁不变。这里确认的是既有材料完整性与可解析性，不重审45条文学解释。

标准后续校验依旧要求当前段存在、段文本hash相符、TP用途锚在组内及AF047→D758迁移证据；没有通过新函数豁免这些校验。空值字符串、空列表、坏格式和完全无锚的拒绝均实际验证；唯一发现的遗漏是R1。

**224条投影核验通过，限于机械摘录及限制传递。**

已核两C的实际处置表、A对这些处置的采用界及源消费差分；不重新判断是否应当排除外源。脚本的8项输入锁全部有效。在内存执行原脚本`project()`，其JSON对象与锁定输出完全一致；按原脚本CRLF序列化后，字节及SHA256也完全一致，未调用写出入口改写原产物。

前段恰为C1的N01—N07七组、93个成员，七段理由逐字相等；后段恰为C2“保留”列131行，逐行理由按原序逐字串接。合计224个唯一ID，全部符合`TP-[0-9]{3}`，没有`tp:`前缀。剩余203个ID与该224集合不交，合集恰为427；输出明确说明它们不由本片段判断研究或装配是否完成。`actual_prior_checks`与对应组成员一致，表述明确归属于此前C/A的实审范围，没有冒充本C重读TP、没有外推到1485条目负向池。

各组`local_anchors`恰为组内所选用途锚的去重集合，hash逐一等于当前段`zh_critical`的UTF-8 SHA256。脚本对最终锚集合排序只影响序列化，不影响每个TP先选哪一锚。

共享接口仍在原理由中：前段149→Q24、153→Q04、201→Q47以及141／185／187印类、202夺舍反例均随原组保留；后段264／311／316→G05、309→G16、352→R13、365→G21、367→G23、404／406→G26均未丢失。TP-327属于其余203，不在这224中，不能借本片段关闭它的G16接口。全局限制还明确要求保留所有共享词族接口，最终挂接沿既裁结论，不把“无需另加”读成“没有文化背景”。

D758消费限制通过每组确切C、A、迁移说明和TP全文的hash引用保留，并非将所有差分重新内嵌为新主张。TP-228逐项理由明确“以当前战星野消费，见四锚表”；所锁C/A保留1190P21/P29、1198P2/P3及“人物推断／尚未融合”限制。前段183、187的C补列由每组A及相应C完整引用携带，避免仅沿原迁移P漏掉补列。TP-191不在本片段，未被误计完成；367、371等仍携带1887／1891用当前校字、不得并主体或抹字差的限制。该片段足以忠实交接，但本C不把引用链等同于最终正式装配已完成。

| 机械投影锁定输入 | SHA256 |
| --- | --- |
| `data/nomenclature/discovery/r1-20261004-tp-001-213-external-screening.counter-review.md` | `33B891D29011096E474E802A78E3211CAC81A799DA98EB983CDE48DD59621E1F` |
| `data/nomenclature/discovery/r1-20261004-tp-214-427-external-screening.counter-review.md` | `45EE6381A32B9BBB6855D8FE7E8C95587F3D65D82E1F0FCC71B42167BB044A1D` |
| `data/nomenclature/discovery/r1-20261004-tp-external-screening.adjudication.md` | `6EB57910D4573507DF1331C8DD8BA7911BFA034919BE424C00FCA8993C0E57DF` |
| `data/nomenclature/discovery/r1-20261003-tp-current-source-consumption.producer.md` | `94AA69768357272F03EB85D28251EBC8E8984444871C0C10AFDDB0AFF7BC26D1` |
| `build/translation-preparation/tp4-v2/materials-v2.json` | `63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805` |
| `docs/research/translation-preparation/tp4-materials-v2.md` | `2D6E648355D54C5C0E4A5FCBD32E350E6BFD27077868D9CB48089AED1CCF71E6` |
| `build/manifests/paragraphs.jsonl` | `86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB` |
| `build/zh-critical.txt` | `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00` |

**实际测试及标准校验。** 留证复跑命令从项目根执行：

```powershell
python -B -X utf8 build/cli-construction/resume-m2-tp-anchor-technical-counter-20261004-b/job-01/technical-probes.py
python -B -X utf8 build/cli-construction/resume-m2-tp-anchor-technical-counter-20261004-b/job-01/standard-state-probe.py
```

第一条在本进程加入项目根与`tests`至`sys.path`，将既有fixture的输出目录定向本job的`test-fixtures/`，不修改测试文件或全机配置。留证结果为8个新锚测试＋29个external_route＋7个external_foundation＋12个bounded_review＝56项，0失败、0错误、0跳过，耗时5.507秒。初次常规调用未作为留证计数；没有宣称全库测试通过。三份既有模块锁依次为`5255C1CA7DE7EA82F8AD53FC6BE910859E465617D2FDBC44E2C68B892376B377`、`3055F5CAB4C9468B9A3066FF908BDE251DD5DD1253870770BAD185B697BFE699`、`21FCC77AA307C3AF325274FA483F13F5EFF6D481E99DFE1348596430620AC4A2`。

第二条只调用现有标准函数重建内存corpus及验证，不调用会写全局build的命令。为说明proof关系，有限查看并调用现有M0承接逻辑；`scripts/m2_recovery_successor.py`锁为`3D7CDFCCB8725CE4AB3C9D24EAE6BAC7D4B679BD6513005C2B963B596C1CC136`，未改该文件。实际结果：

- registry有效，2283条receipt、441个已接受裁链；M0承接链有效，`new_literary_acceptance=false`、`m1_re_signed=false`、`receipt_input_rewritten=false`。当前兼容证明锁`6625A7810B50E6BB4AA2FECB789DC8826AA6B67D27A65BBBF30C8E6B9CA846A1`。
- M1标准校验有效、2093／2093完成，既有M0/M1 gate锁均有效。本次修正没有使这两级proof失效，不需要新增验收层或文学第三裁。
- M2标准校验不通过，`chinese_research_complete=false`；筛选正式载荷仍为空，实报`M2 screening dispositions must be a nonempty array`，输入数3744、装配去向0。此0仅指正式载荷，不能抹去既有文学研究成果。
- 当前M2快照仍stale，并报旧schema/profile与现行路线不匹配；正式表尚有既有receipt绑定、subject、类别等错误。没有将这些错误归因于新增锚函数或在本任务修复它们。M2与M3接受开关仍为false。

为核实精确改动的影响，另把旧candidate的census函数在内存代入当前未改的筛选校验器：前后同样拒绝空dispositions，仅census摘要由`726383F8C8FC8B58689863CF9E30892E3FDB650130B2B9149488C014EE6C2581`变为`0E285B0FBAB494C364FA381E8159C1721B3D62BAF58DF294905FF5F997102C04`，对应那45个None的修正，没有假通过M2。未来正式组合须绑定新摘要，不能沿用旧摘要冒充同一payload。`build_is_fresh=false`亦已记录；标准fingerprint本来包含主脚本字节，代码改变会影响派生报告新鲜性，这与M0/M1文学接受失效不同。本C未运行全局重建、未补新proof层。

核验前后，底本仍`0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，patch仍`CCF4550029DC1DA158FC13C296035D728D94B4C7A119D321596EF99F6D19B5ED`，registry仍`878894B9C11FE09E1465E2268CD3252CA0560E20B49CD81A71FC543386852E3A`。输入、TP、正式items／origins／sources、manifest、gate、快照及受审代码均实核不变，完整锁清单见探针结果。未改宿主管理文件，未签收据或更新正式接受。

本job随附的可复现探针、执行结果及锁如下；标准校验错误保留总数、规范摘要及前12条，以免把无关旧错堆入本反审。

| 本job文件 | SHA256 |
| --- | --- |
| `technical-probes.py` | `3A02E81F670B61AB16C35D5FC8E730E40C5931CA3745D14A62AA592F437D6887` |
| `probe-results.json`（含427项选取锚及原记录锁） | `BA725D6519421F41FC5B339C016E8D6A3B046EB80B74BFEA89B8D1581A11C920` |
| `tests-56.log` | `0F5BDD3F67A8D64532721DC96E8BC0C3F4C0AF8A13FF038061CE8A0AA9B54A0B` |
| `standard-state-probe.py` | `6055E2218672833D5762851A608769EB0E847D6929A6611A9F9BB83CBA3BBDA8` |
| `standard-state-results.json` | `5B96C8955EF1FD0D986611982C5FD8D7A732621F8971F33594950E24871D26AF` |
| `screening-delta-results.json` | `C5E6D3C2EA307E84E43AD042E3C5180DFBE34A0CB1A7ED1C59EB775696532BE8` |

根主任务可据本稿保留实际数据／投影核验结果，局部修复R1并补测后采用代码。本稿不授予文学接受；也不要求为这处技术修正另设第三文学裁定。交付时冻结，本文SHA256由外部计算，不写自指锁。
