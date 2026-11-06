# V02/V04/V05 后续 P 与首片 C：窄机械接收

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。继承主任务给定的 M5 accepted `676cd0d2361d45efea7d6967ba5e46fd247fc569`；当前仅 M6，TR-META 已正式 approved，正文尚未安装。本件不重跑其验收，也不从这一状态推导任一正文片已经文学接受。

本轮五组均机械就绪，已各自核完即分别报主任务。根已启动对应 C/A，本辅助没有重复派工。仅新增本文，不改文学原件、正式目标/台账/收据/ID、代码、schema、Git或远端，不派生或互投，不运行全库 QA。

## 1. 结果与真实身份

| 领域 job（前缀 data/editorial/m6/） | 实际角色 / thread.started UUID | 输出锁内输出 | 当前直接输入 | 作用域及候选 |
|---|---|---:|---|---|
| v02/read-064-070-20261106/job-01 | P `01a1ae69-228a-7c20-9a21-afa719c28c1e` | 3/3 | files 55/55 | 7unit / 320段 / 7题，22个 en 替换 |
| v04/read-192-195-20261106/job-01 | P `01a1ae78-ac5f-74d0-a24e-53da4ffd5067` | 3/3 | files 32/32 | 4unit / 529段 / 4题，7个 en 替换；4个 candidate hash匹配 |
| v05/read-397-403-20261106/job-01 | P `01a1ae78-ac5f-7b52-859c-db6242e115e3` | 3/3 | inputs 38＋targets 7，共45独立path | 7unit / 451段 / 7题，5个 en 替换；7个 candidate hash匹配 |
| v04/counter-186-191-20261106/job-01 | C `01a1ae73-0a29-70d1-a73f-3827bacd287a` | 3/3 | files 43/43 | 原 P 六单元 / 537段 / 11改；C支持原样，待实际A |
| v05/counter-391-396-20261106/job-01 | C `01a1ae73-3235-77a2-babf-5cedf453f5c9` | 3/3 | files 40/40 | 原 P 六单元 / 441段 / 5改；另1条建议未入候选，待实际A |

各 job 恰有一条真实 `thread.started` 和一条 `turn.completed`，UUID 与其本人冻件及 host request 一致。五个 request 均为 completed；requested_model/effort 与启动 args 都明确为 `gpt-6-astra` / `xhigh`。这是实际宿主请求/启动记录一致性，不是独立服务端模型/推理档位证明，也不推断这些 ephemeral 任务目前仍在运行或可原身份续起。未调用旧 native 身份或编造其运行。

五组本人最终确认分别实查于锁中的 confirmation 及/或报告末节。C04 的唯一第一身份行含 LF，77B，SHA `6F93B0485D0C3551250AF59B92D59D6EC7579E7ACA795C1F36333646F5F2A899`，另按其精确声明核合；没有把后续追加 stdout 当作同一锁。

## 2. 有限输入/reader 与复用边界

实际使用既有 `pipeline_governance.verify_handoff_files()` 核上述输出和准确直接引用集合的 hash/bytes，末尾再次核未漂移。遇不同布局不改原锁：V02 的 `files` 是55项原件数组，而 `inputs` 是7个单元的范围/源/题名说明；V05 的 `inputs` 是38项直接引用，`targets` 是另外7项准确目标锁。分别显式消费对应集合，没有将说明对象或不同集合冒充 generic aliases。

明确历史读取限于：

- V02 P：7条 `historical_git_edges` 的准确 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 目标基底，现有 `GitPinnedEditorialView` 读指定 blob 并核同当前锁。当前直接列出的 ARTIFACTS `.producer.reading.json` 用既有 `read_judgment_view` 核其显式原件的完整对象等价，不把条目全包当本辅助文学输入。
- V04 P：4个目标同样核指定 edb8 基底；`pinned_git_inputs` 的唯一0080原P由其明确 `.producer.reading.json`、Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`、原路径/hash/bytes读取，核完整原件等价。
- V05 P：7目标核其声明的 edb8 基底；6个 `explicit_pinned_readers` 分别是 ARTIFACTS、ABILITIES、ORGANIZATIONS、0080、TITLES、PERSONS，均只用其所列 reader_path / original / `340d9c4e...` / selected_pointers。实际调用既有 `read_judgment_view`、原件 byte reader 并核 SHA/bytes；只确认声明记录存在和表示等价，不重新文学裁定整包。
- V05 C：其唯一 TITLES pinned original 通过同一已声明 reader/commit 验证。C04 没有新增独立历史 Git 输入；同一 P 的准确四件原件和当前目标字节已在43项直接输入中核同。

没有递归旧 P/C 清单的全部附件、查全库 hash、恢复 build 树、建立别名/迁移表或运行 Git 管理/写入。现成 reading reader 内必要的一跳原件引用按它既有语义读取，不变成通用历史重放。

## 3. 三份 P 的具体机械检查

源只取已留 `data/source/history/source-units-8E0A7047DCB2.jsonl` 与 `paragraphs-BFB1F7BD9B4C.jsonl`；仅解析各 assigned 单元完整稳定 ID、顺序与相关 hash，不按 source_line 当 JSONL 行号。各目标 source hash、源 ID 有序完整覆盖、声明题名和段数均匹配：

- V02 SU64–70：`41/36/35/52/56/52/48 = 320`。
- V04 SU192–195：`211/167/55/96 = 529`。
- V05 SU397–403：`67/66/68/60/56/62/72 = 451`。

三份共1300段、34个 en 替换。逐条核准确路径、唯一 target ID、完整 source_paragraph_ids、before、原声明 pointer（若有）；after 非空且实有差异，只在内存应用明确 en 修改。对内存候选与原件比较，全部非 en 字段、段序、章题、完整 unit/segment notes、状态和源锚不变。V02 的7个 unit notes/2个 segment notes 也未变。未把修改理由的正确性、名称适用或声音判断交给机械断言。

V04 4个 `candidate_canonical_json_sha256` 与 V05 7个 `candidate_json_value_sha256` 均以既有 `novel_pipeline.canonical_payload_sha256()` 对完整内存对象复算吻合。它们不是新安装 raw bytes 或全卷 subject；V02 未另声明这种完整候选 hash，不要求新镜像或更名字段。

## 4. 两份 C 的接收，不重做已核 P

复用之前报告已通过的 P exact candidate/coverage 检查。两份 C 的直接输入再次锁住相同原 P 四件及相同目标字节，故未重读/重算整片文学或递归原 P 全树：

- V04 原 P output-locks 仍为 SHA `64A2F827106CAB46E4C8BBCDD9BFBCCF4983507A5C34C51C8F50018CAFF4CE1B`。C 的实际UUID与P `01a1ae5a-ea2f-7f33-bc75-04f417840f64` 不同；scope与6个源单元hash/题名相符，537段分母仍匹配。C明确支持11个原差分、mandatory revisions与new holds为空。这只是接收C锁定结论，不替A接受。
- V05 原 P output-locks 仍为 SHA `4E509C742597AA47E10A218298A6CE4C09A3F1A988D50E43A2D578879536D42C`。C的实际UUID与P `01a1ae5a-ea30-7e80-a53a-e5d26bf5e7df` 不同；6个单元/441段及原5差分是同一候选。C明确支持5改、无mandatory/new hold；**SU394P32的第二句位置附着建议未进入候选，必须留给实际A显式处置**。机械核原 P 差分不包含该target ID，没有把建议偷偷变成第六改。

C 输出里全片阅读声明属于其真实责任，本文仅核其冻结版本/范围/输入关系，不冒称本辅助完成相同独立文学阅读。

## 5. 准确输出 bytes / SHA256

路径以前缀 `data/editorial/m6/` 起算；均为文件 raw SHA256。manifest自身外算身份，不改其自 hash 策略。

| 文件 | bytes | SHA256 |
|---|---:|---|
| v02/read-064-070-20261106/job-01/output-locks.json | 3645 | 791FBBC044450D360887CC5278A2157234CEE72698350E06BC45BE90143D7DAF |
| v02/read-064-070-20261106/job-01/producer-reading.md | 17468 | FE118C183A66834DC153576CD1A69E66A5BBDB67A4B08E93C629E47D149863CD |
| v02/read-064-070-20261106/job-01/changes.json | 21144 | 2D584994B2AE7DE41240E35C18EDED180D26A5A9497916DDD4664F9094102949 |
| v02/read-064-070-20261106/job-01/input-locks.json | 28062 | 14360E3F10458939F60783784EB7C024FE643B1A2F61C72622FCD510DA182148 |
| v04/read-192-195-20261106/job-01/output-locks.json | 5492 | 0003EE88F84F0BCB781CDDC00049B011E8841CE6A064ECFF26162181EBB95776 |
| v04/read-192-195-20261106/job-01/producer-reading.md | 13779 | 0E6CDBE714C93D9A33255EFA1F1D2AAA7D32F80C0609D55C61FF53A6903509A6 |
| v04/read-192-195-20261106/job-01/changes.json | 6696 | F7CBBAF4EECA0927CE438FBCC1F8008D9060D16677B2B13186F1E4627E78D8A1 |
| v04/read-192-195-20261106/job-01/input-locks.json | 11320 | 7DB78F32DFBB56883EC7707F4E93030782C696C100D554F5244AAAD66D6FD807 |
| v05/read-397-403-20261106/job-01/output-locks.json | 4403 | 81338D19F5D673C979E381681B676C40CC89D5DC4DA405D30603315157177C1D |
| v05/read-397-403-20261106/job-01/producer-reading.md | 10096 | 4A65364205B02BA6845C3A16C46964E1468A16B274683B8867A96647E449998E |
| v05/read-397-403-20261106/job-01/changes.json | 3940 | A6AFF2EF05DDECE75918E4B0AF76606DD2BCDF2C5E84CF2D5F002E8D62E5CD33 |
| v05/read-397-403-20261106/job-01/input-locks.json | 19503 | 260BA9E8A5A4911D0621A8327D4FEE11B7B8F4B94C4CFB3270C6788437611CB2 |
| v04/counter-186-191-20261106/job-01/output-locks.json | 3082 | CB5136A67914DE7DE17CD2A03B2DF0FC3842504C3199C9FE1E8590EB94D1B75A |
| v04/counter-186-191-20261106/job-01/counter-review.md | 16873 | E02B919BFF73EB11F664590527F320724C96F96F968704ECA7F99231E917A3F1 |
| v04/counter-186-191-20261106/job-01/reading-scope.md | 7174 | 0395FDCAC9FBA0ED77B472E246669A7CC6B78F6D0C0166B927C8061A8FC7BFE4 |
| v04/counter-186-191-20261106/job-01/input-locks.json | 19849 | 3A11A039055069411469B2ACAD0EBCD0A11D3DF5A086F6009BBA6AC4F9521211 |
| v05/counter-391-396-20261106/job-01/output-locks.json | 4004 | D45100701AD2CE7B543FBDEC3A7B47E2CF8B2D9B6A39E7EE36D89D5F910264FE |
| v05/counter-391-396-20261106/job-01/counter-review.md | 15021 | 6C1B25E9943B7B445F3F16B9E9A83FC21B9091909A25B0F7F3EC95E4ABA1B9FE |
| v05/counter-391-396-20261106/job-01/reading-scope.md | 8685 | F5ABB7FABA219DDFC1C0FA7C526EE41703BEC20C2BDD921CD2EB1E04D5C5F256 |
| v05/counter-391-396-20261106/job-01/input-locks.json | 14429 | 6412B881A4B6AB0A7AFEBA57EF0679D94CD312BDCE5136D15C3C55AA72468CF9 |

本轮未发现阻断五组交下一个不同角色的机械缺口。主任务继续唯一正式接收/组合/派工出口；下一项仅依其新增指派做已A首片的窄安装准备，另写指定技术报告，不在本文或本次接收中安装。
