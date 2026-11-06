# 施工主任务续作入口

## 当前执行入口

本机 M6 已获用户授权，当前无暂停；完成 M6 后停止，M7、远端推送/上传/发布及效率研究未授权。施工主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 是唯一派工、正式合成、ID、安装及 Git 出口，Dot 不并行施工。继承已接受 M5，不接回旧桌面待办。现行源疑、完整注及局部 hold 继续有效；派工和技术通过不等于文学接受。辅助最多16名，不派生、不互投。完成细节留在既有领域记录与 Git，不新建状态页。

### 当前状态与待办

- M5 在 `676cd0d2361d45efea7d6967ba5e46fd247fc569` 已 accepted：2079正文单元、120697源段、23项元数据。真实全书 P/C/A 收据 `RCP-20261104-4203/4204/4205`，见 `data/editorial/full-draft-approval.json`、`delivery-gate.json` 与 `m5/project-20261104/`。不可变初稿为 `data/editorial/m5-full-draft-snapshot.json` 和 `data/editorial/history/M5-full-draft.zip`，不随 M6 改稿重冻。
- TR-META 23项已正式 `approved`，收据 `RCP-20261106-0001/0002/0003`，见[正式接收记录](../../data/editorial/m6/metadata/installation-20261106.md)。十三卷正文包仍 `not-started`；片段裁定/安装不提前批准整卷。整卷正式状态以 `data/editorial/translation-work-packages.json`、`data/alignment/status.tsv` 及实际接收结果为准。
- 接管文学基底 `edb8cca217b424e02b647f79716cbddfaba9e7fc`；M6窄准入已通过，不重复开工检查。按原十三卷和TR-META全覆盖双语审读，以连续场景滚动分片，不另建逐段/逐章接受链。优先顺序为：**已裁待安装 → 已审待裁 → 已交P待独立C**；单份就绪即接下游，不等整批，不为填槽追加上游冗余。

### 当前下游待办

2026-11-06 本轮已实际接续如下。表内路径均接 `data/editorial/m6/`；各锁稿保真实身份、完整读域、准确候选、处分及限制。已运行任务不重复派发。

| 卷包 | 优先交付 | 同卷后片 |
| --- | --- | --- |
| TR-V01 | SU1—14／541段已裁并安装当前draft，见 `v01/installation-001-006-20261106.md` 和 `installation-007-014-20261106.md` | 下一连续片自SU15起，尚未派发 |
| TR-V02 | SU57—63／255段已裁并安装，见 `v02/installation-057-063-20261106.md`；SU60P25完整联合注保留 | SU64—70／320段，C已交；A `01a1aea1-8af5-7612-acce-0159e5b33bf9` 在 `v02/adjudication-064-070-20261106/job-01/`运行，须处分C对四处P摘要误记的限读 |
| TR-V03 | SU126—131／428段已裁并安装，见 `v03/installation-126-131-20261106.md` | SU132—139／380段及139P33后继P/C已交；A `/root/m6_metadata_adjudicator_astra`在 `v03/adjudication-132-139-20261106/`运行。组合原0—4加后继替代原5，仍六改 |
| TR-V04 | SU186—191／537段已裁并安装，见 `v04/installation-186-191-20261106.md` | SU192—195／529段原C已交；195P33记忆“似乎”局部P已冻在 `v04/revision-SU195-P33-20261106/`，不同C `/root/m6_v03_counter_next_astra`在 `revision-SU195-P33-counter-20261106/`运行；原七改加本条为八改，C后交不同A |
| TR-V05 | SU391—396／441段已裁并安装，见 `v05/installation-391-396-20261106.md`；A已明确不采394P32非阻断建议，无第六改 | SU397—403／451段原C已交；403P72悬垂分词局部P `01a1aea2-b676-7e62-b16e-5079229585aa`已冻于 `v05/revision-SU403-P72-20261106/job-01/`，不同C `/root/m6_v01_counter_astra`在 `revision-SU403-P72-counter-20261106/`运行；原五改加本条为六改，C后交不同A |

本轮累计39单元、2202源段已完成独立终裁并写入当前draft，实际38处en改动、21个unit文件；不等于全卷正式接受。SU128P35已关闭；A排除旧说明“吞丹/吐还”“灰色眼睛”的事实效力，旧原件不改。139P33、195P33、403P72各只hold真正依赖的后继，不暂扣其余未改内容或重开命名/源。

技术角色 `/root/m6_entry_support_sol` 承担窄接收和已裁分片安装准备；已通过的同代码/同输入核验直接复用，主任务只核最终安装对象、实际变化及必要依赖，不两方重跑整组测试、同态全量QA或源重建。已有依据在 `technical-20261106/` 的接口说明、首三份P接收、V04/V05首片接收、下一V01/V03接收；本轮后续接收和安装准备仍放同域，不另建管理体系。

### 阶段边界与源疑

- 技术接续复用 `python -X utf8 -B scripts/novel_pipeline.py milestones --m6-only`，不走 `--refresh` 的全局旧史重建。它核 M5 不可变归档与当前 M6 稿，输出 `entry_authorized=true` 只代表阶段前置通过；M6 尚未接受时退出码 2 是未完成状态，不是要求重开 M5。M6 改稿后的 M5 历史状态读取此输出的 `upstream_m5`，不用旧 `--m5-only` 对当前改稿重判原初稿。默认 `freeze-stage M6` 已接同一有界入口、有效根和输出回滚，只有真正满足原 M6 出口条件才可冻结；不要在开工时运行冻结命令。冻结不是文学接受，最终三身份与审批锁仍独立保留。旧 `--m3-evidence-commit` 是显式全局诊断，不作为正常 M6 接续或失败兜底。
- 三处未决字面源疑为 `SU-002073-P0029`、`SU-002073-P0034`、`SU-002074-P0001`：已接受的具体英文及完整源注、程序后补和真实 P/C/A 由 `data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/local-source-issues.json` 定位。中文保持原貌，唯一修复仍未决，不能删注或把猜测当修复。旧 M1/M2 重建候选不是 M6 全局前置；只有新的实质证据或具体依赖冲突才沿原责任链局部处理。一般 mandatory notes 也须作为所审稿一部分完整传递，不把当前存有 JSON 当作 M7 读者版渲染已认证。

### 有效输入与责任

- 中文原生 critical SHA-256：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。用现有 `scripts/novel_pipeline.py` 和 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`、`source-units-8E0A7047DCB2.jsonl` 按 ID 读取 `zh_critical` 与实际段 patch；`source_line` 不是 JSONL 物理行。不得静改中文或使用既有英文版。
- 继承 M1–M4 与 TP 已有效结论及其范围、条件和真实责任；依据 `data/editorial/gate.json`、相关领域快照及 `data/governance/task-receipts.tsv` 定位原件。按 assigned scope 仅读本职必要的准确有效输入及局部 hold，历史仅在实际依赖时读取；`original_record_ref` 按准确 path/hash/bytes/pointer 和所指 Git 版本读取，勿以未搜到词头推断没有准件。不建别名表或旧任务树镜像。
- 沿已验证分工：文学审读、P／返修、独立 C、A 及复杂合成用 Astra／xhigh；必要技术核验或分包整理用 6.1 Sol／xhigh，Luna／max 仅做窄机械工作，不代判文学。原生与 CLI 辅助合计最多 16 名，不含主任务；按就绪情况滚动并行，优先复用现有 CLI，实际模型/effort 须核实，不静默降级。P、C、A 必须是真实独立身份，C 实读锁定 P，A 实读完整有效 P/C 链并逐项处分，原 P 实际接回有效裁决。主任务不审裁自己生产或反审的结论。辅助只拿本份范围、准确有效输入和必要边界，不读整页历史，不派生、不互投指令；随读保存，结论与完整依据留在既有领域，未变原件明确引用，不复制整包旧史。
- 准确文学稿的字节与目标未变时继承有效确认、判断和 QA；不另设搬移后重复作者确认、同态全量 QA 或机械工具门。新内容、目标绑定变更或具体冲突回相应责任人；仅 hold 真正依赖该问题的稿。安装须核实际新增或改变内容及必要依赖，原子验证/回滚；候选或工具返回不明时先核正式目标、台账及实际结果，不盲重试。

### 保存与恢复

稳定成果和必要领域原件沿现有 Git 本地提交；旧冻结字节、真实责任、未决及适用条件保留。已完成进程不重跑，ephemeral CLI 不冒名续起；身份以实际 `thread.started` 或原生canonical task_id及本人确认稿为准。用户不承担编辑或签核劳动，不建常驻协调任务、邮箱、服务或自动化。

既有 Drive 恢复记录与历史/LFS 保留，存储清退仍暂停；远端备份须另获当前授权并沿原恢复链，不另建体系。遇真实阻塞只报告具体受影响范围及已保存接续点，不恢复旧全局前置。
