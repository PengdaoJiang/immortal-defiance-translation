# 优化接入：领域原件与有界运行时

## 完工维护与历史取证

M7 已完成，文学施工已停止；准确接收状态见[现有 M7 接收记录](../../data/editorial/m7/master/reception/installed-master.json)。成品在 [`translation/en/master/`](../../translation/en/master/)，阅读、核对和补缺恢复均不复工、不重做文学审裁。仓库根运行：

```text
python -B scripts/restore_master.py --repository . --check
python -B scripts/restore_master.py --repository .
```

第一条只读核对；第二条仅在成品缺失时使用，核准冻结字节后只补缺件，不覆盖漂移文件或改锁。两者均不依赖或生成 `build/`。

维护使用 Python 3.11+ 和 Git；原有检索工具另需标准库 SQLite 支持 FTS5/trigram。保留正常 Git 历史及必要领域原件，不用浅克隆或源码 ZIP 冒充完整可恢复仓库。仅做当前成品阅读不需取齐历史 LFS；确需完整历史备份时使用 `git lfs install --local`、`git lfs fetch --all origin`，已齐备则增量同步。三份历史 LFS 原件的正文不等于 `git show` 返回的指针；按明确版本取回前确认对应对象已齐备且目标没有新改动。不要批量转换原件换行或重新规范化锁稿。

Windows 克隆需允许仓库已有的长路径；以下配置仅作用于该克隆，不改全机设置：

```text
git clone -c core.longpaths=true https://github.com/PengdaoJiang/immortal-defiance-translation.git
```

历史取证只选必要原件及准确版本，不自动搜索历史或重建旧树。现有 `scripts/editorial_delta.py --read-evidence PATH --evidence-sha256 LOCKED_SHA` 可只读原件；已有基底／变化表示的 JSONL 再显式给 `--record-bundle BUNDLE --record-version VERSION`，可用 `--line`／`--json-pointer` 限定读取。上述大写值必须来自实际原锁和明确表示，不能猜测；[原 README 的准确示例](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/d911749b552072ff45b337026d8edf76a2e576b2/README.md#L100-L116)保留操作细节，不是运行时转接表。

确需旧安装／审裁原件的命令，沿用各自明确参数，不把下表变成日常读取前置：

| 显式参数 | 准确 Git 版本及用途 |
| --- | --- |
| `--m3-evidence-commit` | `242df26b1efe6139c420bf3d34b7f1e602ccaccb`：缺席的已锁 M3 附件、必要前代稿及登记输出 |
| `--m2-evidence-commit` | `e237f01bb8ce60911514b29dbae5487f9e495177`：适用接收入口中的准确 M2 签定原件，不替代现存领域原件 |
| `--m2-predecessor-commit` | `ce592febedd70fd88947b8b4da36a708eea02119`：特定 M2 前态；不能拿前两种版本替代 |

参数是否适用看相应命令；现存原件漂移或版本／原锁不符仍拒绝。M2 旧根账、历史 M5 输入和特定接收路径的细节按需查[原 README 历史读法](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/d911749b552072ff45b337026d8edf76a2e576b2/README.md#L178-L229)。清退批次、恢复范围和实测记录留在[既有清退记录](../../data/governance/incidents/build-storage-closeout-20261027.json)与 Git 历史，不在本页复制流水账。

`novel_pipeline.py` 的 `build`、`audit`、全阶段 QA、`gate --refresh`／`milestones --refresh` 等全局操作会生成或重建 `build/`；`search` 也可能生成派生物，`doctor` 不是纯环境探测。它们都不是成品阅读入口。普通 `translation-qa` 只读现存正文，不能替代文学验收；assemble／capture／freeze／master 等写入命令仍需相应授权。

## 历史 M6 优化投影：已测范围与限制

以下正文原样保留其当时的 M6 实测范围、版本与限制；其中“当前”、未安装状态和新实例命令均指该历史技术场景，不是今天的派工或 M7 成品恢复前置。不要为阅读已接受母版重新构建 native 实例或复跑全书准入。

这是 GitHub 项目内的实现，不以某一种操作系统、某一台电脑或旧实验目录为领域契约。Python、Git 与 SQLite 是显式运行依赖；操作系统机制位于独立平台适配层。内容身份、P/C/A、源绑定、note presence、当前版本与恢复语义不随适配器改变。能力探测判断具体文件系统/进程能力；不能满足某项写入保证时，应在写入前明确拒绝，不冒成功，也不暗中退回日常全书重校验。

## 硬边界

- 日常读取/修订/重启不重新扫描全书、回放全部历史或重走旧文学责任链。新实例首次全书导入是独立的、显式的一次性动作，不是普通命令的失败兜底。
- 一次小修订只增加局部内容页、树路径和必要技术事件，不复制全书原文或重新导出 full pack。普通查询默认不向 SQLite 累存每个 root 的完整结果；该无用副本也不成为隐藏的日常增长来源。全书导入输入和完整 pack 是可重建本机工作数据，不提交 GitHub。
- Git 领域原件是唯一文学事实权威。native 的 UNKNOWN/pending 不能授予或取消责任、批准、实际采用或 hold。M5 冻结证据、当前 M6、已冻未安装稿和源疑保留原状。
- 接入工具不产生新文学判断、不授权安装、不任命新作者。正式文学写入仍由当前工作流指定的唯一出口完成。
- Git 文学提交与 native 投影不是一个跨库原子事务。Git 先决定当前事实；投影不匹配当前版本时不可作为当前正文读取。明确报不可用或读当前 Git 原件，绝不返回旧 native 内容冒充当前。

## 文件分层

- `scripts/optimized_translation/mainline_bridge.py`：精确 Git 快照、真实 P/C/A 直接证据、内容变更语义、外部 plan 身份。
- `scoped_source.py`：已准入源版本的按 ID 范围索引。源/patches 改变时拒绝沿用旧源历史；不把重新索引旧 JSONL 当成新源准入。
- `entry.py`：读领域事实、首次源索引、准备正式候选；调用现有 pipeline 的 scoped validator，不另立文学判断工具。
- `git_install.py`：准备 tree 与精确 commit/ref 绑定、备份和 CAS；拒绝推进已被工作树检出的分支。
- `runtime/`：内容寻址的局部图、不可变版本、局部依赖传播和小型 checkpoint；平台机制另层提供。
- `provision/`：从已 pin 的 Git 对象重建全书导入原件、一次新实例构建、热使用与持久操作恢复。没有旧绝对目录依赖。

## 普通文学操作

从仓库根运行，所有 HEAD/hash 都从这次实际读取结果中保留，不手填猜测值：

```text
python -B scripts/optimized_translation/entry.py --repository . --expected-head EXACT_HEAD read --unit SU-000885
python -B scripts/optimized_translation/entry.py --repository . --expected-head EXACT_HEAD admit-source --output NEW_SOURCE_INDEX.json
python -B scripts/optimized_translation/entry.py --repository . --expected-head EXACT_HEAD prepare --source-index NEW_SOURCE_INDEX.json --source-index-sha256 RETURNED_SHA --final-a-lock data/editorial/m6/v08/adjudication-883-890-20261106/job-01/output-locks.json --final-a-lock data/editorial/m6/v12/adjudication-1789-1792-20261106/output-locks.json --output NEW_PREPARATION_DIRECTORY
```

源索引首次读取约 82 MB，之后入口只读取选定源范围与有界直接输入。index 的外部 SHA 与源 basis Git blob 都必须匹配。`prepare` 仅生成准确 payload、plan、QA 与未发布 Git tree；不修改正式 worktree/index/ref。实际使用的 pipeline Python 原件也与该 Git 快照核对，不能让脏工作树代码改变 QA 含义。

新增 `combined_adjudication.py` 有界读取一或两份准确 P delta，分别保留真实 P/C 和同一独立整片 A；契约见[组合候选](combined-adjudication.md)。已观察 V02/V05 两来源及 V03 单来源格式的小测试和独立技术审查通过，真实最终 A 的 prepare／scoped QA 仍逐批记录；不把这些合成测试当实际安装。旧 target revision 只保历史出处，核对当前同路径准确字节，不强迫复活旧 Git 对象。暂不支持的 V04 `source_anchors` 格式明确停止。

原实证 A adapter 覆盖两份 V08/V12 已冻协议，另有同一直接协议下新增、替换、删除 segment notes 的合成完整 P/C/A 试验。未知格式停止，不能猜测接受。missing、null、空串是三个不同原值状态；当前新 notes 按现有 schema 要求为字符串。native 暂不支持 note 新增/删除/改绑定；发生这些合法领域动作时，保留准确 Git 事实并失效相关投影，不静默丢弃。不得把这个窄接入宣称任意未来 A/source/schema 都已支持。

## 新机器的一次性配置

1. 正常 clone/fetch 项目，保留指定基底 commit `9f9d13d94eac30731142fdc1577bb298eb5ff2b9` 的 Git 对象。运行能力检查与小型合成流程。平台名称不是通过条件，报告只证明本次实际能力和已运行测试。
2. 用 `provision/rebuild_capture.py` 从上述精确 Git 对象重建 2079 owners 的原始导入输入。源、当前 target 和 M5 archive 的所有字节/hash 都核对；不从历史工作目录复制缓存。
3. 用 `provision/build_runtime.py build` 在新目录执行一次完整 native 构建。supervisor 必须观察 worker 正常退出，核对 source inventory、对象计数、独立 expected roots、checkpoint、grant、完整 pack 的实际 hash，再签发本实例 BUILD_HOST。失败不签发，保留日志，不自动循环重试。
4. 普通使用走 `native_use.py query/prepare/apply/recover`，保留外部 host/operation SHA 与 expected latest。不要把旧实例 checkpoint 复制到新实例上使用，不重签旧证据。
5. 若指定唯一出口随后安装了这两份确切 A，`sync_installed_targets.py` 仅在当前 Git units tree、最终 A/源/接口 identities 都匹配时，按明确四步 manifest 热同步。零变更分支也认证实际 native ref/host/checkpoint。主线有其它新内容时明确拒绝，交给实际当前范围对齐；不会悄悄回退到旧稿。

## 两阶段本机恢复

`prepare` 在 CAS 前持久写入 parent checkpoint、journal 和 operation envelope，返回独立 SHA。调用方先保留这个 SHA，再允许 `apply`。输出目录必须事先可新建；普通参数错误不能先推进真实 ref 才报错。

中断后读取实际 ref，用原 operation SHA 调用 `recover`。它只接受准确 parent 或准确 candidate：parent 时完成一次 CAS，candidate 时验证已完成并重新导出本实例 checkpoint。第三种状态停止，不强推，不猜测成功。重复恢复必须保持相同 root/state。备份与失败证据保留；正式 Git 回滚用新 revert commit，不强制倒退共享 main。

## 验证边界

完整全书构建、真实四个已裁 target 修订与 before/after-CAS 恢复已有实测，具体代码身份/数据身份/大小结果见本入口相邻的技术验收报告。平台重构前的证据保留为历史结果，不伪称新版代码已跑。只把最终新版实际完成的测试写入发布报告。性能数字用于描述已测场景，不能代替“不日常全量重验、不小改全量膨胀”的行为测试。

技术合并基底为 `436828e73b44c0422f3e06e8b29bd6a4a0c68503`。它相较捕获基底 `9f9d13d94eac30731142fdc1577bb298eb5ff2b9` 仅变更 AGENTS、README 与续作入口，源/正文/领域数据对象均相同，因此不重复复制或重新准入同字节文学资产。正式文学主任务可按现行交接规则跨端承接，不永久绑定旧桌面任务；技术合并本身不替代接管记录。

当前全书三处源疑、M5 接受、M6 整体未接受、十三卷正文包与 TR-META 状态继续以原领域原件为准。新安装与新批准必须分别有真实事实，不能由技术报告推导。

## 可重复的新实例命令

这些命令供获授权的项目执行任务使用；不是要求用户承担编辑或签核工作。以下 `build/optimized` 是可重建工作目录，已被项目忽略；若既有目录存在，先查清其结果，不覆盖或自动重试。

```text
python -c "from pathlib import Path; Path('build/optimized').mkdir(parents=True, exist_ok=True)"
python -B scripts/optimized_translation/provision/check_capabilities.py --runtime scripts/optimized_translation/runtime --runtime-sha256 616c7d97ef4313e207f8a86fa19772de3f4e8b32965cf0a531d8fe128fdd8c75 --scratch-root build/optimized
python -B scripts/optimized_translation/provision/rebuild_capture.py --repository . --expected-base 9f9d13d94eac30731142fdc1577bb298eb5ff2b9 --runtime scripts/optimized_translation/runtime --runtime-sha256 616c7d97ef4313e207f8a86fa19772de3f4e8b32965cf0a531d8fe128fdd8c75 --output build/optimized/capture
python -B scripts/optimized_translation/provision/build_runtime.py build --runtime scripts/optimized_translation/runtime --runtime-sha256 616c7d97ef4313e207f8a86fa19772de3f4e8b32965cf0a531d8fe128fdd8c75 --capture build/optimized/capture --output build/optimized/native
python -B scripts/optimized_translation/provision/native_use.py query --runtime scripts/optimized_translation/runtime --runtime-sha256 616c7d97ef4313e207f8a86fa19772de3f4e8b32965cf0a531d8fe128fdd8c75 --repository build/optimized/native/native.git --expected-latest 1296168aa686fe1a65fd09019e5cb0274aaf7db9 --host build/optimized/native/BUILD_HOST.json --host-sha256 BUILD_RETURNED_HOST_SHA --checkpoint build/optimized/native/checkpoint.json --target SU-000885-T0018
```

`BUILD_RETURNED_HOST_SHA` 必须使用本次独立 build 返回并保留的 SHA，不能照抄另一台机器的值或临时重算一个未知 HOST 来冒认证。N0 为 `ec54f7cf495154a5232b75f70d33959ac1b07b3a`，M 为 `1296168aa686fe1a65fd09019e5cb0274aaf7db9`，两者均须匹配独立预期；实例身份与 checkpoint SHA 则按本次实际产生。普通命令不调用构建命令、不重读全书、不作全量 replay。

若正式主线仍是同一未安装数据，M 即其完整正文投影。若已有正式新修订，必须依据当前 Git 对象对齐；不能把 M 当作任意未来 main 的当前版本。当前 `INSTALLED_TARGET_REPLAY.json` 已随本地正式稿更新，描述十一份实际最终 A 的111处准确 en 修订（原V08/V12四处，加本日V01/V02/V03/V04/V05一百零七处）。必须满足其准确已安装 units tree 与源基底条件，再调用同步；实际文学事实由对应Git领域原件与安装记录承担，历史接口不转为递归日常校验。未知更新明确停止，不能静默套用旧 manifest。本地这111个不同target的已知prefix热对齐已完成；P57真实零改保留通过领域P/C/A接收，不制造native修订。新实例仍须一次明确完整build，再按这些已知prefix热施用，不宣称本日重新跑过完整fresh-build。


### 2026-11-09 真实日常续作实测

V03 537段、V02/V05合937段、V04 524段的普通prepare分别1.813、2.575、1.929秒，各一次已有pipeline scoped QA，安装复用不再跑。同实例73处新en热对齐分别55.218与16.873秒，逐目标当前查询与durable prepare/apply，无cold/全源重建/全库QA、无query-cache增长。两份增量transport pack分别669662B和230898B，不重建约139.6MB全包；这些是具体实测，非全平台性能保证。实际可恢复host/checkpoint和journal在各运行实例单独保留，不作可移植checkpoint。必要摘要在 `data/editorial/m6/technical-20261106/current-native-alignment-20261109/`。

V02 SU93—100本次普通prepare2.269秒，局部QA274段一次，安装阶段新增QA0；8处同实例热对齐8.417秒，增量pack90352B、host/checkpoint/journal55087B，0cold/全源重建/查询缓存。本次仍只覆盖已证明的不同target且无segment note的en替换，整注仍由Git精确保全。

V05 SU420—427本次普通prepare1.400秒，局部QA449段一次；14处同实例热对齐13.329秒，增量pack192696B、host/checkpoint/journal97059B，0cold/全源重建/查询缓存。

V01末片SU51—56普通prepare1.188秒，局部QA228段一次；两处同实例热对齐1.989秒，增量pack21674B、host/checkpoint/journal13630B，0cold/全源重建/查询缓存。V01全卷逐片覆盖完成不等于整卷正式接受。

### 2026-11-10 有限C根兼容与当前投影边界

combined读入器新增仅精确独立C根协议的worker/producer字段兼容，保留外选三身份、准确C→P根及inputs、冻结字节、源锚与before检查。作者24项窄测及独立9项检查通过，原真实P/C八件不变；不代替实际最终A或后续一次scoped QA。证据见 `data/editorial/m6/technical-20261106/counter-identity-compat-20261110/`。

当前已安装稿为369单元，native认证仍限历史307单元，V04四处斜体载体尚不支持，不得作当前交付或PASS_CURRENT。源basis未变，已认证source index v2仍可准确读取当前Git对应中文范围，不因此重新准入/重建全源。
