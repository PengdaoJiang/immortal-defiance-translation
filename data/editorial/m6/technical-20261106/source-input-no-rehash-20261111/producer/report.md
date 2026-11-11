# 源身份不回退全文读取：技术 P

- 真实任务：`/root/resume_m6_and_backup/repair_source_identity_guard`。
- 结论：提交一个待独立技术 C 的小补丁，尚未应用受控代码或正式安装。新增 9 个微型测试及精确选择的 8 个既有测试通过；不是全套测试通过声明。真实源容器没有读取、散列、重准入或复制。
- 基底：`c7502850c8a2e1e27cab52200216117c6d38a1c4` 的两份相关代码与工作树精确相同。补丁 `patch.diff` 为 17748B，SHA256 `e96b57546babcc37745634a26618be34ab339d4c7349ba5225393ee10df3d3f1`。完整代码基底／候选大小及 SHA 在本目录 `input-locks.json`。

## 原因与修复范围

本次事故是父层一次性内联 Python 将 selected-edge 的 `source_inputs` 混入普通 `Path.read_bytes`／SHA256 循环，不是正式 `prepare` 的既有行为。原／注后继各两容器的额外 164413188B 成本已在现有 continuation 更正，本次不再复跑。既有 `Snapshot.verify/evidence` 对 admitted 源已经复用身份，`scoped_source.read` 已经 seek 并校验选区，均应继续使用。

确有一个可持久堵住的受支持入口回退：普通 `Snapshot.read` 可以全文读取 admitted 源；未认证已知源的 `verify/evidence` 会落回普通读取／散列。

补丁仅修改：

1. `scripts/optimized_translation/mainline_bridge.py`：按现有 `scoped_source.SOURCE_FILES` 和当前 admitted 路径识别源容器，不按 blob ID 猜类型。普通 `read` 先拒绝源全文读取，先于 ref/cache/cat-file。已知源的 `verify/evidence` 要求 authenticated admission 与非空 guards；来源仍为既有索引，Git blob 必须匹配。源 row 的 bytes 仍精确比较且拒绝 bool，SHA 仍大小写兼容地精确比较；若 row 提供 git_blob，也必须相同。旧 path/bytes/SHA-only row 仍兼容。普通原件仍走原 Git 内容身份、全文 bytes/SHA 校验。
2. `scripts/optimized_translation/scoped_source.py`：`build` 唯一一行传入 `source_admission=True`。该 opt-in 仅允许没有已有 admission/guards 的已知源容器；build 原 `check_basis` 先行不变。`entry.py` 的显式 `admit-source` 仍构建未认证 Snapshot 后调用 build，故首次完整准入不受误伤。正常 prepare、既有 scoped reader、QA 和安装器不改。
3. 新测试 `scripts/optimized_translation/test_source_identity_guard.py`：两单元微型 Git fixture，另测同 blob 普通别名。没有真实项目正文输入、大 JSONL 或工程镜像。

调用核查：代码范围内只有 `entry.py` 的显式 `admit-source` 分支调用 `build(snapshot, output)`。其他 `Snapshot` 正常读取及 prepare 路由继续传普通单参数；两条精确 prepare 路线及真实微型 Snapshot/选区/QA 流程已覆盖。延迟引用现有 SOURCE_FILES 避免第二份源路径／身份表；导入时不调用相互依赖的方法。

## 实际针对性验证

每条实际测试命令、结果及只读适用性检查在 `tests.md`。9 新测 + 8 既有精确选择均成功。新测证明：

- admitted 源的 verify/evidence 不调用普通 read、磁盘 read_bytes、源 SHA 或 source cat-file，read_bytes=0；读取已有 cache 不能绕过源 read 拒绝。
- 已知未认证源的 read/verify/evidence 显式拒绝，不静默全文 hash；缺所选 admitted 文件或空 guards 也拒绝。
- 错源 row bytes/SHA/可选 git_blob、错 index 认证摘要、换 source Git blob、换 guard 均拒绝。
- 既有 scoped reader 仅发出索引给定选区大小的有界 read，两种源选区字节损坏和 index 字节改变均拒绝；读量小于微型两文件总量。
- 普通原件 bytes/SHA 不符及 Git 返回内容身份不符仍拒绝。同 blob 普通路径不误判为源。
- 首次显式 build 在受控 fixture 上输出原索引形状且仅全读微型两容器；已有 admission 或变化 basis 拒绝。

## 边界及后续

这不是 OS 文件访问拦截器，不能阻止任意内联代码直接调用 `Path.read_bytes`、Git 命令或自行显式要求首次准入。补丁的边界是当前受支持的 Snapshot/source 路线。索引的外部预期 digest 仍必须来自既有可信 admission；本补丁不产生新认证来源，也不把任意自行计算摘要变成可信来源。

建议唯一正式 writer 在现有 continuation 短更：后续 selected-edge 身份核验统一使用同一 authenticated Snapshot 的 verify/evidence；source_inputs 仅复用已认证索引与 source guard/Git blob，并通过既有 scoped_source.read 核必要选区，不混入普通原件 read_bytes/SHA 循环。普通证据仍保留精确 bytes/SHA/Git 检查；显式首次 admit-source 不作普通工作前置。不增加管理文件、全源重 hash、全库 QA、cold/native 或镜像。

兼容断点为有意拒绝旧的默认全源 read、未认证源 verify/evidence、已认证 Snapshot 再 build，以及源 row 提供错误 git_blob。仅定义 `read(path)` 的外部自造 duck Snapshot 若要自行调用 build，须支持该显式关键字；仓内唯一正式 build 调用使用真实 Snapshot，未发现这样的正式调用。未运行全套测试、真实 admit-source、真实 prepare/QA/安装、全库验证或任何 native。现有其他未选择测试的状态不作推断。

P 确认上述 patch、候选代码与实际测试范围；本报告不授予文学批准、不修改任何已有冻结原件，不作正式安装或项目 Git 写入。
