# M6 有界入口：独立实现预审（未冻结）

2026-11-13 UTC。Reviewer `/root/resume_translation_work/review_m6_final_reuse_design`。

**状态：静态预审，等待正式冻结集合。不是实现通过，也不是拒绝继承历史接受。** 本轮按要求先审 `candidate/historical_m5.py` 与 `IMPLEMENTATION_PLAN.md`，并只读有关 receipt guard、approval validator、Snapshot 与集成调用处。候选正在变化；期间已看到作者增加原三收据整行比对。没有运行实际 prepare、验收或候选测试，没有改作者候选。

最后观察身份：
- historical_m5.py SHA256 `a2740e5a2aa48e43764df8ac4d446d5c78be46bb45c831897eb4c0877fb2a763`
- IMPLEMENTATION_PLAN.md SHA256 `4bd71972c46d446dae789e42803fcfa5a2d14e317c48464ae3c49424cbc149bd`

## 已成立的具体结构

1. 固定真实接受 commit；逐个比较命名 source/config/control 的不可变对象，大小控制另读 guarded worktree 并与 Git 字节相等。没有把任意 mutable ZIP 当已验证对象。
2. 保留 M5 decision 与准确三锁组；小控制实际 SHA 与原锁比对；ZIP 通过原已接受对象身份继承，不秘密重放2083件旧译稿。
3. 精确五事实键及真值，approval 与 snapshot 的 source/target-tree 绑定，固定4203/4204/4205。最新版本还要求当前选中三 receipt row 与接受边界原行完全相等，改善了只核固定 ID 的不足。
4. 使用既有真实 selected receipt/output validator；报告 complete 必须为真。`historical_acceptance=True` 本身会跳过当前机器/target 适用性检查，但本候选已在调用前明确检查 approval/snapshot target-tree 相等，不以参数代替该绑定。
5. 用原 row 函数，且旧/新 row 与五事实算法 AST 相等；原审批和 accepted 依赖的逻辑允许认证后继承，不要求补一份旧打印报告。旧摘要缺失不构成必然全源扫描理由。

## 待冻结前必须解决或明确准入的保证

### A. 历史语义准入仍是外部前置条件，而非模块已证明事实

`full_draft_snapshot_valid=True`、M4 accepted、2079/2079、locks verified 都是在复用真实原接受，不能由当前五个 snapshot flags 推导。PLAN 末节诚实说明需要 accepted-boundary/recovery 原件的独立准入，这是正确边界。

有限检查集成处发现：`historical_acceptance_evidence` 当前允许任意 Git 文件，只要 bytes/SHA 正确且 purpose 覆盖两个字符串。`Snapshot.verify` 证明选中文件身份，不证明文件内容真的记载该接受/恢复事件。故任意两件真实小文件也能满足结构。**若最终合约由独立审定的准确 selection pins 提供语义准入，这可以成立；若入口对任意自选 JSON 都宣称该事实已认证，则不能接受。** 最小修复不是扫描历史，而是冻结并审定具体 original boundary/recovery 的 commit/path/hash/含义，令正式入口只接受已准入的准确证据集或明确受控的最终输入合同。字符串 `formal_writer_task_id` 也只是声明，不是外部审批认证。

### B. Snapshot/源准入辅助代码也必须进入实际运行代码闭包

观察到运行模块 guard 包含 pipeline/kernel/capture/status/historical/loader/bounded/governance，但直接负责 Git对象与源索引认证的 `mainline_bridge.Snapshot` 和 `scoped_source` 未见列入这段 guard。仅 guard 调用方不证明被调用认证实现就是独立审过的字节。冻结复核时需确认这两个及实际相关依赖已有明确 pinned/guarded 身份，或补到受控代码闭包；无需读取中文正文。

### C. Snapshot 的身份保证应精确描述

`Snapshot.read` 对读取 blob 重新计算 Git SHA1；`ref` 仅从指定 commit 的 ls-tree 取对象ID。未读取的旧 ZIP/源仍依赖先前已认证 Git恢复及对象身份。当前代码并未重新验证整个 commit/tree 对象数据库，不应把一次 `ref` 相等宣传成新完成 ZIP 内容 SHA256。PLAN 已作此区分；正式证据必须保留相同限定。若最终要声明 mutable worktree ZIP 无漂移，应另有可靠既有守卫或一次约12MB完整性读取，不能用对象身份冒当前工作树字节。

### D. 后续正式测试的重点

- 精确 provenance pins 被换、缺少一种角色、真实但无关文件、错误恢复链必须拒绝或明确不可进入正式接受。
- 原 receipt 保ID但改行字段/输出/角色，必须拒绝；本轮不运行未冻结测试。
- immutable controls 与 worktree 漂移、helper字节漂移、HEAD并发变化、snapshot/lock变更，必须拒绝。
- 用真实原算法但合成 fixtures 比较完整 row，不接受 mock lambda 只回 toy 字段当 digest 等价证明。
- 确认正式两个入口都不可能退回重扫路径，并完成其余 source/whole partition/META/global relations/archive/PROJECT chain 保证；本预审不对这些尚未完整审的代码宣称通过。

## 下一步

等待父线程提供冻结集合、具体准入证据选择和测试命令；再做全候选静态、纯合成/抽取函数测试及必要负例复核。当前无需真实 prepare 或最终验收来发现以上缺口。未全源扫描、未全库语义 QA、未上传/提交或改正式控制。

---

# 冻结 V1 正式复核结论

## 判定：REQUEST CHANGES，两个具体接受/并发保证缺口

已核 FROZEN_V1.json 2452B / `99c4930cd15a76cff33e90f973e82fde2564e2d52c46349c2d688ff36c98be8d` 及其中15件精确身份，pipeline SHA `dd21cd773eac371e1889b614fc6e8ae65844b33003c2cf42180a70aa370a830b`。原53项隔离测试复跑通过。但以下两个新增反例表明 V1 尚不能被评为双入口保证等价。不得激活或实际执行最终验收来试错。

### R1：实际 M5 artifact lock 失败被读取后忽略（高优先级）

`m6_final_reuse._delivery` 调用 `validate_delivery_gate()`，但只返回结果。`command_freeze` 检查 M6 decision 与 historical_m5 重建的 accepted row，不要求 delivery 的 `full_draft_accepted` 实际锁 verified。`command_status` 同样用该预先重建的 M5 row 作依赖，而 M6 row 只会检查自己的 decision/lock。

因此：immutable Git 的历史 M5仍真实，但工作树 M5 ZIP 缺失或损坏，使实际锁 reader 返回 `verified.full_draft_accepted=False`、`states.full_draft_accepted=drifted`，两入口仍可能继续；M6自身完备时 status 甚至返回 accepted。原 `m5_bounded_freeze.prepare_m6` 明确要求 full_draft decision AND verified，并将三锁文件加入 guard。V1手册称保留 mutable artifact 完整性检查，但“调用检查而忽略其失败结果”不保留该保证。

独立 `test_EXPOSES_v1_ignores_failed_current_M5_locks` 用这一准确返回形状复现：freeze 返回0；随后合成M6独立approval/locks成立时status返回0/accepted。没有伪造真实项目状态，都是临时一单元fixture。

最小修复：共享 delivery preparation 要求真实M5 decision与实际 verified，注册其准确三锁字节/预期SHA并在最终核验；沿不可变历史继承机器语义，不重新解包旧2083件或做历史QA。旧ZIP必要完整性读取约12MB不是全源/全库语义重验。

### R2：M6 lock 校验与首次 guard 间可接受漂移字节（高优先级）

status 顺序是：`_delivery` 得到verified → `guard.add(approval/snapshot)` → archive若存在则add → snapshot/approval语义验证 → guard.verify。第一次add没有传入已验证lock的expected SHA。若lock检查刚完成后、第一次add之前，M6 snapshot仅notes被改，snapshot语义仍完整，guard却以变更后的字节作为基线；此前旧锁的verified值未重新绑定，于是最终accepted。

独立 `test_EXPOSES_v1_snapshot_changed_after_lock_check_is_accepted` 在准确边界注入notes改动，使用真正抽取snapshot validator和真正原row算法，确实返回0/accepted。静态代码说明同样的时间窗适用于其他首次登记的锁文件，不是只改notes的特例。

最小修复：在实际锁检查之前或同一次受控读取中将所需锁文件按delivery中的expected SHA加入read set，并在末尾verify；或等价地保证reader返回的verified绑定到最终guard捕获字节。仅补R1的boolean if不能解决R2。不要因freeze要写M6输出而把输出的旧身份当永久输入锁，freeze/status可区分需要注册的锁组。

## 新增独立测试范围与实际结果

新增 `independent_v1_test.py` 与 `INDEPENDENT_V1_TEST_RESULTS.txt`，8个合成测试全部达到其断言；其中**两个 EXPOSES 测试断言的是缺陷确实存在，不是安全通过**。

测试只替换真正prepare为一单元合成capture，不import整个novel_pipeline；AST提取候选中的原 snapshot validator、target-tree helpers、timezone predicate和milestone row。实际使用现存ReadGuard与output_transaction，对临时目录真实ZIP/JSON写入、成员读取、hash、回滚进行验证。PROJECT receipt/approval仅使用清楚标明的toy结果，不冒真实P/C/A。

六个正常/失败保护用例证明：
- freeze之前status不接受；freeze之后只有snapshot complete，没有PROJECT不会接受；
- 未接受时重复freeze ZIP字节一致；独立PROJECT/锁toy成立才接受，已接受拒绝重冻；
- 第二输出部分写入失败，原有ZIP与snapshot均恢复；新ZIP原不存在时失败后移除；
- 新ZIP损坏由真实snapshot validator拒绝；
- 写后当前target变更由实际guard检测，ZIP/snapshot回滚。

这补足了V1没有filesystem transaction integration test的缺口，但不测试磁盘断电、恶意文件系统、外部进程在最后一个检查之后的无限并发；不代表真实2079件已审完。未执行实际prepare、真实freeze/status、全源或全库QA。

## 历史准入与先前预审项的处置

V1已把provenance选择固定为两个准确原件，任意同purpose文件不再通过。本人读取其确切Git原件：continuation第220行明确676cd M5 accepted、2079/120697/23与原4203/4204/4205；947行及DRIVE_RECOVERY_VERIFIED.json明确桥、回读身份与既有前置关系。真实M5 A第106–116行记录原snapshot raw SHA、2083清单digest、archive SHA与原生事实继承，并区分上游兼容行与当前实际准入。这些结合固定接受边界、六件原P/C/A、原三registry row、锁与源/config对象相等，足以作为**已有接受的历史继承基础**；不因旧打印报告缺失而要求重新跑历史语义。

特别限定：恢复bridge以676cd为prerequisite，不能把其bundle验证写成对所有基底对象新做了一次完整校验。认可的是项目既有恢复/不可变对象模型下的事实延续，不是新M5批准。这不免除R1要求的当前实际artifact锁状态。

Snapshot/scoped_source/project_paths已进入V1运行代码guard，预审对应缺口闭合。另曾向父线程提出“运行presentation helper未guard”疑点，随后定向检查确认实际validate_presentation只在**不会由本路径运行**的unit validator中调用，metadata并不调用。当前仅复用whole QA并比较旧/当前Git helper身份，故**不将该疑点列为V1阻断**；不能因存在import就声称本路径有可达错误。

其余静态结构保留：13 distinct whole选择和精确partition、实际source index与config/META原件、V01特殊接收/V07真实单载体后继、完整当前status关系、原package/META/issue谓词、当前2083capture、新ZIP成员/hash、真实PROJECT链、原M6 row，未见为了计数放行文学审批或heavy fallback。当前只有10卷已装的外部进展，不得据此生成缺少的3卷selection/审批；本测试没有这样做。

## 后续复核

请作者以新冻结版本修复R1/R2，增加“锁失败必须阻断”和“锁后首次guard前漂移必须阻断”的negative测试，然后交独立复核。保留本V1精确集与测试结果，不暗改既有冻结身份。只做必要字节完整性与精确改动测试，不运行全源重扫或历史全库语义重放。
