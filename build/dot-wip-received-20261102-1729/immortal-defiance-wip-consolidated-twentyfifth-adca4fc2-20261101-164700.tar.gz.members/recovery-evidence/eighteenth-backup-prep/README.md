# 第十八独立备份：待 root 独立窄核的最小候选

## 已得结果（不是第十八真实备份完成）

- 仅写此新目录；没有改正式 repo、旧候选或 `[historical staging path omitted]` 现行工具，没有正式 Git 提交/refs 写入、分配收据、上传、删备份、改权限、唤醒本机或另派助手。
- 固定正式提交 `da95f545867045a95d8943232bf1be692e039ea6`，tree `c2d846b2b20efa826e7d81c7a54c7334981c1e35`；root 给定统计 1477 draft / 86439 source paragraphs、10 produced，M5 未完成、M6 全 not-started。只读再核 HEAD/tree、1477 路径与 10 produced/M6 状态；未重做已完成的全部正文核读。
- `synthetic-tests-20261031-0847/REPORT.json`：沿已审原机制 36 项全过（15 transport、21 Git/保全/部署）；仅在本目录内创建 synthetic bare/对象/refs 和模拟档案，未运行真实 full baseline/LFS 或第十八建包/恢复。
- `CHECK-current-snapshot-20261031-0848.json`：现行 snapshot 实际 `--check-only` 成功，7397 scope files、69 would-write members，after-capture changes 0、new-after-inventory 0；没有输出 WIP tar。这是该次只读观察边界，不是以后捕获结果保证。
- `CHECK-bindings-and-scope-20261031-0848.json`：四输入实际 manifest 的顺序 lineage、完整逻辑 transport manifest 锁、各 tar 字节长度与当前精确 roots 通过。metadata-only 旧版本规划为 8184 旧 member 实例、8163 唯一路径、21 个额外 prior 目标、0 碰撞、36 条继承 Git refs。没有以此代替最终全字节旧包保全审计；旧 tar 全 SHA/原字节沿用 root 已完成核验，避免重复全部 member 核读。

## 窄差异与现行 scope

- 四个运行源从已审 `seventeenth-backup-prep` 复制，只改 `seventeenth→eighteenth`、对应文件日期 `20261030→20261031`，以及 WIP description 的 four→three successor deltas；算法、函数 AST、history 保全 loop、thin-pack construction 均不变。
- `archive_transport.py`（9520 B / `8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332`）和 `audit_wip_input_preservation.py` 为已审源逐字副本。
- `snapshot_m5_wip_workspace_eighteenth_candidate.py` 只是准备时真正现行 `[historical staging path omitted]` 的**逐字基线副本**：25785 B / `95aac7ffb368bcf7ef70e04f4c1ceb86b8dff962ee64f6aae4d26a628cd672ab`；已保 `[historical staging path omitted]`、全部当前 V10、V09 A/C 及其余精确 scope。没有拿十七旧 snapshot 覆盖回退，没有部署这个副本。运行 consolidation 仍导入并锁定 root 执行时的真正现行 `[historical staging path omitted]` 工具。
- `test_candidates.py` 只换本轮候选路径，静态对照改为已审十七源；“拒旧十六 tar ID”的测试从 `module.NEW_BASE_ID` 改为原字面 ID `private-drive-d04869628d218070c2`，因为现行 default 已是有效十七 manifest ID。报告实得精确旧 ID guard 错误，不靠同名输出已存在制造伪通过。
- `DIFF-vs-seventeenth.patch` 及各 `*.diff` 可逐行审；`SOURCE-PROVENANCE.json` 记各原源与候选 hash；`SHA256SUMS.json` 只锁 compact 源/配置/证据，不枚举大 synthetic fixtures。
- root 独立窄核后，才将本轮必要源/配置/审计证据的**准确文件列表**加入当时最新现行 snapshot 的 `RECOVERY_FILES`，并重新钉其 SHA。不要 blind-add 本目录、递归镜像 fixtures，或整文件覆盖当前 scope。原 builder 有限 `BACKUP_SOURCE_NAMES` 已保本轮七个必要工具源，不会扫描整个准备目录。

## 实际输入配置

`inputs-seventeenth-plus-three.json` SHA256：`ec219e78f8a3f123885855bd0dcdeddaf65643208f6cb8b7e317fc91fd805270`。顺序固定：

1. verified17 **完整原 tar.gz**：34427504 B / `2bf584822f09bacc354f796d5352595164191eaa7508ae9d3c8e9643ec8ca0c3`；其 `drive_id=private-drive-a8741903ea787faf0f` 是逻辑 completed transport manifest ID，**不是 part ID**。
2. 0647：529605 B / `b04f7db9c544e597c81b8df7949ae55446da43bd5dbdc011c66faa4851373b69` / Drive `private-drive-478b7d7d325277d6f0`。
3. 0700：363660 B / `caa5e8a5b931d4c6eca3e5dd60b9eecfa070c7caf6b2b24d1c65220c1285cf14` / Drive `private-drive-99041807fe127cbb9d`。
4. 0834：2991501 B / `d08b1a489d87708adb81e5ad9a13912284ff2d6cd1c88d51a59d1985ed31d3d6` / Drive `private-drive-322197e65b2f128d4f`。

17 的 complete transport manifest 是 `backups/immortal-defiance-wip-consolidated-seventeenth-320106df-20261031-053600.tar.gz.complete.transport.json`，1909 B / `738903ff25c6c89ebca30926e676b498ceab9673de00720ba0307115fe5feeb4`。配置第一行仍指本地完整 tar，locator-kind 为 `archive-transport-manifest-v1`。没有退休十六 tar、旧21链、十七 cumulative 或小 Git 增量作为本轮 build/restore 输入。

## root 唯一真实执行命令（本候选未执行）

先通过独立窄核，更新必要精确 allowlist 并核新 snapshot SHA；root 选择唯一未使用 `YYYYMMDD-HHMMSS` STAMP。不可 `python -O`。当前 consolidation 首尾仍要求 `HEAD==TARGET`：可继续未提交正文工作；若正式 HEAD 已前移须停该命令，由 root 明确解决边界，不能静默放宽、混称新提交属 da95。正式 Git 内容固定到 TARGET；活跃 WIP 是实际逐文件捕获时段，非同一全局原子时刻，变化必须如实记录，必要时在新唯一 stamp 重捕，不覆盖失败部分产物。

```sh
export PYTHONDONTWRITEBYTECODE=1
W=[historical staging path omitted]
P="$W/eighteenth-backup-prep"
B="$W/backups"
TARGET=da95f545867045a95d8943232bf1be692e039ea6
TREE=c2d846b2b20efa826e7d81c7a54c7334981c1e35
INPUTS="$P/inputs-seventeenth-plus-three.json"
: "${STAMP:?root-chosen NEW YYYYMMDD-HHMMSS}"
: "${SNAPSHOT_SHA256:?root-frozen actual current /tmp snapshot SHA AFTER reviewed exact allowlist additions}"

python "$P/build_m5_cumulative_eighteenth_20261031.py" \
  --output-dir "$B" --stamp "$STAMP" --target "$TARGET" --tree "$TREE"
python "$P/consolidate_m5_wip_eighteenth_20261031.py" \
  --inputs-json "$INPUTS" --output-dir "$B" --stamp "$STAMP" \
  --target "$TARGET" --tree "$TREE" --snapshot-sha256 "$SNAPSHOT_SHA256"

CUM="$B/immortal-defiance-cumulative-e237f01b-eighteenth-$STAMP.bundle"
SUM="$B/WIP-consolidation-eighteenth-summary-$STAMP.json"
WIP="$B/immortal-defiance-wip-consolidated-eighteenth-${TARGET:0:8}-$STAMP.tar.gz"
GIT_RESTORE="$W/independent-eighteenth-$STAMP.git" # must not exist
WIP_RESTORE="$W/independent-eighteenth-wip-$STAMP" # must not exist

python "$P/verify-cumulative-eighteenth-20261031.py" \
  --target "$TARGET" --tree "$TREE" --drafts 1477 --paragraphs 86439 --produced 10 \
  --increment "$CUM" --dest "$GIT_RESTORE" --report "$B/VERIFY-cumulative-eighteenth-$STAMP.json"
python "$P/verify_consolidated_wip_eighteenth_20261031.py" \
  --summary "$SUM" --dest "$WIP_RESTORE" --git-dir "$GIT_RESTORE" \
  --report "$B/VERIFY-wip-consolidated-eighteenth-$STAMP.json"
python "$P/audit_wip_input_preservation.py" \
  --summary "$SUM" --inputs-json "$INPUTS" \
  --report "$B/AUDIT-wip-old-byte-preservation-eighteenth-$STAMP.json"

python "$P/archive_transport.py" prepare \
  --archive "$WIP" --manifest "$WIP.transport.json"
# Root records the resulting manifest SHA, then verifies it explicitly:
python "$P/archive_transport.py" verify \
  --manifest "$WIP.transport.json" --manifest-sha256 "$TRANSPORT_MANIFEST_SHA256"
```

新 cumulative 只做 `TARGET minus e237f01bb8ce60911514b29dbae5487f9e495177`。Git verifier 仅导入 original full bundle 与这个新 cumulative 到新空 bare，核 tree/正文/历史/LFS/fsck；不从活动仓 objects、alternates、hardlinks、十七累计或小增量补件。原 full/LFS 地址/锁沿已审机制，raw LFS 核不冒实际 checkout。WIP verifier 只读本轮新 WIP 与新独立 bare；旧四包只能由分离 preservation audit 做独立对照，不补新包缺件。所有旧 member 历史版本仍由原 history loop 保留。

完整 WIP 若 `>=33554432` B，**保留完整原 tar + 16MiB 有序分片 + 逻辑 manifest**，恰32MiB也分片，绝不裁内容。若 cumulative 也达阈值，套同一字节 transport 机制，恢复前拼回完整 bundle，再交原 verifier；其 baseline 不变。只有 root 实际上传/逐片 raw 回验；填完真实 `transport_files[].drive_id` 后另存 completed manifest、重新钉 bytes/SHA、上传并 raw 回验其实际返回 ID。manifest ID 不等于任一 part ID。只有重组整包 bytes/SHA 验过才可将它当一个 tar/bundle；part 不能单独解压。未来新 WIP base 绑定完整 tar SHA 与逻辑 completed manifest ID，沿现行 adjacent-helper 锁，不能只更新ID却漏 transport 语义。

## 复跑候选测试

```sh
PYTHONDONTWRITEBYTECODE=1 python \
  [historical staging path omitted] \
  --dest [historical staging path omitted]
```

只接受新的不存在本目录子目录；不删既有夹具，不触正式 repo，不扩大 scope。36项已通过仅证明候选静态/合成机制；真实第十八 full+single-cumulative 独立恢复、WIP全展开/回读、旧字节保全、分片重组、远端raw回验及回执仍待唯一root执行。
