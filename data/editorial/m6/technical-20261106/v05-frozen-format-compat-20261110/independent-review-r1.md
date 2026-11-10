# V05 冻结格式兼容独立技术审阅

审阅者：`/root/continue_m6_reading/review_v05_reader_compat`。本报告只作技术审阅，不是 P/C/A 文学判断、正式 QA、准备或安装。

## 结论

**当前 governance 候选暂不可应用：有一项已证实的旧协议兼容回归，须实施者经唯一正式父任务修正。** 未发现 receiver 增量绕过 P/C/A、外部 root pins、一次 QA 或原有安装回滚检查。修正 selector 后可复核局部增量，无需重开文学判断或重跑全部相同测试。

审阅对象：

- `../v05-volume-format-compat-20261110/candidate/scripts/pipeline_governance.py`，SHA256 `f0622f74e98760193e97526c21262569d4a282fbea328228e7bc537a4494360a`。
- 同目录 `candidate/receive_takeover_volume_v05_successor_20261110.py`，SHA256 `d056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14`。
- 真实 V05 P root `data/editorial/m6/v05/volume-producer-20261110/output-locks.json`，5565 bytes，SHA256 `de407859b3507eb1a346a47daadd0502ee845da6676b4d30bd42ed4230f337a1`。

## 阻塞 B1：V05 selector 抢占不相关的旧合法表示

位置：候选 governance 第 146–150 行；第 168 行开始无回退的 V05 专用验证。

只要顶层出现任意 `author_confirmation`、`first_freeze`、`frozen_at_utc`，或普通 `candidate` 元数据中出现任一 nested subject 名称，就选择固定 V05 身份/范围分支。上述普通字段原来不是全局保留的格式识别符。共享 reader 原来合法的 canonical subject dossier、旧冻结 M6 表示会因此被误判成 V05 并返回 None。

纯差分证据：`check_selector_regression.py` 与 `selector-regression-results.txt`。只比较保留的原 governance 与准确候选源，在内存中构造输入；未写任何角色产物。

- 两个控制通过：canonical-only；未改真实 V01 P root。
- 8 个旧 reader 可读输入被新 reader 拒绝：canonical subject 分别附三个普通顶层字段、分别附两种普通 candidate 元数据；真实 V01 的内存副本分别附上述三个普通顶层字段。
- 这证明旧接口契约退化，**不声称未修改的现存 V01/V02/V03 文件已经失败**。原作者已有这三个实件回归通过，本审阅复用其记录。
- 原 39 / 新 50 测试的日志没有覆盖普通 metadata 与新 selector 碰撞，因此其通过不否定此问题。

影响调用链：R 原 governance 第 835–853 行仅在 receipt `role == "producer"` 时调用此 subject parser，未发现 C/A receipt 在此被作为 P 解析。问题是该 parser 服务所有阶段/范围的 producer，并由独立文件 reader 导出，不限 V05；把普通元数据全局保留会误拒其他合法 P。不能通过声称“仅是 P reader”免除兼容问题。

修复建议：仅在可明确识别的 V05 whole-volume 格式上下文中选择新方言，普通 metadata 单独出现必须保留旧行为。可用特定新状态或 nested subject 布局，配合 V05 producer / scope / whole-volume 上下文作区别，而非单个通用字段。保留 raw pairs 中已见 whole-volume role 的防重复降级处理；对已识别的新格式，其缺字段、冲突 alias、重复 key、未知字段仍须失败，不能退回 canonical。增加以上差分例作为小回归测试；现有“unknown author_confirmation + canonical”但没有任何 V05 上下文的用例须按旧合法 canonical 契约区分，不能用该测试反过来收紧共享接口。

## 其余技术核对

### V05 新格式解析

候选第 171–249 行确实绑定实际 producer 与唯一 outlet、schema 类型和值、M6、明确未接受状态、first freeze、真实 UTC 时间/五分钟未来容差、TR-V05/V05、顺序完整 SU391–457、四个准确 domain 输出路径。nested current/proposed 只接受大写 64 hex；已知 root aliases 须值和类型相同；outputs/files/output_files 的冲突经既有 `handoff_file_refs` 拒绝。新格式 raw 重复 key 和非有限数值会拒绝。作者确认词句检查不被当成 C/A 批准。

解析器只提取 subject，未自行验证输出声明的全部真实文件 bytes，也未由 prose 证明阅读真实性。这是既有职责界面，不是遗漏：实际 receipt 和 receiver 另作选定原件、输出哈希、subject 重算与独立链检查。

### Receiver 增量没有削弱门禁

与保留原 receiver 的差异只有新增 `producer_freeze_fields`（575–587 行）及 prepare 中三处 P 字段读取替换。新 helper 先要求精确 whole-volume P role，经 governance 绑定实际 producer，再取 P 冻结时间/current/proposed。它不处理 C/A。

- `Snapshot.doc`（R `scripts/optimized_translation/mainline_bridge.py` 第 24–29、64 行）先严格拒绝全部深度重复 key 和非有限数值，再形成 dictionary。helper 的 `json.dumps` 不会给真实接收路径掩盖最后值覆盖的问题。
- 外部代码身份先于项目 import（receiver 458–469 行）；P/C/A root 和各自 input lock 的外部 SHA/bytes/Git blob pins、live/snapshot 一致性、直接输出真实哈希仍在 610–615 行检查。
- P/C/A 实际 distinct IDs、三个 ordered scope、receipt 时间不早于各自 freeze 均保留（616–630 行）。P 的 current/candidate 还需等于父任务外部 BASE/FINAL pins。
- `combined.prepare_combined_adjudication` 仍独立读取真实最终 A，其既有 reader 要求最终状态、真实 A 自确认、精确组件 P/C roots、完整已接受 changes 以及实际输入对应关系。receiver 631–638 行没有以 P 解析取代它。
- 656、658 行仍从实际目标与选定 delta 重算 BASE/FINAL subject；771 行及 apply 的 874、903 行仍验证三份 receipt 和接受链。
- 776–787 行唯一正式选定 QA 调用未改变；manifest 的 `qa_calls == 1` 和 QA hash 在 apply 复用检查未改变。
- 正式 payload allowlist、protected/direct-input guards、实际 pipeline/source/index/HEAD 重检和 `_install_with_evidence_handoff` + 异常恢复确认均未改变（788–918 行）。继承的是既有普通 in-process Exception 回滚，未宣称 crash-atomic 多文件事务。

### 有效测试复用与未测边界

`SHA256SUMS` 全部 28 项校验通过，准确绑定原件、候选、diff、runner、全部日志。复用原基线 39/39 与最终候选 50/50 的准确代码、真实锁输入及测试日志；没有无意义重跑。初次失败与后续修正记录仍保留。另做上述 10 例 narrow differential check，确认 8 个回归。项目 import 使用先验不存在的唯一 `[historical staging path omitted]` pycache_prefix 和 `python -B`，前后均确认 prefix 不存在，未删除 cache。

没有准备真实候选、构造/签发 C/A、分配 receipt、正式 QA、install 或触发 main。最终实际 C/A 与父任务 pins 下的 end-to-end 接收尚未执行，须保留这个事实，不能由静态审阅或 50 个单测声称已完成。

## 原件保全

- 当前 R governance 与两个旧测试都 `cmp` 等于候选附带的保留原件；H 原 receiver 亦相等。
- V05 原始五件当前 SHA256 与作者 before/after 记录逐件相同，包含 P root 的指定 SHA。
- 历史 R receiver 当前 SHA256 为 `f79f0f417c1dea3e262663363fb11b13480611827bb26c42d29aa429394d05c8`，等于既有 before/after 记录。
- 本审阅仅在 `../v05-volume-format-review-20261110/` 新写本报告和最小验证证据。未修改 R、原候选、P 锁、Git/index 或其他角色文件；未 commit/push/upload。

下一步：唯一正式父任务将 B1 返回实施者；其提供新 candidate SHA 与局部回归记录后，本审阅可仅复核相关差异。现有 SHA 不能据此报告作为“独立审阅通过”应用。
