# 第十七备份候选独立机械核审

## 结论

**核心算法有界通过；现行 `[historical staging path omitted]` 的 manifest 模式尚须两项窄修，不能直接宣称已可执行。**

- 独立身份：`/root/audit_seventeenth_backup`，不是准备作者 `/root/prepare_seventeenth_backup`。已读 software-engineering skill、正式 repo `AGENTS.md` 和第十六恢复回执。
- 首先核清单完整 **3297 B / `037cc7064588620a3632182cc560d68d09883a6de7eca0b4a95e028f294d7ea8`**；14 项实际文件 bytes/SHA 全匹配，结束前再核未变。完整读 README、两份 diff、8 个 Python（共 81611 B）、输入配置、十六 refs 证据和锁定合成报告；两份 diff 均由实际旧/新源逐字重建相同，8 个 Python 编译通过。
- 锁定候选原合成在本 audit 目录实际重跑：**15 transport + 12 Git/保全/lineage 项通过**。不只是采信准备方报告。
- 独立补测：32 MiB−1 单包；空 bare 只导入 synthetic full + 候选原样 thin-pack 核；历史/当前同路径的 refs union；历史有而 TARGET 无；错误历史 hash 拒绝；manifest 底座后继链和旧单 tar 模式均通过。
- 只读实核真实五个旧输入：5 个完整包 SHA/bytes、**7337 个数据成员实例/7337 个 path+SHA+bytes 版本**全部读哈希、顺序 lineage 正确。十六的 **18/18 refs 确实都指 `e060f7d6…`**，四 delta 没有新增顶层 necessary_git_inputs；不能因此称第十六已损坏。
- **未捕正式 HEAD、未造真实第十七、未实恢复真实 full/LFS/第十七、未上传、未改默认或现行脚本。** 本结果不替代这些真实层。

## 两项具体发现

### F1 — `[historical staging path omitted]` 直接合 main 后找不到新增 helper（集成阻塞）

位置：候选 snapshot **105–108 行**，`from archive_transport import validate_manifest`；README 要求同目录 helper，但没有把实际 `[historical staging path omitted]` 部署落实为执行步骤。准备方测试先把 prep 加入 `sys.path`，因此不能证明现行路径可用。

实际环境：cwd `[historical staging path omitted]`，`PYTHONPATH` 未设置，精确路径 `[historical staging path omitted]` 不存在。独立子进程把 script search dir 设 `[historical staging path omitted]`，只 mock Git/空 selection、使用合成 base/manifest，实际在该 import 报 **`ModuleNotFoundError: No module named 'archive_transport'`**；没有读取生产 scope 或写 delta。

最小修复：root 明确把锁定 helper 同置现行脚本旁并核 SHA（或使用相对 `__file__` 的明确加载），将该**单个必要 helper**纳入有限恢复文件清单。不得靠 prep 绝对路径/PYTHONPATH 才能恢复运行。实测将原样 snapshot+helper 放入 audit 的独立 `restored-tools-backup/`，不把 prep 加入 import 搜索路径，在当前 cwd 合成执行通过；因此恢复 tar 的 `tools/backup/` 同目录布局本身可行。候选 builder 已明确保留 helper，但 root 合入 `[historical staging path omitted]` 和以后 delta 的部署/留存仍须落实。

务必仅合 `main` 的 lineage/import 变化及必要单文件 allowlist；保留 root 捕界前**最新全部 RECOVERY_DIRS**（包括此后增加的 1443–1450 等）。不得整文件覆盖，也不运行指向旧 shared 仓的 `[historical staging path omitted]` 新捕。

### F2 — 新 manifest 模式接受空逻辑 base ID（输入校验缺口）

位置：候选 snapshot **110–114 行**。现有检查仅拒旧十六 ID、拒与 part ID 相同，没有拒 `--base-drive-id ''`。

复现：其余输入均为有效完成版合成 manifest，传空字符串，实际成功输出合成 delta，内含 `required_wip_base: ""`。证据位于 `independent-snapshot-lineage/…222505.tar.gz`。这是无效逻辑 locator，不是远端有效 ID。

最小修复：在 base 循环前拒空/纯空白或首尾空白 ID；继续独立确认它是**实际上传完成版 manifest 返回的 Drive ID**、不等于任一 transport file/part ID。不能在 manifest 内加入自身 Drive ID/hash 造成循环。此缺口不否定已通过的非空确认 ID 正常路径，但 manifest 模式正式使用前应修复。

## 关键机制核对

### 分片与单包

- `archive_transport.py` 明确 `<33554432` 单包，`>=33554432` 保留完整源包并另生 16 MiB 二进制片；恰 32 MiB 为两片。独立补测 33554431 B 单包路径保留原文件、没有 `.part`、往返相同。
- 清单锁整包及各片 bytes/SHA、canonical index/name/order；assemble 先核锁和各片、再顺拼、最终整包再核。实测缺清单/缺实片、篡改、重复、乱序、错整包 hash、危险名字、重复远端 ID 和覆盖均 fail closed。
- 各片不是 tar；恢复先拼成完整 tar 再跑成员检查。上传流程先片→填片真实 ID→钉完成 manifest→上传 manifest→另记返回 ID；无自引用循环。当前工具不声称上传。

### 版本保全、旧权威和纯恢复分离

- 实际 diff/AST 确认原 `history` 保全 loop、稳定读/selection/capture 未改。旧 archive 的每个成员实际读 hash，按 path/hash 保持所有独有版本；同路径旧内容入 `prior-wip/`，没有用旧包补回新包缺内容。
- 独立 audit 以另行冻结的 `--inputs-json` 实际旧包为权威，不采信 builder 自产 `input_archives` 即算覆盖。合成把新 tar 与自产 rows 一起自洽地漏一个旧版本，外部对照仍实际拒绝。
- 纯 WIP verifier 只读 new tar 和指定 bare；合成把旧包路径全改成不存在，完整 verifier 仍展开、落地重读、核历史 refs，报告旧包读取 0。真实执行时仍须**另跑**旧权威 audit；不能拿纯恢复的自洽通过冒充保全覆盖。
- 原保全 loop 对同分钟产生的旧版本目标碰撞会 assert，不吞字节。未来真实若触发应窄修冲突命名，不关闭 assert，不使用 `python -O`。

### Git 引用与恢复隔离

- 候选输入 loop 收集全部旧 `necessary_git_inputs`，以 `(commit_oid,path)` union；随后对每个旧 ref 核 ancestor、实际 `commit:path` bytes/SHA/blob OID；再加入 TARGET 当前 18 refs、按二元键去重。不是只重新保当前 18 项。
- 独立 synthetic full+thin-pack 在第二个全新 bare 实导入后，精确执行上述继承/current/dedup 节点得到 3 项：旧 same、旧 deleted、当前 same；新 verifier 按每项 commit 读取全部通过。错误旧 hash 实际拒绝。新 bare 无 alternates、hardlinks、remote、shallow，strict fsck 通过；没有任何正式仓 objects 输入。
- 累计 builder 保持原 TARGET−e237 thin-pack 核，TARGET/TREE/stamp/output 均显式；WIP builder 明确输入配置和 snapshot SHA，并首末核固定 TARGET，未将“现在的 HEAD”自动分配为第十七边界。
- WIP verifier 自身不重新证明 bare 来源；真实 root 必须传入此前累计 verifier 成功生成的**同一新空 bare**，不能随便换一个已有仓。这是端到端证据配对条件。

## 正式执行前仍需 root 建立的证据

1. 修上述 manifest 模式集成/ID校验；若准备文件改字节，重新锁新版本并独立核变更，不能继续沿用本清单为新版背书。
2. 固定明确 TARGET/TREE/统计/stamp、最新 snapshot SHA 和权威完整输入清单；有新增后继逐项追加，不靠目录发现、也不拿前缀 lineage 成功宣称包含未列尾包。
3. 捕获前保最新 recovery roots。只准确留存这 14 项必要候选/报告与本审计所需报告，**不将 prep/audit 整目录、fixture `.git` 或大再生二进制加入 scope**。
4. 真实建累计/WIP；在 workspace 新空目录仅以原完整 full+单累计恢复，另处纯 WIP 展开；单独以冻结真实旧输入核每个旧版本。原 full/LFS 只读使用，不能以活动仓/alternates/旧增量补数据，不把 raw LFS hash 核称为 actual checkout。
5. 若达阈值分片，逐片远端 raw 回验、下载后在无原完整 tar 的目录按锁重建、整包再核及 member 核。完成后才更新底座默认与回执，旧 tar ID 不重解释成 manifest ID，旧证据不改写。

## 证据文件

- `locked-inputs-verified.json`：14 项实测锁。
- `actual-core-diff-at-audit.patch`：实际重建 core diff。
- `candidate-suite-rerun.json` / `rerun.log`：15+12 项重跑。
- `independent_checks.py`、`independent-checks.json` / `.log`：独立旧 authority、阈值、隔离 pack/union、链和空 ID 复现。
- `integration_import_smoke.py`、`integration-import-smoke.json`、`integration-smoke/` 小日志：`[historical staging path omitted]` 缺 helper 失败及独立同目录成功。
- `AUDIT.json`：机器可读结论及报告时现行 snapshot SHA/scope 观察。源仓可继续写；这里不冻结未来 scope。

所有新写均在本 audit 目录。未改 repo、prep、现行默认或现行工具，未删除、改权限、提交、上传或 spawn。测试夹具留存但不是备份输入。
