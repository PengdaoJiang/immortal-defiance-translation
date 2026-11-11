# V08 两组件接收候选：独立技术审 r1

## 结论

**BLOCKED，须由原候选作者另交 r2，再只审有关差分。** 精确 r1 候选存在两处新 V08 边界缺口：最终 A 的首冻时间可以早于其所选新 C 视图；新 C 视图可以同时声明相互矛盾的 `subject_sha256` 与 `candidate_subject_sha256`。下述最小内存负例均确认了缺口。未正式应用候选，也未执行真实 prepare、源读取、QA 或 apply。

这是技术审，不是文学 C/A、全卷阅读证明、文学接受或第二正式 writer 授权。唯一正式 writer 仍是 `/root/continue_m6_correction`。

## 精确对象与审者

- 审者：`/root/continue_m6_correction/review_v08_combined_reception`。
- 原作者：`/root/continue_m6_correction/prepare_v08_combined_reception`。
- r1 `CANDIDATE_LOCK.json`：3466 bytes，SHA256 `bbbdaea905ec5316192c1020094b194ad329353e84fbe1c974ae99405fa8f42a`。
- receiver 基底：106062 bytes，SHA256 `d40d8245db018d61631b1ce0618d950098e264b2a69d5f522b7892a7b20151e8`。
- 外部候选 `H/v08-combined-reception-testing-20261111/receive_volume_candidate.py`：119646 bytes，SHA256 `0841c271f3c82f7dfe1d16ccb7708f7c067cd43b6fc95f3e384678dfa2fa69c6`。H 是 checkout 父目录，仅描述本次临时测试位置。
- r1 `receiver-v08.patch`：SHA256 `6d0f838f6bb90adadb84b298416c9a661f08c6ff8876f30585a7f38db062ff79`。
- r1 `v08_helpers.py`：SHA256 `9047ac38fb825e74332b33c089c099ba52b60194f7be0d825755b59e8f18a9df`。
- 父拥有的机械 FINAL12 输入 `parent-subject-identity.json`：SHA256 `7cff105d4b1f5345a79e4c411f5c531c72900369ca057baccec2522c3ccce522`；FINAL12 `A49F8259127450553BAB2F9272433762C24860A14EA422E435B49C5D7129CE86`。本审只校验该文件的既有身份，没有重新读全卷或重算文学 subject。
- 当前只读 consumer：`combined_adjudication.py` SHA256 `034d082084643d3ab3b967cba16923eee886dd244ee8eef554f74f3e9f9445c2`；`pipeline_governance.py` SHA256 `4be7b792367d574c8bce97d5aa17784aa49737c6ddc7fcbf6c6a494ece59a1f9`。两者均未改。

已逐件核对 r1 lock 的全部 outputs、父输入及实际基底/候选；由基底与候选重新生成的完整 unified diff 与提交 patch 逐字相同。

## 必修问题

### R1-1：缺少 final A ≥ selected new C 的首冻时间约束

- 精确位置：r1 `v08_helpers.py:124–130` 只比较新 P/C 各自原件及 C ≥新 P；该函数不检查 `roots[2]` 的时间。候选 receiver `999–1001` 的共同检查只是 `created >= frozen`。
- 触发条件：新 P/C 视图均为 `2026-11-11T16:40:00Z`，A 的 `first_frozen_at_utc` 为 `2026-11-11T16:39:59Z`，共同 receipt 时间为更晚的 `17:00:00Z`。身份、scope、两组件、subject 和全部现有直接行不变。
- 实测：`test_observed_gap_backdated_final_A_not_rejected_by_new_checks` 调用实际 r1 `v08_role_views`、`v08_producer_fields`、`v08_combined_plan` 并逐字评估共同 freeze predicate，均未拒绝。没有以此运行真实 prepare 或声称完整接收通过。
- consumer 静态核对：`combined_adjudication.py:545–710` 验证 final-A 身份、明确确认、组件与直接输入，没有角色首冻时间顺序比较。governance `1074–1082` 只比较 receipt 行的创建时间，而三个新 receipt 可以具有同一个更晚时间；它不能填补 A 根早于所选 C 根的缺口。
- 影响：新 whole-A 明确负责阅读本次新 C 视图，时间证据却能表示其在该视图冻结以前已最终冻结。父已确认这是应修的真实边界。
- 最小修正：仅在本次严格 V08 分支检查 A 的真实 aware `first_frozen_at_utc >=` 所选新 C 视图的真实冻结时间。不要回填文学时间，也不要扩改既有普通/V07 路径。

### R1-2：新 C 的 subject alias 可以自相矛盾

- 精确位置：r1 `v08_helpers.py:115–118` 强制 C 的 `candidate_subject_sha256 == FINAL_SUBJECT`，却用 `(i == 1 or ...)` 跳过其 `subject_sha256`。r1 正例 fixture 为 C 提供了两者，作者要求亦写明 C 使用与 P 相同的 subject 身份。
- 触发条件：仅令新 C `subject_sha256 = E×64`，同时保留 `candidate_subject_sha256 = F×64`（合成 FINAL）；全部实际身份与根/孩子选择不变。
- 实测：`test_observed_gap_counter_subject_alias_conflict_not_rejected` 调用实际三个 V08 helper，未被拒绝。
- consumer 静态核对：combined reader 读取 C-to-P 身份和精确输入，但不解析 C 的 subject alias；governance `990–1008` 的 dossier subject 解析仅针对 producer。因此其余已读 consumer 不补上这个一致性条件。
- 影响：新的 C 接收视图可以同时承担两个不同 governed subject 身份。P 与实际候选最终计算仍可相符，因此这不是凭此改正文的漏洞；但它违反这次新视图的内部明确身份，不能作为严格 V08 证据接受。
- 最小修正：在新 C `subject_sha256` 存在时要求其等于 FINAL（与 candidate alias 一致）；无需向旧 C 原件新增字段，不改旧锁或通用 consumer。

## 已确认保持的边界

1. **真实责任与阅读范围。** strict format 精确限定原八项 P/C、原四项 P/C及最终 A 的五个不同实际 task ID。原四项 P 的 26/26 与 C 的31/31分别锁定，个人 whole-volume reading 明确为 false。同作者的继承确认、四项独有责任、原八项责任保留和完整新视图/原件读回均有独立字段。它们是作者必须实际写下的声明，不是本审替其签署的证据。原八项没有改称新 P 的十二项工作。
2. **根、孩子与直接边。** 四个原根的 path/bytes/SHA 精确内嵌；各原 input 必须是其选中 own output，全部原 own children 有实际 handoff 验证。每个新视图保留两件原文学孩子，只替换新 input manifest；新 manifest 精确选原根及其三个孩子和旧 whole P/C 根。新 C 另直接绑定新 P 根与三个 own outputs。原根及全部孩子加入 guard，因此 prepare/apply 之间不能悄悄退休。没有递归遍历历史或来源引用。
3. **两组件、身份与 primary receipts。** whole-A 必须为原八项后新四项的两个 exact component，完整选 `/changes/0..7` 与 `/changes/0..3`，每项保留其实际 P/C。四个新 carrier ID 固定。原件实际两份 delta 在本审读回：12个不同地址、7个目标文件，无重叠。既有 combined reader 对所有 own outputs、C-to-P和组件 delta 做精确验证，并拒绝重复/重叠地址。实际 governance 内存 fixture确认新 Pview→新 Cview→whole A 三个 primary receipts 可绑定完整 subject，错误 full subject仍拒绝；没有分配任何真实 ID。旧八项 P/C作为完整真实 A 组件保留，不伪造另外三条 primary receipts。
4. **全 subject、notes 与 retention。** V08 contract 精确限定 SU875–1122、248/13911、12 en/7 files、94个 present segment notes和13817 absent、254 installed en retention且无 supersession。原 common `census` 完整反演每个 unit，只允许 accepted en变更；全部标题、unit notes、segment note值/缺键、source/TID/order及其他字段必须重建回原件。`unit_invariants` 与全 subject计算仍在；`verify_retained_afters` 要求254独立地址的 before/after逐字保留。四项 non-en 映射及其完整注释不计作新增 en；实际 A 对它们的阅读/处置仍须由其完整文学证据完成，本审不代替文学结论。
5. **QA、允许写与 rollback。** 唯一完整 selected QA 调用未增加；apply函数逐字未改。原 scoped ALLOW仍为所选248个unit加 STATUS/CONTROL/REGISTRY，旧 receipt前缀、其他包和显式保护件不变，prepare后全部字节/guards再核对，apply复用同一QA证据。原 writer 的 Exception rollback保持，仍不承诺进程崩溃意义上的多文件原子性。
6. **普通 whole-volume与V07分支。** AST逐函数比较确认除 `prepare` 与 `main` 的声明增量外，全部原函数相同，包含 `configure`、`producer_freeze_fields`、`census`、`verify_retained_afters`、`selected_chain`、`apply` 及全部 V07函数。完整 diff仅注入V08 helper、严格format路由、V08条件分支和额外原件guards；非V08依旧执行原producer/one-component逻辑，新增原件guard集合为空。此前父审过的 d40d alignment-order 修正完整继承。没有重跑全套旧suite。

## 实际运行及可复用证据

命令：`python -B -X pycache_prefix=<本审目录>/fresh-cache-never-created <本审目录>/check_review.py`。

最终 exit0，13项，0.182s，详见 `test-results.txt`。同13项先跑过一轮（0.179s）；第二轮仅增强本审两个缺口fixture，把变更根重新序列化并更新内存contract行，确认不是陈旧内存pin造成的假象。两轮均无真实prepare/源/QA。其余5项中的3项为独立身份/AST/实际两delta非重叠验证，另外8项定向复用作者 fixture：原孩子不得缺失、C必须锁新P每个孩子、协调者不得签视图、真实governance三primaryreceipt可用/错fullsubject拒绝、C不得早于P、错误note计数拒绝、错误retention计数拒绝。两个名为 `observed_gap` 的测试成功只表示成功复现缺口，不表示候选安全通过。

已读并复用 r1 hash锁定 `tests.log` 的28项及 `existing-four-tests.log` 的4个小型 combined reader测试记录；本审未冒充重跑这32项。其来源和代码身份已锁定，深度与本次相关边界相符。

## 未运行与写入边界

- 真实文学 prepare0、apply0、真实target QA0、源container读取/全源hash0、cold/native0、Git/remote0、全repo镜像0、正式IDs0。
- 未修改现行receiver、候选、scripts、正文、旧锁、父机械输入或正式接收件，未执行Git操作。仅新写本审目录中的报告、身份、最小测试、结果及其hash表。
- 未读完整13911英语或必要中文，没有产生文学C/A。本审也没有证明尚未存在的新作者视图、最终whole-A根或最终正式contract可接收。
- r2应保留r1精确冻结输出，新建差分与锁；父是唯一可决定 exact-hash正式应用及执行后续一次必要QA/prepare/apply的writer。重新交本审只需相关修正差分与定向测试，不必重复真实源读取或全旧suite。
