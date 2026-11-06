# M6 SU466—473 A 实际阅读范围

2026-11-06，Asia/Shanghai。A `01a1af61-94f9-7272-91fd-0ef194bef6f3`。身份取本job宿主首条thread.started，不用owner或环境继承ID。P `01a1af35-f569-7940-ba2f-6bbf27aa4ed2`、C `01a1af4d-3ea8-7032-ac63-29d95002f0cd` 各首条身份也已核对。模型请求为Astra/xhigh/default，没有降级或派生。

本文只登记本人实际读过的范围。P/C清单的其他记录是已见的清单条目，不因此计为本人读过对应原件。完整处置见 [adjudication.md](adjudication.md)，准确内容身份和reader见 [input-locks.json](input-locks.json)。

## 正文的两轮阅读

第一轮按466至473连续顺序逐段显示并阅读zh_critical与候选en，完整读各段patch_ids，八个完整source-unit记录的题头/锚点/patch信息和八个目标unit的题目、notes及字段。第二轮在第一轮全数完成后，重新按466、467、468、469、470、471、472、473顺序，完整连续阅读候选英语。第二轮不是重读十六处改动或工具自动计数。

| 单元 | 完整双语段 | 另轮完整英语段 | 改动 | 原值保留 | 题目/notes |
|---|---:|---:|---:|---:|---|
| SU-000466 | P0001—P0069：69 | 69 | 0 | 69 | 完整 |
| SU-000467 | P0001—P0059：59 | 59 | 0 | 59 | 完整 |
| SU-000468 | P0001—P0060：60 | 60 | 0 | 60 | 完整 |
| SU-000469 | P0001—P0060：60 | 60 | 3 | 57 | 完整 |
| SU-000470 | P0001—P0055：55 | 55 | 7 | 48 | 完整 |
| SU-000471 | P0001—P0062：62 | 62 | 2 | 60 | 完整 |
| SU-000472 | P0001—P0055：55 | 55 | 1 | 54 | 完整 |
| SU-000473 | P0001—P0054：54 | 54 | 3 | 51 | 完整 |
| 合计 | 474 | 474 | 16 | 458 | 八题、八unit.notes |

候选以八个显式Git原件加P十六完整after在内存组成；没有写候选镜像。题头原文及源单元结构直接取历史source-unit文件，段文按paragraph_id从历史paragraphs文件选择。source_line仅为源行号，不作为JSONL行号。474个segment均无notes键；八个unit.notes都指向同一49381-byte领域production-notes，已全文阅读，包括三处必注和其他完整说明，未以零segment.notes免读。

另外双语读当前SU465 P0060—P0069及SU474 P0001—P0003，共13段，仅核接口。两邻source-unit元信息为锚点核对而读，不计邻章接受或整章阅读。没有惯例扩读整邻章。

## 当前 P/C 锁链

全文读 `data/editorial/m6/v06/read-466-473-20261106/job-01/` 的producer-reading.md、changes.json、input-locks.json、output-locks.json；全文读 `data/editorial/m6/v06/counter-466-473-20261106/job-01/` 的counter-review.md、reading-scope.md、input-locks.json、output-locks.json。遇显示截断后按相关部分重读，最终四加四原件内容完整。P对after的确认及C实际读域、未读项、理由限缩均读，不只看支持结论。

P input原件44058 bytes / `40EFF457C26D18F360ADDFF6B64C922C8084790603C96281C2F38B063B74A0E8` 作为下文D/N编号的准确记录表；D指其domain_inputs零基索引，N指nomenclature_selected_inputs零基索引。每个记录直接给领域路径、whole-file bytes/SHA及必要Git版本。本份不重嵌整张上游原表；本份input对实际读取对象有明确pointer，引用不替代实际阅读。

## 规则、M5和原理实际读域

| P input记录 | 本人实际阅读 | 用途 |
|---|---|---|
| D0—3 | AGENTS、translation-production、translation-style-guide、taste-profile全文 | 权限、文学职责、风格和审裁要求 |
| D4 | 按ID选474本片段及13接口段zh_critical/patch记录；另核whole-file身份 | 源文及锚点，不声称读全书源文件 |
| D5 | 八个完整本片unit记录及两个邻unit元信息 | 题头、段数、hash、patch与接口 |
| D7 | L1—37、63—76、103—110、132—144 | 卷级继承责任和本片相关条件 |
| D8—9 | production-notes.md与ancestor-bounded-correction.md全文 | 八unit所指整注；有效Ancestor限制 |
| D10—14 | three-combat-calls原P、P2、P3、C、A全文 | 三口号、阶段撤回、文化竞争、现场前缀 |
| D15—17 | two-source-surfaces原P、source-C、source-A全文 | 白薇/伟、朝问道/失解完整限制 |
| D18—20 | gleam原P、C、A全文 | 从而有过的损失和悬置 |
| D21 | L74—85、109 | 465试炼接口原理 |
| D22—23 | PLACES原P L300—306；use-review L416—421 | 紫云阁/紫林阁实际地方用处 |
| D24—26 | TITLES item-A L80、102、280；A L1—30、47—60；AY原P L241 | 相关称谓/祖与师承原理 |
| D27—29 | PERSONS current-decisions L17；item-review L14；A全文 | 涂司整名、非姓氏拆分 |
| D30—32 | ABILITIES原P L391—400、439、618；item-C L12、53；A全文 | 灵力、道心相关原理 |
| D33 | TECHNIQUES dispositions L56、594—595 | 相关术法根和本地限制 |
| D34 | SPECIES decisions-final L19 | 敬天兽及命名边界 |
| D36—39 | CULTURE P L76、96；use-decisions L254—262、425—429；C L25、30；A全文 | 魔道、道心及文化路线限制 |
| D43—44 | editorial_delta.py L7766—7836；novel_pipeline.py L3090—3133 | 使用已有精确reader和字段QA规则；导入已有hash函数 |

上述是内容范围，不是要求下游打开整份旧任务树。D10—20旧链完整读后，保留各原件实际责任与最终条件；本A只判当前实际用处，不重签上游。D7的其余章节、D6前片input导航、D35器物整件、D40—42组织/度量原件未作本次文学阅读。相关未变用法的有效局部条件取已经全文读的M5本片笔记、P/C及必要旧链，不宣称所有历史表或整包已重读。

## 名称所选记录及准确reader

P所列nomenclature producer通过显式Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 的原路径读取，当前C/A取manifest指定领域原件。统一调用已有 `scripts.editorial_delta.read_evidence_selection`，给准确path、whole SHA、commit、JSON pointer；没有按hash全局找文件、恢复旧树或建别名。下列每个所选索引的C `/item_reviews/i` 和A `/item_adjudications/i` 都全文读，包括原理、继承说明、限制及处分。

| N记录及索引i | 实际P读取 | C/A |
|---|---|---|
| N0 PLACES：56、57 | exact_current_projection中的item、selection | 各完整记录 |
| N1 TITLES：22、139 | exact_current_projection中的item、selection | 各完整记录 |
| N1 TITLES：169 | 完整/item_records/169 | 完整记录 |
| N2 ABILITIES：5 | 除actual_uses和完整projection以外的顶层全部；projection内item、selection、name_analysis、promotion | 完整记录 |
| N2 ABILITIES：46 | projection内item、selection | 完整记录 |
| N3 PERSONS：7 | 同N2/5的顶层及projection选择 | 完整记录 |
| N4 CULTURE：14、19 | 同N2/5的顶层及projection选择 | 各完整记录 |
| N6 TECHNIQUES：54 | projection内item、selection | 完整记录 |
| N8 SPECIES：15 | projection内item、selection | 完整记录 |

P input `/additional_git_inputs/0` 另以显式Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb`，whole SHA `DFC8C8CCDDD4F03B77C4BD9738DF1B4BFA410D272C17568CBF325B4E9FE03FCB`，`exact-P-scope-handoffs.jsonl`第170行、pointer `/effective_sources/strategy_P`，读取完整AH261记名弟子原P原理。所含历史地址仍是历史，不恢复旧build。selected P里的历史actual_uses整表未重读；本片真正实际用处在上述474段全部读，相关原始论理另按D22—39实际读。

N5/N7/N9/N10/N11/N12以及其余未列索引没有本次原件阅读声明。列表存在或hash核过不算阅读。没有查现成英文版、外部平台目录或网页；继承旧外部引证不等于本次重新访问。

## 窄核、局限与自读

本人窄核范围为准确输入原件、八个Git unit、两接口当前文件、source/target/pointer/before/after、474段全覆盖、八题及notes、八候选语义hash。没有全库QA/tests、源重建、安装或Git写操作。源全文件hash仅校身份，不计全文件文学阅读；算法不代替意义判断。

A支持十六改、保留458段和八题，但明确处置P/C旧句错误诊断的过强部分，纠正C说明中“屠司”字误为“涂司”，并保持三处整注的损失/推定成本。三处全书源疑、mandatory notes和未变有效A条件继续存在，无新增本片hold。

adjudication.md、reading-scope.md、input-locks.json均在本份授权领域目录首次写入；首次output锁前由本人全文回读最终准确三件，确认后才冻结。output-locks只锁三件，不自锁、不锁宿主可变日志；manifest自身bytes/SHA另行报告。只交根最终窄QA/安装，不签邻章或整卷，止于SU473。
