# M7 已冻结事务的版本差异独立复审

reviewer_task_id: 01a1d7ef-2641-7052-aa41-7be025bfc826  
identity_source: 本 job 的宿主 stdout.jsonl 首条 thread.started.thread_id  
model/effort: 宿主 request.json 指定 gpt-6.1-sol / xhigh  
role: independent technical reviewer；不担任文学 P/C/A、正式写手或协调端  
date: 2026-11-14 Asia/Shanghai

**结论：指定版本的 install-successor 多组机制有界可用；当前工作文件组合暂不可正式运行，因为 check_current.py 在复审后发生版本漂移。** 两个层次不得合并成“事务从未审过”或“当前新版已经通过”。完整核读、实测的是下表指定字节；它们保留了真实文学判决、三角色独立性、精确源锚、M6 与已选前缀、完整末态树、旧收据及异常回滚。无需等下一条文学链、全书 QA 或 MASTER 才能评价这个安装机制。实际新组仍必须有自己的完整已裁链，唯一正式根仍须按真实当前授权、HEAD、代码及 before 构造请求。

指定 adapter 的 render 路径另有可复现限制：拒绝现合同允许的 parts[] 组合注。这个限制不阻断初始 partial 选择下、无 placements 的正文两改安装，但阻断含组合注的全书渲染。新观测 adapter 看来修改了该函数；本任务没有授权把漂移字节替换为指定输入，故不补签其修复，也不要求删注绕过错误。当前缺最终选择、实存冻结母版及真实 QA/MASTER 两链，本件不授予这些接受。

**责任与继承。** 已读根 AGENTS.md，并遵守本份派工的授权与暂停边界；未展开续作整页流水或其他角色待办。续作文件仅作为准确授权字节被 hash，并由现有解析器提取当前执行入口；没有把其余历史当任务输入。指定前审 output-locks.json 的 SHA 为 `755EB9ED6B6B5E8EF0AA7E8AC8C51929F351D13248C5A68802DC4DCEDB90B763`，其中 review.md 的 SHA 为 `6F80F988D8A7FF8E99C9A0393A3EAF7D6574EC4F95F256817374738307E460AA`，均核实并读其结论与限度。完整继承其实际两改、116 段 scoped QA、旧单组机制及未使用旧版本的处置；不重复文学审裁或全库 QA。本件只解答新指定源码差异，不消除其既存输入与阶段条件。

**实际审过的实现。** write_steps.py 与 check_current.py 均按完整源码读过；preflight、14+6 窄测和 WRITE_STEPS.md 完整核读。大型 pipeline 与治理实现按实际调用的末态树、包责任恢复、收据合并/链验证、读者注协议、母版/最终 QA 验证接口限域阅读，不声称全文审计。read_master_chapter.py 只核身份及原已有界结论，未重审整个离线阅读器。所有路径相对项目根。

| 文件 | 本次实际审/测的 SHA256 |
| --- | --- |
| data/editorial/m7/technical/final-reception/write_steps.py | `1F7C0BEA5C849B68EA13754D44DF93FDD2696F04BC13B477DEEFAD3EFBF2EB0D` |
| data/editorial/m7/technical/final-reception/check_current.py | `BBF945CFA93544B517469EEBA6042D296BC8CD65A86C290CC9C552DFDB805049` |
| data/editorial/m7/technical/final-reception/preflight_successor.py | `D57D62D7792E4471B3C6DE6A8B0EAD7EDC133C930E47FB86A64DBA8161E5490B` |
| data/editorial/m7/technical/final-reception/test_write_steps.py | `759AE4047ED5144035FD6E414517889637E6352AD021414E4538F1D188E83B80` |
| data/editorial/m7/technical/final-reception/test_adapter.py | `F66AC3A538DCB2F3B796BED55CE89F21600F86E772E23B90A9BAF417E4758A5D` |
| data/editorial/m7/technical/final-reception/WRITE_STEPS.md | `C08BF293219DFD6BEB12C2ECDC5AD4A1A417846E5B705FC74E777BDD0C7C7071` |
| scripts/novel_pipeline.py | `1A2BB912AEA78DCC677B859BF5576114D9C3A6DBAAF60629F7B2732F06780DC2` |
| scripts/pipeline_governance.py | `63966D72F86CF06D8126E08F875FA2122407BA76DE67F4766689B5F0439B1D32` |
| scripts/m5_bounded_freeze.py | `9558184BB325F9124877F3D99716F153B7B227BE522ACDA5908A07C71FA6EA97` |
| scripts/optimized_translation/mainline_bridge.py | `489833E544AE5143483BDAC172A63BF13F72195EFB321676C1D36D20E3A0DAF6` |
| scripts/master_note_text.py | `61C9BE28A7FAF62206FCE94E6D378939F3E6C3429AE0326B95ADC5869F521AB2` |
| scripts/translation_presentation.py | `8E5C42B71D632B4E924C256202D122AAE1034CD4F512817A5131F7ACE13D2B52` |
| scripts/read_master_chapter.py（身份核对） | `7D2B7CFC9FB7D1E495130FA63528BC0F705444C61320C74A7C20C27076250F20` |
| tests/test_m7_master_domain_witness.py（相关组合注用例源码，未执行） | `067F13ABE69EFCF2D07E57885CB6402056E7CB542CE85CC028F22754C851DEF5` |

最后一次完整实跑开始/结束，上表及该轮记录的全部输入 SHA 均相同。此后实际观测到 check_current.py 为 **`5D69A386D6F0DF16D431A1E1734ACFFB5E0E9750646D1DB3CF3E0B3C00CCC618`，34305 bytes**；其 LastWriteTimeUtc 为 2026-11-14 02:48:52。write_steps.py 仍为指定 SHA。新函数片段增加了 parts 遍历及两个阅读/文本模块的 guard；这只是漂移观察，不是对新版完整逻辑或运行结果的独立放行。没有保存重建旧 adapter、改锁套新版或再运行漂移实现。正式请求的 code pins 也必须反映同一准确实现组合。

2026-11-14T02:53:10Z 的封稿核对另见 adapter 再次变化，文档和执行入口也变化。以下只记录新观测，不追赶重读或将其纳入批准。执行入口在末轮实跑的 SHA 为 `3FCFBF7DE29FFC5AF4E7CB8EDD06960545EBF60D31A78B8300A683B8C31DCE81`（325938 bytes），下表新字节不是本件已测授权输入；本任务实际权限仍由本份派工界定。

| 新观测文件 | bytes | 未审 SHA256 |
| --- | ---: | --- |
| data/editorial/m7/technical/final-reception/check_current.py | 34387 | `29C51279304D05751CE5B46940BF98D10069A56CB9E2F10A7CF003668EE5C4E9` |
| data/editorial/m7/technical/final-reception/WRITE_STEPS.md | 15093 | `D63A31ACBA6707501943CEB7F9CFA5A22F6566AD555FF5DB5E0AA2F06F58F6D6` |
| docs/workflow/continuation-20260919.md | 326023 | `D2C0E4B4E4B435690CAE0CF5A0F3D998E6B73A740D599337BB752FE3857E9273` |

**授权、缓存与可运行条件。** 指定 writer:58–91、377–409 使用原有执行入口而不增加权限登记：请求精确 expected_head；Git 中该 commit 的完整入口 bytes；worktree 同一文件的准确 SHA/bytes；唯一当前授权 writer；实际 caller 与 request writer 一致。短事务在备份前后、验证后、结果后、提交清理后复核边界。实测拒绝错误 caller、错误入口 SHA、工作入口字节不同、重复入口和事务内/后边界漂移。按本任务“不得 Git”限制，Git show 和 HEAD 查询均以明确 mock 测协议，任何子进程在测试审计钩子中被禁止；本件没有核当前真实 Git HEAD、提交内授权文件或生成可正式执行的请求。正式根需实际提供这些事实，不能用本件的 mock HEAD `aaaa…`。

`prepared=` 的旧问题已在指定 writer:402–406 改为核准确 selected_successor、pipeline、snapshot/tree 和 guard。遗漏已装组的缓存负测确实被拒；相同选择的子例通过该绑定后，在“结果路径未于 before 声明”的下一个合法护栏被拒。该子例测试自身错误地期待再后一层“空 groups”错误，故该项不是通过，详见下文。代码审查支持正确 before 下的绑定逻辑，但不把这个子例写成完整缓存成功或真实 whole-book 准备通过。默认 CLI 使用 prepared=None，仍是本件主要可用路径。

正式可运行仅指：精确已审组合可再次从其领域原件提供，真实根身份及 Git/入口边界一致；当前批准和 M6 原件未漂移；current_successors 准确列出全部已装组；新 groups 各自有真实三收据、三冻结根、正确 subject；before/output 集合准确；QA、MASTER、checksums 尚未开始且 master 空。旧版本未保留时本件不是重建旧代码的许可。对当前漂移组合，须由原技术责任端确定准确新版本后再有界复核，不能直接拿本件作其批准。

**多组、末态树、源锚与旧责任的处置。** 指定 adapter:180–238 将每个非空 delta 的完整已知 M6/已选 prefix 作为基底；每组保留自己的准确 subject。逐条断言完整源 ID/行/hash、实际 TID 的 source_paragraph_ids、文件成员 SHA、en pointer、before 与非空不同 after，拒绝 TID 重叠、非 en 指针、未知对象键、错路径与未选前缀。替换完整 JSON string token 仅准一次，再与现有 apply_content_changes 的完整 document 结果比较；不重序列化其它字段或整文件。states 保留每个准确前缀，不把任意当前树认作基底。

独立合成试验有两组、三个 en 字段、两个变化单元，同文件两个不同字段，另保留未变单元及 META。两组同 M6 基底时逆序组合 byte/tree 相同；第二组改用第一组准确已选前缀时末态仍相同；分两次 job-local 事务与一次事务的全部正文/元数据字节相同。合成树 SHA 为 `0B2AF82736CC6F0856DA28631EA2DCB0C0CA362C75B86FC0F249F8E156C54F46`，只是机制夹具，不是小说候选。其 author 明示无任务/无文学批准，没有造第二个真实文学链或正式收据。

新组 `en_receipt_groups` 使用原治理合并器，要求每组恰三实际行并按各自实际 scope 检验 subject、P 所属作者和完整三冻结根。原治理协议检查三角色 task_id 互异、输出互异、C→P/A→C、状态与 scope；本件对真实链的 self-review、错 scope、错根均实测拒绝。给原两改 subject 加入额外操作，或用原 triple 担保另一单条 subject，都被实际治理 subject 检验拒绝；未尝试制造第三条有效文学链。缺链不能靠 delta 能机械组合就获得正式状态。

post 验证不是只核变化文件：adapter:312 比较整个 current target-tree entries，:313–314 再核组合 after 的准确 bytes。真实 M6 清单含 2083 个 entries；本件用真实已验证原链和真实组合、只模拟清单中 META hash 漂移，实测完整树校验拒绝。该负测 mock 的只是当前 tree reader 和已实际验证的 receipt report，不是捏造 accepted 判决。多范围 M6 pushback 试验验证 inherited_package_check 将所有受影响单元替回准确 M6 documents，未变单元与 metadata 原样交原 validator，当前文档未被就地改写；该传参试验没有伪造包验证通过。原全量包 validator 的真实包 subject 机制已读，本件未重新运行全部十四包。

**真实原件及载荷。** 0007/0008/0009 和三冻结根按原治理/preflight 实读验证，三真实责任仍为 `/root/m7_literary_producer`、`01a1d7c4-ec53-72e1-894b-e3b512f2a3e9`、`/root/m7_literary_a`。producer delta `11FC8FFC7D966253CAB4741E592ECD09915550DAF5F9E6D9A96FC2A480802BC7` 仍仅含两个完整 after。三根 SHA 依次 `0FC511C5C1083B0E879B6FA499CAF154B459D4EB3D486539C442C87069479A45`、`78C102B70227CBBC2CA716FC5A3A321F498479DBB8A52F923E5AC9139DC36B2D`、`DE772B0A9B5EC14667BC4C75BFFBE6B0769379FA7431294CFF27B17FE36B4658`；receipt-candidate.tsv 为 `0F53051FB0EBB4EC9E865ECB5C072351A2253173B4EC77C6508AF2623A2FED07`。必要文学正文、旧 P/C/A 论证及全表继续引用前审表列准确领域原件，不在此重嵌或重新审裁。

`preflight(source_and_compose=True)` 对准确留存 source 的 2079 单元、120697 段及选定两个源锚作实检；不是重新准入源、历史重放或全书双语 QA。预期当前树为 `2FDC1168B4BDE8F52F06AD1340D38C934DAA7A6FA3E42687FF01C42A226EDAC3`。两份 payload 与前审相同：

| 正式对象 | 生成 bytes | 实际 after SHA256 |
| --- | ---: | --- |
| translation/en/units/SU-000920.json | 19239 | `64912248F193455A2EC62DCF4E24130B2F02B65422F0983C72ED9AB489C9CB57` |
| translation/en/units/SU-001761.json | 18729 | `7CF9F4B5A7A6EDBB913355329A8DF68CC436B0A6A3535C29490EB7E9F05C1F50` |

当前真实 registry 为 `26BE461205E6BFD65A060AF271D1B4A073E36266A148A565EE227C1B7123E67D`，合并准确三行后的字节为 `50BC707BF8370593DA644B779C4BCECAB3BEA73E66FB0A55DC50FE7005C5D7E1`，本件实证新字节以整个旧文件为前缀。通用 merger 对任意未来 TSV 编码逐字节保持的限制仍继承；不能据此推断任意表示都不重序列化。真实两份 payload 和完整 merged registry 另在 job-local 隔离根经原 apply_transaction 写入，post 回读精确字节并用真实原 dossier 再验证合并链；临时备份清尽。这是实际载荷的隔离事务，不是正式 execute_request，不含一次新的116段 QA。

**CAS 与失败状态。** 指定 writer:94–187 仅移出明确声明输出的旧 guard，写后绑定已知 payload SHA 并读回，而非采纳任意写后文件。before、精确输出集合、输入 guard、备份后再次 CAS 与 formal boundary 均保留。原14+6测试和本件新增备份期漂移、内外边界/写后漂移窄测确认：错误 before、额外动态输出、验证错误、unexpected payload、备份期改动以及事务内授权漂移不给成功结果，旧字节恢复、新结果移除；回滚后按已知旧 hash 复核，未用旧 inode 误判。提交清理后 boundary 失败则精确报告 COMMITTED_BUT_POSTCHECK_FAILED，并保留已提交新字节与结果，不谎称回滚。清理失败与恢复失败的原有区别、备份保留条件、断电/强杀未验证限度完整继承前审；不称多文件断电 ACID。

**render 与两个 MASTER 对象的边界。** 指定 adapter:251–261 的 watch_selection_origins 只读 placements[].source，合法组合行只有 parts 时即报 `explicit selected reader origin missing`。本件用 job 内真实可读的两份合成文字原件、完整合法 transport schema 实跑：pipeline._master_reader_notes(preview=False) 接受同一 whole-book/parts 语法，而 adapter 拒绝。初轮夹具错误把 source 放在不属 editorial/target 的相对目录，先被正确领域规则拒绝；修正为 job 的项目相对领域地址后才复现 adapter 问题。tests/test_m7_master_domain_witness.py 已有真实 V06/V08 冻结 P 的同协议相关例子；本件只读其源码，未运行其预览，也没有采纳任何新读者选文。指定 adapter 的此缺口需技术修正并对新 hash 精确复核，不能修改真实选择或删掉 parts。

当前 reader-notes.json 的确为 partial（SHA `A927702F98E42323B62081ECFFD2DA999F94D7E50F2DAEC39CEA3B15B0B4A11F`），non-preview reader 实跑拒绝；final-qa、book-master-approval、checksums 均 not-started，master 未见实存文件，distinct_master_originals 实跑拒绝。whole-book 只是语法标记，非空 selection_evidence 也不自动证明必随项、混合/缺键/题注和披露位置已裁完；真实正式根仍按既有领域链整合，未齐继续 partial。这里不添加新文学审批层。

指定 writer:449–492 要求 finalized 选择、准确原件、空 master 及显式 artifact 集合，调用真实 renderer 并回读 canonical bytes/checksums，完成也只 freeze 技术输出。install-qa 核其独立 M7/MASTER subject、真实三收据及 P input_manifest；install-master 另要 approved final-QA、自己的 control/三收据、只改变既有 gate 决定与 lock，并由 verify_final 检查两组独立输出、两个输入 manifest、真实 canonical/QA/gate 与 accepted milestone。两个 governed subject、六项 QA 完整性和真实角色要求继续继承原协议，未去掉判决以求工具成功。

只有先取得并实检真实最终产物及对应链，才能据实使用这些接收入口。本件没有真实母版、最终六项 QA 或 MASTER 产物供运行，因此未执行 render-master、install-qa、install-master、verify_final，也不发其正式可运行接收结论。指定 check_current.py 裸 verify-final CLI 仍未传 current_successors，安装后应经带准确组选择的 writer/verify-result --rebuild 路径；这个入口限制不取消 install-successor 的有界机制结论。verify-result 不加 rebuild 只证明列出的 current output bytes；加 rebuild 仍需真实输入与原 validator，绝不能以历史报告代替当前接受。

**实跑记录与如实保留的测试缺陷。** 所有测试以 `python -B .\reviewer_checks.py` 从本 job 执行；临时目录显式放在本 job。审计钩子拒绝 job 外写入与任何 subprocess.Popen。没有正式区写入、Git、网络、分工或他人文件修改。输入 byte manifest 在两轮各自起止均一致；最后的代码漂移发生在第二轮结束之后。

| 轮次 | 测试代码 SHA256 | 实际结果 | 精确输出摘要 |
| --- | --- | --- | --- |
| 初轮 | `41AD031FAE8D1E9B7339113E3DBAC6E9C9355F671D1DF3E7D238FE3425FD646B` | 35项：34通过，1夹具错误；exit 1 | evidence JSON `B946B11D3159679F87365737EC0D899874EAD086C3345981B5C1228B555EFD22`；transcript `E9E16BC1621204482A3761FA68A969432423852253A71F40C9B1AE97126118C2` |
| 末轮 | `479BD62300F729DBE873007CADE36401BE4C790B47EAC3438785D2FFC634C5A1` | 37项：原14+6全通过；新增17项中16通过、1夹具断言失败；exit 1 | evidence JSON `BE312D6215128F3ED98031B50F35195CDD0876B2C65496A3B28CB9ABD8C71018`；transcript `F7EBA01088C1343130FC302482B034ABF9337D2ECFD991860CE0AF372DF08645` |

输出摘要针对测试脚本 encode(evidence) 的准确 UTF-8/LF bytes，不包含末尾 OUTPUT_SHA256= 行或工具的 JSON/换行包装；transcript SHA 针对 evidence.test_transcript 的 UTF-8。真实输出由宿主 stdout 工具记录保留，未创建另一份全链或临时目标副本作持久证据。计时及临时目录随机值会使复跑 transcript 摘要不同。

末轮唯一失败为 test_cached_preparation_must_match_exact_selected_successors 的 matching=True 子例：产品正确拒绝未声明 result before；测试错误期望更后面的空 groups 检查。不是生产事务接受了失败输入，也不是缓存负测失效。曾在未冻结本人测试中补 before，尚未再跑即发现 adapter 漂移；随后恢复为实际末轮已跑的准确测试 bytes，锁为历史复现件。没有拿未实跑修正版本冒充通过，未改生产代码迁就夹具。该脚本不是全绿发布套件；运行时的指定 SHA 护栏会拒绝当前漂移 adapter。当前源码冻结/新复核到来前不继续重复全库。

本件自身可以完成并冻结；未决限于当前 adapter 版本漂移、上述 render 协议缺口/未审修复、尚缺的真实选择与最终产物、缓存正向子例的夹具限制，以及原先未验证的整书运行/崩溃边界。没有要求重做不变文学 P/C/A，没有把技术结论提升成正式安装、最终 QA、MASTER 或 M7 接受。
