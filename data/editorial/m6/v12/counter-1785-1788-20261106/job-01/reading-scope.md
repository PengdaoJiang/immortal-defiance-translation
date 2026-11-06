# SU1785–1788 独立 C：实际阅读范围

C task_id：`01a1aeea-de13-7c83-8f0b-b5b6ab66b3eb`；日期2026-11-06。身份只取同域宿主 `stdout.jsonl` 的首条 thread.started 事件。当前无暂停，继承 M5 accepted `676cd0d2361d45efea7d6967ba5e46fd247fc569`；本任务止于所派 C，M6 后停，M7／远端／效率研究未授权。

## 两轮完整阅读

|范围|完整双语|另轮准确候选英语|题名／unit notes目标|完整段注位置|
|---|---:|---:|---|---|
|SU-001785 P0001–P0051|51|51|题已对照；production-SU-001785.md全文|P39、P51|
|SU-001786 P0001–P0058|58|58|题已对照；production-SU-001786.md全文|P4、P25、P57|
|SU-001787 P0001–P0053|53|53|题已对照；production-SU-001787.md全文及有效集称后继|P12、P33、P38|
|SU-001788 P0001–P0055|55|55|题已对照；production-SU-001788.md全文及P50有效P2|P50|
|合计|217|217|四题、四目标原件|九条|

第一轮按 source paragraph_id 顺序显示完整 zh_critical 与完整候选 en，存在的 notes 全文同读；source_line 只作来源字段，不作 JSONL 物理行号。四 unit 的实际完整 source-units 记录已显示读取。第二轮在所有必要旧链阅读后，另按1785→1786、1787→1788两组连续显示完整英语、四题及九注；不是只读四个 after，也不是以第一次双语读冒第二轮。

前接仅 SU-001784-P0059–P0062 四段中英及缺注态，另计。读取了该 JSON 的标题／unit notes 字面作导航，未追读它所指整章生产文件；没有给1784全章新批准。1789未读。提取脚本在内存解析记录，不把解析过而未显示的邻段算文学阅读。

## 直接原件与完整有效链

准确领域路径和文件身份引用 `data/editorial/m6/v12/read-1785-1788-20261106/job-01/input-locks.json`（22064 B，`08909909DD6E3F23C50525BBA3520F878A2EF3CB4A3D83D6356E5898129CC2A1`）的 `/files` 原表。这里只记本 C 实读范围，不复制该整表或旧意见全文。

- `/files/0–3`：根 AGENTS、production、style、taste 全文。本轮根规则只全文读一次；不读整 execution entry，现行状态用派单摘录。
- P 本次四件全文。第一次合并显示被截断，随后完整单读 input-locks.json 与 changes.json 补齐；producer-reading.md 与 output-locks.json 已完整显示。未把被截掉的内容算已读。
- `/files/4–7`：四目标只从指定 Git edb8cca… 取准确基底，在内存依 P changes 的 target/sourceIDs/field/pointer 和 before 断言后替换 JSON 字符串 token，保其它原字节。candidate 四 whole 与 P output-locks 全部吻合。
- `/files/8–10`：1784基底只读上述四邻段；paragraphs原件读上述217＋4完整源段；source-units原件读四个实际 unit 记录。217段逐条 patch_ids 为[]，逐段 critical_sha256 与原 zh_critical 字节窄核一致。
- `/files/11–14`：四份 M5 production 全文，包括原局部责任、竞争及限制，不只读它们列出的主形。
- `/files/17–28`：1785-P51、1786-three-joints、1787-five-joints 各自原 P、完整 C、完整 A、全部 carrier 全文。
- `/files/29–36`：1788-P50 原 P/C/A RETURN_P、原 carrier、P2、P2 carrier、C2、A2 全文。两版都读，只采用有效252/243；不以旧 C 建议抵销旧 A。
- `/files/37`：nine-sects 原 P 说明全文；适用继承只在1787两段。`/files/38`：仅 field_changes 中 SU-001787-P0012 的 en／notes 和 P0013 的 en 三个完整对象。`/files/39`：C1 L1–30、45–55、66–68；`/files/40`：A L1–30、45–57、70–76。包含共同条件、两段实际处分、选中1787 whole及旧联合排除；不把出现的他段边界说明算他段审读。
- `/files/41`：ORGANIZATIONS reader 的 original/source_git_commit；document/item_records 0、112 的完整名称投影、effective_inherited_literary_chain、N2/N3/N4及选择。actual_uses未作为全书用法实读。`/files/42–43`：current C item_reviews 0/112、current A item_adjudications 0/112。
- 明确 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json`：实际读 `/item_records/0/exact_current_projection/item`、`/item_records/0/exact_current_projection/rendering_candidates`；另补 `/item_records/0/effective_inherited_literary_chain/current_original_P_operations/0/basis` 和 `/item_records/112/exact_current_projection/rendering_candidates`，补全 reader 所指的适用原内容。整原件2201042 B／`61FFC1672077FE94288E7B9EAF353A188D84E82748D3B5957BDB326FAE01BD58`。只读 git show，没有旧树 checkout 或 build 恢复。
- `/files/44–48`：原 P L32／139；item-opinions TSV表头及L2／114；group-opinions完整G01（L7–23）；use-review L15／21／23／29；adjudication.md全文。适用继承只为恒岳／归一和相关边界，旧九宗表面依明确后继覆盖，不重开211项包或旧未决。
- `/files/15`：导航实读L1–14、23、27、29、31、55；用组织／称谓段核当前原件地址，其余为同页范围背景，不接回旧待办。`/files/16`：L1–14、16、36、38、40、44、46、100、102、118，核卷P责任、1784/85交界及1787后继接收。未全文读这两件，也未以它们的转述替代上述必要原件。

## 窄核与限度

机械窄核49个选定文件身份（目标／邻段文件取指定 Git 字节，其余取明确领域原件）与一个所选 Git 命名原件。四候选 whole均符；217个源段绑定／原字节哈希／空patch逐条符；只有1787-P4/P49、1788-P32/P39四个en不同，其余213段en、四题、顶层notes、status、source绑定、段序和全部非en相同。九条notes准确bytes/SHA符；五个1787旧联合中前三条原无notes键，仍无键。有效旧carrier及九宗两段三字段与候选逐项符；被退P50载体未混入。

一次最初的内存候选检查错误地把 changes 的 target/sourceIDs 当作基底 segment 键，触发 KeyError，未生成或修改文件。已改读取为实际 target_segment_id/source_paragraph_ids，随后四候选重建及窄核全部通过。没有为格式“修复”任何锁稿。

上述是定位／身份／字段保持的检查，不是全库QA或文学判定算法。独立意义、自然英语、声音、节奏、竞争及成本见同域 counter-review.md；本记录不冒称重读全部M1–M4/TP、全命名族或全卷。未查现成英译、平台目录或外源，无全局hash搜索、自动化、助手派生、安装、freeze-stage、Git写入或远端操作。

本人确认此读域记录随 counter-review.md 和 input-locks.json 一并以 output-locks.json 所列最终原字节首次冻结；不增加片／卷／M6接受。
