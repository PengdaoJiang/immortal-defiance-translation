# 第十七候选 v2：F1/F2 独立窄复核

## 结论

**有界通过：原 F1（helper 部署/路径）和 F2（空逻辑 ID）均已闭合，无新增阻塞。** 本次只复核两项修复及必要回归，继承未变算法的既有审计，不重新开展大范围研究。原 `AUDIT.md` 保持原字节，仍是 v1 当时结果；此文件记录 v2 后继结论。

**这不是实际部署或真实第十七验收。** 没有写真实 `[historical staging path omitted]`、改当前默认、捕正式 HEAD、生成真实第十七、实恢复真实 full/LFS/WIP、上传或远端回验。实际部署、固定捕界及这些真实层仍由 root 完成。

## 锁与真实差异

- v2 `SHA256SUMS.json` 完整 **11695 B**，SHA256 **`92fc0c0dd68e46de94daba8728aa153df943df08dd278e9d1b1d9336dcb461e0`**；所列 **36 项**现行/归档源和证据的 bytes/SHA 全部实读匹配，结束前再核。
- `DIFF-v2-vs-v1.patch` **20808 B / `562393463a701fd748575d704c51dab7f3885bb6f35ee16e44bfdb776cc4f97d`**。已从实际 v1/v2 三个改动文件（snapshot、test、README）重新生成，逐字一致。
- v2 合成报告 **12682 B / `adf8b5c685377212baacb56abb5fb54897e6d1bfc3d224f342e4fe043442c75a`** 核合；其原27+新增9=36项结果已读。本次不再生成大分片fixture；独立另跑下述10个窄案例。
- 原14项通过 `v1/ARCHIVE-MAP.json` 对原3297 B锁逐项核准，保留字节未改，没有复制大再生fixture。本审计旧 `AUDIT.md` 仍为 **8846 B / `9cbbd0ac0721dd05952dd136ff60d6ed89d172e1a9e7f2690e8e5de236185db2`**。
- 8个 Python 编译通过。相对v1，**6个其他运行源完全未变**；只有 snapshot 运行源变为 **14885 B / `6069000b0b8b56d7b5ef38e304232f8586a98c5ccbf9afc6c39a0f808be03bed`**，另改测试及说明。原保全、thin-pack、真实旧权威/纯恢复分离、Git refs union 的既有有界结论继续适用。

## 独立复现与闭合证据

没有只在prep同目录重跑测试。读取当时**实际最新** `[historical staging path omitted]`（SHA256 `d00faf2da9f0cf51981e4ca38626a2bf018f45c2b7313674e386d5ec055d5369`），只在audit新目录副本替换完整v2 `main()`、增加单helper `RECOVERY_FILES` 项。

验证该模拟窄合：`RECOVERY_DIRS` 整个AST未变；原 `RECOVERY_FILES` 全项原AST保留，仅多准确helper项；全部非main函数及三个现行底座默认未变。root新增的 **`v09-1443-1450-resumed`** 确实保留。实际生产脚本审前/审后字节相同，未写入。

每个案例用独立干净子进程：cwd为实际workspace、清除 `PYTHONPATH`、prep不在 `sys.path`，仅用已有小合成base/manifest，mock Git/有限selection，未枚举生产scope。额外在模块缓存放同名毒化模块，以证明不走旧import缓存。

| 独立案例 | 实测结果 |
|---|---|
| 合法 manifest ID + 同置原helper | 成功；按准确键 `tools/backup/archive_transport.py` 实际归档helper，读回SHA相同；毒化模块未用 |
| 同置helper缺失 | `FileNotFoundError`；selection=0，输出目录未创建 |
| 同置helper篡改 | 固定SHA拒绝；selection=0，输出目录未创建 |
| 旧默认单tar且无helper | 成功，locator仍`tar-gz`，无manifest对象 |
| 以transport file/part ID冒逻辑base | 拒绝；selection=0，输出目录未创建 |
| 空串、单空格、混合空白、首空白、尾空白（5项） | 均在Git=0、selection=0、输出目录未创建时明确拒绝 |

F1闭合位置：snapshot **40行**保留相邻helper；main **110–115行**从自身真实`__file__`同目录读原字节，先核固定SHA后执行该已核字节。没有prep绝对地址、cwd/PYTHONPATH或同名module缓存依赖。helper仍为 **9520 B / `8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332`**。

F2闭合位置：snapshot **98行**在任何Git/selection/输出前检查manifest模式逻辑ID，拒空及首尾空白；不改写合法不透明ID。远端ID真实性仍须root实际上传/回读确认，代码不会把本地字符串当作远端已存在证据。

## root 最小采用/验证清单

1. 在实际脚本旁部署**这一原字节锁定helper**（当前实际脚本在`[historical staging path omitted]`时即`[historical staging path omitted]`）；已有不同文件先停查，不覆盖，不改权限。README的单helper部署模板现已准确说明。
2. 保留**采用当时最新**全部roots/files、过滤/稳定读与默认；只合完整v2 main及单个helper allowlist。现行从未安装v1兼容main，故不能把`DIFF-v2-vs-v1.patch`当可直接应用到现行的补丁；应按完整v2 main窄合，**不得整文件替换旧scope副本**。模拟窄合源仅是本审计的合成证据，不是新的生产默认。
3. 合后核helper锁、确认最新scope（包括1443–1450及后来新增项），重新冻结**整个现行snapshot SHA**；root自行选明确TARGET/TREE/统计/stamp与完整权威旧输入清单。若又有后继包，显式补全，不能拿旧清单保证尾部覆盖。
4. 实际建包后：workspace新空bare仅原full+单累计，另空目录纯WIP恢复，再独立真实旧authority保全audit；不能借活动objects/alternates/hardlinks/退休增量补数据，不把raw LFS核称actual checkout。
5. 达32MiB保留完整tar、16MiB分片，按完成manifest锁逐片/整包/成员远端回验；只有实际manifest返回ID才作未来逻辑base，非part001。全部通过后再更新默认和正式回执。
6. 只有限保留必要候选源、锁和报告；不宽捕整个prep/audit目录、测试`.git`、再生分片等大fixture。

## 新增审计证据（全部在audit目录）

- `v2-locked-inputs-verified.json`：36项实测锁。
- `v2-actual-diff-verified.patch`：实际重建的v2差异。
- `v2_independent_narrow_checks.py`：独立10例及最新scope窄合检查代码。
- `v2-independent-narrow-results.json`、`v2-independent-narrow.log`：机器结果与原始输出。
- `v2-independent-narrow/`：小合成副本、分案例stdout/stderr和小tar；不是生产恢复结果或备份scope。
- `AUDIT-v2.json`、`REPORT-v2-SHA256SUMS.json`：机器结论和紧凑证据锁。

未改repo、prep、真实`[historical staging path omitted]`、默认或旧审计，未删除/改权限/提交/上传/spawn。
