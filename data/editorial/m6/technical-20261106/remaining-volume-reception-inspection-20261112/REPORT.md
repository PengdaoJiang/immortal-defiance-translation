# 剩余四卷 whole reception：有界静态预查

日期：2026-11-12。仅技术载体检查，不是文学判断、接收合同批准或 PASS。唯一正式 writer 仍为 `/root/continue_m6_correction`。

检查时 `HEAD=d5a64c0b5e75040fd64796d103d63dc9c2d4d0fb`（父任务持续推进，非冻结接收基底）；`HEAD:scripts=2a710c8c4974bce2d50e60798ffa4710d6224e83`。实际 runtime `../volume-scope-candidate-20261110/receive_volume.py` 为 141818 B，SHA256 `0cd6a29612acc21cebb58ef200fd04d8a6ec656010cf7665b81adb765754759d`，与委派身份一致。下称 **W**；`scripts/optimized_translation/combined_adjudication.py` 下称 **C**；`scripts/optimized_translation/mainline_bridge.py` 下称 **B**。

## 1. 结论与最小下一步

- **四卷目前均被 scope 白名单挡住**：W:178–186 仅允许 V02–V08、V13。域内卷计划 `data/editorial/translation-volume-plan.tsv:10–13` 给出 V09=1123–1467/345单元19134段；V10=1468–1603/136单元8010段；V11=1604–1784/181单元9999段；V12=1785–1991/207单元11717段。以后真实合同仍须与卷计划逐项一致（W:1325–1336）。不能据滚动片计数批准整卷。
- **V09/V10若真实 whole 候选只改 en（或 delta0）、所有 unit.notes 原来均 present，且下述首冻结构齐全，则静态所见需改的入口条件仅 scope 字面允许**。本次没有读其全卷 target，没有判定它们缺键，也没有证实其他前提或运行 PASS。
- **缺 unit.notes 的卷另需按实际基底保留 presence/value**：当前普通路径要求每单元都有该键（W:683–690）；仅 V13 的精确范围可比较基底的缺键/完整字符串，prepare/apply 也只给 V13 传基底（W:692–707、1339–1341、1556–1559）。不得补空键“过关”。等真实 whole 读域给出该卷现状，再作仅覆盖该实际卷的最小兼容，prepare 和 apply 同时保持 authenticated before，不复制 V13 的假定计数。
- **现 generic whole 只允许既有 en 替换，不能接新的整段注替换**：W:298–332 强制 `field_kind=en` 且深比较恢复所有 en 后的完整对象。底层 C/B 已能处理 segment.notes 的完整替换（C:871–899；B:218–236），不等于 whole wrapper 已支持。V12 若最终接受1787P12整注，应等真实最终 whole 候选、独立 C/A、基底和具体计数齐全后，才做准确到这一已裁操作的有界技术适配；不是现在启用窄提议。
- **delta0 有现成静态通路**，无需为技术制造修订，见第3节。V08成功的18项两组件路径绑定特定卷、角色、计数和主体（W:1028–1047），不是剩余卷的通用模板。

## 2. 新 whole P/C/A 一次首冻可采用的已存在结构

采用 V13 已成功的**普通单组件、显式 direct inputs**形状，不混入另一套 `flat_chain` 或 `role_groups`。以下是现读器字段说明，不是新建样本或已批准的新合同。

### P 与 C

1. P root 的必要 whole 表达：`schema_version:1`；`role:"actual whole-volume literary producer"`；实际 `producer_task_id`；`stage:"M6"`；准确 `scope_id` 与 `scope={scope_id,kind:"volume",volume_id,source_unit_ids}`（整卷有序列表）；`first_frozen_at_utc`；`current_installed_subject_sha256` 与 `candidate_subject_sha256`（大写完整主体，不是只哈希变更）；状态字符串准确为 `completed-and-first-frozen-producer-proposal; independent-whole-volume-C/A-and-formal-reception-pending`。`producer_confirmation` 含本人 `confirmed_by`、真实 `statement` 和确已完成的 `complete_own_four_files_read_back_before_first_freeze:true`。依据：W:772–784；`scripts/pipeline_governance.py:339–377`。
2. 复用真正四个 P child：本人判断正文、阅读范围、`input-locks.json`、`changes.json`。root 的 `outputs` 按实际域内路径/bytes/SHA锁定，input 只列一次；不要锁临时地址或在原root上改签。C 保持实际 `counter_reviewer_task_id`、明确 `producer_task_id` 与 exact `producer_output_lock`，有自身 `first_frozen_at_utc`，锁本人判断、阅读范围、input三child，input明确选中该P root及全部P child。实际阅读/继承范围分别如实写，不能借其他人的全卷阅读。参考 `v13/volume-producer-continued-20261111/output-locks.json`、`v13/volume-counter-continued-20261111/output-locks.json`（均在 `data/editorial/m6/`）。W:1291–1312检查真实三身份、输出中的input、首冻时间和scope。
3. P input 保存整卷**当前已装基底**身份与真实读取的源/接口/必要原件。全卷 target 基底身份必须对应未来正式接收选定HEAD的同一字节；历史 revision 不能替代当前基底。源输入沿用已认证 index 的两个精确域内容器身份、guard和实际 ranges，不重新哈希整个源容器、不把容器大小冒充个人实读。C可显式引用P完整target清单及读域，不复制全部历史链。
4. 普通 `changes.json` 是对象，含实际 `producer_task_id`、`base_git_revision`、`change_count`、`changes`。每个新 en 是完整 before/after 字符串、`path`、`pointer=/segments/i/en`、`target_segment_id`、准确 source paragraph ID、`op:replace`、两个presence=true，以及完整平面 source/base 组：`source_paragraph_ids, source_critical_sha256, source_line, patch_ids, target_segment_id, base_git_revision, base_git_blob, base_file_bytes, base_file_sha256`。可保完整 before/after UTF8 hashes。此处统一用已有 canonical `patch_ids` 可免不必要别名歧义；已经冻结的旧 `source_patch_ids` 原件不重写。C:711–741、825–898检查当前whole-file identity、source/TID与完整before。只写真正差异，已装after不再重放。

### A 与明确的接收选择

1. A root 使用 `format:"combined-final-adjudication/v1"`，真实 `adjudicator_task_id` 与参加的 P/C ID；`first_frozen_at_utc`；相同scope；真实接受时状态为 `completed-final-literary-adjudication; exact selected whole-volume candidate accepted; not installed`。`author_confirmation` 含本人 `confirmed_by`、`actual_final_literary_adjudication:true`、`complete_effective_assigned_P_C_chain_read:true`，其余文学阅读事实如实记录。**不要声称 `complete_effective_P_C_two_roots_and_six_children_personally_read`**：本形状P有4个child、C有3个，该另一字段会进入强制3+3的分支（C:611–619、683–688）。A至少锁自身判断、阅读范围、input三child。
2. A input：相同scope；`target_bases` 为整卷有序当前身份行；`source_inputs` 精确列已认证index的两个源文件身份；`interfaces` 可空但不能与target交叠。`direct_P_C_inputs` 只有一个对象，字段为 `component_id, producer_inputs, counter_inputs`。每条身份均须确实存在于对应冻结P/C input中；C侧明确列P root/各child及实际直接依赖，P侧列实际current bases/source/接口和必要原件。没有递归追旧原件内部地址的要求。依据 C:117–122、629–660、689–706；成功实例 `v13/volume-adjudication-reception-view-continued-20261111/input-locks.json:11–104`。
3. A `candidate.components` 只列一个实际whole P/C：`component_id, producer_task_id, counter_reviewer_task_id, producer_output_lock, counter_output_lock, change_file, accepted_change_pointers`；所有change指针必须一次且全部选中（C:715–717）。`candidate` 须如实含 `new_mandatory_revisions=0,new_local_holds=0,extra_English_edits=0,pending_requirements=[],unresolved_holds=[]` 才可走final接收。generic wrapper另外强制这一组件的P/C就是合同的两实际身份（W:1318–1323）。不能把窄P root换个role冒充whole P。
4. **首冻就明确 installed-after 选择**：建议在A input放 `reception_retained_selection`，每行是实际旧delta `{path,bytes,sha256,可选git_blob,array_locator:"/changes"或"root",selected_array_indices:[精确索引]}`。索引只选当前有效的本卷 en after，真实完整选择由A负责；禁止凭模糊容器计数推断。一个carrier只列一次、一个en地址只选一次；不得把note/title行混入这个en专用列表（W:342–393、550–596）。全部旧完整对象/判断仍按其原身份保留。
5. 若本次whole要取代已选旧 en after，A自身锁定可读正文明确处置完整旧after→新after；父接收合同 `superseded_afters` 使用 `{delta_path,change_index,a_output_path,excerpt}`。旧after必须等于当前baseline，新的before必须等于该旧after，excerpt必须来自本次A自己的output；未使用的豁免也会拒绝（W:596–633）。非en字段原样保留由完整对象比较保护，不能伪列为en。

### 父任务接收合同

沿用 `technical-20261106/v13-volume-reception-20261111/reception-contract.json` 的**字段形状而非值**：`format,formal_writer_task_id,head,pipeline_code,scope,counts,base_subject_sha256,final_subject_sha256,roles,receipt_ids,created_at,contexts,stage_notes,receipt_notes,retained_selection,superseded_afters`，不多不少（W:164–258）。`counts`精确为 `units,paragraphs,changed_en,changed_unit_files,present_segment_notes,missing_segment_notes,retained_installed_afters`。`roles`按P/C/A顺序，每个 `{task_id,output_lock,input_lock}`；外部身份行严格为 `{path,bytes,sha256,git_blob}`，普通role两个lock同目录。`retained_selection={role_input_index:2,pointer:"/reception_retained_selection"}`。三ID由正式writer实际分配；`created_at`使用已有成功接收的秒级UTC `Z`形式且不早于三首冻。所有身份/计数取实际最后锁定输入，不抄V13值。

## 3. delta0 是正常 whole 结果

静态可用条件：P的 `changes:[]`、`change_count:0`；A唯一component的 `accepted_change_pointers:[]`，另外有 `retained_scope={target_bases:[整卷准确当前身份行],producer_retention_output:本人锁定非空判断文件身份}`。该判断必须是P own output、不是delta或input，C直接选中它；所有target都被retained_scope覆盖（C:330–348、715–723、769）。P input和A选中的P direct inputs须包含这些全部target身份。

父合同 `changed_en=0,changed_unit_files=0,base_subject_sha256=final_subject_sha256`；计数规则并不要求正改动（W:187–200），census也允许空差集（W:298–332）。旧安装after选择仍完整，完整标题/notes/presence/source/TID/order必须保留。随后只由正式writer按既有路径变更本卷lifecycle/alignment/m6和三收据（W:1346–1401）。这是读器静态结论，未运行零delta测试或接收。

## 4. 未来窄命名候选的安全并入边界

本次只检查 `v12/collective-naming-closure-20261112/producer/output-locks.json` 的载体（4788 B，SHA256 `431c9c0e77208885abf49be48b21be5681e1e6be07ff4abae7404db928d55051`）：当前仅P提议，未启用或文学评价。`changes-v11.json`已有独立5项en数组；`changes-v12.json`是16项en加1项既有完整note替换。1787P12 note在后者 `/changes/1`，target `/segments/11/notes`，before/after都是完整字符串（118/119 UTF8 B），`replace,true,true`，不是加注或截词（该文件:68–92）。

- 等真实独立窄C/A明确接受最终准确各项后，让各卷真实whole P在自己的当前全卷读域中**明确采用并负责新的whole候选**，保留原窄P/C/A的实际作者、原delta指针/身份、原完整before/after和限制。新的whole delta只载本卷尚需安装的最终差异，并由新whole C/A审其完整有效组合。新whole P不能把窄原件当自己的child重命名、改task ID或重签；也不须镜像原链。
- 现已按卷拆分的两delta不强迫整跨卷选取。C:717的“全部选中”是**所选change_file内全部changes**，不是把root拥有的所有delta全部执行；但generic whole仍只接受一个真实whole P/C组件。若将来需要对一个carrier内仅部分记录进行新接收，现reader不支持静默subset，须等实际最终选择再作有界处理，不能预先扩大接口。
- rolling继续期间，窄原件的 `base_file_*` 可能已经过时。C:843–846要求当前整个target文件身份；B:225–228要求准确typed before。不要用旧change直接覆盖新安装，更不能原地“修正”冻结before。whole P以最终当前base重建自己确实负责的差异，明确引用旧窄提议及接受链：当前值已等于最终after时列为retention、不写no-op；仍等于旧before时可以显式采用exact after；既不等于before也不等于after时，交实际P/C/A解决相撞内容，不由技术自动rebase。
- 1930P5、1931P1/P3不在当前窄delta内；1934P54、1944P19与未装rolling候选的交接要由实际原P/同C/A及后续whole明确消费，不在本检查中替代任何一方判断。窄提议不增加整章覆盖。
- **若V12 note确实进入最终whole**：待明确的最终whole P/C/A roots和children、唯一最终delta、完整note before/after及hash/source/TID、当前base身份、all-field retention与分类计数、必要旧注处置一起到齐，再限定调整whole census/计数与对应prepare/apply保护。保留旧冻结原件，恢复允许差异后仍须完整对象相等；既有note不能误计为新增note。当前contract没有notes-replaced计数字段，不能擅加字段或把它算成changed_en。单凭底层能replace不构成通过。

## 5. 本次没有执行

仅只读AGENTS、指定helper及其实际读取器相关行、V13/V08成功合同/角色结构、该窄P载体、卷计划，以及小型文件/commit身份。未读剩余四卷全target，未扫描或读取源正文容器，未做文学判断；未运行项目算法、prepare、apply、测试、QA、native、cold admission、安装、源构建或整历史重放。未改helper/core/source/target/旧锁/收据/控制文件；未分派、互投、commit或upload。唯一写入本REPORT。后续技术兼容建议均待真实输入及独立技术审，不代表已有授权的实施方案或PASS。
