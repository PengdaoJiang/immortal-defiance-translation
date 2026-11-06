# V01/V03 下一片及 SU128P35 后继：窄机械接收

技术辅助：`/root/m6_entry_support_sol`。日期：2026-11-06（Asia/Shanghai）。本次仅新增本文；不改代码、schema、文学稿、原锁、候选、ID、正式表，不作 Git 管理/写入，不跑全库 QA，不派生。已审兼容补丁不再改动。

结论：下列三份均机械就绪，已在各自核完时分别先交主任务；没有等全部完成才交。它们仍待真实独立 C/A 的本职判断，本文不裁文学取舍、不关闭原 C 问题、不授予卷级或阶段接受、不作正式安装。

## 1. 实查范围与结果

| 交付 | 实际 P 身份 | 选定输出 | 直接当前输入 | 明确附加 reader / scoped 输入 | 源与 delta |
|---|---|---:|---:|---|---|
| V01 SU7–14 | `01a1ae69-228b-7113-9450-760fd72952f1` | 3/3 | `files` 17/17 | `pinned_git_inputs` 8/8；status 8行投影 | 8unit/256段/8题名，7个 en；8个本人声明 candidate hash 全吻合 |
| V03 SU132–139 | `01a1ae69-228b-7761-b831-2136b1a39834` | 3/3 | `files` 50/50 | `git_edges` 3条/12个明确 blob；status header＋8行锁 | 8unit/380段/8题名，6个 en；未另声明 candidate hash |
| SU128P35 局部后继 | `/root/m6_v01_counter_astra` | 3/3 | `files` 16/16 | 继承原 P/C 的已核读域，不递归其附件 | 一个完整 en 段；完整第二句不变；与原四改无交集 |

两份新连续分片共636源段；P35是一处旧片中的局部修订，不将它或本次11段邻接阅读冒算为新的全片完成。实查分母依 SU 顺序：V01 `34/30/28/29/30/38/34/33 = 256`；V03 `53/49/46/45/46/49/45/47 = 380`。

共通方法：读取准确 output-locks 的本人最终确认及待独立审查状态；用既有 `scripts/pipeline_governance.py::verify_handoff_files()` 检查所选直接输入/输出 hash 与 bytes；末尾再次核当前输入/输出未漂移。使用既留 source-units/paragraphs 领域原件，只解析 assigned 单元的完整稳定源 ID、相关源 hash 与计数，不按 source_line 当 JSONL 行号、不重建源、不运行全库/阶段 QA。

对所有改动，核精确 before、路径、唯一 target_segment_id、完整源 ID 数组及原有 pointer（若有）；after 必须是实有差异的非空字符串。只在内存把这些明确 en 替换叠到准确基底，比较章题、完整 unit/segment notes、源锚、状态与其余字段均不变。没有写全章镜像，没有替原输出更名字段或补协议字段。

两个 CLI P 的准确 `stdout.jsonl` 均恰有一个 `type=thread.started`，UUID 分别与上述锁和主任务指定一致；只提取该事件身份，不读凭据或私有思考。局部后继 P 使用既有真实 native canonical task 路径，主任务及本人冻件一致；没有为它编造 CLI UUID，也不将旧 CLI P/C 署到该 native 任务名下。

## 2. V01 的准确基底、status 投影与 candidate hash

目录：`data/editorial/m6/v01/read-007-014-20261106/job-01/`。

- 本人 `producer_confirmation` 明确冻结准确七替换及完整八单元候选；output-locks/changes/input-locks 的 task_id 一致。
- `pinned_git_inputs` 原声明是 `git show <git_revision>:<git_path>`；全部八条精确指向 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 的 assigned unit。实际用既有 `GitPinnedEditorialView` 读取相同明确 commit/path 的 blob，逐条核 hash/bytes，并再核当前 worktree unit 与所声明相同 bytes。没有分支查找、全局按 hash 搜索、checkout 或旧树恢复。
- `selected_status_input` 是单独的 scoped 声明，按其规则以 UTF-8-sig、universal newlines 读当前 status，保 header 和 selected ID 的八行及其解码后换行顺序；投影 SHA 精确为 `4820E68BF78B412AF34518A827C67DFA2D2FF1E9FB08D23A66A5C6384457CCF1`。八行状态/源 hash 还与当前 unit 一致，不把整份可变 status 当该投影 hash。
- 全部实际源 ID 与每个 unit 的 ordered source_paragraph_ids 精确相等；8个 `validation/candidates/*/content_sha256` 以现有 `novel_pipeline.canonical_payload_sha256()` 对基底＋七差分的完整对象复算，全部吻合。它们是 content identity，不是 installed raw-file hash 或全卷 subject。
- `effective_notes_readers` 的八条导航全部指向此次已锁 `files` 内的现存领域原件；保原历史 notes 字节，不恢复 notes 中旧 build 地址。两个边界阅读锚另列，不计入256段。

## 3. V03 的兼容输入布局与明确历史边

目录：`data/editorial/m6/v03/read-132-139-20261106/job-01/`。

- output-locks 的 producer_confirmation 指向本人报告“完成、作者确认与交接边界”节；实际核到本人最终准确确认。候选定义是八个锁定当前目标＋六个 segment en 替换，未另列完整 candidate content hash；不因此要求作者新镜像/重冻。
- 此 input-locks 的 `files` 才是50项文件集合，`inputs` 是基底/界限/scoped_validation 的对象，不是另一个文件数组。实际明确验证 `files`，并单独验证其声明的 `inputs/scoped_validation/status_source`，没有把对象当数组或改锁以迁就 generic reader。
- status 的 header hash 与八条 `utf8_text_line_sha256` 均精确匹配 universal-newline 解码后 **含 LF 的原行**；header 为 `D2135EC19C86BD09B9F5804EA7C268AB1A00AE0FB98ADF3571741AF117506073`。逐行 source hash/status 与相应当前目标一致。
- `git_edges` 第一条是明确 `edb8...` 基底的10个 unit（assigned8＋SU131/SU140邻单元）；hash/bytes取该同一锁的准确 `files` 项。两条历史 actual-use 都固定 `242df26b1efe6139c420bf3d34b7f1e602ccaccb`，使用其自己给出的原路径/hash/bytes：
  - `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.cultural-20261022/current-assets/M3-N2N4-20261011-0079.final-20261013/actual-use-current.jsonl`，49914248B，SHA `D51004F4B8832BCF4FF3220088315B5DA91CCD1AB6B747C5B1F23ABD18B2D988`；只解析声明的1679、1680行，所列 SU139P16/P17 源 ID 可定位。
  - `data/nomenclature/batches/attempts/M3-N2N4-20261011-0078.final-m2-20261015/actual-use-current.jsonl`，6295646B，SHA `FDF791115898231B029DBC5A088857550E4FDBD9815ED8552DE57C3F8F84F996`；只解析声明的143、144、146、147、164行，所列四源 ID 可定位。
- 共12个明确 blob 身份和7个 selected actual-use 行核合。只核这些直接边及所列源 ID，不重新裁其文学条件，不递归展开整条旧历史链或另立映射。
- 六个原记录以唯一 segment ID 解出的 en 位置为：SU134 `/segments/18/en`；SU135 `/segments/25/en`；SU137 `/segments/41/en`；SU138 `/segments/3/en`、`/segments/23/en`；SU139 `/segments/32/en`。before 和完整源 ID 均吻合；这只是精确读取位置，不补入原 changes。

## 4. SU128P35 一段后继

目录：`data/editorial/m6/v03/revision-SU128-P35-20261106/`。

本人 `author_confirmation` 明确只生产本段、不认领原四改或整片428段，并确认完整第二句不变。实际核所选三输出及有限16直接输入，含已冻旧 P/C 的八件领域原件；旧 P/C 全片输入读域按主任务已核范围继承，不重放其 inputs 的全部附件。

唯一改动为 `translation/en/units/SU-000128.json#/segments/34/en`，target `SU-000128-T0035`，源 `SU-000128-P0035`。当前 exact before/source array/target ID 均吻合；P35 段 hash `14021EBA9B1532E710FCE44B2602810C0F29FA4ADDBBAAC2D903EAE21B0622D5` 及 unit 源 hash 都与所声明当前有效源一致。声明的 P5–8、P34–40 共11个锚全部存在且与对应完整目标数组相符；这是机械定位，不是本辅助完成11段文学审读的声明。

完整第二句精确保持：`Refined by an artifact crafter, it could expand or contract at will and split into countless branches.`（对比的是准确字符串，未作语义替写）。原四改文件 SHA 仍为 `184356DF6985DE9074B04C9CB8F2005E4476A53F2104E81B1614BD461E8AFB7E`，计数4，path/target ID 集与本次P35无交集；所以原四改＋此一改可以按已声明候选组合，旧四改不被此新 P 代签。章题、全部 notes 与其余字段不变。

这不判断首句的新文学选择是否正确，不关闭原 C 必修，不把 M5 L43 的历史注释重新认作 SU129 事实；后两项依原 P/C 的有效责任与限制保留。

## 5. 准确输出身份

下表路径以前缀 `data/editorial/m6/` 起算。hash 均为 raw 文件 SHA256；output-locks 自身 hash 另算，不嵌入其自身。

| 文件 | bytes | SHA256 |
|---|---:|---|
| v01/read-007-014-20261106/job-01/output-locks.json | 2909 | 7FABD8C756F16642BB9734FAE8B5F3A6EF8C8237D998102103A660B6A5F58208 |
| v01/read-007-014-20261106/job-01/producer-reading.md | 15413 | B42BF86FA813ED5829F8E703064E4643DC5EFC0EAC27B1DCA188D6322FB9C7BF |
| v01/read-007-014-20261106/job-01/changes.json | 6516 | 8660605BD571A9114887D9A8663B059EBB3389F4076DFC6318AC2968700F4E2A |
| v01/read-007-014-20261106/job-01/input-locks.json | 17834 | 7CA0871312A8624354419AF1D6E764779131CEB5DB40277C75B5AF0F24B97DC5 |
| v03/read-132-139-20261106/job-01/output-locks.json | 1874 | A136F05A583F798409D12C4DCA54200144BE3615E15C3AA19E9FA686C3E4B372 |
| v03/read-132-139-20261106/job-01/producer-reading.md | 12014 | 4CF56BF04F2629E6DED03211604DBFCADC3D3CBA160E2578CD9D0B0DF8F07811 |
| v03/read-132-139-20261106/job-01/changes.json | 6364 | 18E16DFD64414839AAF7D7859C32F82A948BE0F9210522E0C09CF1DCD866A3D8 |
| v03/read-132-139-20261106/job-01/input-locks.json | 22766 | 78AD025532F123E56478BF2610B3E56E5ADC5CDA35317F3C483A1FB220BF7211 |
| v03/revision-SU128-P35-20261106/output-locks.json | 4583 | 60B21DCEB7043471033C39283D08C957F24FD270CACB1DAE554E5CF6AF0A59C5 |
| v03/revision-SU128-P35-20261106/producer-revision.md | 8585 | F205ADD1111FEC36EF98D4F8255967C924E5249CE4D57D0FBDD112F5167EE3BE |
| v03/revision-SU128-P35-20261106/changes.json | 1168 | 37F102A69D550C38E4264211BE5E50DBE66EA345BB9EA1342B92E180002DECE8 |
| v03/revision-SU128-P35-20261106/input-locks.json | 9845 | 391F37F06A503E590F6CC4C771490D21F9AAEECF00D24F7F3E2C2160763808E6 |

本轮没有发现阻断这三份交独立角色的机械缺口。只是安全接收，不是文学接受；主任务继续唯一派工、组合、正式登记/写入出口。至此停止。
