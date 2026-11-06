# V04/V05 P 窄接收与 metadata 登记兼容建议

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。仅在本技术目录新增本文；未改代码、文学稿、原锁、源文、正式表、Git 或 ACL，未派生辅助，未运行全库 QA。当前 M6 授权/边界按主任务给定继续；没有读取整页执行入口或旧 backlog。

## 1. 两份 P 已逐份机械就绪

V04 核完即先交主任务，没有等 V05；V05 核完也已单独交接。两者只是既有卷包内的未接受 P 分片，仍需不同真实身份 C/A，本文不作文学取舍、独立反审或接受。

| job（前缀 data/editorial/m6/） | 真实 P UUID | 输出 | 直接当前输入 | 另列明确 pinned 输入 | assigned 覆盖 | 精确 delta |
|---|---|---:|---:|---|---:|---:|
| v04/read-186-191-20261106/job-01 | `01a1ae5a-ea2f-7f33-bc75-04f417840f64` | 3/3 | 39/39 | 无 | SU186–191，537段，6题名 | 11个 en |
| v05/read-391-396-20261106/job-01 | `01a1ae5a-ea30-7e80-a53a-e5d26bf5e7df` | 3/3 | 36/36 | 1/1，按其既有明确 reader | SU391–396，441段，6题名 | 5个 en |

实际窄核：

- 读取各准确 output-locks 的 `producer_confirmation`、冻结/待 C 状态和 candidate_definition；两个本人声明都明确候选为锁定 baseline 加所列 en delta，没有自称接受。只从准确 `stdout.jsonl` 的 `type=thread.started` 事件取身份，各恰有一个且吻合上述 UUID；未用 owner 代替实际执行身份。
- 使用既有 `pipeline_governance.verify_handoff_files()` 核所选三输出及各自 `files` 直接输入，hash/bytes 全合。没有把旧原件内部每条历史路径递归变成新输入。
- V05 另有独立声明的 `pinned_originals`，没有因不叫 `files/inputs` 而漏读：唯一条是 `data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022.producer.json`，4662757B，SHA `8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D`，明确 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。实际调用其声明的 `scripts.judgment_references.read_judgment_view`，消费直接已锁 `.producer.reading.json`，核 reader header 的相同 commit、完整原件对象等价及两个已声明完整 record pointer `/item_records/159`、`/item_records/169` 存在；再以现有 original-byte reader 供 handoff verifier 核原件 hash/bytes。只是该现成 lossless reader 的机械等价检查，不是新文学复审、全局按 hash 找文件或恢复旧树。
- 从既留 `data/source/history/source-units-8E0A7047DCB2.jsonl` 和 `paragraphs-BFB1F7BD9B4C.jsonl` 只解析 assigned 12单元的元数据、完整稳定源 ID 及所需 hash。各当前 unit source hash、完整有序的一对一源 ID 集、段数、英文章题和中文题名均与各自 coverage 声明吻合。没有将 source_line 当 JSONL 行号。V05 另读的29邻段不计入这441段，本辅助也未据此认领邻景文学审读。
- V04 changes 原样使用 `path/target_pointer/target_segment_id/source_paragraph_ids/before/after`；11个 pointer 都精确解到当前 segment.en，before/source IDs/target ID 完全匹配，after 非空且与 before 实有差异，无重复/越界。
- V05 changes 是外包对象内的 `changes` 数组，原样使用 `target_path/target_segment_id/field=en/source_paragraph_ids/before/after`；5个唯一 target ID 均定位成功，before/完整源 ID 及另锁 `source_paragraph_sha256` 都与当前有效源记录一致。没有补写原文件未声明的 pointer。
- 两份候选只在内存按精确 delta 形成，核题名、完整 unit/segment notes、源锚、状态及全部其余字段不变；没有要求 P 提供不存在的全章镜像，也没有创造候选文件 raw hash。两份锁没有另列完整候选对象 hash，故未冒称核过不存在的锁。末尾再次核各输出和直接当前输入，未漂移。

实际分母（依 SU 顺序）：V04 分别 `48/67/53/109/106/154 = 537`；V05 分别 `67/80/74/70/74/76 = 441`。合计978段、16个 en 替换。机械就绪不证明这些文学建议已被 C/A 接受。

V05 由唯一 segment ID 得到的准确 en 位置供消费者读取（不是补入原锁的新协议）：SU391 `/segments/36/en`；SU392 `/segments/15/en`；SU394 `/segments/29/en`、`/segments/33/en`、`/segments/49/en`。

## 2. 两份准确输出身份

以下路径仍以前缀 `data/editorial/m6/` 起算，SHA 是文件 raw SHA256，不是整卷 subject：

| 文件 | bytes | SHA256 |
|---|---:|---|
| v04/read-186-191-20261106/job-01/output-locks.json | 2223 | 64A2F827106CAB46E4C8BBCDD9BFBCCF4983507A5C34C51C8F50018CAFF4CE1B |
| v04/read-186-191-20261106/job-01/producer-reading.md | 13096 | 2D5FF65687A11565CDD8C47F889396655CFA1EDECC0FB9D0842FE34CF2C3FBFF |
| v04/read-186-191-20261106/job-01/changes.json | 10703 | B079F998E6F396631D4B2B0A8574E7A02E77E3B210E8FE6B2427AB1B3CE88636 |
| v04/read-186-191-20261106/job-01/input-locks.json | 16976 | 91C07E5FCB5ECB5C7CD51F9AA374F61A0B0DB0EF3AFD57BB799E9B674B03A716 |
| v05/read-391-396-20261106/job-01/output-locks.json | 2371 | 4E509C742597AA47E10A218298A6CE4C09A3F1A988D50E43A2D578879536D42C |
| v05/read-391-396-20261106/job-01/producer-reading.md | 18003 | 4D95216A1C54543A196CB23DE82EEA30051A2A97237D948439C54AE35DD0C65C |
| v05/read-391-396-20261106/job-01/changes.json | 6154 | EE10F16B256D2CE7C0BFEA5FCE12AB43653FBCE025BE6A8D2DE31DAD2402E2AA |
| v05/read-391-396-20261106/job-01/input-locks.json | 14432 | E9A6148047EB8E7746AB43D8B24AE17B635A32D5DB2F84EC07788347B12375D8 |

## 3. Metadata subject 登记：现有代码不能把别名/散文原样当 exact 字段

仅为登记接口检查，不重做主任务已核的23项、candidate 或文学判断。原 `data/editorial/m6/metadata/read-20261106/job-01/output-locks.json` 明确本人冻结全23项，字段 `candidate_subject_sha256` 为：

`5D62087B72967AB654345392E3308D360A468F5B1794E4E9ADB3F6D57395F8B2`。

实查 `scripts/pipeline_governance.py:103` 的 `_parse_dossier_scalar_field` 只认一条 exact plain/dash-list 字段；`:123` 的 `_parse_dossier_subject_sha256` 对 JSON 只读 root `subject_sha256`，对 Markdown 只读独立 `subject_sha256: HASH` 行，不读散文、不认 candidate 别名。实际只调用现有 `read_dossier_subject_sha256()`，对 metadata 的 `producer-reading.md`、`output-locks.json`、`metadata-candidate.json`、`changes.json`、`input-locks.json` 均返回 `None`。

`_validate_task_receipts_uncached` 在选中 producer output 时强制取得该 exact subject（约753–767行），失败报 `producer dossier must declare exactly one subject_sha256`。`validate_producer_receipt()` 又比较它与阶段 recomputed subject。`novel_pipeline.assemble_task_receipts()`（25213）也调用同一 selected-output 检查，不存在另一个免 parser 的正式登记口。receipt `notes`、`input_sha256`、只手填内存 `_subject_sha256`、以 candidate/manifest 换掉实际 P dossier，均不能使之后的完整包 reader 持续有效；把 byte_reader 返回值改成带字段的文本也会破坏原 output hash，不是原样兼容。

因此：现有 exact 冻结成果的文学责任/候选不因此失效，但当前不能声称其五件中的任一件已可直接原样成为 formal producer dossier。这是有限登记表示缺口，不是要求重审23项或新建文学链的原因。

## 4. 最小建议（本件不实施）

当前已有不改代码的“同一真实 P 登记补充”历史范式：`data/editorial/m5/local-20261028/v03-180-184/producer-registration.md`。它由原 P 本人确认 exact input/subject，引用而不复制/重写完整原 dossier，明确仅补登记字段、不新称文学审读。现有 parser 对该原件直接返回其正确 subject。但这只证明已有这种表示，**不证明这次 metadata P 能以同一身份继续执行**。

主任务随后明确：原 metadata P 使用 `--ephemeral` CLI，目前没有证据能以同一 UUID `01a1ae56-e00e-7bd3-a297-749ae5f67c54` 续起。因此，本例不能以“让同一 P 再补字段”为现成可执行方案，更不能由根/技术辅助或新任务冒充该 UUID、代作者签一份包装。不能仅因字段拼写而要求重新文学审读、换 P 身份或重新签署已经有效的候选。

此处最小后续方向是：由主任务决定并实现 **既有 parser/登记 reader 的受控表示兼容**，原样消费原 P 本人已经精确确认的 `candidate_subject_sha256`，而不改变任何冻件。兼容需继续核本人冻结、stage/scope、exact candidate/hash、唯一无冲突 subject 和必要可读原论证的锁定引用；不能泛化成扫描散文或任意字段，也不能把一个机械包装变成新文学作者/新 acceptance 层。已有原 `output-locks.json` 是该 P 自己确认、且明确链接完整 producer-reading/候选/输入的领域原件；可作为主任务选择显式兼容 reader 的对象，不需制造另一个作者输出。当前实现仍不能直接登记，不能提前宣称已修好。

原 output-locks 与所有既冻输出保持 bytes/身份/语义/限制不变。原 P 的全23项完成和 subject 不因别名解析失败而被否认；现有真实独立 C/A 仍按有效锁定 P 全链审其本职内容，不因纯表示兼容重做未变文学。正式组合、登记及兼容实现是否采用由主任务决定，本辅助不写代码、不登记、不代签。

该方向不涉及 ACL 修复、M2 重开、全库 QA、新链或 M7。至此停止。
