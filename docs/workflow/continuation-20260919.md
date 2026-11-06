# 施工主任务续作入口

## 当前执行入口

本节是现行入口，就地维护；完成过程和证据留在既有领域记录与 Git，不新建状态页。2026-11-06 用户授权在本机修通 M6 入口后恢复既有施工主任务；以下以已同步的 M5 正式结果为基底，不接回原桌面任务记忆中的旧待办。

### 当前状态与待办

- M5 已正式 accepted：2079 个正文单元／120697 个源段、23 条元数据及 14/14 producer 包齐备。全书真实独立 P→C→A 收据为 RCP-20261104-4203/4204/4205，见 `data/editorial/full-draft-approval.json`、`data/editorial/delivery-gate.json` 与 `data/editorial/m5/project-20261104/`。不可变初稿在 `data/editorial/m5-full-draft-snapshot.json` 和 `data/editorial/history/M5-full-draft.zip`。当前英文及状态账本的 `draft` 不等于 M6 approved；不改写或重冻 M5 来迎合后续修订。
- 当前任务为 M6 全书双语反审、必要修订及独立裁定，完成 M6 后停止，M7 未授权。2026-11-06 本机已启动下面的首批实际工作；14 个 M6 正式卷包仍为 `not-started`，没有 M6 正式收据，不能用分片派工把整卷升级为 `in-review`。后续正式进度以 `data/editorial/translation-work-packages.json`、`data/alignment/status.tsv` 和实际登记结果为准。旧桌面 99 单元进度、SU219/220/221、命名安装待办均不能直接复活，实际有效后继已在同步基底中。
- 接管基底为 `edb8cca217b424e02b647f79716cbddfaba9e7fc`。技术交接已实际运行 M6 窄入口：`entry_authorized=true`，upstream M5 accepted，摘要 `2F2D78681E27674FE33624A60E6E36E8D36E97F0848B64A011AA4DAE7B1F6909`；退出 2 表示 M6 尚未完成，不重跑此准入。继续按十三卷与 TR-META 安排连续场景的全覆盖审读；已锁定就绪稿交不同 C，再交适格 A，主任务只核接口、版本和正式安装。每段必须进入独立双语审读，风险决定补核深度而非是否覆盖，不以派发或机械通过代替完成。

### 当前在办范围与技术交付

首批六份 P 已完成并本人冻结，覆盖31个正文单元／1946段及全部23项metadata；主任务已接收，输入、候选锚点及真实身份的窄机械核验通过。下表保留准确P入口；完整文学判断仍由实际C/A负责。文学 CLI 显式执行 Astra／xhigh、ordinary，无 API-key 回退，启动参数已核；不冒独立服务端遥测。M5归档和历史锁不改。

| 范围与下一安全交付 | 实际任务 | 当前领域原件目录 |
| --- | --- | --- |
| TR-V01，SU1—6，285 段；完整对读及必要修订后锁定 P 交不同 C | `01a1ae56-dfee-7e10-8d06-f19e96340eaa` | `data/editorial/m6/v01/read-001-006-20261106/job-01/` |
| TR-V02，SU57—63，255 段；含卷首承接，锁定 P 交不同 C | `01a1ae56-e00d-79f2-a392-086fd9f3c445` | `data/editorial/m6/v02/read-057-063-20261106/job-01/` |
| TR-V03，SU126—131，428 段；含卷首承接，锁定 P 交不同 C | `01a1ae56-e00b-77e3-a242-62c34981b6f1` | `data/editorial/m6/v03/read-126-131-20261106/job-01/` |
| TR-META，全部 23 项；完整 P 交不同 C | `01a1ae56-e00e-7bd3-a297-749ae5f67c54` | `data/editorial/m6/metadata/read-20261106/job-01/` |
| TR-V04，SU186—191，537 段；滚动新增卷首片，锁定 P 交不同 C | `01a1ae5a-ea2f-7f33-bc75-04f417840f64` | `data/editorial/m6/v04/read-186-191-20261106/job-01/` |
| TR-V05，SU391—396，441 段；滚动新增卷首片，锁定 P 交不同 C | `01a1ae5a-ea30-7e80-a53a-e5d26bf5e7df` | `data/editorial/m6/v05/read-391-396-20261106/job-01/` |

2026-11-06 09:31（Asia/Shanghai）接续点：

| 卷包 | 首片独立链当前状态 | 同卷下一连续片 |
| --- | --- | --- |
| TR-V01 | C `/root/m6_v01_counter_astra` 已完整审285段；A `/root/m6_v01_adjudicator_astra`已报告接受六改及279未改段，保留两项解释限定，待主任务核接。C原件为 `v01/counter-001-006-20261106/`，A为 `v01/adjudication-001-006-20261106/` | SU7—14／256段的P `01a1ae69-228b-7113-9450-760fd72952f1` 已报告冻结，`v01/read-007-014-20261106/job-01/`待接收交不同C |
| TR-V02 | C `01a1ae67-33d3-7300-a612-e813929995b4` 已完整审255段，无必修；A `01a1ae78-ac61-7ef2-9fb0-35634cc527f9` 在 `v02/adjudication-057-063-20261106/job-01/` 实际启动 | SU64—70／320段，P `01a1ae69-228a-7c20-9a21-afa719c28c1e` 在 `v02/read-064-070-20261106/job-01/`在办 |
| TR-V03 | C `01a1ae67-33dd-7c41-9c6a-2b63c8169b39` 已完整审428段，四改支持，SU128P35新增一处必修。`/root/m6_v01_counter_astra`现仅在不重叠V03范围作局部后继P，写 `v03/revision-SU128-P35-20261106/`；不冒原CLI P身份，不担本链C/A | SU132—139／380段的P `01a1ae69-228b-7761-b831-2136b1a39834` 已报告冻结，`v03/read-132-139-20261106/job-01/`待接收交不同C |
| TR-V04 | C `01a1ae73-0a29-70d1-a73f-3827bacd287a` 在 `v04/counter-186-191-20261106/job-01/`完整审537段 | SU192—195／529段，P `01a1ae78-ac5f-74d0-a24e-53da4ffd5067` 在 `v04/read-192-195-20261106/job-01/`实际启动 |
| TR-V05 | C `01a1ae73-3235-77a2-babf-5cedf453f5c9` 在 `v05/counter-391-396-20261106/job-01/`完整审441段 | SU397—403／451段，P `01a1ae78-ac5f-7b52-859c-db6242e115e3` 在 `v05/read-397-403-20261106/job-01/`实际启动 |
| TR-META | C `/root/m6_metadata_counter_astra`与A `/root/m6_metadata_adjudicator_astra`均完整审23项；A已接受准确候选，原件在 `metadata/adjudication-20261106/`，output-lock SHA `6B5658E5E0660C2DFF370927BEA9468D5A62B58419D780CE514C16BA7F7FE663` | 主任务待完成现有subject读取器的受控字段兼容、正式登记/QA/安装；目前尚未升级正式包状态 |

表内短路径均接 `data/editorial/m6/`。首片C原件分别在同卷 `counter-057-063-20261106/job-01/`、`counter-126-131-20261106/job-01/`等所列领域。SU128P35只须去掉英文无据的神奇程度排序，不改中文或重开上游；另保留C对M5说明第43行“吞丹/吐还”误记不入SU129事实的限定，旧原件不改。其余已读未变范围及真实原责任继续继承，不把一处返修扩成全片重审。

技术辅助 `/root/m6_entry_support_sol`（6.1 Sol／xhigh）已交[接口说明](../../data/editorial/m6/technical-20261106/package-interface-and-first-inputs.md)、[首三份P接收](../../data/editorial/m6/technical-20261106/first-three-producer-reception.md)及[V04/V05接收与metadata登记说明](../../data/editorial/m6/technical-20261106/v04-v05-producer-reception-and-metadata-registration.md)。当前只修现有subject reader对原P已确认的 `candidate_subject_sha256` 的有界兼容，不冒名续起ephemeral P、不回写锁稿、不以字段拼写要求重审文学。`notes`仍属于文学subject；兼容不替代真实P/C/A、实际subject重算与安装核验。

主任务已核首片C：metadata 3输出/47输入；V01 3输出/36当前＋6明确Git输入；V02 3输出/60输入；V03 3输出/39输入。V03输入锁的 `inputs` 是对 `files` 的说明对象，消费其明确39件 `files`，不改原锁或强套同名数组。metadata A的3输出/51输入亦核合。哈希通过不是文学接受；分片不提前登记整卷in-review/approved。用户补授权只限必要项目档案当前用户读权限；示例M2-N1-0001.counter-review.json已可读，Git blob与676基底同为 `4bded10c12f05ee480149a30f65c4c05e6067c79`，本次未作ACL修改。

原生与CLI按就绪工作滚动，辅助合计不超过16，不预建等待任务。已完成进程不重跑；持久身份和结果以各领域准确request、公开thread.started及本人确认稿为准。辅助不写正式译文或表、不配ID、不派生；主任务唯一合成、登记和Git出口。

### 阶段边界与源疑
- 技术接续复用 `python -X utf8 -B scripts/novel_pipeline.py milestones --m6-only`，不走 `--refresh` 的全局旧史重建。它核 M5 不可变归档与当前 M6 稿，输出 `entry_authorized=true` 只代表阶段前置通过；M6 尚未接受时退出码 2 是未完成状态，不是要求重开 M5。M6 改稿后的 M5 历史状态读取此输出的 `upstream_m5`，不用旧 `--m5-only` 对当前改稿重判原初稿。默认 `freeze-stage M6` 已接同一有界入口、有效根和输出回滚，只有真正满足原 M6 出口条件才可冻结；不要在开工时运行冻结命令。冻结不是文学接受，最终三身份与审批锁仍独立保留。旧 `--m3-evidence-commit` 是显式全局诊断，不作为正常 M6 接续或失败兜底。
- 三处未决字面源疑为 `SU-002073-P0029`、`SU-002073-P0034`、`SU-002074-P0001`：已接受的具体英文及完整源注、程序后补和真实 P/C/A 由 `data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/local-source-issues.json` 定位。中文保持原貌，唯一修复仍未决，不能删注或把猜测当修复。旧 M1/M2 重建候选不是 M6 全局前置；只有新的实质证据或具体依赖冲突才沿原责任链局部处理。一般 mandatory notes 也须作为所审稿一部分完整传递，不把当前存有 JSON 当作 M7 读者版渲染已认证。

### 有效输入与责任

- 中文原生 critical SHA-256：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。用现有 `scripts/novel_pipeline.py` 和 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`、`source-units-8E0A7047DCB2.jsonl` 按 ID 读取 `zh_critical` 与实际段 patch；`source_line` 不是 JSONL 物理行。不得静改中文或使用既有英文版。
- 继承 M1–M4 与 TP 已有效结论及其范围、条件和真实责任；依据 `data/editorial/gate.json`、相关领域快照及 `data/governance/task-receipts.tsv` 定位原件。按 assigned scope 仅读本职必要的准确有效输入及局部 hold，历史仅在实际依赖时读取；`original_record_ref` 按准确 path/hash/bytes/pointer 和所指 Git 版本读取，勿以未搜到词头推断没有准件。不建别名表或旧任务树镜像。
- 沿已验证分工：文学审读、P／返修、独立 C、A 及复杂合成用 Astra／xhigh；必要技术核验或分包整理用 6.1 Sol／xhigh，Luna／max 仅做窄机械工作，不代判文学。原生与 CLI 辅助合计最多 16 名，不含主任务；按就绪情况滚动并行，优先复用现有 CLI，实际模型/effort 须核实，不静默降级。P、C、A 必须是真实独立身份，C 实读锁定 P，A 实读完整有效 P/C 链并逐项处分，原 P 实际接回有效裁决。主任务不审裁自己生产或反审的结论。辅助只拿本份范围、准确有效输入和必要边界，不读整页历史，不派生、不互投指令；随读保存，结论与完整依据留在既有领域，未变原件明确引用，不复制整包旧史。
- 准确文学稿的字节与目标未变时继承有效确认、判断和 QA；不另设搬移后重复作者确认、同态全量 QA 或机械工具门。新内容、目标绑定变更或具体冲突回相应责任人；仅 hold 真正依赖该问题的稿。安装须核实际新增或改变内容及必要依赖，原子验证/回滚；候选或工具返回不明时先核正式目标、台账及实际结果，不盲重试。

### 唯一出口、恢复与暂停边界

- 本机施工主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 是本轮 M6 唯一派工、正式写入、组合/ID 和文学 Git 提交出口。本对话先完成入口技术小修与本地提交，再交其施工；不形成第二文学写入者。Dot 不与本机并行施工。其他旧任务不自动唤醒，辅助仅由施工主任务按实际需要派发；不建常驻协调任务、邮箱或自动化。用户不承担编辑、核读或签核劳动。
- 稳定成果与必要证据沿现有 Git 本地提交，不复制整份工作树。既有 Drive 恢复记录和历史/LFS 保留，存储清退与效率研究仍暂停；本次本机复工不自动触发 GitHub 推送、Drive 上传或权限变更。确需远端备份另按用户当前授权执行，继续使用原工具与恢复链，不另建备份体系。
- 授权止于 M6 完成；M7、发布、共享权限变更未授权。仅 hold 实际受影响范围，已裁未变直接继承；不为机械迁移重签文学稿、不重跑同态整包核验。发现真实阻塞先给出准确范围与已保存接续点，不恢复旧全局前置。
