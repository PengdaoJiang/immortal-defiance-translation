# TR-V09 SU1123–1130 — C 实读范围与限度

task_id: `01a1aee6-fc15-7b40-98cd-8458fcac3dae`，取自本 job `stdout.jsonl` 首条 `thread.started`。角色仅独立 C；P `01a1aed5-8f80-7171-bb29-9e91ea17e997`。本次实际读取与下表相符；不承别人读过即自己读过。

## 正文和独立英语顺读

| 源单元 | 全量双语实读 | 段数 | 题名及实际注 |
|---|---|---:|---|
| SU-001123 | P0001–P0053 | 53 | Snow；完整 unit notes；P30 完整四界注 |
| SU-001124 | P0001–P0049 | 49 | Rain；完整 unit notes；无非空段注 |
| SU-001125 | P0001–P0044 | 44 | Zeng Niu；完整 unit notes；无非空段注 |
| SU-001126 | P0001–P0056 | 56 | The School of Return to the Source；完整 unit notes；P20 完整许芸／孙芸注 |
| SU-001127 | P0001–P0059 | 59 | Lü Yanfei；完整 unit notes；P41 完整卢海／卢迪注 |
| SU-001128 | P0001–P0051 | 51 | Essence-Soul；完整 unit notes；无非空段注 |
| SU-001129 | P0001–P0058 | 58 | Purple Vapors from the West；完整 unit notes；无非空段注 |
| SU-001130 | P0001–P0054 | 54 | Rainbow；完整 unit notes；无非空段注 |

合计424唯一段、八题。八份 unit notes 均为领域 production-notes 引用，该原件已全文实读，包括早期 pending、1126-r2、1130-r2 和1123最后闭合，按有效先后消费而不删除历史。

本次以 Git `edb8cca217b424e02b647f79716cbddfaba9e7fc` 八个基底对象，在内存准确施加 P changes 数组四个 en after 后显示逐段源／译。中文按实际 paragraph_id 取 zh_critical；八个源单元完整实际 JSON 记录同时显示并读到题、章号、边界、段数、哈希、flags/patch_ids，未把 source_line 当物理行号。

其后另作完整英语顺读，依次1123–1124（102）、1125–1126（100）、1127–1128（110）、1129–1130（112），总424，不夹换其他候选。八题、所有 unit notes、三个实际非空 segment notes 均再次显示、阅读。四个差分段和420未变段全部读到，不按变更抽样。未保存整片中英副本或新增候选文件。

接口另计八段：SU1122 P64–68 和 SU1131 P1–3 的 generated Chinese 与指定相邻英文输入。只检验逃路／离域与到场／战后相接，不审邻章其余段，不赋予邻章接受。

## 完整有效 P 与适用旧链

1. `data/editorial/m6/v09/read-1123-1130-20261106/job-01/` 下 producer-reading.md、changes.json、input-locks.json、output-locks.json 四件全文实读。首次组合工具显示产生的截断不充作阅读；input-locks 和 changes 随后单独完整显示。P output-locks 的准确基底／逻辑候选及三个输出锁均独立校验。
2. 根 AGENTS、translation-production、translation-style-guide、taste-profile 全文读。初次并行显示在风格部分截断，style/taste 另行完整显示补齐；production 的完整正文已读。只读用户摘入的现行状态／暂停边界，不读整 continuation 或其他角色待办。
3. 本片 M5 production-notes 全文读；其开头在首次总显示中被截断，随后前52行完整补显，含先前责任与1124。卷 `v09-1459-1467/volume-producer-dossier.md` 读 L1–75 的身份／输入继承，L97–132 的完整注及卷首接口，L199–末尾限制。那些卷级概括不作为邻章全文阅读证据，不扩大本任务分母。
4. `local-issues-01/producer/producer.md`、`proposals.jsonl` 唯一完整记录、`counter-review/four-realms-C.md`、`adjudication/four-realms-A.md` 全文实读。完整 carrier、整注、三 limits 与 SU1123P30 实际对象共同审查；不把旧 pending 视为本片仍待闭合。旧 AY/PLACES 引文按有效本地链继承，未递归重开其全包。
5. `read_judgment_view` 逐一验证指定 reading 文件与其明定 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 原对象等价；不是仅读未展开引用包装。MATERIALS `/item_records/141`、OTHER `/item_records/14`、ABILITIES `/item_records/22` 各项完整展开内容实际阅读，包含有效原判断、旧竞争项、当前主选、n2/n3/n4、用法条件和声源限度。对应各当前 A 的 `/item_adjudications/141`、`/14`、`/22` 完整实读。并消费 MATERIALS 原 producer-choices L150、ABILITIES 原 producer-inherited L96/125/415/744，未将纯映射字段当作文学理由。
6. 0080 `/item_records/81` 实读完整 current_original_P_interpretation（含 full_effective_literary_record 与全部 overrides）、actual_uses、exact_current_projection、n2/n3/n4、主选及继承优先级。effective chain 的 interpretation 与 n3 内该对象逐对象相等，故不重复显示同一对象；未将 current_original_P_operations 全包或1219段落纳入本次阅读声明。明确领域 `0080-rework-nine-current-uses.jsonl` 中1126P9/10/14/16/17五条完整 before/after/condition 已读；有效 rework A81 的 reason、counter_review_disposition、current_counter_review_as_locked、五条完整 nine_uses 分支均读，A 的 original_P_interpretation 与已读 P 完整对象相等。next-locals 当前 A81 完整读，继承当前闭合，不采旧异人排除或 P10 的性情比较概括。
7. TECHNIQUES dispositions L57/446/573/591–593 完整六行，涵盖定令及择／泽两表面；ALLUSIONS group-adjudication G03 完整节及 usage-adjudication U035 完整节读至下一同级标题。搜索时附带显示的其他索引上下文不计作额外正文阅读。

reader 的首次定点调用曾误把 item_id 当局部序号而产生 StopIteration，随后以输入所指 JSON 数组下标 `/81` 等准确读取；一次将 operations list 当 dict 的显示尝试亦中止。两次失败均未形成文学覆盖声明；之后完成上述实际所需读域及校验。未用全局 hash 搜索、旧 build 恢复或新位置别名寻找原件。

## 本次实际用法与处置接口

完整文学理由见 counter-review.md，此处仅标示原判断在候选中的落点：四界完整配对为1123P30，星域关系延至P33–44、1127P47和1128P44；Selection/Favor 为1124P25–31，1128P41普通回述；Beishui Wine 为1125P23并同读P20–24；Xu/Sun五处及1126P20整注、P21以后行动连续；感知边界为1126P35与1127P6–9/19/25/28/45；Hold 为1127P59、1128P1–14、1130P41–43；西来题与1129P52–58/1130P4–14/21的方向对应；Summon the Rain 为1130P40/P49；器阶为1130P49。所需实际英文全在424段中完整消费，无需用全史检索代替它们。

## 有限机械核验与责任限度

核验 P 四件实际 bytes/SHA、所有选用直接文件身份、八基底 Git 原始 bytes、四 changes before／pointer／target_segment_id／source_paragraph_ids、八候选 canonical JSON 校验、源单元及段锚哈希、424唯一顺序覆盖、四变／420不变、八题及三个完整段注与其他字段不变。完整四界 carrier/note 同 proposal 逐字校验。技术验证只服务本片准确对象，未跑全库 QA 或 stage freeze，亦不代文学判断。

源正文与目标基底始终只读；唯一新增四件是当前授权领域 job 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json，仅通过 apply_patch 写入。宿主文件不改，旧锁不改，必要原件不复制。输出锁前三件供下一角色按准确版本阅读，不冻结全库或取代正式接收。

没有外访或既有英译／平台资料，没有派生、互投、安装、表格／收据写入、Git 或远端操作。现行三全书源疑及 mandatory 注只保既有边界，本片实审并不宣称完成全书源疑检查。无新增 dependent hold；M6 完成后停止的总边界与本 C 交根即停的局部边界同时有效。
