# 《仙逆》文学英译项目

本项目以中文通读、校勘、文化考据和文学英译为主体，关注语义、人物声音与叙事节奏。程序辅助精确对齐、取证和完整性检查，不替代文学判断。目标语言为英语。

## 从这里接续

- **当前状态、暂停／复工、有效版本及待办只有一个入口：**[施工主任务续作入口](docs/workflow/continuation-20260919.md#当前执行入口)。
- 已授权范围为继承有效 M1—M4、TP1—TP5，完成既有局部修订与 M5；是否可以现在施工仍以当前入口和最新用户指示为准。M6—M7、公开发布和远端仓库操作没有因此获准。
- [AGENTS.md](AGENTS.md)规定源文、文学责任与权限；[里程碑合同](docs/workflow/milestones.md)定义接受条件，不另维护第二份运行状态。
- 暂停的效率研究及隔离视图不作为正式文学输入，也不作为施工前置；云端交接暂不推进。

## 文本与证据

| 内容 | 位置与使用边界 |
| --- | --- |
| 不可变中文基线 | `仙逆.txt`；不直接编辑，清理日志不是小说文本 |
| 已审中文修订 | `data/editorial/patches.json`；绑定基线和准确锚点 |
| 翻译工作中文 | `build/zh-critical.txt` 与稳定源 ID；只能从有效生成中文翻译 |
| 当前正式研究、命名和控制 | `data/nomenclature/`、`data/termbase/`、`data/editorial/`；结合入口指定的有效后继，不以候选覆盖正式结论 |
| 英文草稿及对齐 | `translation/en/`、`data/alignment/status.tsv`；draft 不等于 approved |
| 文学依据与责任 | 原 P／C／A 可读稿、锁件及 `data/governance/task-receipts.tsv`；按实际依赖取原版本 |
| 检索缓存 | `build/corpus.sqlite3`；可从受控输入重建，不是文学权威 |

原文有 13 卷、2079 个物理单元，显示章号到 2088；范围题头和重号按本地事实保留，稳定 `SU-*`／段落 ID 承担对齐，显示章号不是主键。不取用既有英译、平台目录或清理前桌面文本替代本地基线。

2026-10-26 的存量清空及领域归位已完成，9,193 个已退役副产物也已实际删除。正文、锁稿和必要证据在其所属领域；`build` 仍可用于本轮工作和可重建缓存。这不恢复施工或改变文学接受状态。完成事实、两份必须保留的旧输入及恢复边界见 [存储收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)。

当前消费明确选定领域原件；部分旧锁仍通过指定角色目录、原已锁定的包内附件声明或明确Git版本读取。全局旧址兜底和安装时追加别名的支路已退役，没有另一张全局替代表。锁稿中的旧路径保留为历史记录，不改稿、不重签，也不再据此恢复旧施工树。当前可变控制表不能冒充原锁要求的历史版本。

复用 `scripts/pipeline_governance.py` 的 `verify_handoff_files`：显式指定当前领域角色目录，按原输出锁核完整输出；只有原输出锁已签定的归位声明可用于该包。输入锁、真实 P→C→A 边、当次源文及必要附件分别按实际消费核对，输出可读不等于全部历史输入重新审完。缺 A 仍为待办，不因存储修复变成接受。

必要旧版本可从明确的完整 Git 提交读取，并核原锁；不搜索其他提交，不从同名新文件兜底，不 checkout 旧树。当前文件定位工具 `python -B scripts/project_paths.py <实际领域相对路径> --sha256 <原锁SHA>` 只核实际文件，不解析旧地址。普通遍历只列当前实体；旧实验的完整运行回放不是接续前置。

2026-10-27 已将75件确认退役的旧版本／副本退出当前目录：36件旧源文及生成记录、36件旧安装树中的重复用法附件、3件已由成功后继闭合的失败安装报告。完整原字节仍在可达提交 `d87ca7881adb59d9269a7d08a58112b113168153` 的原相对路径中。当前三件源文／段表／单元表、附件的领域原件、成功安装结果及 P／C／A 锁稿不变。原 `archive-index-v35.json` 保留原字节，但其已退役条目供历史取证时应明确读取上述 Git 版本，不再假定旧实体全部常驻；没有新增自动转接。

同日后续又将1,058件确认退出当前消费链的材料转入历史：856件旧命名镜像、182件重复对齐清单、2件暂停实验大文件，以及18件旧展开视图／全量报告。恢复版本为 `2086aea325e38b3742f28a72c90a4cabd75e4961` 的原相对路径；其中3件大文件必须同时使用下述历史 LFS 正文，不能只取 Git 指针。历史引用和旧失败结论原样保留，不自动转接、不用新成功摘要替代原报告。当前角色原件、四份当前成功报告、三件当前中文源文件及实际使用的 `m3-thirty` 清单保留；本轮没有改生产读取器或重做文学判断。

同一材料的后续修订使用正常 Git 提交保留旧版本；关闭且退出当前消费链的全量副本不再长期并排展开。P／C／A 是独立论证与责任，仍各自完整保留，不能折叠为最终稿的差分。历史取证使用 `git show <完整提交>:<原相对路径>` 或已有的显式 Git 读取器；需恢复实体时用 `git restore --source=<完整提交> --worktree -- <原相对路径>`，先确认目标没有需要保留的新改动。此处只改变存储生命周期，不恢复施工或批准新文学结论。

**新工作锁前归位；安装只管真实新增依赖。** 新 P／C／A 原件及必要输入／用法附件在冻结前使用领域地址，不只移动外层报告。安装出口拒绝新增直接 `build/`／`data/archive/` 正式依赖，`--evidence-bindings` 已移除；保持唯一原子写入、实际验证与回滚。必要的候选表仍可用既有 `--candidate-bindings` 显式免复制读取；它是本次有限输入，不是全局历史迁址表。已接受未变的 M2 和 M3 分包按实际内容与责任链继承，不因全局快照换版重演旧研究、旧 M0 工作流环境或每一代候选树。

**存储生命周期：临时制作 → 领域原件冻结与交审 → 正式接收 → 临时副本退役。** 新稿可在 `build` 起草，但后续角色从领域位置取得准确稿及必要依据，不等正式安装时才补迁址表。已有冻结或暂停的工作不重签，仍按其准确原件和既有链接续；唯一必要文件不能当缓存清理。沿现有正式接收保留结论、条件、声源与揭示边界、源文锚点、真实责任和必要审裁依据，读回核实后退役临时副本；不新增状态机或验收层。

| 原件类别 | 沿用的持久位置 |
| --- | --- |
| 命名研究及 P／C／A、锁件、用法附件 | `data/nomenclature/batches/attempts/`；筛选后继用 `data/nomenclature/discovery/attempts/` |
| 中文源修及对齐证据 | `data/alignment/batches/attempts/` 或既有 `data/editorial/` 对应范围；正式补丁仍为 `patches.json` |
| 必要的历史中文与原有段表／单元表 | `data/source/history/`，保留准确版本及原锁；归位不是重新认定源版本 |
| M4 试译／风格链 | `data/editorial/pilots/attempts/` |
| M5 正文／过程证据 | 正文 `translation/en/units/`；停点、工作包及审裁材料在 `data/editorial/` 按卷或局部范围归并 |
| 冻结的目标文本版本 | `data/editorial/history/`，不把快照指回 `build` 中的 ZIP |
| TP及其他研究 | 原始输入、输出、必要调用记录在 `data/research/`；可读结论在 `docs/research/` |

保留原件的旧锁和字节不改，重复副本与工作区不因此永久保留。必要的原始输入／输出、审裁理由和争议条件要留下；已退出消费链的全量副本、展开映射与可重建缓存可以退役。关闭的隔离实验可放弃旧全量状态的即时重放，但保留原始结果及来源，并在既有清理记录说明。只归位本次实际需要的原件、调整新引用，不重做文学审裁、不以迁完整份归档作为施工前置。

## 克隆与运行

核心读取、中文生成和确定性检查使用 **Python 3.11及以上（标准库，SQLite需支持FTS5/trigram）＋Git**，不依赖另一台机器、另一研究项目或本机Python环境目录。完整保留库另需 **Git LFS**：仅三件超过100 MiB的原始文件使用LFS，具体规则在 `.gitattributes`，不是项目自建迁址表。原文、领域稿件和记录禁止Git自动转换换行；不要对这些文件执行批量格式化或 `git add --renormalize`。

未来存在已授权远端后，从完整仓库克隆；Windows需支持长路径，克隆时保留如下仓库配置：

```text
git clone -c core.longpaths=true <已授权仓库地址> immortal-defiance-translation
cd immortal-defiance-translation
git lfs install --local
git lfs fetch --all origin
git lfs checkout
python -X utf8 -B scripts/novel_pipeline.py --help
python -X utf8 -B -m unittest tests.test_project_paths tests.test_git_evidence_bytes tests.test_handoff_readers
```

不要用浅克隆、单独下载源码ZIP或只复制当前表代替完整迁移：当前安装前态仍明确依赖 `ce592febedd70fd88947b8b4da36a708eea02119` 等可达历史对象。完整Git历史、LFS原件与领域文件共同构成可接续仓库；缺历史或只拿到LFS指针应明确报错，不能当作证据通过。旧日志中的本机绝对路径只作历史来源说明，不要求在新机器重建。

三件 LFS 大文件现在只在历史版本展开：暂停实验的 `model-inputs.json`，以及旧 PLACES／FORMATIONS 的 `lossless-view-map.json`。本地 `.git/lfs/objects/` 中的三份完整正文共362,913,008字节已逐件核对；不可因它们不在新 HEAD 而清理掉。未来远端迁移还须已获授权地备齐这些历史 LFS 对象，上述 `fetch --all` 用于取齐可达历史，不只是当前版本；离线迁移也必须携带它们。普通 `git show` 对这三件只返回指针；正文齐备后，可用固定历史提交的 `git restore --source=<完整提交> --worktree -- <原相对路径>` 按需取回，确认目标没有新改动且未禁用 LFS smudge。已有普通 Git 原件读取器不冒充 LFS 正文解析器，不增加项目自建兼容表。

只验证本次2026-10-25暂停态的迁移时，可显式设置环境变量 `IMMORTAL_CURRENT_READ_INTEGRATION=1`，再运行 `python -X utf8 -B -m unittest tests.test_m3_recent_scope_inheritance.Paused20261025CloneReadTests -v`。它只读必要角色原件、实际M2和安装前态，不启动模型、不安装、不授予文学接受；默认跳过，也不是未来每次施工的新门禁。

真正执行已授权CLI文学任务时才需要本机可用的Codex CLI与账号；认证、机器私有配置、虚拟环境不入库。旧TP实验的原注册库和源快照必须由调用者明确提供并匹配原锁，不自动查找 `long-text-relations-research`，更不以当前源冒充旧实验源；已退役完整运行环境不保证可重放，也不阻塞当前施工。

仓库可迁移不等于获准公开作品。本轮只做本地存储／Git技术收口，不创建远端、不推送；[使用范围](data/editorial/use-scope.json)、原始调用记录的公开范围及作品／代码许可不因此改变。将来上传或公开须另按有效授权处理，不能把本地提交当作小说和译稿的发布许可。

## 日常读取不等于重新验收

询问进度、接收未变成果或核对停点，先读当前入口和它指向的已存准确结果；使用 `scripts/pipeline_governance.py` 已有的 `stored_translation_summary`、`handoff_file_refs`、`verify_handoff_files`。完整证据可按需取回，不把整份运行结果和全池历史默认交给每名文学任务。

`scripts/novel_pipeline.py --help` 可查看既有命令。以下是**显式操作，不是日常状态探测**：

- `build`、`audit`、各类 `*-qa`：可能执行全量验证并生成文件。
- `doctor`：包含较广的源文／治理检查，不只是环境探测。
- `gate`、`milestones`、`search`：在某些状态下会重建派生物，不能当作必定只读。
- assemble／capture／freeze／master：按各自权限和前置条件执行；不能因文档列出就启动。

实际变化先定位范围与必要依赖，正式后继仍走适用的标准验证。已存报告不是永不过期的通行证；结果读错字段只修读取，不重复已完成事务，也不以摘要替代新验收。

## 架构边界

里程碑是作品成熟度与覆盖的验收节点，**不是每次局部修订都要重做的生产层，也不是物理目录划分**。工作输入、原始证据、派生缓存各司其职，不另建管理层：

- 文学任务只收到本次问题、准确稿、必要原文／用途／条件及有效责任；不默认加载完整项目史。
- 未变可信判断直接继承；变化的意义、条件、声源和实际用法由真实独立 P→C→A 处置。代码核身份／锚点／覆盖／一致性，不决定文学优劣。
- 唯一出口约束组合、ID 分配和正式提交，不要求所有准备、反审与技术窄核串行。辅助仍按主任务准确分工，不互投 prompt。
- 正式存储和完整验证仍有粗粒度遗留，不能仅靠文档宣称已实现逐项增量接受。已裁稿、旧锁、门禁和暂停状态不因本页变化被改写。

## 按需参考

- [中文源文政策](docs/editorial/source-policy.md)、[中文全文对齐](docs/workflow/full-text-alignment.md)
- [名词考据与命名](docs/workflow/nomenclature-research.md)、[术语政策](docs/editorial/termbase-policy.md)
- [风格基线](docs/editorial/translation-style-guide.md)、[品味档案](docs/editorial/taste-profile.md)
- [责任与机器边界](docs/editorial/codex-governance.md)、[卷级生产合同](docs/workflow/translation-production.md)

退役入口、旧候选三表及暂停研究只按明确引用取证；`.ignore` 仅收轻默认检索，不删除原件。不要从旧记录里的“下一步”重新派工，不新增邮箱、服务或重复台账。
