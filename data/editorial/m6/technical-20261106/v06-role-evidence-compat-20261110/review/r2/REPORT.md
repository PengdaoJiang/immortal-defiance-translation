# V06 role-group 兼容 r2 独立后继审查

结论：批准此精确 r2 技术兼容候选。r1 的两个显式冗余 Git blob pin 缺口均已关闭，无剩余阻塞发现。该批准不等于实际 A 已完成新的 formal prepare/QA/安装，也不是文学重裁。

## 精确对象与差分

- r2 原作者候选：`../../v06-role-evidence-compat-20261110/r2/combined_adjudication.py`，47989 bytes，SHA256 `aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7`。
- r1：47533 bytes，SHA256 `7c92cb3bc9ef072da339c5042b2644bcc6be68895c8a16bbe6e3dc99d9ccd8c7`。
- 最初已审基底仍为 38169 bytes，SHA256 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`。
- 本轮只审 r1→r2。`COMPLETE_VS_R1.patch` 为完整两处差分。独立脚本逐 bytes 证明去掉这两处修复即可还原原 r1，函数集合不变，唯一 source 改动函数为 `_role_group_edges`。
- prepare 入口及其他全部函数与 r1 source 完全相同，包含两个既有 title patch_ids 保护函数。r1 的 14 个已钉审查产物逐项复核未变。

## 两项修复的独立结论

1. 当前 `locked_manifest`：如没有 optional git_blob，保持原兼容；如存在，必须为合法全长 OID 字符串且等于当前已绑定 P input manifest 的 Snapshot.ref。共享 helper 同时保护 existing_exact_dependency_index 与 authenticated_ranges_reference，不再静默忽略冲突字段。
2. 历史 descriptor：在既有明确 path/bytes/SHA256/commit/view/pointer 对应通过后，仅调用精确 `Snapshot.git('ls-tree','-z',commit,'--',path)`，响应必须逐 bytes 等于唯一一条 `100644 blob <git_blob>\t<path>\0`。错误 blob、mode、type、path、记录数、终止符或缺对象均显式拒绝，无其他 reader 或历史 payload fallback。

这个修复只认证声明的历史 Git 元数据，不把历史原件加入当前 direct edges 或重新读历史内容。原 current reading-view 路由与已冻 selectors 保持不变。

## 本轮独立测试

`independent_pin_guard_tests.py` 仅复用本审查 r1 自写 fixture 的构造，不执行原测试。全部使用直接 `_role_group_edges` 调用，prepare/source read/QA 均被明确禁止。

6 组 test methods 全过，共 33 次纯合成 helper 调用、16 次合成精确 Git 元数据调用：

- 两种 manifest 引用的 absent/exact optional pin 均接受。
- 两种引用的冲突、非规范、畸形和非字符串 pin 均在历史元数据调用前拒绝。
- 历史另一个合法40hex blob 拒绝，恰好查其一个明确 commit/path。
- 空、重复、多余换行、缺NUL、可执行/软链 mode、tree type、另一个path或blob 均拒绝。
- 缺历史对象时传播明确 Git-read 拒绝，不读 payload，不fallback。
- 原 r1 两个独立失败案例用相同构造重现：r1 接受且不查旧元数据，r2 正确拒绝。没有重复其余11组旧测试。

完整输出：`INDEPENDENT_TEST_OUTPUT.txt`。计数：`INDEPENDENT_RUN_COUNTS.json`。

本轮测试真实 Git 对象调用 0、实际 A construction/prepare 0、QA 0、源文读取 0、历史 payload 读取 0。当前内存目标与全部内存锁定文件在 helper 调用前后原样。

## 实际输入证据的有限复用

r1 已独立核对的实际 A 选择充分性和此前11组有效保护性测试原样复用，不因并行 HEAD 增长而重验。固定选择仍是 `28f42ddb54a393a685d18bd22b137ce43982ad97` 上的真实 A、一个10-change组件、59当前索引、4历史索引及其明确 targets/source/interfaces/ranges。

本轮没有重读这59项、四个view全文、实际译文/源文或实际A构造。原作者本轮已经执行的四条实际历史 metadata 结果被保留并审查，而非由此审查再次执行：

- `../../v06-role-evidence-compat-20261110/r2/ACTUAL_HISTORICAL_METADATA.json`，3557 bytes，SHA256 `83826cd8495d50d1c878db1353832e0436d98a5e2dd1fab77677057405ff1ddd`。
- 独立把其4个完整参数/commit/path/observed blob、P/A input bytes/hash 与 r1 自己已核的 selectors/历史 descriptors 对照，全部相同；元数据脚本也已检查，确实只用 safe Git wrapper 做4次精确 ls-tree，没有历史 payload 读取。
- 其4个 observed blob 均匹配冻结值：0079 `42f25b0c0ed8ce151d131b5692436e1e6d2bf255`、TITLES `4b6798bacc05527b0d6631a4d075ef7508221e52`、SPECIES `b9a18120f22e9803de1eaec603a63bba87073c83`、CULTURE `d428da788c60fa671b7e4996c7734510b4bdfe4f`。
- 实际两个 locked_manifest 未带 optional git_blob，因此原拼写仍支持。

`SUCCESSOR_AUDIT.json` 保留完整差分与证据对照结果。明确区分：作者实际 metadata 查询4次，本审查新增实际 metadata 查询0次；不声称本审查重新执行了那4次查询。

## 边界与下一步

只写本 review/r2 新目录，未改原作者候选、r1报告/失败记录或任何 checkout、P/C/A、译文、index/ref。没有帮手派生/互发、commit/upload、formal entry/tree/install、plan/payload persistence。每次 Python 均在 shell 检查全新不存在的 `[historical staging path omitted]` prefix 后，以 `python -B -X pycache_prefix=...` 运行，脚本入口再次检查，没有 cache 删除。

正式主任务可接收上述精确 r2 候选并继续其授权范围内的实际 formal prepare/QA/安装。此技术审查不授予额外文学范围，不把准备结果冒充安装，不改变唯一正式出口 `/root/continue_m6_reading`。
