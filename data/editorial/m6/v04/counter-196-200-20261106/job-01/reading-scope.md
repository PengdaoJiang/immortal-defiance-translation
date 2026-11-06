# TR-V04 SU196–200 — C 实际阅读范围

counter_reviewer_task_id: 01a1aee6-fc00-7363-99f2-a0df572ade98  
producer_task_id: 01a1aece-5dde-7f92-bff2-add001077b7e  
date: 2026-11-06  
coverage: 完整双语488段、五题、全部notes；候选英语完整连续复读488段；另读边界11段。

本表是本人实际完成的范围，不把 P 的阅读声明转写成本人的阅读证明，不把文件哈希成功写成全文阅读。结论和理由在 counter-review.md；必要输入身份引用已有精确领域原件，由 input-locks.json 锁定。无新正文镜像、全链展开副本或全库QA。

## 本职规则与 P 提交

根 AGENTS.md 已在本任务完整读过，当前同版不再全文重复读取。docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md 全文实读。后来为判断200P101动作遗漏，另定点回看后两件有关动作、条件、重复和偏好不自动构成错误的条款。未读整个 continuation entry 或其他角色待办，授权边界来自派工所给摘录。

P 目录为 data/editorial/m6/v04/read-196-200-20261106/job-01/。producer-reading.md、changes.json、input-locks.json、output-locks.json 四件完整实读，按派工准确 bytes/SHA 核准。较长工具输出中未显示全的必要部分已定点补读，未将截断当完成。P reading 的第53行与 changes 的第95行另回原文核实两处说明错字。

## 正文、题、notes 与边界

| 单元 | 中文与候选英文双语读域 | 后续完整英语连续顺读 | 中文题／英文题 |
| --- | --- | --- | --- |
| SU-000196 | P0001–P0099 / T0001–T0099，99段 | T0001–T0099 | 云天宗 / Cloudheaven School |
| SU-000197 | P0001–P0047 / T0001–T0047，47段 | T0001–T0047 | 奢侈 / Extravagance |
| SU-000198 | P0001–P0150 / T0001–T0150，150段 | T0001–T0150 | 故人 / An Old Acquaintance |
| SU-000199 | P0001–P0091 / T0001–T0091，91段 | T0001–T0091 | 惆怅 / Melancholy |
| SU-000200 | P0001–P0101 / T0001–T0101，101段 | T0001–T0101 | 罗月 / Luo Yue |

源读取 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl，以 paragraph_id 取 zh_critical、patch_ids；五条 source-unit 完整记录读取 data/source/history/source-units-8E0A7047DCB2.jsonl。没有以 source_line 当物理行号，没有把来源清理日志当小说。五单元标题、单元 critical 对应和段序也核验；整书 critical 身份是派工给定的 B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0，不宣称本次读过整书或重建其内容。

有补丁的七个本范围源锚均实际按生成后 zh_critical 阅读：196P24；198P91/P100/P126/P142；199P66；200P51。准确 patch_ids 表沿 P input-locks.json 的 /chinese_source_files/0/read_scope/nonempty_patch_ids 引用；本次没有新增或改写补丁。

英文五基底只来自 edb8cca217b424e02b647f79716cbddfaba9e7fc 的明确同路径 Git bytes。将已核七项 en after 在内存应用，随后按196→197→198→199→200顺序读完整英语，不把七处差异校读称为全读。五份JSON所有单元字段及全部segment字段均检查；只有单元级 notes 指向 production-notes.md，无segment notes。

边界读取当前已安装195P92–96（对应33340B / CFC96E60EEACBC50BFC8590DF7D4AC3136FA22CCB3FAACC9A740CC209A31C4FB）及201P1–6，共11段中英。正文读毕又定点回看这些边界与200P101，确认修订影响及空间名接口。未读201余文，不授195或201接受。

## M5 本范围有效材料

共同目录 data/editorial/m5/local-20261028/：

- v04-366-373/producer-registration.md 全文；volume-producer-dossier.md 只读职责及相关范围，含行5–16、37–53、69–80、160–165、202–214、234–250及相关标题定位。继承五单元作者与卷作者的原有责任，不据旧路径安排人员或要求恢复旧地址。
- v04-196-204/production-notes.md 的本范围完整适用说明与后继：行1–24、70–245、301–328、345–387。包括五条局部结果、SU198 first release、末尾有效确认及321–323完整 mandatory source-conflict note；未把同件内SU202–204其余说明算作本次正文阅读。
- v04-196-204/voice-gaze-repair.md 的行1–158及215–243，涵盖本范围十九处最终修订及确认。开头范围说明包含其他单元名称，仅作限制说明；未据此审读它们的正文。

以下五组位于 v04-196-204/local-issues/。各组全部列明原件均实读全文，路径／bytes／SHA直接沿 P input-locks.json 的 /effective_local_chain_inputs/0 至 /4，不在本件复制既有整表或旧意见全文。

| 组 | 完整实读的生产、后继、反审、审裁 | 对读最终正文 |
| --- | --- | --- |
| tiansun-pill | producer/tiansun-pill.md；counter-review/tiansun-pill.md；producer/tiansun-pill-p2.md；counter-review/tiansun-pill-p2.md；adjudication/tiansun-pill.md | 196P4 P1、P5 P2 |
| dragon-child-cauldron | producer/dragon-child-cauldron.md；counter-review/dragon-child-cauldron.md；producer/dragon-child-cauldron-p2.md；producer/dragon-child-cauldron-p3.md；adjudication/dragon-child-cauldron.md | 197P27–33；P31 P2，其余P1；P3撤回说明 |
| wang-tong | producer/wang-tong.md；counter-review/wang-tong.md；producer/wang-tong-speaker-p2.md；counter-review/wang-tong-c2.md；producer/wang-tong-speaker-p3.md；producer/wang-tong-speaker-p4.md；adjudication/wang-tong.md | 198P130/P145 P4；P148 P3及完整注 |
| dragonrock-zhi-remnant-land | producer/dragonrock-zhi-remnant-land.md；counter-review/dragonrock-zhi-remnant-land.md；producer/dragonrock-zhi-remnant-land-p2.md；counter-review/dragonrock-zhi-remnant-land-c2.md；producer/dragonrock-zhi-remnant-land-p3.md；adjudication/dragonrock-zhi-remnant-land.md | 199P72/P73 P3 |
| cheng-ling-cloud-bells | producer/cheng-ling-cloud-bells.md；counter-review/cheng-ling-cloud-bells.md；producer/cheng-ling-cloud-bells-p2.md；adjudication/cheng-ling-cloud-bells.md | 200P12 P2；P17/P22 P1 |

总计27件完整链原件；相关17个最终段落完整en与上述最终P原件相符。实际独立处置包括旧稿撤回、C/A分歧及未决，不由此表的“读过”两字代替。

## 名称和实际用法的限定原件阅读

四个 .reading.json 只读取其 reader 元数据及必要指向，不把大包装全文列为阅读范围。均按明确 source_git_commit 340d9c4e502b9ae3a60f0f9593f50b4d82941674 读取指定领域原件，不恢复旧 build，不按hash全局找。完整身份表沿 P input-locks.json 的 /nomenclature_readers；当前 A 身份表沿 /nomenclature_current_adjudications。

| reader 所指生产原件 | 实际读域 | 当前 A 实际读域 |
| --- | --- | --- |
| M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.json | /item_records/10 完整项：NOM-000091 | 对应 adjudication.json /item_adjudications/10 完整项 |
| M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023.producer.json | /item_records/14、/item_records/374 完整项：NOM-000215、NOM-002863 | /item_adjudications/14、/item_adjudications/374 完整项 |
| M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json | /item_records/267 完整项：NOM-002154 | /item_adjudications/267 完整项 |
| M3-N2N4-20261011-0080.next-locals-20261025.producer.json | /item_records/21 的有效选择、姓名结构、论证和限制；顶层 /final_binding_and_inheritance。未逐字读该项庞大的 effective_inherited_literary_chain 内嵌历史数组，不声称重审全链 | 有效 representation A 全文及下列实际用法原件；非重新裁定整包 |

P input-locks.json 的 /nomenclature_necessary_originals/0–17 已给下列准确领域路径及身份。这里只列本人真实选读位置，未逐层复制整表：

| 数组索引／原件 | 实读位置 |
| --- | --- |
| 0 artifact-naming.md | 天逆完整条目第187行；相邻适用说明第154、162、168行等相关限制，未声称全件阅读 |
| 1 artifacts 原 C review.md | 第21、104行相关完整处置 |
| 2 同 C literary-tradeoffs.md | 第9行完整天逆得失 |
| 3 artifacts complete/adjudication.md | 第1–22行，含天逆适用处置 |
| 4 techniques delegated-final/adjudication.md | G5第76–81行，明列本次两个实际锚 |
| 5 同组原 P use-rules.md | 第30行完整规则 |
| 6 同 P selections.tsv | 第16、376行完整记录 |
| 7 同 P producer.md | 第37行神道分流判断 |
| 8 原 C counter-review.md | 第81行完整G5处置 |
| 9 同 C item-review.tsv | 第16、376行完整记录 |
| 10 0080 representation/adjudication.md | 全文27行 |
| 11 places 原 P use-review.md | 第159行完整 Xianyi lands 用法 |
| 12 places 原 C additional-uses.md | 第21行对应处置 |
| 13 places additional-adjudication.tsv | 第14行完整相关 A；实际hash为3BA6AB… |
| 14 materials producer-choices.md | 第29行药名相关项、第168行灵液项 |
| 15 materials producer-usage.md | 第21行来源边界；其旧F1/F2排除须同后继C/A读 |
| 16 materials counter-review.md | 第26行R2及第44行相关范围 |
| 17 materials adjudication.md | 第1–17行，含R2接受处置 |

Luo Yue 的 P51 两项实际用法另外按 /luo_yue_actual_use_original 指定 Git bytes，读 data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013/actual-use-current.jsonl 第43、44、530、531、1015、1016行，共六条完整记录及其 P/C/A 投影。它们支持昵称到师姐的改口，不把历史许可短句变成删掉当前老人家笑点的指令。本单元全名、简称、题及P51–52都已在完整双语读域内实看。

上述引用只用于本次实际名称、用法和限制，不宣称重新阅读或审裁整个M3包。没有外访、现成英译、平台目录或未明示的历史依赖。

## 窄核结果与阅读限制

已核五基底准确 Git 长度及SHA，当前工作区版本在核验时也与之相符；七before及完整source数组唯一匹配，合成只改七en，481段其余正文及全部非en字段原样。488个源锚唯一且顺序正确，99/47/150/91/101段数与五条source-unit相符；十九声口After片段及17个局部最终整段均匹配。P manifest 所明列74个文件记录按准确工作区或明确Git版本完成身份核验；文件身份全件核验不扩大上述实际文学读域。

只读取指定域中必要原件；没有复制整章候选、改源、改正式表、写收据、安装、Git写入或外传。M5的接受及原历史身份仍按原责任继承，不意味着本次M6通过。C发现的200P101问题及P说明两处错字详见 counter-review.md，其余未决和注也在那里明确处置。

本人确认此范围如实、前三件内容为本次最终 C 输出。output-locks.json 锁定其准确字节；此后只向主任务报告四件身份并停止本任务。
