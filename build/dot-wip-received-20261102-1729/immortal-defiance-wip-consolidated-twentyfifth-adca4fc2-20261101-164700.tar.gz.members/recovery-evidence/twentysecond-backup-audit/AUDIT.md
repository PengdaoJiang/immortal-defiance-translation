# 第22备份候选独立技术审计

**PASS：可交 root 按固定边界执行；不代表第22实包、独立恢复或远端恢复已经完成。**

审计者 `/root/audit_twentysecond_backup`，2026-11-01 UTC。只对候选 `twentysecond-backup-prep` 和现有输入作只读核验；未调用真实 cumulative/consolidation builder，未恢复生产包、上传、切默认、提交或修改正式源文件。候选总锁 `SHA256SUMS.json` 为 `caa568a750fff87bb9f664ad3f73386ac5e2eb8bab162cfc64d0dbcb8243ff31`，其中19个文件的长度和 SHA 全部相符。

## 已完成的独立核验

- 实际 twentyfirst standalone + 2003/2022/0444/0527/0619 五个 delta：六个 whole 文件长度/hash、每个 tar 的所有 regular payload member 长度/hash、manifest成员集合与有序实际父链全部核验；未抽取旧包到磁盘。共11193 member实例、11169路径、11193不同path/hash版本，24个额外 prior 目的地，无碰撞。
- base逻辑completed manifest为2170 B / `0ca5ca20…ffff502`，whole为53369632 B / `bb260a30…840be4`；逻辑 ID 与各 part ID 分离。0619的父路径仅使用精确绝对地址或相对于真实repo的精确拼法，身份字段未放宽。
- 108条继承历史Git引用均按原commit/path实际读回，核blob OID、长度、SHA、目标祖先关系。此处从现repo读回仅是候选可用性预检，**不是空bare隔离恢复证明**；真实恢复脚本只使用原始full与一个新cumulative，且逐条按历史commit读取WIP外部引用。
- 原始full `1098196619 B / 50f060b2…240fe` 和历史LFS archive `13348771 B / 22d12730…d837b` whole hash实核；LFS内3个对象总362913008 B逐字节重hash。未执行生产基线恢复或LFS checkout。
- 正式边界精确 `92057f2b8f8f9c5d2d6e6d1212ef0b8cd0646aff`，tree `a47aeb3fd202aaff674a0b81b8a0f22334d23700`；从该commit列得1613草稿、固定source-unit索引合计94399段、11/14 produced，所有M6为not-started。TR-V10 receipt `RCP-20261101-0001`在该commit内。后续未提交稿不进入这些正式数量。
- 当前snapshot保留old21与新reference的所有旧root/file和全部函数AST。1619例外仅限单一旧不存在sibling地址→repo内真实目录；核C.md、无symlink、旧六输入无该key成员。两个独立负例（错误1619映射、其他key映射）均被拒绝，没有通用放宽。
- root随后确认的1618-A实际repo目录以**新独立key**加入，旧sibling key保留；两份真实A文件可见。终端一致性检查：56085 B / `5cb86fa72b9c3a7b2c8e7e15fbde9f827b2066faeed1f2531ceec64e421d66c8`，9843 selected paths。数量是有界观察，不是未来cap或全局原子快照。root新增精确审计证据后必须重新冻结SHA，此观察值不能充当未来执行锁。
- maker未改函数在本独立scratch重跑39小payload案例，另4个真实32MiB边界的metadata案例，全部PASS。payload只在测试模块内临时按32KiB/16KiB缩放；**没有实际32MiB大payload验证**。生产helper始终32MiB阈值（含等于）、16MiB有序parts。独立wrapper调用原测试函数，是因maker CLI只允许fixture写其prep目录；该CLI被拒绝后没有改它的限制。
- 审阅生产逻辑：原始full+单一cumulative进入新空bare，禁alternates/hardlinks/remote/shallow并fsck；纯WIP恢复只读新tar+成功新bare；另独立旧输入审计抓漏版本，不充当恢复fallback。transport先逐part/whole重组hash再恢复；真实remote raw下载、size/hash/byte compare、completed逻辑manifest raw核和remote-only恢复必须由root完成才能切默认。

## 实际尚待 root 执行

1. 复核本目录 `ROOT-ALLOWLIST.json` 的8个精确紧凑文件及prep的13个精确文件；只追加到**当时实际**snapshot，不扫描整个prep/audit/fixture/cache树；重冻snapshot SHA，保持选定HEAD。
2. 用全新stamp按prep README执行新cumulative、standalone WIP、原full+单一cumulative新空bare恢复、纯新WIP恢复、独立所有旧byte版本审计及transport准备。
3. root上传私有既有Drive目录；对每个实际返回binary和completed manifest作raw核验，再从远端下载独立目录按manifest重组whole并恢复。结果不明先查再重试。
4. 全部通过、准确最终receipt后才改默认。保留所有旧archive与失败残留；不得删历史来满足体积。

候选代码层面无真实阻塞；上述是未运行的生产门槛，不是声称已完成。Denied/待查不确定上传结果：均无（本审计未上传）。5.4GiB剩余空间只作当次观察，不授权清理；root实跑前仍应检查磁盘。

## 可执行入口

```sh
export PYTHONDONTWRITEBYTECODE=1
W=[historical staging path omitted]
P="$W/twentysecond-backup-prep"
export TARGET=92057f2b8f8f9c5d2d6e6d1212ef0b8cd0646aff
export TREE=a47aeb3fd202aaff674a0b81b8a0f22334d23700
export DRAFTS=1613 PARAGRAPHS=94399 PRODUCED=11
: "${STAMP:?root chooses NEW YYYYMMDD-HHMMSS}"
: "${SNAPSHOT_SHA256:?root freezes current tool AFTER exact evidence additions}"
test "$(git -C "$W/immortal-defiance-translation" rev-parse HEAD)" = "$TARGET"
test "$(sha256sum [historical staging path omitted] | cut -d' ' -f1)" = "$SNAPSHOT_SHA256"
python "$P/check_bindings_and_scope.py" --report "$P/CHECK-root-execution-$STAMP.json" \
  --target "$TARGET" --tree "$TREE" --drafts "$DRAFTS" --paragraphs "$PARAGRAPHS" --produced "$PRODUCED"
# Continue the exact build/restore/transport commands in the locked prep README;
# retain this new check report only by a further reviewed exact-file addition.
```

## 操作边界与残留披露

主审计入口已禁pyc，所有真实证据/fixture写本新scratch；但一次临时scope差异查询遗漏该标志，意外生成/更新两项解释器缓存：`twentysecond-backup-prep/__pycache__/snapshot_m5_wip_workspace_twentysecond_candidate.cpython-312.pyc` 和 `[historical staging path omitted]`，已立即告知root，未清理、未纳入retention。源文件、候选锁与正式repo未修改。另保留CLI目的地拒绝日志、当前scope检查曾误猜A.md文件名的失败日志；实际文件名核实后最终脚本改为两份准确A文件并通过。没有把失败、预检或小fixture称作真实第22恢复完成。
