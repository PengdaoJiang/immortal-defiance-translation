# 《仙逆》文学英译项目

本项目以中文通读、校勘、文化考据和文学英译为主体，关注语义、人物声音与叙事节奏。程序辅助精确对齐、取证和完整性检查，不替代文学判断。目标语言为英语。

**快速入口：**[英文全文](translation/en/master/immortal-defiance.en.txt) · [中英对照](translation/en/master/immortal-defiance.bilingual.jsonl) · [人物／地名译名](data/termbase/entities.tsv) · [术语译名](data/termbase/terms.tsv) · [别名／称号](data/termbase/aliases.tsv)

## 阅读已完成译文

- [英文全文](translation/en/master/immortal-defiance.en.txt)
- [完整中英对齐母版](translation/en/master/immortal-defiance.bilingual.jsonl)
- [原母版说明](translation/en/master/manifest.json)与[冻结依据](data/editorial/local-master-checksums.json)

成品固定放在 `translation/en/master/`，不以 `build/` 或旧施工树为阅读前置。仓库仍为私有，阅读和技术整理不构成公开发布授权。

## 中英译名词典（正式译名表）

查本书实际采用的译名，请从以下正式表开始，无需先读施工记录或研究候选：

| 想查什么 | 直接打开 | 中文 → 英文列 |
| --- | --- | --- |
| 人物、地点、组织、法宝等具名事物 | [实体译名表](data/termbase/entities.tsv) | `zh_canonical` → `en_preferred` |
| 境界、功法、概念及通用术语 | [术语译名表](data/termbase/terms.tsv) | `zh` → `en_preferred` |
| 昵称、化名、称号及对应实体 | [别名表](data/termbase/aliases.tsv) | `zh_alias` → `en_alias` |

采用值看 `status=approved` 的行；`deprecated` 是已退役记录，不作当前推荐。可以按中文或英文搜索表格，但同字不同义须结合条目 ID、类别、释义／适用范围和备注区分；别名还需看有效区间，不能用于不适用的章节。正文中的词形、大小写及称谓变化以已裁的具体用法为准。

目前这是可查阅的正式 TSV 底表，不是另建的一套词库，也尚未提供统一双向搜索界面。[英文先例](data/nomenclature/english-precedents.tsv)和[译名候选](data/nomenclature/rendering-candidates.tsv)供追查研究过程，包含未采用、否决或退役内容，**不能整表当作本书最终译名词典**。

## 完工状态与维护

- [原施工入口](docs/workflow/continuation-20260919.md#当前执行入口)保存完工边界及历史授权，不是新派工清单；下述恢复与检查均不恢复施工。
- M7 已于 2026-11-14 完成全书总校与本地主母版验收，文学施工已停止。实际接收与独立责任见 [M7 接收记录](data/editorial/m7/master/reception/installed-master.json)；恢复文件或拉取仓库不启动下一阶段、不重新授予文学接受。
- [AGENTS.md](AGENTS.md)规定源文、文学责任与权限；[里程碑合同](docs/workflow/milestones.md)定义接受条件，不另维护第二份运行状态。
- [现有私有GitHub仓库](https://github.com/PengdaoJiang/immortal-defiance-translation)是多端版本与证据交换通道。已授权工作可用任务分支交付；全项目仅有一个当前正式文学合并／ID／安装出口，可跨端交接。提交、推送、技术验证与文学接受不是同一件事，拉取仓库不自动复工。
- [有界读写入口](docs/workflow/optimized-translation.md)保留其实际技术适用范围；历史暂停的效率研究不作为已完成文学工作的前置。仓库继续私有；本地主母版验收、文件恢复及私有同步均不授权公开发布、分发或修改共享权限。

## 核对或恢复已接受母版

保留正常 Git 历史和所需领域原件；历史 LFS 原件按需由 Git LFS 获取。Windows 的 Git 克隆需允许仓库内已有的长路径（仅设置该克隆，不改全机配置）：

```text
git clone -c core.longpaths=true https://github.com/PengdaoJiang/immortal-defiance-translation.git
```

使用 Python 3.11 及以上，在仓库根只读核对现有成品：

```text
python -B scripts/restore_master.py --repository . --check
```

仅在成品缺失时恢复：

```text
python -B scripts/restore_master.py --repository .
```

入口只恢复已接受的准确字节，不运行文学施工、不重做审裁、不改控制或锁稿。它按现有 M7 接收记录、实际输入和冻结清单复建三份文件，核对冻结 SHA-256 后只补缺件；已有且吻合的普通文件保留，漂移、未知文件、符号链接或目录联接明确拒绝，不自动覆盖。完全缺失或部分缺失均可恢复，重复调用不会重写正确文件。每份文件完整暂存后才发布，异常时不回删已存在的文件；可能留下可重试的准确子集，只有三份全部吻合才报告恢复成功。

| 恢复结果 | 用途 |
| --- | --- |
| `translation/en/master/immortal-defiance.en.txt` | 连续英文正文及默认读者注 |
| `translation/en/master/immortal-defiance.bilingual.jsonl` | 中英对齐、原注、顺序及样式信息 |
| `translation/en/master/manifest.json` | 该准确母版的原始身份与范围 |

三份成品按准确原字节归入 Git，`build/master/` 旧副本不再作为成品输入。2026-11-15 已完成物理清退，`build/` 为零文件、零子目录，删除后只读核对仍通过；必要旧材料保留在 Git 历史，详见[既有收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)。正式内容身份仍以 [冻结清单](data/editorial/local-master-checksums.json)为准；清单及原 manifest 中的旧路径保留为接受时的历史事实，不是当前寻址表。恢复／检查只读写上述固定成品位置，不创建或读取 `build/`。使用接受版本的阅读器查看单章或主动查阅附注：

```text
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --unit SU-000216 --output chapter-216.html
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --lookup-original SU-001122-T0024
```

完整 JSONL、三份母版及绑定的阅读器共同承载已接受成果；单独 TXT、孤章 HTML 或摘录不自动成为等价、可独立发布的版本。恢复不会修补被删改的领域原件，也不替代正常 Git/LFS 获取。

2026-11-14 已在无 `build/`、不共享 Git 对象的 Windows 干净克隆中验证：恢复三件共 81,528,860 字节，与冻结母版二进制直接比对完全一致；重复调用不改已有文件，单章阅读及原注查阅可用。已锁阅读器按准确原字节存入 Git，不再被通用换行规则改写。恢复窄测 9 项通过；1 项真实符号链接创建因本机权限跳过，模拟符号链接／目录联接拒绝检查通过。此验证不是新增文学验收，也不宣称已在其他操作系统实测。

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

**2026-10-27 文学资料归位后的实际位置：**已把228份完整原件从Git恢复为领域常驻文件：59份资料／线索／历史审查与命名提案在 [discovery](data/nomenclature/discovery/)，168份现行用法附件、旧审裁及必要用法原件在 [batches/attempts](data/nomenclature/batches/attempts/)，1份暂停研究的计算结果在 [原研究目录](data/research/editorial-revision-efficiency/editorial-joint-solver-20261020-v1/summary.json)。其中151份现行用法附件已验证可直接从领域实体消费。历史版本、原身份、条件与不确定性保持原字节；恢复不把旧提案升格为现行裁定，不重开里程碑，也不要求角色默认通读全部旧账。

TP晶体核读、实验语义复核及现行校勘理由原已在各自领域，未重复复制。仅含重复展开、重复整表、计数或调用过程的载体继续保留在Git历史；没有恢复旧build树或兼容表。下文各批清退数字描述当时动作，当前常驻状态以本次归位及[同一收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)的后续记录为准；恢复的不是“新文学成果”，也不撤销此前实际读取减负。

**2026-10-27 单份原件与明确引用：**前一步把上述恢复件中的34份同字节副本收为各组一份领域原件，1份PLACES旧完整展开包转为明确Git读取。旧锁的准确字节继续由既有 `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 提供，不把旧引用偷偷改指新版。PLACES的369项完整后继、0079两版各自受选的差异及独立研究／P/C/A意见始终保留，随后存储表示及物理清退见下段；历史锁稿不原地改写。PLACES准确unsigned原件及确认书／输入清单的准确读取也已接通。未来各角色保存自己的范围、完整处置和新增判断，未变依据引用原件，不再逐层嵌入整份上游包。

**结构去重与本批物理清退已完成：**18个用法／交接系列的40版现以一个领域基底及明确变化保存，逐版可还原原字节；104份大审裁／生产载体另有相邻 `.reading.json`，引用45份独立原件中的完整记录，展开后与原锁稿的全部JSON内容相同。0079两版的真实差异仍分别保留，不把旧版当新版。原锁、完整原字节和责任仍在Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`；引用表示不是新裁定，不能将其字节冒充旧签名。当前M2的两份C/A原件仍实体保留，不因这次存储改造放宽其守卫。用户执行受限删除后，已核实126份展开文件全部缺席、205项保留输入未变，清单与Git删除差分完全一致。被撤文件原占464,211,968字节磁盘分配量；计入新增表示和Git开销后，整轮仓库实际占用由约3.49 GiB降至3.22 GiB，精确测量口径见同一收尾记录。施工仍暂停。

**本轮命名材料内部／跨领域去重已实际完成：**再撤下87份重复展开载体；19个系列的41版用法和交接表，复用已有bundle保存36份源的重复行结构及长字段，逐版原字节可还原。另51份JSON使用既有相邻reading表示，完整独立意见、真实版本差异及条件不删减，准确原件在Git `9647643e7a343b8067415bc669c9aabba47c64dd`；引用源若属前批则显式固定340版本，不递归指向reading。当前M2原件／必要输入和仍被SU031、SU054直接锁定的MEASURES稿保留。已核87件缺席、407项保留输入未变，当前19P／3371项继承、M2守卫、37条M5旧锁读取边及99份正文检查通过；22条已用完的测试临时硬链接也已删除。载荷净减172,831,663字节；扣除新增Git对象后的磁盘净减另记在[同一收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)，不把逻辑字节当实际释放。本轮不打包／裁剪Git或LFS历史，施工仍暂停。

只读原件／选区使用现有 `editorial_delta.py --read-evidence`，显式选择基底／变化版本，无需另抄整包。例如：

```powershell
python -B scripts/editorial_delta.py --read-evidence data/nomenclature/batches/attempts/M5-local-naming-20261022/PLACES-exact-P-scope-handoffs.jsonl --evidence-sha256 3582A67871ABF497F5AAF730749C4440E550B50D3DCA46BBC9E92E5CF1AEE48D --record-bundle data/nomenclature/history/record-versions/places-scope/bundle.json --record-version m5-existing --line 1 --json-pointer /item_id
```

历史原件另显式传 `--evidence-commit <完整提交号>`；引用表示可显式传 `--judgment-view <相邻reading.json>`，仍须给原path/SHA，引用源不递归指向其他reading表示。三种来源不能混选；均不传时只读当前指定实体，缺件不暗查Git。可省去行号／指针读取完整原件，或按准确行及JSON指针读取完整相关判断；输出保留原件身份与选区，不写文件、不授予接受，也不把局部读取冒称整链核读。旧版本的全部原字节仍保留在Git，不重写历史或删除LFS原体。

实际M3读取及接收命令可按本包需要明确追加 `--m3-record-bundle <bundle.json>`／`--m3-judgment-view <reading.json>`（均可重复），只选择本次要读的表示，不扫描目录、不建立全局兼容表。未选的必要旧附件继续使用既有242版本。收据验证仍读原字节；语义读者验证完整展开对象。各次读取在回到既有安装预检之前完成检查，不在原子安装写完后新加失败点。只读API为 `m3_evidence_storage(...)`；此处列出安装参数不解除施工暂停。变更自己的结论仍需原独立P→C→A，不以引用表示绕过审读。

2026-10-26 的存量清空及领域归位已完成，9,193 个已退役副产物也已实际删除。正文、锁稿和必要证据在其所属领域；`build` 仍可用于本轮工作和可重建缓存。这不恢复施工或改变文学接受状态。完成事实、两份必须保留的旧输入及恢复边界见 [存储收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)。

当前消费明确选定领域原件；部分旧锁仍通过指定角色目录、原已锁定的包内附件声明或明确Git版本读取。全局旧址兜底和安装时追加别名的支路已退役，没有另一张全局替代表。锁稿中的旧路径保留为历史记录，不改稿、不重签，也不再据此恢复旧施工树。当前可变控制表不能冒充原锁要求的历史版本。

复用 `scripts/pipeline_governance.py` 的 `verify_handoff_files`：显式指定当前领域角色目录，按原输出锁核完整输出；只有原输出锁已签定的归位声明可用于该包。输入锁、真实 P→C→A 边、当次源文及必要附件分别按实际消费核对，输出可读不等于全部历史输入重新审完。缺 A 仍为待办，不因存储修复变成接受。

必要旧版本可从明确的完整 Git 提交读取，并核原锁；不搜索其他提交，不从同名新文件兜底，不 checkout 旧树。当前文件定位工具 `python -B scripts/project_paths.py <实际领域相对路径> --sha256 <原锁SHA>` 只核实际文件，不解析旧地址。普通遍历只列当前实体；旧实验的完整运行回放不是接续前置。

2026-10-27 已将75件确认退役的旧版本／副本退出当前目录：36件旧源文及生成记录、36件旧安装树中的重复用法附件、3件已由成功后继闭合的失败安装报告。完整原字节仍在可达提交 `d87ca7881adb59d9269a7d08a58112b113168153` 的原相对路径中。当前三件源文／段表／单元表、附件的领域原件、成功安装结果及 P／C／A 锁稿不变。原 `archive-index-v35.json` 保留原字节，但其已退役条目供历史取证时应明确读取上述 Git 版本，不再假定旧实体全部常驻；没有新增自动转接。

同日后续又将1,058件确认退出当前消费链的材料转入历史：856件旧命名镜像、182件重复对齐清单、2件暂停实验大文件，以及18件旧展开视图／全量报告。恢复版本为 `2086aea325e38b3742f28a72c90a4cabd75e4961` 的原相对路径；其中3件大文件必须同时使用下述历史 LFS 正文，不能只取 Git 指针。历史引用和旧失败结论原样保留，不自动转接、不用新成功摘要替代原报告。当前角色原件、四份当前成功报告、三件当前中文源文件及实际使用的 `m3-thirty` 清单保留；本轮没有改生产读取器或重做文学判断。

随后按已核定范围撤下1,194件（848,293,350字节）：350件旧M3全量视图／嵌套副本、801件旧M1清单／M2整表状态，以及43件已结束的机械调用记录。完整原件均为提交 `ba8278bebdeffdd4cd1e94d63f9bf095b909f5ee` 中原相对路径的普通Git正文；本次提交的删除差分给出精确清单，不新增转接表。文件实际缺席后的当前读取、M1原锁输入及M0必要调用记录实读均通过；现行151个用法附件、P／C／A证据、暂停M5输入和三份历史LFS正文不动。其余调用日志不因本批通过而自动退役。

再将541件（382,648,436字节）旧状态退出当前目录：360件旧M1清单、11件旧M2全量状态／报告、73件旧M3阅读展开及97件已结束的调用记录。完整原件保存在 `3ae3eb39664b9b332571bcdc31366db8163813e4` 的原相对路径，精确范围见本次提交的删除差分。撤下后实际读取通过；四份现用M1 prior、SU220仍锁定的0078用法整表、当前审裁与M5输入及历史LFS正文保留。没有修改原锁或新增自动历史读取兜底。

下一批222件（147,808,206字节）也已撤下：20件有现行后继的M3旧载体／审读副本、9件旧登记表／未署名模板、3件M4旧机械投影／诊断，以及190件闭合调用记录。完整原件仍在 `6c0a15f5cc037b019fbd932cb2354a818bd89fd2` 的原相对路径，本次提交的删除差分给出精确范围。当前接续、M1／M0必要读取和六份M4责任原件的读取通过；五件仍被M5锁定的旧载体、当前成功结果及全部必要审裁证据不动，不据本批扩大清退其他日志。

再撤下781件（595,309,849字节）：779份旧M3调用的stdout／stderr和两份旧全量QA报告。完整原件在 `39f12b5f95cc920a2781a8b329d184dcb7985a34` 的原相对路径，精确范围见本次提交删除差分；SU215和当前0080审裁仍引用的三份日志、全部其他保留文件及历史LFS正文未变。文件实际缺席后的当前消费测试通过，未尝试读取本批候选；调用的最终答复、请求、身份记录和必要文学证据不因日志历史化而删减。

随后撤下701件（380,476,206字节）：499份旧M2／源修／对齐调用日志、181份TP3历史日志、18份已有领域原件的同字节副本及3份旧阅读展开。完整原件保存在 `17b330e96aff43c4ff739833cf26e54b879a4c1b` 的原相对路径，精确范围见本次提交删除差分。当前消费和M0必要读取通过；M0两组、M2三组运行时证据、last24／TP3 B042及此前M3三份仍被引用的日志保留，必要审裁和覆盖结果不变。重跑已退役日志的旧TP3显示审计须先从该明确版本取回日志，不要求它们常驻，也不新增读取兜底。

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

跨端接续从现有私有GitHub取得完整仓库；Windows需支持长路径，克隆时保留如下仓库配置（账号凭据由各端自行提供，不入库）：

```text
git clone -c core.longpaths=true https://github.com/PengdaoJiang/immortal-defiance-translation.git immortal-defiance-translation
cd immortal-defiance-translation
git lfs install --local
git lfs fetch --all origin
git lfs checkout
python -X utf8 -B scripts/novel_pipeline.py --help
python -X utf8 -B -m unittest tests.test_project_paths tests.test_git_evidence_bytes tests.test_handoff_readers
```

不要用浅克隆、单独下载源码ZIP或只复制当前表代替完整迁移：当前安装前态仍明确依赖 `ce592febedd70fd88947b8b4da36a708eea02119` 等可达历史对象。完整Git历史、LFS原件与领域文件共同构成可接续仓库；缺历史或只拿到LFS指针应明确报错，不能当作证据通过。旧日志中的本机绝对路径只作历史来源说明，不要求在新机器重建。

三件 LFS 大文件现在只在历史版本展开：暂停实验的 `model-inputs.json`，以及旧 PLACES／FORMATIONS 的 `lossless-view-map.json`。本地 `.git/lfs/objects/` 中的三份完整正文共362,913,008字节已逐件核对；不可因它们不在新 HEAD 而清理掉。完整跨端恢复须备齐这些历史 LFS 对象，上述 `fetch --all` 用于取齐可达历史，不只是当前版本；已齐备时按增量同步，不反复上传／下载整库，离线迁移也必须携带必要原件。普通 `git show` 对这三件只返回指针；正文齐备后，可用固定历史提交的 `git restore --source=<完整提交> --worktree -- <原相对路径>` 按需取回，确认目标没有新改动且未禁用 LFS smudge。已有普通 Git 原件读取器不冒充 LFS 正文解析器，不增加项目自建兼容表。

只验证本次2026-10-25暂停态的迁移时，可显式设置环境变量 `IMMORTAL_CURRENT_READ_INTEGRATION=1`，再运行 `python -X utf8 -B -m unittest tests.test_m3_recent_scope_inheritance.Paused20261025CloneReadTests -v`。它只读必要角色原件、实际M2和安装前态，不启动模型、不安装、不授予文学接受；默认跳过，也不是未来每次施工的新门禁。

真正执行已授权CLI文学任务时才需要本机可用的Codex CLI与账号；认证、机器私有配置、虚拟环境不入库。旧TP实验的原注册库和源快照必须由调用者明确提供并匹配原锁，不自动查找 `long-text-relations-research`，更不以当前源冒充旧实验源；已退役完整运行环境不保证可重放，也不阻塞当前施工。

现有私有GitHub用于已授权的多端交换，不等于获准公开作品；[使用范围](data/editorial/use-scope.json)、原始调用记录的公开范围及作品／代码许可不因此改变。贡献者的本地提交／任务分支、正式主线合并与远端推送分开承担：当前正式主任务统一文学合并和安装，获授权的同步者可推送已确认提交，不固定由桌面或本协调任务代办。推送前同步并核对远端前态，出现并发更新先协调，不强推覆盖；公开发布、共享权限变更或新增远端另需授权。当前文档修订与同步不解除施工暂停。

## 日常读取不等于重新验收

2026-10-27 已收窄实际安装与控制读取：同源 M3 前态只核当前 M2 的明确 P／C／A；M2／M3 snapshot、M4 控制和候选收据分别核实际引用，工作包只核其明确责任链，完整注册表结构仍检查，未选输出不能借局部结果获得接受。日常新鲜度只依赖当前控制、源文、正式表、真实当前链及其必要直接证据，不再递归全部历史输出和旧过渡证明；实际当前输入漂移仍须失效。

`python -X utf8 -B scripts/novel_pipeline.py translation-qa` 现为只读已存正文检查，不构建整套报告。加 `--full-stage` 才进入原全局 QA；现存 draft 的机械 QA 不授权新生产、不解除当地 hold、不批准新稿。全局审计和 `run_build` 仍保留，不把日常检查冒充全文文学验收；当前暂停不变。

缺席的已锁 M3 附件、确需前代稿及登记输出，由调用者明确传 `--m3-evidence-commit 242df26b1efe6139c420bf3d34b7f1e602ccaccb` 读取原字节；该选项已接入 M3 安装／PROJECT／快照、M4 接收，以及 build、audit、doctor、nomenclature-qa、translation-qa 的 `--full-stage`、chinese-qa、gate、milestones、freeze-stage、master 的既有读取路径。命令列出不构成施工授权。它不替换 `--m2-predecessor-commit ce592febedd70fd88947b8b4da36a708eea02119` 的前态用途；不自动选HEAD、不搜索历史、不恢复旧树。当前读取中的错误版本／SHA／长度及仍在工作区却漂移的原件均拒绝。没有显式版本，不能假定缺件已从Git读取。全历史收据校验仍校全体，只有缺席且明确登记为M3的输出可在此调用内读指定Git版本，登记表、现存输出与读期间漂移检查不跳过。

暂停M5的特定历史输入仍按原锁用 `GitPinnedEditorialView` 与 `verify_handoff_files(byte_reader=view.read_bytes)`：上述242版本用于219—221原六条边及SU216／SU220两条旧载体边，见 `tests/test_m5_git_carrier_inputs.py`。M2旧根账／继承map在确需回读时固定 `a8cd685ea9a1ddde81716b18ee4ff2c9c371b436`，见 `tests/test_m2_git_history_inputs.py`；它们不再是日常M5前置。明确历史阅读不拿今天的同名新文件冒充旧版，也不把选择边的通过算作整锁或文学接受。

M3快照接收只核登记结构和唯一当前PROJECT责任链，再由原验证检查范围、版本、完整命名与独立身份；M5—M7及final-QA控制只核自己声明的责任链。未启动控制不能借局部检查获得接受。`gate`／`milestones` 默认只读，缺少当前报告就明确返回“NOT CURRENT”；只有显式 `--refresh` 才允许原全局构建路径，暂停期间不要使用该选项。

通用 `receipts-assemble` 检查完整登记结构，但只读取本次追加收据及其必要反审祖先的完整输出，不为接收新链重放全部历史稿件。若该链确需缺席的旧M3原件，显式传上述 `--m3-evidence-commit`；缺失、漂移、错误版本不能跳过，原子写入与回滚不变。局部接收不宣称全历史输出已重验，也不代替阶段文学接受。

该入口收窄后曾撤下76件旧账、旧M3审裁原件及整载体：当时逻辑192.82 MiB、文件分配量130.38 MiB。随后按用户要求，其中62件有实质内容的原件已恢复领域常驻；13件机械结果及1件内容相同、身份不同的旧前版仍保留在 `8f7efa943aa3f653f8d5dba421cb2b5bfd7c83a2`。8件原保留旧账、30份旧M2审裁原件及现行输入始终未动。精确范围与验证见已有[收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)，不新增自动转接或复工指令。

新鲜度中的六份M2签名表复用当前守卫的领域读取器：退役副本可由同字节正式原件供给，不因副本存在与否判失效；当前正式表仍独立参与新鲜度，真实变化不会被历史原件掩盖。本轮固定代码下，147件虚拟保留与实际清退的指纹一致。

本批30件（四份成功报告、两份退役清点、一个暂停实验结果及23份当前附件）已由用户精确删除，随后核实全部缺席；完整原件仍在上述Git提交，重新读取后逐字节及原SHA／长度核对均通过。实际缺席后的3项当前消费测试及99份正文只读检查通过，新鲜度指纹与删除前一致。撤下307,866,881字节逻辑内容（293.60 MiB），按删除前NTFS分配量释放252,211,200字节文件占用（240.53 MiB，非含提交开销的全仓净减量）；空目录未动。范围与验证见已有[收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)，它不是运行时寻址表。

本次再实际撤下147件：12件M2旧台账／继承载体与重复整表、128件当前用法附件的工作区实体、7件旧载体／报告。完整原件在可达提交 `a8cd685ea9a1ddde81716b18ee4ff2c9c371b436` 的原相对路径，精确清单见本次提交的删除差分；M3实际读取继续使用上述242版本，覆盖此前23件和本轮128件共151附件及必要前代稿。必要内容及审裁条件没有丢弃。撤下283,246,442字节（270.13 MiB），按已核单链接文件分配量释放252,497,920字节（240.80 MiB，非全仓净减量）。实体缺席后的9项消费检查、99份正文只读QA及显式3683项收据校验通过；没有构建、安装或复工。详见同一收尾记录。

M0 那次有限规则修订默认继承已锁裁定中的宿主身份核验；`verify_declared_milestones_inheritance(..., audit_identity_logs=True)` 才重读原始调用。三份旧日志已由用户精确删除，随后核实全部缺席；完整原字节仍在 `4eaa775bbaabd3e0e2be3fa1816f5569009d1d87`，已重新读取并核对SHA-256。历史审计测试直接读取该版本并在隔离夹具中复核，未建运行时兜底。删除后当前消费及历史证明11项测试通过；撤下803,533字节逻辑内容，按删除前NTFS分配量释放434,176字节文件占用（非全仓含提交开销的净减少量）。具体范围与实测见已有[收尾记录](data/governance/incidents/build-storage-closeout-20261027.json)。其他锁稿、暂停输入和整载体未因本次减负自动退役。

询问进度、接收未变成果或核对停点，先读当前入口和它指向的已存准确结果；使用 `scripts/pipeline_governance.py` 已有的 `stored_translation_summary`、`handoff_file_refs`、`verify_handoff_files`。完整证据可按需取回，不把整份运行结果和全池历史默认交给每名文学任务。

`scripts/novel_pipeline.py --help` 可查看既有命令。以下是**显式操作，不是日常状态探测**：

- `build`、`audit`、其他 `*-qa` 及 `translation-qa --full-stage`：可能执行全量验证并生成文件；不带 `--full-stage` 的 `translation-qa` 例外，为上述只读检查。
- `doctor`：包含较广的源文／治理检查，不只是环境探测。
- `gate --refresh`、`milestones --refresh`：报告缺席或过时才执行显式全局刷新；不带该选项的状态查询不构建。`search` 在某些状态下仍会重建派生物。
- assemble／capture／freeze／master：按各自权限和前置条件执行；不能因文档列出就启动。

实际变化先定位范围与必要依赖，正式后继仍走适用的标准验证。已存报告不是永不过期的通行证；结果读错字段只修读取，不重复已完成事务，也不以摘要替代新验收。

## 架构边界

里程碑是作品成熟度与覆盖的验收节点，**不是每次局部修订都要重做的生产层，也不是物理目录划分**。工作输入、原始证据、派生缓存各司其职，不另建管理层：

- 文学任务只收到本次问题、准确稿、必要原文／用途／条件及有效责任；不默认加载完整项目史。
- 未变可信判断直接继承；变化的意义、条件、声源和实际用法由真实独立 P→C→A 处置。代码核身份／锚点／覆盖／一致性，不决定文学优劣。
- 唯一出口约束全项目的正式组合、ID分配、安装与主线合并，不绑定固定主机或历史任务，不要求所有准备、反审与技术窄核串行。获准接管者确认旧正式写入已停、同步远端main及必要证据，在现有入口更新真实任务身份、所在端、起始提交、范围和暂停边界即可接替；不需唤醒旧端重复确认。旧端不自动恢复，原P/C/A身份与锁稿保持不变，未变成果和有效核验直接继承。辅助跨端合计仍最多16名，按当前主任务准确分工、不互投prompt；不另建交接表或服务。
- 正式存储和完整验证仍有粗粒度遗留，不能仅靠文档宣称已实现逐项增量接受。已裁稿、旧锁、门禁和暂停状态不因本页变化被改写。

## 按需参考

- [中文源文政策](docs/editorial/source-policy.md)、[中文全文对齐](docs/workflow/full-text-alignment.md)
- [名词考据与命名](docs/workflow/nomenclature-research.md)、[术语政策](docs/editorial/termbase-policy.md)
- [风格基线](docs/editorial/translation-style-guide.md)、[品味档案](docs/editorial/taste-profile.md)
- [责任与机器边界](docs/editorial/codex-governance.md)、[卷级生产合同](docs/workflow/translation-production.md)

退役入口、旧候选三表及暂停研究只按明确引用取证；`.ignore` 仅收轻默认检索，不删除原件。不要从旧记录里的“下一步”重新派工，不新增邮箱、服务或重复台账。

当前M2签定原件的后继读取：M3安装、PROJECT收据、snapshot capture及M4收据可显式传 `--m2-evidence-commit e237f01bb8ce60911514b29dbae5487f9e495177`。仅在保留领域原件缺席且可变正式槽已更新时，以既有Git读者在准确正式路径按原P锁SHA／长度读回；现存保留原件漂移、当前Chinese事实／责任／source／接受漂移仍拒绝。该版本不是ce592 M2前态，也不是242 M3原件；不可删除已保留的精确M2 NAME原件。它不回滚工作树、不复制旧表，不授予新文学接受。
