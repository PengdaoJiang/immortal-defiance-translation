# 第十九独立备份：最小技术候选，待 root 独立窄核

## 已得结果（不是第十九真实备份完成）

- 只写新 `nineteenth-backup-prep/`。没有改正式 repo、旧候选或 `[historical staging path omitted]` 现行工具；没有正式提交、建真实包、恢复真实包、上传、删除、改共享、唤醒本机或另派助手。
- 只读固定 HEAD `2ed2fe9c4c0dcf152d56b14e70e365c4804e1db1`，tree `66ca594dbcf725b1192ddadad454cb4838b13276`；1520 draft 路径，按钉住 source-unit 索引汇总 89080 源段，10 M5 produced，M5 未完成，14 包 M6 全 not-started。未重复全部正文/文学核读。
- `synthetic-tests-20261031-1353/REPORT.json`：沿第十八已审机制的有限合成套件 **36/36**（15 transport、21 Git/保全/部署），全部夹具在本新目录。恰 32MiB 和超过 32MiB 均实际按 16MiB 分片、在无原整包的模拟下载目录重组；错锁/错序/缺片/坏片/覆盖/错误逻辑 ID 均拒绝。
- `CHECK-bindings-and-scope-20261031-1354.json`：九输入实际 manifest 的顺序 lineage、`parent_archives` 全关键字段、十八 completed-manifest 锁与完整 tar 语义、实际文件长度均通过。完整 tar/SHA、数据 member 原字节和远端 raw 沿 root 已完成核验；本次不重做全部正文和原 full/LFS hash。metadata-only 旧版本计划：9011 member 实例、8953 路径、58 个额外 prior 目标、0 碰撞、54 条继承 Git refs。它不替代真实新包生成后的独立旧字节保全审计。
- 当前真实 snapshot 的逐字参考副本为 `snapshot_m5_wip_workspace_nineteenth_candidate.py`，31664 B / `fef9193cb75156edafc651ba81ade83db309ea2b3ba8f89bb40297ee6569f96f`，**未部署**。8030 个当前 selection 路径及全部精确 recovery roots 完整，包括 1516–23、1524–31、1532–39。此数只是该次只读观察，不是未来捕获边界。

## 最小差分与输入

四运行源仅从已审第十八源替换 `eighteenth→nineteenth`（含首字母大写）及 description `three→eight`；日期仍 20261031。算法、函数 AST、history loop、thin-pack construction 均未改。transport helper（9520 B / `8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332`）与 preservation auditor 逐字继承。test 只切本轮路径与第十八比较源；旧十六 ID 用原固定字面值，实得精确 guard 错误，不靠已存在输出伪通过。见 `SOURCE-PROVENANCE.json`、`SOURCE-DELTA-CHECK.json`、逐文件 `*.diff`、`DIFF-vs-eighteenth.patch`。

`inputs-eighteenth-plus-eight.json`（SHA `d6a2e25fe624e8a8571235c8bbb4d73d6bd5e5d5c5e3ee7639a6eaf7e47cc5d3`）固定顺序：

1. 完整十八 tar `immortal-defiance-wip-consolidated-eighteenth-da95f545-20261031-085800.tar.gz`，39032445 B / `15d096265b385a8380b248de9f4b7530beb0e5bd4074b3b5dca83f8044c115e6`。Drive `private-drive-4f45a2011ef84f5d2e` 是 **logical completed manifest**，不是 part。其相邻 `.complete.transport.json` 1906 B / `9eaf87edff27e554d184b215a2c7fddaf20c9db9c53759772d5c813df8bb1da7`。
2. 依次为 1052、1111、1123、1149、1238、1303、1331、1349 八个 `immortal-defiance-wip-delta-20261031-*.tar.gz`；精确 bytes/SHA/Drive IDs 见配置，不用退休十七链、旧21链、十八 cumulative 或八个小 Git 增量作为新 build/restore 输入。

第八回执 `RESTORE-increment-2ed2fe9c-20261031-1349.md`：1673 B / `8ec0f94f3308b53ad6c7c490ae719e823fed4838b6d86a5dc64b34636e030ad0`，root 已核 Drive `1t8E9XGFophCdmG44c70sgtlKWLhYyhCU`。当前恰达八增量上限；**不要运行 snapshot 去造第九小增量**，其八 parent guard 应拒绝。当前 scope 检查仅导入 actual snapshot 并列 selection，不生成 WIP。

## Root 唯一真实执行命令（本候选未执行）

先独立窄核并按 `ROOT-ALLOWLIST.json` 的准确列表，把必要紧凑证据追加到**当时最新 actual** snapshot 的 `RECOVERY_FILES`；该清单不含整棵 prep 或 fixtures。七个必要工具源由 consolidation 原有 `BACKUP_SOURCE_NAMES` 精确保留，不再重复列为 recovery-evidence。保留全部最新 roots，再钉完整 snapshot SHA。**不要把本参考副本部署覆盖 actual snapshot**。root 可再追加独立 audit 的准确文件，然后重新取 SHA。

用唯一未使用 stamp；不可 `python -O`，不可并发同 stamp。下列 target 是本次已核固定边界；consolidation 首尾仍要求 HEAD==TARGET。若正式 HEAD 前移，停旧命令，由 root 明确新边界和对应统计，不能静默放宽。未提交 P/C/A 可以继续，WIP 是逐文件稳定读取区间，不是全局原子瞬间；如有漏读、消失或捕获后变化，记录并按必要性换新唯一 stamp 重捕。失败残留保留，不覆盖。

```sh
export PYTHONDONTWRITEBYTECODE=1
W=[historical staging path omitted]
P="$W/nineteenth-backup-prep"
B="$W/backups"
TARGET=2ed2fe9c4c0dcf152d56b14e70e365c4804e1db1
TREE=66ca594dbcf725b1192ddadad454cb4838b13276
INPUTS="$P/inputs-eighteenth-plus-eight.json"
: "${STAMP:?root-chosen NEW YYYYMMDD-HHMMSS}"
: "${SNAPSHOT_SHA256:?root-frozen actual current /tmp snapshot SHA AFTER reviewed exact allowlist additions}"
test "$(git -C "$W/immortal-defiance-translation" rev-parse HEAD)" = "$TARGET"
test "$(git -C "$W/immortal-defiance-translation" rev-parse "$TARGET^{tree}")" = "$TREE"
test "$(sha256sum [historical staging path omitted] | cut -d' ' -f1)" = "$SNAPSHOT_SHA256"

python "$P/build_m5_cumulative_nineteenth_20261031.py" \
  --output-dir "$B" --stamp "$STAMP" --target "$TARGET" --tree "$TREE"
python "$P/consolidate_m5_wip_nineteenth_20261031.py" \
  --inputs-json "$INPUTS" --output-dir "$B" --stamp "$STAMP" \
  --target "$TARGET" --tree "$TREE" --snapshot-sha256 "$SNAPSHOT_SHA256"

CUM="$B/immortal-defiance-cumulative-e237f01b-nineteenth-$STAMP.bundle"
SUM="$B/WIP-consolidation-nineteenth-summary-$STAMP.json"
WIP="$B/immortal-defiance-wip-consolidated-nineteenth-${TARGET:0:8}-$STAMP.tar.gz"
GIT_RESTORE="$W/independent-nineteenth-$STAMP.git" # must not exist
WIP_RESTORE="$W/independent-nineteenth-wip-$STAMP" # must not exist
python "$P/verify-cumulative-nineteenth-20261031.py" \
  --target "$TARGET" --tree "$TREE" --drafts 1520 --paragraphs 89080 --produced 10 \
  --increment "$CUM" --dest "$GIT_RESTORE" --report "$B/VERIFY-cumulative-nineteenth-$STAMP.json"
python "$P/verify_consolidated_wip_nineteenth_20261031.py" \
  --summary "$SUM" --dest "$WIP_RESTORE" --git-dir "$GIT_RESTORE" \
  --report "$B/VERIFY-wip-consolidated-nineteenth-$STAMP.json"
python "$P/audit_wip_input_preservation.py" \
  --summary "$SUM" --inputs-json "$INPUTS" \
  --report "$B/AUDIT-wip-old-byte-preservation-nineteenth-$STAMP.json"

python "$P/archive_transport.py" prepare --archive "$WIP" --manifest "$WIP.transport.json"
TRANSPORT_MANIFEST_SHA256=$(sha256sum "$WIP.transport.json" | cut -d' ' -f1)
python "$P/archive_transport.py" verify \
  --manifest "$WIP.transport.json" --manifest-sha256 "$TRANSPORT_MANIFEST_SHA256"
```

新 cumulative 只做 TARGET minus original `e237f01bb8ce60911514b29dbae5487f9e495177`。独立 Git verifier 只导入 original full 与这个 single new cumulative 到新空 bare；不借活动 repo objects、alternates、hardlinks、十八累计或小 Git 增量。原 full/LFS 地址与锁逐字继承；raw LFS 核不冒实际 checkout。WIP verifier 只读本轮新 standalone 与同一成功的新 independent bare，不读旧九包补件；分离 preservation audit 才用九个旧权威输入核每个旧 member 的每个 byte version。旧版本和 Git 历史原承诺不变。

若 WIP 或 cumulative `>=33554432` B（恰32MiB也算），**保完整原档案 + 16MiB有序分片 + logical manifest**；不删减内容，也不以任何 part 代 tar/bundle。cumulative 达阈值时，对 `$CUM` 另套同一 prepare/verify。实际上传由 root 执行；中断先查成功状态再重试。逐片 remote raw bytes 核验后，用真实 `transport_files[].drive_id` 另存 completed manifest，锁其 bytes/SHA、上传并 raw 核其真实返回 ID。manifest ID 不等于 part ID。

在只有下载 parts/manifest、没有原整包的新独立目录，先调用原工具 `assemble --manifest COMPLETED_MANIFEST --manifest-sha256 LOCK --output NEW_WHOLE_ARCHIVE`；只有整包 bytes/SHA 成功后才交原 tar/bundle verifier。远端纯恢复须指向重组后的完整档案并再做独立恢复，不让 local 原整包掩盖问题。全部真实层完成并留准确回执后，root 才能切新默认；本候选不提前切默认，不称 M5 完成，不启动 M6/M7。

## 有限重跑

```sh
PYTHONDONTWRITEBYTECODE=1 python \
  [historical staging path omitted] \
  --dest [historical staging path omitted]
```

仅新建本 prep 下不存在的夹具目录；不删旧夹具。`check_bindings_and_scope.py --report ABSOLUTE_NEW_REPORT_IN_THIS_PREP` 是上述有界 metadata 检查的复跑入口，要求当前固定 HEAD 与尚未变更的本次 scope 参考。准备/合成结果不能替代 root 的真实建包、full+single独立恢复、standaloneWIP恢复、oldinputaudit、远端 raw 逐片/重组核验与回执。
