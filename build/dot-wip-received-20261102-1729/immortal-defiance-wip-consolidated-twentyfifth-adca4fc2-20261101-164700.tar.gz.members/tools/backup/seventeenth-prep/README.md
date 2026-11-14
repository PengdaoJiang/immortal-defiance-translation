# 第十七备份：候选机械准备（未执行真实捕获）

## 状态与边界

- 唯一正式仓：`.`；唯一正式 writer/commit/upload 为 root。本目录只是可审候选，不写正式仓，不捕其当前 HEAD，不提交/上传，不改现行默认，不删文件或改现行权限。
- 已读 software-engineering skill 与正式 repo `AGENTS.md`。不施工正文，不做效率研究，不 spawn，不唤醒旧助手；旧 shared 只读。
- 当前输入配置 `inputs-sixteenth-plus-four.json` 锁定十六独立 WIP + 2024、2047、2105、2143 四后继的绝对本地地址、Drive ID、bytes、SHA。配置不钉未来正式边界。以后新增包必须 root **逐项显式追加**，不可用目录发现代替；中间漏包会被原有 lineage 检查拒绝，但不可借此假称末尾未列包已包含。
- **此处没有生成/恢复/上传真实第十七。** 所有通过项只限脚本静态及合成验证。原 full baseline/LFS、新真实单累计、新真实 WIP/parts 的独立恢复及远端 raw 回验仍待 root。

## 文件与窄差异

1. `build_m5_cumulative_seventeenth_20261030.py`：沿用原 thin pack（精确 TARGET 减原 e237 full baseline）算法，只改轮名、显式输出目录/唯一 stamp 参数。
2. `consolidate_m5_wip_seventeenth_20261030.py`：沿用十六逐包/逐 member 全核、`history` 多版本保全、原 `selection/readstable/capture`，配置改显式输入清单和输出/stamp；仍导入 root 执行时现行 `[historical staging path omitted]`，且要求 root 先钉其 SHA。只增有限七个候选工具源地址，不扩大目录扫描。
3. 必要 Git 引用最小修复：收集各输入的 `necessary_git_inputs`，依 `(commit_oid,path)` 继承并实读 byte/hash/OID、验证该 commit 为新 TARGET 祖先；同时保留原18项新 TARGET 依赖。新纯恢复 verifier 按每项 `commit_oid:path` 而非一律 `TARGET:path` 读取。
4. `verify-cumulative-seventeenth-20261030.py`：内容/历史/LFS/fsck 核保持；新空 bare 和报告位置改为必填 workspace 路径，拒绝正式仓内路径，**不再默认 /tmp**。不冒 LFS checkout。
5. `verify_consolidated_wip_seventeenth_20261030.py`：完整 tar 全成员实际展开、落地重读、无链接和 Git 依赖核保留；纯恢复不读旧 WIP 包。旧包对照另拆 `audit_wip_input_preservation.py`：以 root 单独冻结的权威输入配置及其实际旧 tar 为独立对照，核每个旧 path/hash/bytes 在新 tar 原路径或 `prior-wip` 确实存在，绝不从旧包补出缺内容；不以 builder 自产 inventory 自证。两项都必须 root 实做。
6. `archive_transport.py`：只运输字节，不解 tar、不上传。`size < 33554432` 可单文件；**恰32MiB也分片**。`>=33554432` 保留完整原 tar.gz，另生 `原名.part001...`、每片16MiB（末片不足16MiB）；小 manifest 记全包/每片 bytes+SHA、严格顺序。assemble 仅按清单拼接，整包再次核准后才可解压。缺片/篡改/重复/乱序均拒绝；单片不可当 tar。
7. `snapshot_m5_wip_workspace_seventeenth_candidate.py`：现行 capture 的 opt-in 小兼容候选。仅新增一个准确同目录 helper 的 `RECOVERY_FILES` 项，并在 `main()` 加 `--base-transport-manifest PATH SHA256`、显式 locator-kind 与完整逻辑档案字段；旧三个底座常量原样保留，所有源过滤/稳定读/选取函数 AST 不变。此副本包含准备时的 RECOVERY_DIRS；若 root 之后新增 recovery root，**只将本 diff 的 main 改动及单个 helper allowlist 项合入当时最新现行脚本，不可整文件覆盖掉新增 scope**。运行时按自身 `__file__` 的同目录读取 `archive_transport.py` 并核固定 SHA 后执行，不依赖 prep 绝对路径、cwd、PYTHONPATH 或模块缓存；root须按下节明确同置部署并核锁。

完整差异：`DIFF-core-vs-sixteenth.patch`、`DIFF-new-tools.patch`。其中capture的原侧使用v1当时观察且已锁的现行源（SHA256 `ef13d6b4f2fbf50aba0043650001d0d7b588f7ff4316a210bb6e241398dcaf64`），不能把它当作之后最新scope的整文件替换。v2采用应审 `DIFF-v2-vs-v1.patch` 的main与单helper项窄变化。逐源 bytes/SHA：`SHA256SUMS.json`。不携带整旧候选目录或新管理系统。

### 十六 Git 引用风险的准确措辞

旧 verifier `backups/verify_consolidated_wip_sixteenth_20261030.py:28–29` 虽遍历各行，读取固定 `TARGET:path`；旧 builder `:104–106` 只创建当轮18项 TARGET refs。实际十六 manifest 的 `formal_base=e060f7d6f78d507c8024215c2a9bb17a7552258a`，**18/18 行 commit_oid 全等于 formal_base**。因此是下一轮继承时的潜在不足，不是已实证十六漏/错依赖或损坏。`sixteenth-gitrefs-evidence.json` 留有字段计数和原源 SHA。

## 已做合成验证

v1原27项报告：`v1/synthetic-tests-20261030-2213/REPORT.json`。v2最新完整报告：`synthetic-tests-v2-20261030-2232/REPORT.json`：原15+12项全部重跑通过，另9项窄补测通过，共36项。

- 15 个 transport 项：8193 B 小包、恰32MiB、33MiB+17B；16MiB片长/顺序；在不含原整包的模拟下载目录精确复原；manifest 锁错、缺清单项/缺实际片、乱序、重复项/索引/远端ID、篡改片/全包SHA、安全路径、拒绝覆盖均实际拒绝。
- 12 个 Git/保全/lineage 项：仅本目录新建 synthetic bare；同路径在旧 commit/TARGET 为不同字节；旧路径在 TARGET 被删；继承旧 refs 且新读法都通过。精确执行候选输入/保全 loop，独立权威旧包核5个旧 member/2个同路径旧版本；故意制造新包与自产清单都自洽的漏旧版本，外部审计仍拒绝。
- 完整纯 WIP verifier 对旧包路径全部不可用的合成 standalone 实跑通过（旧包读取=0）。mock Git+空 selection 的合成 capture 验证逻辑 manifest ID 作 base、全 tar SHA 不变，拒绝 part ID、旧十六 tar ID、缺远端ID和 manifest 锁错；模拟 root 更新新 base 默认 ID 后仍通过。
- AST 对比：builder 的 `now/sha/git/safe/snapstat/readstable/capture/selection`、cumulative 建包/核包工具旧函数、capture 的 `allowed_source/sha/now/signature/stable_read/git/selected_files` 全未变；原 history 保全 loop 与 thin-pack 核 AST 原样。
- 初次 `synthetic-tests-20261030-2210` 在**测试夹具**把不同输入命名到同一 archive 分钟时触发原保全代码的重复目标 fail-closed；修正夹具的唯一分钟名后2211、2212、2213通过。没有改保全算法或删除失败夹具。后续真实输入若同分钟旧版本目标冲突，也会失败而非吞内容，需 root 另行窄处理，不能绕过 assert。

可重跑（换新且不存在的本目录子目录；不删旧测试目录）：

```sh
python [historical staging path omitted] \
  --dest [historical staging path omitted]
```

## root 未来真实执行模板（这里未执行）

**先由 root 明确固定 TARGET、TREE、DRAFTS、PARAGRAPHS、PRODUCED、STAMP、SNAPSHOT_SHA256 和完整 INPUTS；不得把此刻 HEAD 自动当第十七边界。** stamp 为 `YYYYMMDD-HHMMSS`。作者只受现有逐文件短捕获边界影响，不为长验证停工。

```sh
W=[historical staging path omitted]
P="$W/seventeenth-backup-prep"
B="$W/backups"
INPUTS="$P/inputs-sixteenth-plus-four.json" # 如有后继，先复制并显式追加到新冻结配置
: "${TARGET:?root-fixed 40-hex target}"
: "${TREE:?root-fixed 40-hex tree}"
: "${STAMP:?root-chosen unique YYYYMMDD-HHMMSS}"
: "${SNAPSHOT_SHA256:?exact current capture-tool SHA256 frozen by root}"
: "${DRAFTS:?root-fixed count}"; : "${PARAGRAPHS:?root-fixed count}"; : "${PRODUCED:?root-fixed count}"

python "$P/build_m5_cumulative_seventeenth_20261030.py" \
  --output-dir "$B" --stamp "$STAMP" --target "$TARGET" --tree "$TREE"
python "$P/consolidate_m5_wip_seventeenth_20261030.py" \
  --inputs-json "$INPUTS" --output-dir "$B" --stamp "$STAMP" \
  --target "$TARGET" --tree "$TREE" --snapshot-sha256 "$SNAPSHOT_SHA256"

CUM="$B/immortal-defiance-cumulative-e237f01b-seventeenth-$STAMP.bundle"
SUM="$B/WIP-consolidation-seventeenth-summary-$STAMP.json"
WIP="$B/immortal-defiance-wip-consolidated-seventeenth-${TARGET:0:8}-$STAMP.tar.gz"
GIT_RESTORE="$W/independent-seventeenth-$STAMP.git" # 必须不存在；只导入原 full + CUM
WIP_RESTORE="$W/independent-seventeenth-wip-$STAMP" # 必须不存在

python "$P/verify-cumulative-seventeenth-20261030.py" \
  --target "$TARGET" --tree "$TREE" --drafts "$DRAFTS" --paragraphs "$PARAGRAPHS" --produced "$PRODUCED" \
  --increment "$CUM" --dest "$GIT_RESTORE" --report "$B/VERIFY-cumulative-seventeenth-$STAMP.json"
python "$P/verify_consolidated_wip_seventeenth_20261030.py" \
  --summary "$SUM" --dest "$WIP_RESTORE" --git-dir "$GIT_RESTORE" \
  --report "$B/VERIFY-wip-consolidated-seventeenth-$STAMP.json"
# 分离的旧权威输入对照；不是恢复输入或修补步骤
python "$P/audit_wip_input_preservation.py" --summary "$SUM" --inputs-json "$INPUTS" \
  --report "$B/AUDIT-wip-old-byte-preservation-seventeenth-$STAMP.json"

python "$P/archive_transport.py" prepare --archive "$WIP" --manifest "$WIP.transport.json"
# root 单独记录该 manifest 的SHA；填真实远端片ID后SHA会改变，须重新钉完成版
python "$P/archive_transport.py" verify --manifest "$WIP.transport.json" \
  --manifest-sha256 "$TRANSPORT_MANIFEST_SHA256"
```

原 full/LFS 路径和锁沿用已核十六的 transfer 地址；本候选不把活动 objects、alternates、硬链接、旧增量引入新 bare。不能拿无工作树的 raw LFS 核替代实际 checkout。

## 分片远端交付与恢复语义

- 只有 root 实际上传；不因分片删任何独有内容。先上传每个 `transport_files[]` 文件并 raw 回验 bytes/SHA；填每个真实 Drive ID，钉**完成版 manifest** bytes/SHA，再上传它、记录返回的 manifest Drive ID并回读。当前工具只填 `drive_id:null`，**不会上传/认证远端**。
- 分片时，后续 `required_wip_base` = **逻辑 transport manifest Drive ID**，绝不是 part001 ID。`NEW_BASE` = 本地完整 tar.gz 地址，`NEW_BASE_SHA` = 整包 SHA。root 收到并核完真实 manifest Drive ID后才更新现行三个常量，并安装/合入兼容 main 逻辑；每次后续捕获还须显式传锁定完成版 manifest。仅改三个常量而不声明 manifest 语义，不算完成兼容。
- 旧当前 capture / 旧 builder 对 `required_wip_base` 只做字符串等值/lineage 检查，没有按该ID自动下载/解包；因此旧 opaque 比较不需破坏式改动。新候选额外写 `required_wip_base_locator_kind`、`base_transport_manifest`、`parent_archives[].drive_locator_kind`；未来再归并时配置的 base `drive_locator_kind` 填 `archive-transport-manifest-v1`。旧十六 ID 仍指旧 tar，不重解释旧回执。
- 新恢复消费者先取 manifest，再按 `transport_files[]` 的 index/name/Drive ID下载，核每片，顺序拼接核整包；只对完成的完整 tar 做成员检查/解包。各 part 不是独立 tar。完成版 manifest SHA应在 root 回执中独立固定，不能只信自描述 hash。

分片下载后拼接模板（`D` 下有完成版 manifest/parts，`R` 为新空目录；不依赖原完整 tar）：

```sh
python "$P/archive_transport.py" verify --manifest "$D/$MANIFEST_NAME" \
  --manifest-sha256 "$COMPLETED_MANIFEST_SHA256"
python "$P/archive_transport.py" assemble --manifest "$D/$MANIFEST_NAME" \
  --manifest-sha256 "$COMPLETED_MANIFEST_SHA256" --output "$R/$(basename "$WIP")"
# 用该重建完整 tar 另建summary（保留原整包bytes/SHA及内manifest锁）再跑纯恢复。
# <32MiB 的单文件模式下载的就是完整 tar，无需在同路径再次assemble。
```

后续首个新 WIP（仅 root 已选新正式边界并核完远端后）：

```sh
python "$P/snapshot_m5_wip_workspace_seventeenth_candidate.py" "$DELTA_STAMP" \
  --formal-base "$NEXT_FORMAL_TARGET" --base "$WIP" \
  --base-drive-id "$COMPLETED_MANIFEST_DRIVE_ID" --base-sha256 "$WHOLE_WIP_SHA256" \
  --base-transport-manifest "$COMPLETED_TRANSPORT_MANIFEST" "$COMPLETED_MANIFEST_SHA256"
# 首个新delta不带parent；以后仅显式列出本新base之后所有新parent。
# 若现行scope已更新，先只合入本main与单个helper allowlist diff并按下节同置锁helper，再用最新脚本，不直接用旧scope副本。
```

若 <32MiB 且 root 选择仍上传单 tar，可沿旧直接 tar ID 语义，不传 manifest 标志，现行三常量仍指整包；生成的本地 transport manifest只是可审运输清单。


## v2 独立审计窄修与完整最小部署依赖

原独立审计 `seventeenth-backup-audit/AUDIT.md`（8846 B，SHA256 `9cbbd0ac0721dd05952dd136ff60d6ed89d172e1a9e7f2690e8e5de236185db2`）指出F1缺helper实际部署、F2空逻辑ID。未修改该报告或审计目录。原14个锁定artifact已先按原准确相对路径保存到 `v1/`，连同原 `SHA256SUMS.json` 与 `ARCHIVE-MAP.json`，共188049 B；没有复制大再生fixture。`DIFF-v2-vs-v1.patch` 是本次相对v1的完整窄差异。

**必要运行文件只有实际 snapshot 脚本及其同目录的锁定 `archive_transport.py`。** helper保持原样9520 B / SHA256 `8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332`。main按脚本真实 `__file__` 相邻地址读取它，核上述固定SHA后执行已核字节；不从prep地址或Python搜索路径导入。只在manifest模式需要helper；旧默认单tar模式未改变。

root之后采用时的必要顺序（**这里只是模板，本任务未向真实/tmp部署**）：

1. 保留当时最新现行snapshot的全部 `RECOVERY_DIRS/RECOVERY_FILES`、过滤和稳定读。只合入main窄差异及下述一个allowlist项；不得整文件覆盖历史scope。
2. 将经锁helper放在**实际脚本旁**，如实际脚本为 `[historical staging path omitted]`，helper就是 `[historical staging path omitted]`。核SHA后才调用manifest模式；不能只合main却漏此文件。
3. 在实际脚本的 `RECOVERY_FILES` 保留准确项：

```python
 'tools/backup/archive_transport.py':Path(__file__).resolve().with_name('archive_transport.py'),
```

这让以后WIP delta把实际部署helper按固定 `tools/backup/archive_transport.py` 留存。恢复tar的 `tools/backup/` 内snapshot/helper同置后同样可用；不需prep目录。既有standalone builder亦已有限保留同一helper原字节，无须扩大目录扫描。

root未来部署模板（仅安装单helper；不覆盖已有不同文件、不改权限）：

```sh
python - "$P/archive_transport.py" [historical staging path omitted] <<'PYDEPLOY'
from pathlib import Path
import hashlib,sys
source,dest=map(Path,sys.argv[1:]);raw=source.read_bytes()
expected='8a91542153ced30c19f1d94feb5fd12b88dc44241fc291f64d55a503f00c1332'
assert len(raw)==9520 and hashlib.sha256(raw).hexdigest()==expected
if dest.exists():
    assert dest.is_file() and not dest.is_symlink() and hashlib.sha256(dest.read_bytes()).hexdigest()==expected,'Existing helper differs; inspect, do not overwrite'
else:
    with dest.open('xb') as out:out.write(raw)
assert hashlib.sha256(dest.read_bytes()).hexdigest()==expected
PYDEPLOY
# root再合入最新现行脚本的main+一个allowlist项，并重新钉整个现行snapshot SHA。
```

v2 manifest逻辑ID guard在任何Git调用、选取或归档输出前拒绝空串、纯空白和首尾空白；合法不透明ID不被重写，仍拒旧十六tar ID及任一part ID。root仍须把**实际上传完成版manifest返回**的ID作为逻辑base；代码不能代替远端身份确认，也不向manifest塞自身ID/hash。

新增9项已实际验证：5类无效ID均在Git/selection/output前拒绝；4个干净子进程分别验证同置helper成功、缺helper拒绝、篡改helper拒绝、旧默认单tar无helper仍通过。子进程cwd为 `[historical staging path omitted]`、PYTHONPATH从环境移除，prep不在sys.path；只把snapshot/helper模拟放入本次新fixture的script-dir，模拟新delta内实读helper bytes/SHA与准确恢复键。没有向真实/tmp写入或运行现行生产scope。所有既有27合成也在同次完整报告重跑。

## 风险与最小下一步

- 源仓持续施工，scope和正式统计可能继续变化；此配置不是未来全部后继包保证。root 捕界前核后继列表与显式 RECOVERY_DIRS，钉当前 capture SHA。
- 保留原 fail-closed assert，不以 `python -O` 运行。失败后不能把部分产物当通过；不自动删除/覆盖旧输出，应检查失败原因、换新输出 stamp/目录。分片assemble若中途源变化产生部分输出，也明确不可信，不自动删除。
- 下一步是 root/原独立技术身份再核v2窄diff和本合成证据；未通过前不可采用，通过后 root 选真实固定边界，执行真实建包、纯恢复、独立旧包对照审计、必要分片、远端逐片/整包/member回验，再更新默认和正式回执。这里不代替任何一个真实步骤。
