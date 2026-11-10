# V09 1147–1162 接收器独立技术复核

结论：**PASS**。未发现本候选相对于指定基底的安全边界缺陷。此结论只批准所审五处技术增量的正确性，不是文学 P/C/A、真实 preflight、真实 QA、安装或 M6 接受。

独立复核者：`/root/advance_translation_m6/review_v09_note_reception`。唯一正式出口仍为 `/root/advance_translation_m6`。未派生助手，未联系作者或其他辅助任务。

## 精确输入和可复用边界

- 基底：`../advance-following-outlet-reception-20261110/receive_rolling_slices.py`，**37729 B**，SHA256 `05f7ced79af8743f760276a29cfebf1eec430ba4eb6a7ff1b41f894f35aee026`。
- 候选：`../v09-three-note-reception-20261110/receive_rolling_slices.py`，**39034 B**，SHA256 `c1f6dfd7f8a015f5db193be74825d98f23e523e1841e0579eda1c30c1dbe3572`。
- 只新增 `v09-1147-1162`：volume v09、first 1147、last 1162、previous **1146**。
- 只准三处原来缺键的完整非空字符串 `notes` 新增，且选择列表精确、有序：`SU-001147.json#/segments/48/notes`、`SU-001148.json#/segments/13/notes`、`SU-001160.json#/segments/24/notes`，文件前缀均为 `translation/en/units/`。
- `en_changes` 必须为严格整数 0；本 scope 合同不得有 `title_changes` 字段。不能借本结论扩大到其他范围、地址、数量、已有 notes 替换、English 或 title 改动。

## 独立静态证据

1. 独立读取基底和候选并重新计算 bytes/SHA256，与派单相符。逐行差分只有五处：一处 SLICES 新映射、一处合同字段分支扩展、一处新 scope 合同守卫、一处 census 零注仍入守卫条件、一处 census 精确新 scope 守卫。
2. **25 条旧 SLICES 字面行含换行逐字相同**，不仅是解析后的字典值相同。
3. **15 个其他函数含换行逐字相同**。只有 `check_scope_input` 和 `census` 有增量；函数 bytes 和 SHA256 已逐项记录在 `INDEPENDENT_VALIDATION.json`。逐个差分 opcode 进行反向替换后，恢复出的完整文件逐字等于 37729 B 基底，包括模块级内容与空白。
4. 既有 final-A 身份/证据读取及 distinct-role 尾段、`preflight`、`validate_qa`、`checked_totals`、`install`、`parser`、`main` 与外部 fresh-pycache 守卫均未被扩大或移除。继续要求真实当前 A、P/C/A 角色、实际代码/源身份、精确基底/载荷/计划、原有 scoped QA 和唯一正式出口。
5. 安装仍调用原有 evidence handoff/file-set writer，普通 `Exception` 回滚边界未变。本复核没有重新执行安装/回滚套件，也不声称 KeyboardInterrupt、崩溃或断电多文件原子性。

## 实际执行验证

最终运行：`python -B -X pycache_prefix=[historical staging path omitted] ../v09-three-note-independent-review-20261110/review_boundaries.py`。

该前缀首次运行前不存在，运行后仍不存在；没有删除或读取旧项目 cache。候选实际导入在原有 launch guard 下进行。所有 fixture 都是合成文本，无真实文学候选替代物，无 A 文件或虚构角色签署。

### 独立新构造：51 项全部符合预期

**5 个正向、46 个应拒**。独立 fixture 为 16 单元、960 段，与作者的 995 段 fixture 不同；证明机械人口普查按真实数组计数，而非硬编码拟议段数。

- 精确三注通过，960 段 English 全保留；新注正文含 Unicode 组合字符、多行和尾随空格，按完整 UTF-8 哈希对应，不截断或规范化。
- 自洽的零注/零操作/零改文件合同仍被新 scope 守卫拒绝；重复选择、重复操作、漏操作、越范围地址、错段、逆序范围均被拒绝。
- 严格计数拒绝 bool 冒 int、float 冒 int；presence 标志拒绝 0/1 冒 False/True。
- 选中原键为 null、空串、list、dict 时均不能冒充 missing；新增空串、纯空白、null、list 均拒绝。完整正文被截断或 Unicode 字节改变但沿用哈希均拒绝。
- 未选中 missing→null、null→missing、已有完整 note 改动和整单元 notes 改动均拒绝。
- 完整逆恢复拒绝单元/段落额外字段、title 存在性改动、English、source ID、target/TID、presentation 与 draft status 改动。即使把额外 English 或 title 正式声明成 operation 并增加计数，也不能越过新 scope 的 en=0/无 title 限制。
- 只对三个旧 scope 做小型 differential smoke：`v07-708-723` 的零内容改动、`v09-1131-1146` 的原两注、`v08-907-922` 的原一注及 title 替换。基底/候选输出相同。没有重跑旧完整 scope 接受或运行套件。

### 作者 113 项的审查与复跑

已阅读全文、检查 fixture/断言和输出范围，并复跑作者的新边界脚本：**3 正向 + 110 应拒 = 113 全过**。为遵守只写本复核目录，脚本仅在内存 AST 中把最终 `VALIDATION.json` 输出表达式重定向至本目录的 `AUTHOR_REPLAY_VALIDATION.json`；其测试代码、原脚本、候选及原作者报告都未改变。

作者测试的 scope-input 编译到读取 `final_a_lock` 前即停止；其中 None 占位不曾作为 A 或 role 被读取。独立测试采用同样明确的非 A 前缀边界，没有以虚构 A 模拟真实接受。

## 新首冻 P 的元数据对应

派单后主任务告知真实 P 已首冻。本复核只核身份、范围/数量摘要和三条 operation 元数据，不对 English、注正文或其文学论证作判断。

- `data/editorial/m6/v09/read-1147-1162-continuation-20261110/output-locks.json`：**5667 B**，SHA256 `e17fe425998e7d49c089d3211a2c3b3c97ac3e6e84cecc45f097cf91b8df9c55`。
- 真实 P：`/root/advance_translation_m6/produce_v09_1147_1162`；unit_range `[1147,1162]`；摘要 3 note additions、0 English body changes、0 title changes、995 English bodies preserved。
- 所指 `changes.json` 身份与该根锁定行一致，三条仅为上述精确地址的 notes/add、before_present=False、after_present=True、before_sha256=None，技术注册吻合。
- 这仅是 P 元数据对应。没有验证完整文学链，没有把首冻 P 当 C/A 或安装接受。最终实际输入仍需原有真实 C/A、prepare、QA 和 preflight 依次通过。

## 写入和继承限制

只写本新外部目录。候选目录内全部输入、指定基底及所导入 `scripts/optimized_translation/*.py` 的读取前后身份一致，详见验证 JSON。没有改 formal code/prose、旧锁、ledger/status/entry、git/index/ref/commit/native/remote；真实 A/prepare/QA/install 调用均为 0。

作者报告在其产出时写“P 尚未冻结”是当时的状态，不是代码缺陷；当前 P 首冻对应已在此另记，无须为格式或历史状态说明创造新 gate。继承的是指定基底的原有守卫及明确局限，不是重新宣布旧全套验证或真实安装已通过。

## 交付物

- `REPORT.md`：本完整报告。
- `INDEPENDENT_VALIDATION.json`：51 项独立结果、全部函数与输入身份、首冻 P 的元数据对应、明确未执行范围。
- `AUTHOR_REPLAY_VALIDATION.json`：重定向复跑的 113 项结果。
- `review_boundaries.py`：独立复核源，可在新的从未存在过的外部 pycache_prefix 下复跑；只写本目录。
- `independent-diff.patch`：独立计算的五处候选差分。
