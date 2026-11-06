# 首三份 M6 P：窄机械接收

接收辅助：`/root/m6_entry_support_sol`。2026-11-06（Asia/Shanghai）。范围只限以下三个明确 job 的新 producer 输出、它们声明的直接有效输入、实际源 ID/段数与精确 delta；metadata 不在本次范围。

结论：三份均机械就绪，可由主任务分别交不同真实身份 C。它们仍是未接受的内部连续分片 P，不是独立 C/A、正式译文、卷级 REVIEW/APPROVED 或 M6 接受。本辅助已在每份核完时逐份向主任务安全交接，没有等三份齐后才送。文学论证由主任务读取；本文不裁定其正确性。

## 实际方法与界限

- 用既有 `scripts/pipeline_governance.py::verify_handoff_files()` 核三个准确 output-locks 所列的三输出；输出锁自身的 raw hash 另算，未尝试嵌入自 hash，也未改锁的字段/格式。
- 当前直接输入消费各自已声明的 `files` 集合，不递归展开其中旧 artifacts 的内部引用。V01 的 9 条显式 `read_method=git show exact pinned domain bytes` 输入仅用它声明的 `git_revision=242df26b1efe6139c420bf3d34b7f1e602ccaccb`，通过既有 `GitPinnedEditorialView` 和 `verify_handoff_files(..., byte_reader=view.read_bytes)` 验证；不查找替代地址或重建旧树。V02/V03 的全部直接文件均现存并匹配。
- V03 另有不属于 `files` 的明确 `scoped_record_locks` 集合；实际读取其唯一声明的 `data/governance/task-receipts.tsv` 中 `receipt_id=RCP-20261028-0004`，按“UTF-8; row without line terminator”取得唯一 446B 行，经既有 verifier 的显式 row byte_reader 核 SHA `D3DF78D51C8F2EDB5FE33414B9A9761B2BD741238751F6A38E71D24061E58C43`。没有把整份 ledger hash 当这条行锁，也未改锁或创建新映射。
- 使用既留 `data/source/history/source-units-8E0A7047DCB2.jsonl` 与 `paragraphs-BFB1F7BD9B4C.jsonl`，仅解析 assigned source_unit_id 的元数据与稳定源段 ID。逐单元核当前 unit 源 hash、完整且有序的一对一源 ID 集合、实际 paragraph_count；不按 source_line 当 JSONL 行号，不重跑源生成或全库 QA。
- 每条 delta 都对当前锁定目标核准确路径、唯一 segment ID、完整 source_paragraph_ids、精确 before，以及非空且实有差异的 after。仅在内存把明确 en 替换应用到当前锁定对象，核章题、notes、源锚、状态和其余字段全不变；没有写 candidate 镜像或正式目标。V02 还复算全部七份完整 candidate canonical JSON 的 hash/bytes，与 P 声明逐一相等。
- 只从各准确 `stdout.jsonl` 的 `type=thread.started` 记录提取身份；每份恰有一个，分别吻合下表 P UUID。未读凭据、全局配置或私有思考；宿主 result/log 不是本人新文学输出。
- 本人冻结声明均实际核到：V01 的 output-locks `author_confirmation`；V02 的 `producer_confirmation`；V03 的 confirmed 状态/候选定义及 `producer-reading.md:89` 本人准确确认。它们明确都待不同 C，未宣称 accepted。

## 分份结果

| 分片 / 真实 P UUID | 输出文件核验 | 直接当前输入 | 明确 pinned/record 边 | 实际源覆盖 | delta |
|---|---:|---:|---|---:|---:|
| V01 SU1–6 / `01a1ae56-dfee-7e10-8d06-f19e96340eaa` | 3/3 | 40/40 | 9/9，均为上述明确 Git bytes | 6单元 / 285段 | 6个 en |
| V02 SU57–63 / `01a1ae56-e00d-79f2-a392-086fd9f3c445` | 3/3 | 50/50 | 无新增 pinned 读取 | 7单元 / 255段 | 4个 en |
| V03 SU126–131 / `01a1ae56-e00b-77e3-a242-62c34981b6f1` | 3/3 | 35/35 | 1/1 明确旧 receipt 行锁 | 6单元 / 428段 | 4个 en |

表中输入数字是各 job 的声明边计数，不是去重后的全项目文件数。共实际 assigned 覆盖 968 段，14 个 en 替换；未跨 assigned 范围。三个 `changes.json` 都以当前 baseline 加精确 delta 定义候选，无需以不存在的整章 candidate raw 文件要求 P 改锁。

V01/V02 的 changes 使用 `target_path`、`field=en` 和明确 JSON pointer；全部与实际索引吻合。V03 保留其已声明的另一兼容形状：`path,target_segment_id,source_paragraph_ids,before,after,reason`，没有 `target_path/field/json_pointer`。本人不补写字段；依 P 的 `candidate_definition`（仅 en replacements），逐条将唯一 target ID 解到当前精确位置：

- `translation/en/units/SU-000128.json#/segments/28/en`
- `translation/en/units/SU-000128.json#/segments/31/en`
- `translation/en/units/SU-000129.json#/segments/20/en`
- `translation/en/units/SU-000130.json#/segments/74/en`

V02 的 `SU-000060-T0025` 完整 candidate segment（包括 mandatory notes）还与现存已裁 `data/editorial/m5/local-20261028/v02-six/local-issues/producer/proposals.jsonl` 的 `/complete_target_segment` 逐字段相等；源残损的接受限度没有因本次机械接收改变。

## 准确输出身份

所有路径以前缀 `data/editorial/m6/` 起算；下列 SHA 均为文件 raw SHA256，不是全卷 subject。每份 output-locks 的三条已列输出均通过 hash/bytes 核验，随后再次核对它与直接当前输入未漂移。

| 相对子目录 / 文件 | bytes | SHA256 |
|---|---:|---|
| v01/read-001-006-20261106/job-01/output-locks.json | 7196 | 94E3BB09E7ADA479FFB8AA1BF18A19B8BA017CF17F306111A11DB77C0C122AE2 |
| v01/read-001-006-20261106/job-01/producer-reading.md | 16842 | 99FDDECE030E510A6374C13104DD7096617EEE09E691C319714853DA24756409 |
| v01/read-001-006-20261106/job-01/changes.json | 5755 | E26880EA700AD3E0B3EAA92DA173B7351103F46E1FADF9B475252E294D25D80D |
| v01/read-001-006-20261106/job-01/input-locks.json | 21720 | 66AD66FF54602369C54C6EB80D1BA8BE92F67C9AA7D48DD136F18D6A42D891F9 |
| v02/read-057-063-20261106/job-01/output-locks.json | 7388 | CD56CD7BCC2E23171EA7A0ED5A2B9C7B9F4A209C88251BBB106BB3103B39E1F6 |
| v02/read-057-063-20261106/job-01/producer-reading.md | 15753 | 3831E929A23616C60D9D6EA57CA043018AB3236CC475271DB1187937431C35FC |
| v02/read-057-063-20261106/job-01/changes.json | 6782 | E234B9AF6AD0C17845BA85F8A835C4E55DC9577BD71D0354D1F7C8E79BE652A8 |
| v02/read-057-063-20261106/job-01/input-locks.json | 22300 | 6F99BD139D1F3A975E7575C5EAA127D5F4990A05D47EB3EEE0AF818D946FE24C |
| v03/read-126-131-20261106/job-01/output-locks.json | 1865 | F3972C7D8C9DC3DB40619B99EB304E017354E82B20391CED9AFE940140D6F6DA |
| v03/read-126-131-20261106/job-01/producer-reading.md | 14805 | A904BB51EDA63CFA1E0328C9D863E22078EE9C520125FD79F6B2E86BF6A88813 |
| v03/read-126-131-20261106/job-01/changes.json | 4408 | 184356DF6985DE9074B04C9CB8F2005E4476A53F2104E81B1614BD461E8AFB7E |
| v03/read-126-131-20261106/job-01/input-locks.json | 12200 | F4A4E3C5EDDCACDE9B92856C537FF5EEA88C2CC30AA2A57E5AE60FEA781D28D9 |

## 停止与保留

没有发现阻断这三份交独立 C 的机械缺口；后续文学正确性、命名适用、声音和 P 建议取舍仍由真实独立 C/A 完成，不由本接收代签。

本次仅新增本文。前报告 `package-interface-and-first-inputs.md` 保留原字节，仍为 SHA `78E16EFDF1CA2FEE68093A29493591F8A945020656D770DD3776882A6914EC65`。未修改代码、锁稿、英文、源文、M5 历史、正式表、Git index 或 ID；未运行全库 QA/阶段冻结，未创建新 helper、framework 或服务。至此停止。
