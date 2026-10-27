# M1 源生成被历史 M3 词形反向阻塞：最小兼容修正提案

本稿是技术提案及隔离验证记录，未正式合并、未接受任何文学产物。只处理 `run_build` 开头的 termbase 依赖问题；不重裁“叶”名、不更新英文名、不合并实体、不迁移收据或 gate 锁。本任务身份由宿主的 `thread.started` 记录取得，本稿不填写 owner 或继承身份。

建议采用 [minimal.patch](minimal.patch)。它只修改 `scripts/novel_pipeline.py`：保留严格术语总校验，把当前定本的词形出现错误单列，让标准构建生成中文源及失败报告；M0 保留基础完整性约束，M3 与最终 gate 继续要求全部术语检查通过。没有新增构建命令、源生成旁路、治理表或审批阶段。

## 确切输入与阻塞

读取根 `AGENTS.md`，采用宿主摘入的执行入口；未重读 continuation 的历史。相关依赖依据是现行 `docs/workflow/milestones.md` 的 M0/M1/M2/M3 定义、代码的 `validate_termbase`、`run_build`、`compute_pretranslation_milestones`、`evaluate_gate`，及现有定向测试。

候选来自 `build/staging/m1-source-merge-20261003-a` 的 `candidate-inputs.json` 及已投影输入。该文件声明新增 25 条补丁、13 条 issue，旧补丁记录不变，未改变范围接受或 registry。复制时核对 3,733 个输入文件；没有运行其 `prepare_inputs.py`，没有写共享镜像。附加复制现有 tests、schemas，仅供本 job 的隔离验证。

| 输入 | 冻结 SHA-256 |
|---|---|
| 不可变 `仙逆.txt` | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| 受修实现 `scripts/novel_pipeline.py` | `1D2987A0578453B521A06812525E2A1A542F268A9EE82D823197FA08864000C6` |
| 候选 `data/editorial/patches.json` | `BE6678790EC4FBB0DB2E4C8B82996A6FB465CD935CF5C0B49C87FAAD24D6B6BD` |
| 候选 `data/termbase/entities.tsv` | `A8AF362868122E57ECC730BA86B153C88165E37DE2A2A4A71654E4B40CCE1E5B` |
| 候选 registry | `6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB` |
| 候选 gate | `F1E9741F42C929CB6DE4810E6C4C81184F2F95AA8AB3D61414EF63E7A53E8CBD` |

原 termbase 审计只有一条错误：

```text
data/termbase/entities.tsv:349: '夜无忧' does not occur in recorded first unit SU-000899
```

此行是 `ENT-0348`，description/notes 明确注明为 `NOM-000813` 创建的 M3 canonical owner；它不是可以倒推为现行中文校字约束的 M0 文学接受。候选 SU-000899 已按既有裁定改字；历史 M3 行及其 `approved` 表值原样保存。当前 M2/M3 快照都为 `stale`，这些值不能恢复当前英文权威。

原 `run_build` 已在内存通过 baseline、补丁应用与分段，却在输出 `zh-critical.txt`、稳定段落 manifest、检索库和完整阶段报告前因这条错误抛异常。即使只删异常，M0 的 `termbase_valid` 仍取完整校验值，M1/M2 会经 M0 被历史 M3 词形反向阻塞；同时 M3 目前没有自己的完整 termbase machine check。因此这三处依赖需一起修正。

## 具体修法与接受边界

1. 在同一个 `validate_termbase` 中新增 `critical_anchor_errors`，只接收三类现有错误：entities/terms 的当前首见词形、aliases 的当前起始词形、term-variants 的当前首见词形。每条仍进入总 `errors`，仍使总 `valid=false`。不按人物 ID、错误字符串、行号或“历史 approved”特判，不把它们降为 warning。
2. 其余既有校验原样保留，汇成 `foundation_errors` 和 `foundation_valid`。这包括所有表的 schema/列数/ID、引用、状态与所有权约束、有效单元/范围约束、manifest 基线身份、candidate 首见基线证据及不可变频数校验。后增 M3 行也仍受这些共享完整性约束，畸形表不能获得基础通过。本改法按约束职责分组，不另造“历史基础实体名单”，不从 M3 notes 动态授权豁免。
3. M0 的既有 `termbase_valid` machine check 改读 `foundation_valid`；若输入是旧式报告，则回退到原严格 `valid`，缺少报告仍失败。M0 的 subject 函数、三任务链、决策、锁及依赖不变。
4. M3 增加完整 `termbase_valid` machine check，使用总 `valid`。最终 `evaluate_gate`、doctor 和已有 M3 assembly 的严格 termbase 检查继续使用总值。当前词形错误因此持续阻断 M3 接受及翻译 gate；以后修复须走原有相关阶段。
5. 移除 `run_build` 中术语总错误的提前异常。构建继续执行原有流程，输出源、索引和各审计；报告保留全部错误，运行 manifest 的 `termbase_valid` 仍为 false。baseline/补丁/结构、卷计划和新建检索库的原硬校验不变。Markdown 审计同时显示完整结果及基础结果，避免把基础通过读成命名通过。

这是标准 build 的生成职责与已有阶段接受依赖的兼容修正。生成命令成功只说明产物可重建；任何表的真实错误仍进入严格总结果并阻断 M3/gate，基础错误还阻断 M0 及其下游。源变动后的 M1 范围、M2 中文锚点、快照及 M3 stale 处理继续服从原有规则。本补丁不让 M1/M2 自动通过，也不恢复历史英文接受。

## 实际验证

隔离输入及产物在 [isolated](isolated/)；补丁实现 SHA-256 为 `95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27`。

首次执行隔离标准 build 已越过 termbase 阻塞，随后因另一既有硬检查退出：`translation-volume-plan.tsv:13: zh_characters_reference expected 635601, got 635602`。仅在本 job 试验副本同步 V12 派生参考数 `635602 → 635601` 后继续执行。这一统计改动没有纳入 `minimal.patch`，宿主采用时应在候选输入中按已有 corpus 校验同步，不改稳定覆盖字段，不改锁。既有卷计划投影测试已确认此类统计同步保持合同锁，同时真实字数仍须匹配 corpus。

| 检查 | 实际结果 |
|---|---|
| 主线 `git apply --check <job>/minimal.patch`（只检查） | 退出 0 |
| job 隔离副本 `python -B scripts/novel_pipeline.py build` | 统计同步后退出 0；13 卷、2,079 单元、120,697 段 |
| 生成定本 SHA-256 | `E8066FE8CEAB63F68418CFA6E1A2B81471E96A919ABB5B190F71E4FA793C214D`，与宿主候选试投影一致 |
| termbase | 总 `valid=false`；`foundation_valid=true`；原“夜无忧”错误完整保留，基础错误为零 |
| 新检索库 | `search_index.valid=true` |
| M3 | 实际报告 `blocked`，含 `machine:termbase_valid` |
| 隔离副本 `python -B scripts/novel_pipeline.py gate` | 实际 `NOT READY`，退出 1，含 `termbase_valid` |
| [五项定向测试提案](test_dependency_fix_proposal.py) | 最终五项全通过，19.198 秒 |
| 相关既有回归 | 13 项全通过，28.831 秒 |
| 原代码／补丁在同一隔离输入的 M0 subject | 都为 `EA9B798DD1FDF8255B6945F080F1BD1FEA99157CB3E7247FEBB5EFEB4482B9AC` |

五项定向测试覆盖真实候选的严格失败、canonical/alias/variant 三类当前词形错误仍严格报告、基线频数错误／外键错误／空文件导致基础失败、有效合成依赖下 M0/M1 可独立而 M3/gate 因术语失败、审计分组不改变 M0 subject。测试中的合成 true 决策只隔离检查逻辑，未写任何接受文件。

13 项既有回归包括 `tests.test_termbase.TermbaseValidationTests` 的 relation 外键、diplomatic frequency、unpromoted 所有权和当前 canonical anchor 四项；`tests.test_gate_projections` 全部七项；`tests.test_milestones.MilestoneTests` 的两个 M0 subject 测试（忽略 M1 文字级改动／仍捕获基线拓扑与合同变更）。所有临时测试文件位于本 job，未运行生产型 assembly。

可复核的实际标准产物：

- [termbase-audit.json](isolated/build/reports/termbase-audit.json)、[termbase-audit.md](isolated/build/reports/termbase-audit.md)
- [source-audit.json](isolated/build/reports/source-audit.json)、[milestones.json](isolated/build/reports/milestones.json)
- [pretranslation-gate.json](isolated/build/reports/pretranslation-gate.json)、[runs/latest.json](isolated/build/runs/latest.json)

## 采用步骤与尚未验证部分

宿主先核对上述受修脚本与候选输入 hash，按现有技术审理接受后受控采用补丁；对候选同步 V12 派生字数，再运行原标准 build、定向测试和 gate。不需要另立工作流。复验命令示例（在本 job）：

```powershell
python -B test_dependency_fix_proposal.py -v
Set-Location ./isolated
python -B scripts/novel_pipeline.py build
python -B scripts/novel_pipeline.py gate
```

本份未跑全测试套件，未运行 M3 assembly／snapshot capture，也未实作 M1 锁迁移、收据修复、M2 锚点迁移。现有 `test_current_termbase_is_strictly_valid` 等假定旧 source/term 配套的测试不宜在这个已改源、旧 term 未重审的候选上宣称通过；此次只运行与依赖修正直接相关的既有测试，原严格断言不改弱。定向文件固定使用本候选，正式纳入测试时可沿现有 termbase/milestone 测试夹具组织，不需保留隔离构建为第二流程。

实际隔离 M0 为 `stale`，唯一 M0 blocker 是 `machine:m0_codex_governance_chain_accepted`；M1 为 `stale`，M2/M3 为 `blocked`。本稿没有用用户“历史已接受”描述覆盖机器所见，也没有盲改 M0 锁。原代码与补丁在同输入重算出的 subject 完全相同，说明这项现存链问题不是本修正造成的；其治理处置交宿主，不在本份重复全局收据研究。M1 的范围／聚合锁及 M2 完整研究仍需各自按既有链处理。

末次核对：正式与共享镜像的脚本、baseline、patches、entities、registry、gate 仍等于上述各自输入 hash；隔离副本全部 termbase 文件与共享镜像逐字节相同。只在 job 内改过试验脚本与派生卷计划统计，没有修改共享候选、正式表、补丁、收据或锁。本份完整交稿后停止，不进入 M3 文学生产或 M4/TP5。

交付校验：`minimal.patch` SHA-256 `3781738F5AEC4868A3AE842DF306C579CFEEB7101B269A1392246113ECE976FF`；`test_dependency_fix_proposal.py` SHA-256 `92B0138169C64C4612480BCA9BB7EA808B599C3813A2A213AA5951564CC2E2D7`。
