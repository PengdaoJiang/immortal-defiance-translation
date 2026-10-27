# 七组 M1 受控合并准备：独立技术核查

2026-10-03。仅核技术实现、输入依赖、组合约束和追溯；不重新裁文，不实施主线合并。本任务身份仅由宿主的本次 `thread.started.thread_id` 绑定；本文不填写 owner、继承环境身份或代签收据。被核准备任务的真实 UUID 为 `01a1012c-719b-72b2-bedd-ed42cac780f6`，这里只引用其责任，不作为本任务身份。

**结论：25 行载荷、两项留疑的组合要求及 182 批前态映射可以作为实施输入；准备方案尚不能直接执行。为本次最小改动，建议保留现行全局合同，生成 182 批新的机械承接载荷。现行三 JSON／三收据协议因此需要 546 条新收据，但不需要 182 次新文学生产、182 个新任务或全书重读。** 新任务审理实际变更及继承有效性，未变文学内容仍归原作者及原链。不得把这一协议存储量写成新增文学覆盖，更不能把有限七裁当作完整 scope 的新批准。

此路线采用现有批次、收据和组装入口；无需先建设通用局部依赖框架。准备稿建议的全局 manifest 失败保护应与承接包同时启用，不能单独打补丁后宣布恢复。旧 M0 的 schema／route 操作性漂移另作有界技术承接，不因此重开 M0 文学基础。本文及准备稿均不自动 accepted。

本次确切受审文件均在 `build/cli-construction/resume-sol-20261003-a/job-04/`，四个原始字节锁全部复验相符：

| 文件 | SHA-256 |
| --- | --- |
| merge-preparation.md | 2676DBF032DA9F05CA5899BAA593DBB72DE24BBFFF857A16AC785885D88C08E0 |
| merge-proposal.json | BBD61020B20B072ECA624EFC2E57C5A5D857FC2494EAE10FCA22C263A4A16085 |
| minimum-technical-diff.patch | 07B2DA93F76CE7EB48BC44695BDE92BA0E1BB677CD82B09CFD6247ADAA443A21 |
| recovery-successor.proposal.json | 4B59B3E3D1D5DA44B8D292DDA473B9B3B66824661467C737461753953CC5FE60 |

已读根 AGENTS、现行 `docs/workflow/full-text-alignment.md` 全文和 `data/governance/schema.md`，核相关管线函数、恢复 helper 及七链实施限定。宿主已提供现行执行入口，未重读 continuation 历史。七组 P MD／P JSON／C MD／A MD 的 28 个字节锁及接受 payload canonical 锁均复验；逐条 JSON Pointer 与实际旧／新行也相符。没有重新判断七项文学方案。

**只读验证结果及边界。** 权限阻碍已解除。重新调用 `validate_task_receipts()` 得到 `valid=true`、1737 条收据、441 个 accepted chain、errors=[]；1737 个收据输出均存在且可读。另读当前 `data/nomenclature/batches/` 的全部 JSON，无此前 EACCES；不把宿主所述历史档案数或当前目录文件数当验收率。重新调用 `validate_chinese_alignment()` 得到 2093 范围／182 批全部终态、errors=[]；现状为 2043 approved、50 unresolvable。它是**现行代码的前态结果**，不是本轮实施后 QA，也不能弥补下述 manifest 合同漏洞。

用 `_current_corpus_for_assembly()` 从基线和旧 patch 账重建到内存，critical SHA 为 `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`，与当前生成文件相等。25 目标行全部等于 baseline 指定行、diplomatic 和当前 critical；目标无旧行锚占用。核得 32 个替换码点、1 个删除码点；没有扩大改文。

进一步只在内存给拟议 patch／issue 使用准备稿的建议 ID 做机械试验：模拟 patch 可应用状态及 ID 外键，不为正式问题字段作文学生产、不分配正式 ID。通过现有 `validate_patch_ledger()`、`apply_patches()`、`segment_corpus()` 得到以下结果：

- 370 条旧 patch 记录原样承接，25 条整行 patch 可应用；全部旧应用日志按 patch_id 逐条相等，包括 ordered global 命中量及依赖。
- 变化段集合恰为指定 25 段，段落 ID 和顺序无变化；全部保全段的 critical hash／patch_ids 不变，962 题号的 PATCH-NUM-0005 保留。
- 182 批的 ID、scope 集合及 canonical 顺序完全相同。准备稿 182 条 actual-premerge manifest、旧输入摘要、整批 subject、原 P/C/A 指针逐项复算相符，errors=[]。只有 M1-V06-07 的旧 manifest 与当前前态相同，其余 181 批不同。
- 按标准 CRLF 文本组装得到的**预测**新 critical SHA 为 `E8066FE8CEAB63F68418CFA6E1A2B81471E96A919ABB5B190F71E4FA793C214D`。没有运行 `run_build`、没有写新 critical；正式实现须重新生成并复验，不得将此内存结果填成准备稿的 build 成功或全面 QA。

准备稿锁定的正式源、patch／问题／scope／typo 台账、registry、gate、管线等前态仍匹配。唯一已观测的准备输入漂移是根 AGENTS：当前 9643 bytes、SHA `596530D7103A92284DD9294EE4892F3D190414EA721C022D431C6A1C7AF9ABAB`。本次服从已读取的现行授权；在实施说明中另记此输入，不改写准备稿或历史锁。原准备稿的 null、超时和未全面 QA 事实全部保留。

**182 批与 546 收据的具体分歧。** `full-text-alignment.md` 的当前合同明确锁四份全局台账、批内顺序和源 hash、相邻源 hash、段级 hash 及 patch IDs；“新依赖方案”只是迁移方向。`chinese_alignment_batch_input_manifest()`（novel_pipeline.py:4463）确实生成这些字段。当前 `validate_m1_alignment_batch_artifacts()`（:4676）虽然计算该 manifest，却只要求旧 producer 与旧收据相等，再比较最小 scope 字段；没有比较当前 manifest，也没有核全局台账差分、相邻输入或段级 patch 记录。它的 docstring 声称这些依赖全部未变，实际检查不足以证明该说法。

本次对 M1-PT 作有意输入漂移试验：保持 producer／receipt 和所有 scope 字段不动，只让当前 manifest 摘要变为另一值。原函数返回 errors=[]；在隔离内存函数中加入准备 patch 的比较后，正确拒绝该输入。此检查未改主线代码。故不能以当前 QA 通过为无证豁免，不能只给九个改文字批换锁。

如果此轮不改变全局合同，则新台账使全部 182 批生产输入变化；三角色文件和收据的输入／输出 hash 又不能原地重签，且 assembler 每批只允许一个当前 accepted 链。**在这个具体合同下，546 条新收据是协议后果，具有技术必要性；“546 次重新审全文”则没有依据。** 可以由三个真实且互异任务批量负责机械生产、独立核承接和裁定，逐批给出明确处置，不需要 182 组人员任务。反审与裁定必须实际读取各自锁定上游及完整对应，不能由生成器代作 accepted。本文审的是准备版本，不能充作尚未生成的承接包反审。

逐项映射直接沿 proposal 的 `active_m1_batch_dependency_inventory` 补足，无须另造卡库。每批保留旧 P/C/A 文件锁、原收据／原 task、旧 manifest 摘要、旧 subject 与 scope 顺序；另保存本次实际前态的完整 canonical manifest 和最终候选 manifest。两者不得混称“原历史输入”。目前已核 producer 多仅保存旧 manifest 摘要，本次未证得所有历史 manifest 正文；有正文即按原摘要保全，缺失即明记。不能拿今天重算的对象填补历史，也不能据此宣称已有完整局部依赖等价证明。

新包保持未变 scope 的治理载荷和原论证归属，清楚引用原链；机械输入迁移说明单列。当前 hash、notes、issue_ids 或 review_status 实变的 scope 使用实际新载荷，不把旧文字加新 hash 宣称新通读。新任务只承担有界实施／组合复核和继承有效性；七裁已接受的校字方向不需要第八次文学汇总批准。以后若改用局部合同，必须另有旧／新依赖完整性证据和入口验证；本轮不把那个尚缺的实现变成合并前必建工程。

**实际需要核的差分范围。** 以下是内存复算的直接范围，不是排除跨章依赖的证明：

| 类型 | 范围及实施动作 |
| --- | --- |
| 正文实变 | 18 scopes，九批：V08-03／07／08／09／10／16、V09-06／07、V12-09。消费七裁精确载荷并继承未变部分。 |
| 两项新留疑 | 949／951、1056／1086 四 scope；949、1056 与改文重叠，故改文或新留疑合计 20 scope。V08-18 另因 1086 状态改变而须承接。 |
| 批界相邻输入 | 另有 M1-V08-02 的 SU898 following_scope 和 M1-V08-15 的 SU1054 following_scope 改变。加上九个改文字批，共 11 批存在 scope_inputs 字节差分。 |
| 其他前后邻段与跨章证据 | 九个批内全部 previous／following 差分已由标准 manifest 显现。七裁已列 review-context／跨章依赖仍须逐项核继承有效性；不能把“11 批加 V08-18”当作文学依赖全集。 |
| 全局机械依赖 | 四台账新旧差分及每批旧／前态／候选对应覆盖全部 182 批；无内容影响者继承原文学结论，不派全文重读。 |

949P31 只实施欧阳→一尘，原“两初一中”不变；GM3-M1-THREE-REALMS 同时关联 949P31／951P42，前者当前锚迁到 `B51A004E1823E19613C873EB22E93C4F35E33D1AADCBF44EEC5F37833B35C42F`，旧证据照存。1056P33／P40 沉→风须与 P29／P38 及1086P2留疑合并成同一 scope 结果。V08-09 同时消费青龙与 naming；V08-08 961／962 不漏。988 的 P13／P37 GLOBAL-0001、P16 GLOBAL-0111 和其他明确保全锚均已核不变。保留夜／叶的知识范围张力、战星野的思绪引语与未融合条件、终末数字的能力条件、黑衣人物未具名状态；这些来自七裁限制，不是本次新判断。

两个 unresolved issue 可记 accepted（接受保留疑问），四 scope 的最终状态应为 unresolvable。按现行 validator，这些行的 issue_ids 只列合法 unresolved-source-condition 问题；校名／道号 repair 另以 repair-applied、patch 和可读说明承接，不能混入而破坏未决校验。准备 proposal 的问题预览结构不统一，存在 `note`／`notes`、实施前后 relation 和仅 question 字段等差异，不能直接当 TSV 行导入。主任务沿既有 13 个局部发现键形成 11 修复、2 留疑的正式字段及关系；保留原论证、稳定去重，不增加问题数或裁字范围。这是必要格式落实，不是新一轮意义判断。

**M0 与恢复器：需要改的只是有界技术承接。** 当前旧 successor 的 registry 逆向函数仍可精确还原原 1734 行边界：838209 bytes，SHA `5D6D8E30C737084B96F8631F0B9C49CFEC0EB34681C38F0539C4DA5745F77109`，与旧 continuation 所锁一致。旧 `composite_authority()` 运行到 M0 schema 锁时拒绝：`M2 recovery successor M0 evidence has drifted: data/governance/schema.md`。schema 与 route 两条漂移已与 proposal 对回，旧七裁及旧 M0 三份 dossier 字节均保持。

另用现有 `m0_foundation_subject_sha256()` 检查漂移归因：当前值为 `EA9B798DD1FDF8255B6945F080F1BD1FEA99157CB3E7247FEBB5EFEB4482B9AC`；仅在内存将 schema digest 代回旧声明值，即精确复现已接受 v6 的 `45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7`。这是摘要归因试验，未恢复旧 schema 字节，未证明任何任意政策变化可豁免。route 不在此基础 subject 计算中，却在旧恢复器 locked_files 中。当前 M0 gate 锁组 verified，不等于当前 foundation subject 自动等于旧链。

因此不采纳准备稿任何可被理解为“再追加 M0 文学链才能更源”的路径。保留已接受 M0 v6 原输入、原责任、原 subject；本次真实授权及操作性 schema／route 差异由冻结的技术后继明确承接。技术说明核定语法／路由改变的范围，程序只验证其精确路径、版本、hash 和稳定基础投影；不能仅把旧作者挂到新政策 hash，也不能对未来任意 schema 漂移放行。`run_build` 的 M0 receipt 检查处（:12075）亦须消费该有界兼容依据；只修 recovery helper 会留下新的机械阻断。若真实基线、用途、语言、结构、来源政策或文学责任原则改变，仍按既有规则处理，不能混入这个技术分支。

准备稿要求“先在历史视图运行整个旧 helper”可作为有原字节时的复验方法，**不宜成为必须重新构造全套历史环境的工程前置**。本次定向 Git 查询未找到两项所需的精确旧版本，不能声称已恢复。新适配应直接验证原 incident／continuation／successor 的锁定证据、原链和可逆 registry，再分层验证当下技术差异与新源；无法证明的历史输入正文照实保留缺失状态，不伪造。需要声称原 helper 在历史视图通过时，仍必须提供原字节。这个边界不要求另建协调或恢复架构。

重新运行只读 `validate_nomenclature()`，原恢复边界仍准确：valid=false、1979 items，Chinese projection `2623E2C345F2331C29750FEF53337065CBD997463030C89D211F48F495527F01`，2190 errors，排序摘要 `078F30C44144B60849FA1030AAC8B50E2C8738169737D4A5E4B12E1984926D74`。它是前态历史诊断，不是 M2 放行。更源后另锁实际新报告及必要锚／状态／语义差分，不改旧 2190 或把旧139／167恢复批数当今次 M2 全范围完成量。

**主任务可执行的最小顺序。**

1. 再核四稿及实际正式前态；将现有输入和历史工件作非覆盖保全。使用真正隔离的候选根，不能只换 cwd，因为管线 ROOT 取脚本位置。登记13问题和必要关系，给25 patch绑定去重后的正式 ID；370旧记录、typo处置及 baseline 原样保全。
2. 在候选根以标准 build 生成，核新旧变化恰为25行、全部旧patch日志／段ID／结构保持、182批 scope 集合重算仍完整；比对本文预测 SHA。如需修正纯机械描述，独立记差异，不改七裁。索引采用已由第四稿纠正的 `build/corpus.sqlite3`，不再把 search.sqlite3 字样当内容阻碍。
3. 冻结四台账，逐182补全旧／前态／候选映射并生成三角色承接包。局部实变和已声明依赖的审理按上表及七裁做；未变scope明确继承。启用准备 guard。不同真实任务核冻结输出、完整继承对应和逐批处置，不能生成器自批或借本稿预签。
4. 在旧 helper 旁新增一个固定新路径／raw SHA 的边界适配，旧固定分支不变。新分支先把精确追加尾段及明示 status／notes 生命周期逆回本次1737行前态，核839933 bytes／SHA `6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB`；再沿旧三行转换验证原历史边界。只允许声明变动，原42条 stale及其他原行原样，作者／日期／输入／输出／行序不可动。M0操作性兼容、源迁移及五门锁三态在同一个现有后继说明中明确，无需另设 M0 文学批准层。
5. 形成完整 registry 候选：旧182活跃链546行仅关闭生命周期，实际新链追加；再由 `m1-assemble` 按唯一当前 accepted 链生成2093行。新包的scope subject、输入边、问题链接及独立中文QA全部通过后，才能办理M1的五项门锁。2283仅是无其他追加时的账本算术，不是允许删掉实际新增收据的固定边界。M2／M3独立验收保持原要求。
6. 用现有文件集替换函数受控单写入，晋升前再比前态SHA，晋升后复验并保存实际报告。`_atomic_replace_file_set()` 有进程内异常回滚，逐文件 os.replace 并不提供断电安全的多文件事务；既有非覆盖前态快照及明确恢复边界仍要保留，无需新服务。失败不把有后续追加的 registry 整份倒灌，也不将正式 stale 行重新改回 accepted。

实现验证至少覆盖：当前 manifest 与 producer／receipt 不同即失败；未声明全局或邻接差分失败；旧新两个当前 accepted 链失败；尾段重排、未声明 notes 变化、身份或 provenance 变化失败；精确逆向 hash 成立；25行以外变化失败；949／1056组合及988／962旧patch保全成立；M0兼容只接受冻结的技术差异；新恢复边界保持旧事故诊断并单列新源影响。真实新载荷未形成、实际新 build／最终QA未跑前，不把任何准备 null 改成 valid。

本次只新建本文件，未改源、正式表、patch、receipt、gate、代码、旧锁稿或宿主文件；未派生任务。交付冻结即停止。M4／TP5及翻译均不启动。
