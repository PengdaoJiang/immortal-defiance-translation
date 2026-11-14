# 第十八备份候选：独立窄核

## 结论

**有界通过；相对已审第十七机制，没有发现本轮标签/输入绑定引入的新阻塞。** 独立核审身份为 `/root/audit_eighteenth_backup`，不是候选制作人。此结论仅针对锁定候选和所列四个真实输入，**不等于真实第十八已生成、独立恢复成功或远端已回验**。

- prep `SHA256SUMS.json` 实核为 **5478 B / `4b2429936636cdeec537d2b86a3be658adba27cb4f67025cb0778f34644a17c1`**，27 个列项 bytes/SHA 全部匹配。
- 独立复制原样候选到本 audit 目录，实际重跑原套件 **36/36（15 transport + 21 Git/保全/部署）**，不是采信制作方的测试报告。synthetic `commit-tree`/refs/解包/分片仅在本目录内。
- 四个真实旧包完整 SHA/bytes 正确，**8184 个数据成员实例**全部实际读取并核 SHA/bytes；8163 唯一路径、8184 个 path/hash 版本。输入顺序、每个后继实际 manifest lineage 与 `parent_archives` 全字段对应正确。
- 现行 snapshot 实际仍为 **25785 B / `95aac7ffb368bcf7ef70e04f4c1ceb86b8dff962ee64f6aae4d26a628cd672ab`**；候选 scope 基线副本逐字相同，全部当前精确 roots 完整入 selection，包括 review-1470-1475-C、三个 V10 目录和 V09 A/C。没有部署旧副本或回退 scope。

## 最小差分与失败边界

实际重建四个运行源及 test 的逐文件 diff、聚合 diff，与 prep 逐字相同。四运行源整文件只发生 `seventeenth→eighteenth`、`20261030→20261031`、four→three 说明替换；不仅抽查函数 AST。transport 与 preservation auditor 为已审源逐字副本，8 个 Python 无 pycache 编译成功。snapshot 不与十七旧副本对齐，而是与**真正当前** `[historical staging path omitted]` 文件对齐。

测试路径仅切到本轮源及已审十七比较源；旧十六 ID case 改用固定旧字面 ID 合理。本次实得 `Supply the newly uploaded logical manifest Drive ID, not the old sixteenth tar Drive ID`，不是先撞同名输出造成伪通过。缺/改 adjacent helper、空/首尾空白逻辑 ID、part ID 冒逻辑 manifest、缺/乱序/改片、错锁及覆盖均由原 suite 实际拒绝。

原有 fail-closed 条件未放宽：consolidation 首尾要求 HEAD 为指定 TARGET，tree 与当前 snapshot SHA 明确核对；旧输入 hash/bytes、顺序 lineage、Git refs 原值及 prior 目标碰撞不符会停；原 builder 使用显式 TARGET−e237 thin-pack，不写正式 refs。既有输出/报告不覆盖。其保护仍依赖正常 Python assert 及 root 单写者：**不得 `python -O`，不得并发写同一 stamp**；不把这些检查描述成跨进程原子锁。若失败留下部分产物，保留并换新唯一 stamp，不能覆盖重用。

## 四个真实输入、保全与 Git 引用

准确路径、全 hash、字节数和每包 lineage 均见 `INDEPENDENT-RESULTS.json`；配置 SHA 为 `ec219e78f8a3f123885855bd0dcdeddaf65643208f6cb8b7e317fc91fd805270`。

1. 十七完整 tar：34427504 B，`2bf58482…ca0c3`；逻辑 Drive ID `private-drive-a8741903ea787faf0f`。
2. 0647：529605 B，`b04f7db9…3b69`。
3. 0700：363660 B，`caa5e8a5…cf14`。
4. 0834：2991501 B，`d08b1a48…d3d6`。

十七完成版 transport manifest 为 **1909 B / `738903ff25c6c89ebca30926e676b498ceab9673de00720ba0307115fe5feeb4`**。独立只读核本地三片逐片与有序串联整包 hash，无重建输出；逻辑 ID 不等于任一 part ID，manifest 描述的是完整 34427504 B tar。没有把 manifest 字节或单片当 tar，也未访问退休16/21链作为本轮输入。旧历史源/说明含退休引用只是保留证据，不成为新 restore 输入。

按原 history 命名规则独立规划，当前四包的旧版本有 **21 个额外 prior 目标、零碰撞**。这只是 live capture 前的可行性结论；新捕获覆盖旧路径时可能增加 prior，最终仍须对新包独立跑旧权威逐字节保全审计。

四包 union 实得 **36 个 `(commit_oid,path)` 引用**，已从正式 repo **只读**逐项核 ancestor、原 commit:path 的 bytes/SHA/blob OID；未改其 commit 指向。此读核证明输入/机制可成立，**不是独立恢复证据**。新 cumulative verifier 仍仅在新空 bare 导入初始 e237 full + 单一新 cumulative；WIP verifier 仅读新 standalone WIP + 该次成功生成的同一新 bare。不能传活动 repo、借 objects/alternates/hardlinks/旧增量补洞，不能用 preservation audit 补新包缺件。

## 当前范围与时间边界

只读核固定 TARGET **`da95f545867045a95d8943232bf1be692e039ea6`** / tree **`c2d846b2b20efa826e7d81c7a54c7334981c1e35`**；1477 draft 路径、按固定 source-unit 索引汇总 86439 source paragraphs、10 produced，14 包 M6 全 not-started。没有重做正文/文学审，也没有称 M5 完成。

本次 selection 为 **7408 files**，制作方 08:48 的 7397 是此前观察，不是未来封界；活动目录继续有新文件。当前 snapshot 源 hash 未因此改变。现行根和工具 allowlist 全保留，prep/audit 目录及本轮 fixture 未被选入。root 应仅把已审**准确文件**追加到采用当时最新 `RECOVERY_FILES`，重新给完整 snapshot SHA，绝不能整文件部署本 scope 基线副本或递归捕 prep/audit。

正式 Git 内容由 TARGET 固定；活跃 WIP 是逐文件稳定读取区间，不是全局原子瞬间。实际生成时要检查 `unstable_not_included`、vanished、新文件与 after-capture 变化，必要时用新 stamp 重捕，不能把本次静态/只读结果冒成之后捕获保证。若 HEAD 前移，应停止旧 TARGET 命令，由 root 明确新边界，不静默放宽。

## root 仍须实际完成

1. 精确追加必要源/配置/紧凑审计证据，保最新 scope，重新钉真实 `[historical staging path omitted]` snapshot SHA；唯一新 stamp。
2. 新建累计与 standalone WIP；实际 e237 full + single cumulative 独立 Git 恢复、另目录纯 WIP 恢复、另行真实旧权威 byte-preservation audit。
3. `>=32MiB`（包括恰32MiB）保完整 tar/bundle，另存 16MiB 有序分片；manifest 锁、各片、整包重组 SHA 均须核。实际上传后逐片 raw 回验，完成版 manifest 回验及其真实返回 ID 另记；仅在无原整包的独立恢复目录重组核全 hash 后，才可交 tar/bundle verifier。
4. 通过这些真实层后再更新默认/回执。raw LFS 核不称实际 checkout；M6 不启动。

本目录紧凑证据为 `AUDIT.md`、`INDEPENDENT-RESULTS.json`、`independent_audit.py`、`INDEPENDENT-SYNTHETIC-REPORT.json`、`DIFF-AND-TEST-RESULTS.json`、`ACTUAL-DIFF-vs-seventeenth.patch`、`LOCK-CHECK.json`，另有准确建议清单和证据锁。复制的运行源及 `independent-synthetic-*` fixture 不需要再次加入恢复 scope。

所有新写仅在本 audit 目录；未改正式 repo/旧候选/真正 snapshot，未 Git 提交、上传、实际建包/恢复、改权限、删除或另派助手。
