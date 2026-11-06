# TR-V08 SU875—882：C 实际阅读范围

C 身份为 `01a1aeca-348c-7033-be37-303c72771e51`，来源是本 job 的 `thread.started`。本记录区分本次新读、有效旧结论的继承及未读取的范围；文件身份核验不等于文学全文阅读。

## 本次完整新读的候选

| 单元 | 中文 zh_critical 与候选英语逐段对读 | 另一次候选英语完整顺读 | 章题与 notes |
| --- | --- | --- | --- |
| SU-000875 | P0001—P0066，共 66 段 | T0001—T0066 完整 | Return；unit.notes 及全部 segment.notes |
| SU-000876 | P0001—P0046，共 46 段 | T0001—T0046 完整 | The Big-Headed Boy；unit.notes 及全部 segment.notes |
| SU-000877 | P0001—P0056，共 56 段 | T0001—T0056 完整 | A Servant；unit.notes 及全部 segment.notes |
| SU-000878 | P0001—P0059，共 59 段 | T0001—T0059 完整 | Coming Home；unit.notes 及全部 segment.notes |
| SU-000879 | P0001—P0057，共 57 段 | T0001—T0057 完整 | Thank You, All of You；unit.notes 及全部 segment.notes |
| SU-000880 | P0001—P0055，共 55 段 | T0001—T0055 完整 | The Great Dynasty；unit.notes 及全部 segment.notes |
| SU-000881 | P0001—P0055，共 55 段 | T0001—T0055 完整 | Fury；unit.notes 及全部 segment.notes |
| SU-000882 | P0001—P0053，共 53 段 | T0001—T0053 完整 | Corpse Yin School；unit.notes 及全部 segment.notes |

合计 447 段、八题。双语视图分单元完整输出、阅读；英语第二遍按 875—876、877—878、879—880、881—882 连续顺读。均不是五个差分的抽样。447 段按 C 处置分为：支持五个 P after；其余 442 段中 441 段保留，879P35 一段须局部修订。计数不是接受票数。

中文以 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的 paragraph_id 选取 zh_critical，另完整读 `source-units-8E0A7047DCB2.jsonl` 的八个对应记录及题名；source_line 仅作源定位元数据，不作 JSONL 行号。程序扫描文件以选出记录不宣称通读全书。critical TXT 仅校验身份，不用它另起行号或补字。

英语基底只从 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 的八个精确路径读取。核对应 P 输入锁后，逐条核 `changes.json` 的 path、target_segment_id、source_paragraph_ids、field=en 和完整 before，再内存应用五个 after。非 en 字段、其余 442 段、八题和 notes 均同基底。未存全章候选镜像。

八个 unit.notes 均指向 `data/editorial/m5/local-20261029/v08-875-882/production-notes.md`，该文件含 2026-10-30 后继附注已经完整读。447 个 segment.notes 全部检查，非空的 875P24、882P20 完整阅读，并将两个完整 en+note 同有效旧提案比对；空值也未因只查非空项而跳过。

## 邻接及职责文本

另完整双语读 874P54—57、883P1—3，共七段；相邻英文题名亦在所读视图内。只用于前后连续性，不计入 447，不延伸到 883P4 以后，也不授予邻接段 M6 接受。

完整阅读 `AGENTS.md`、`docs/workflow/translation-production.md`、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md`。未默认全文读取 continuation；使用派工所给现行状态、暂停边界及本份具体权限。没有读取别的角色 backlog。

`data/editorial/m5/local-20261030/v08-1067-1074/volume-producer-dossier.md` 的本次阅读为文件物理行 1—39、43—78、87—91，落实卷级责任、声音／披露条件、mandatory-note 依赖及非接受边界；不声称该 dossier 全文或其他卷段的新读。

## 本次完整消费的 P 与两条局部旧链

`data/editorial/m6/v08/read-875-882-20261106/job-01/` 中 `producer-reading.md`、`changes.json`、`input-locks.json`、`output-locks.json` 四件完整读，并校验准确字节。初次组合输出不足以承载全文的部分已以单件输出补齐，未把截断显示记作已读。

M5 共同目录 `data/editorial/m5/local-20261029/v08-875-882/` 下：

- local-issues-01：producer/producer.md、producer/proposals.jsonl、counter-review/counter-review.md、adjudication/adjudication.md 四件全读；有效原提案及 A 分别为 AED6D5D4…、9D42AEAD…。
- local-issues-02：producer/producer.md、producer/proposals.jsonl、producer/producer-p2.md、producer/proposals-p2.jsonl、counter-review/counter-review.md、adjudication/adjudication.md 六件全读；实际有效 P2 及 A 分别为 38D86062…、E93A082E…。P1 已被覆盖，只作读链前态。

完整 SHA 由本 job input-locks 指向锁定 P manifest 的 /inputs/19—28，不复制旧链正文。两条当前 en+完整注已与其有效提案匹配。本次新增的是对实际所在场景、竞争读法及继承条件的反审；未产生新的源修补、旧链重裁或 M7 呈现认证。

## 命名原件的实际新读选择

所有路径均为 `data/nomenclature/batches/attempts/` 下现存原件，具体内容身份由锁定 P manifest 的 /inputs/29—57 给出。本节编号是零起始 JSON 数组下标，不能误作 item_id 或源段编号。

现行包的 P 路径形为 `M3-N2N4-20261011-{包名}.cultural-20261022.producer.reading.json`，A 路径形为 `M3-N2N4-20261011-{包名}.cultural-20261022-adjudication/adjudication.json`。

| 包名与数组下标 | P 实际阅读 | A 实际阅读 |
| --- | --- | --- |
| TITLES 53 | /document/item_records/53 完整；遇原件引用按其精确 path／pointer／SHA 读回对应内容 | /item_adjudications/53 完整 |
| SPECIES 86 | /document/item_records/86 完整 | /item_adjudications/86 完整 |
| CULTURE 25、26、143、150、205 | 每条 exact_current_projection 下 item、selection、rendering_candidates；n4_system_review；effective_inherited_literary_chain | 对应 item_adjudications 条目完整 |
| SPECIES 18 | 同上五部分 | 对应条目完整 |
| TECHNIQUES 23、61、66、351、352 | 同上五部分 | 对应条目完整 |
| ABILITIES 4、12、75 | 同上五部分 | 对应条目完整 |
| TITLES 58、262、263、264 | 同上五部分 | 对应条目完整 |

出现 `original_record_ref` 的上述字段按原件给定的明确地址与 JSON Pointer 读取，并核哈希；未按哈希全局搜索。读到的旧 JSON 片段逐一列在 input-locks 的 resolved_original_records，未将整份旧生产表误记为全文读。TECHNIQUES66/351/352 及 TITLES58 的组合显示中不足部分已分别补读，最终以上各选择完整。所见旧记录及条目概述中不适用于当前场景的内容，不自动成为本片正文事实。

另外实际读：

- WANGLIN.final-m2-promotion-20261018 的 producer /item_records/6 与 adjudication /item_adjudications/6，完整，包括该选择内继承的旧判断。
- M3-species-20261007-complete/producer-inherited.md 第 199 行；同目录 adjudication.md 全文。
- M3-cultural-20261011-complete/P-BZ-producer.md 第 20 行；P-BZ-use-decisions.md 第 29、37 行。
- 同目录 P-BL-producer.md 第 71 行；P-BL-use-decisions.md 第 61—75 行。
- M3-techniques-20261011-delegated-final/dispositions.tsv 第 25、63、68、353、354 行。
- M3-abilities-20261007-complete/producer-inherited.md 第 237、253、397、405 行；counter-item-review.md 第 11、19、82 行。
- M3-cultural-transfer-20261022-evidence 下 P-other/southern-dipper-award-titles-20261018/producer.md、C/astral-nine-20261018/counter-review.md、A/astral-nine-20261018/adjudication.md 三件全文。

这些行号仅用于所列普通文本原件，均从 1 起算；与中文 source_line 的含义无关。没有借标题相似去接读其他包或整个历史。命名准根按其现行条件继承，当前全片实际用途另行读审；外部 URL 及访问日期保留在原件，本 C 未访问外部来源。

## 核验与未决

P 锁中的 58 个直接原件均核 bytes/SHA；内容阅读程度以上述选择为准。八个源单元记录的段数、次序、source_critical_sha256 与准确英文基底核对；447 个源锚逐一匹配。source-unit 顶层 patch_ids 与逐段 patch_ids 是不同层级，逐段读的是已生成的 zh_critical，未因单元顶层空列表忽略已生效补丁。

首个 thread.started 仅取真实身份记录，未把持续写入的 stdout 整文件作为冻结输入，也未读取其后模型流水。未读 owner 身份给自己签名。

完整意义处置见 counter-review。仅 879P35 有新英文修订依赖；875P24 与 882P20 的旧竞争、信息损失及完整注继续有效，三项全书源疑及片外 mandatory notes 不因本次完成消失。没有全库 QA、安装、正式收据、Git 写入、全卷再审或 M7；未派生、互投、创建协调自动化。C 完成仍待独立 A 对准确有效链作显式处置。

