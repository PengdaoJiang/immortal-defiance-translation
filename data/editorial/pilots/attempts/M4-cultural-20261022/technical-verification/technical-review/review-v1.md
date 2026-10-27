# 后继技术候选独立核验：v1 尚有两项需修

核验身份：`/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh。范围仅技术接口，不作文学判断，不正式安装。完整审阅旧 `2526FE92…96A1` → 候选 `DA36B77A…D5D4C` 的函数/CLI差分、新16测试及相关治理/原子写入接口。

## 两个实际缺口

1. `capture_m3_naming_snapshot` 在显式 stale 替换成功后，只保留旧 captured 前代见证，未保存被替换的 **exact stale raw bytes**（最终仍直接 `atomic_write_bytes`）。私有正测中新 PROJECT 验证 complete，但 stale 自身哈希命名档案不存在。最小修复：碰撞拒绝、原字节 stale 档案和新快照纳入同一文件事务，验证失败时一起回滚。
2. 替换旧链仅检查三个不同、未复用、已闭合的 ID；没有检查旧字段的 P/C/A 角色、M3/PROJECT 范围、P→C→A 边。私有负测用当前真实 valid 的3569行登记与真实新 PROJECT 链、subject 和快照验证器：三个闭合 **M0/PROJECT** 收据，或互换旧 P/C 字段，都被接受。哈希命名只证明见证字节自洽，不证明见证是有效 M3 PROJECT 前代。最小修复：精确旧链三角色/范围/边及一致闭合终态；不可据任意三个闭合 ID 放行。

这两项由主任务接修；本候选不能据现有测试宣称全部边界通过。负例中的旧见证是明确合成的测试输入，不是项目历史证据；没有发现或声称正式档案遭伪造。

## 已证与边界

- 独立复跑作者16新测试、既有6 preflight：22/22通过；它们未覆盖上述两根因。
- 本通道另10项有界检查：7通过、3失败，对应上述两根因；全部完整返回见 `independent-results.json` / `independent-tests.log`。真实新 PROJECT 校验、显式标志、缺档拒绝、invalid captured 拒绝、stale 前态漂移拒绝、三控制与历史档案的失败回滚、0079原作者继承正负测有效。
- 快照测试只把**已实际调用标准 `validate_task_receipts`、valid且0错的当前登记返回**在本测试进程内绑定，同时将 staging ROOT 指向私有目录；未 mock 新 PROJECT 链/subject/快照验证，未造正式 proof。复用了已有 nomenclature 报告作为固定 fixture，不宣称重新做过全池 QA。
- 完整代码路径仍保留全18包集合校验、变更包精确三行新增、未变链逐字段同值、旧元数据不变、标准 whole-chain lifecycle/身份/hash/link 校验，以及正式/候选前态字节漂移拒绝。未变首次 `--receipts` 路线。源码核验不等于已运行真实后继 assembly。
- 原子文件辅助函数在强制 post-write 失败时恢复三个控制和 gate，移除本事务新增档案；M0–M2 gate 字段和旧 lock 内容保留。它是既有的进程内失败回滚机制，不是跨进程文件锁或断电事务。
- 实际0079/NOM-000053：当前 P 的 `actual_prior_P` 准确指向 `282473E7…88CE` 原作者 `/root/m3_p_species_artifacts`，声明与 prior item/REND 全等。离线仅变当前确认身份的形状测试表明，可原样保留该准确 origin 绑定，不必递归查祖先或扩作者白名单；误认即时 CLI 为声明作者、或改声明内容均拒绝。此测试不是新文学签名；新完整 P/C/A 仍须标准验证与完整前代输入锁。

保护的正式 registry、M2/M3 snapshot、pilot/style/gate 及候选代码前后哈希相同。没有执行真实 assembly、完整 build / nomenclature QA / M2 guard，没有写正式文件或收据。根所报另5项 legacy 回归属根的实跑事实，本通道未重复计入独立22项。

初次私有测试的固定未来时间触发时间戳校验，尚未到目标分支；其原始结果保留为 `initial-harness-*`，调整为现有有效 snapshot 时间后才取得本报告的7/3结果。不将初次 harness 错误算作产品缺陷。

重现：在项目根以 `python -B build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/technical-review/independent_checks.py` 调用原候选，结果写此私有目录；脚本 exit0 仅表示记录已保存，是否通过必须读 JSON 的 failures/errors。不可在已冻目录原地重跑；后继复核须换新输出目录。
