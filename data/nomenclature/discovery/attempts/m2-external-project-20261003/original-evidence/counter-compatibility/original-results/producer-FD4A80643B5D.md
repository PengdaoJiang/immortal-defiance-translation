本 job 完成了 M1 最终 30 段正式合并后的 M2 整阶段恢复兼容候选。所有产物仅在本 job，正式项目文件未写入；本稿待主任务独立技术审查、受控采用，不是 M2 接受、M1 重审或新的验收层。本次身份仅由宿主的真实 `thread.started` 绑定，本稿不以 owner、继承 ID 或历史 M1 身份代签。

冻结前发生了外部规则更新，必须先说明采用边界：本稿 37+16 项通过结果对应派发时的确切基态。随后根 AGENTS.md 从 `596530D7103A92284DD9294EE4892F3D190414EA721C022D431C6A1C7AF9ABAB` 改为 `D733B891C24D004BCE02600A248AFF56BAB36B04828B67DC290FBA662F095916`；它明示旧 2093 范围 N0 重审／恢复义务不再是 M2 前置，并要求继承 TP 与既有条目，完成输入处置及所需外部中文判断。已重新完整读取并遵守该文件，不再把旧 N0 义务声明为现行工作要求。其余全部已测输入物理 hash 仍相同。真实当前状态上的补充核验 [current-drift-check.json](current-drift-check.json) 确认候选拒绝：`M2 post-M1 protected artifact has drifted: AGENTS.md`。因此本稿冻结为原短任务版本的有限技术成果；不声称现行路线兼容成功，当前不得直接采用它绕过规则迁移或继续旧 N0 重审。没有替换旧证据中的 AGENTS hash、放宽检查或改写正式文件。

受审代码基态为 `scripts/novel_pipeline.py` 原始字节 SHA-256 `E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3`、`scripts/m2_recovery_successor.py` 的 `AC1BA9848D88F2E277675FA0A94A167764C28B5DB83ED4E3E398761286939BA7`。采用前应按 [test-summary.json](test-summary.json) 的全部原始输入 hash 核对，不能把本补丁用于未知漂移版本。

因果链已经机械复核：宿主 [merge-plan.json](../../root-m1-merge-20261003-a/merge-plan.json) 的 hash 为 `52D0E4482E11A2D2F31846AFCF46A1B11DB064394DA94615CFD2A8DB059C1692`；[formal-result.json](../../root-m1-merge-20261003-a/formal-result.json) 声明 M0/M1 accepted、M2 未晋升。当前中文定本为 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。registry 从 1737 到 2283：旧 546 条 M1 收据仅 status/notes 转 stale，新增 546 条真实 M1 P/C/A 收据，其余旧行不变。当前 M1 标准 QA 为 2093/2093 范围、182/182 批次，五项 M1 gate 锁 verified。原恢复入口只认识三条 M0 追加、14 条当时的 M1 批次链和待执行的旧 M1 锁迁移，不能用于这个新状态。

精确修改与采用文件如下。无需复制小说、全部源码或数据树；大型 pipeline 只提交差异，测试在内存中按确切源码应用这些差异。

| 采用目标 | 候选与修改 |
| --- | --- |
| `scripts/m2_recovery_successor.py` | [差异](m2_recovery_successor.py.patch)、[候选代码](candidate/m2_recovery_successor.py)：旧 M0 校验抽为私有 `_route_authority`，保留旧路径的原边界检查；新 `post_m1_authority` 精确校验本次 M1 合并及历史继承。逆变换默认仍为三行；新入口明确要求 546 行、M1 stage，拒绝身份/边/锁变化、重复生命周期项、尾部顺序或行数变化。示例主入口改用新继任路径，`m1_relock_pending` 为 false。 |
| `scripts/novel_pipeline.py` | [差异](novel_pipeline.py.patch)：增加一个固定 path/ID/hash 的 M1 源继任证据；纳入输入指纹。现有 continuation、prestate 和 repair assemble 识别该路径。此路径要求所有活动锁 verified；旧入口仍只允许原先精确的 M1 drift。沿用标准 M1 QA，并核验全部 182 条真实批次链和 546 条旧 M1 生命周期。assemble 的历史锁增加旧 route successor、固定 M0 operational compatibility 和新证据。 |
| `tests/test_milestones.py` | [差异](test_milestones.py.patch)：新增实际当前语料上的恢复前态集成测试，确认 M1 已接受而 M2 gate 仍关闭、snapshot 仍 stale、registry/gate 不改写，原阶段边界不被晋升。 |
| `tests/test_m2_recovery_successor.py` | [差异](test_m2_recovery_successor.py.patch)：旧 M0 层测试改用本次已锁定 merge `before/` 的精确 registry/gate 字节作为历史夹具，先断言其 hash。仅测试层重定向读字节，旧生产入口不会自动跟随新 registry。 |
| `tests/test_m2_m1_source_successor.py` | [新增测试候选](candidate/test_m2_m1_source_successor.py)：可直接采用的有界继任正反测试；正常生产导入，不依赖本 job 的加载器。 |
| `data/governance/incidents/M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003.json` | [新增证据候选](M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003.json)，原始 hash `EEBB1E1A4C145DBAECB17376074013475C49C893F130F065B37BB7C2599997C3`，已固化到代码。不是收据或新的文学裁定。 |

新证据绑定完整、有限的生命周期差异和追加行，当前 registry/gate/snapshot 的字节边界，以及精确 merge-plan、formal-result、合并前 gate。所有接受的 data 目标（含 `data/alignment/carryover/r1-source-merge-30-20261003/` 的真实身份和锁链）及 protected 输入均由该锁定 merge-plan 逐文件核对；其中源码和测试目标不作为待继承的数据锁，因为本次补丁将替换它们。传入的已验证 registry 对象也必须逐行对应当前原始收据，不能在内存中冒换身份或输入/输出 hash。

恢复历史不靠改旧 manifest：先逆转这 546 条 M1 生命周期、移除精确 546 条 M1 尾行，得到与 `before/data/governance/task-receipts.tsv` 完全相等的旧字节，hash `6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB`；再逆转旧三条 M0 差异，得到旧 continuation 的 838209 字节、hash `5D6D8E30C737084B96F8631F0B9C49CFEC0EB34681C38F0539C4DA5745F77109`。旧 incident、continuation、route successor、snapshot、M0 operational compatibility 及旧跨阶段源裁定继续按原 hash 核验。新状态只在内存组合当前源、当前治理边界、M1 技术承接和当前无效诊断；旧恢复计划、原事故材料、限制和历史对象边界不变。

失败诊断的变化也有精确因果证据。[diagnostic-delta.json](diagnostic-delta.json) 使用标准 `read_and_validate_baseline → apply_patches → segment_corpus → validate_nomenclature`，从真实 before patches/registry 复现旧源 `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` 的 2190 条错误，旧 projection 和错误摘要均逐 hash 相等。当前增加 37 条、移除 0 条：六个 N0 批次输入锁变化产生 12 条错误，23 个 N0 范围源 hash 过期，另有 items.tsv 第 813 行的词形见证与 context_anchor 两条错误。当前完整错误摘要为 `A6B7F40F17614B98F84EDB0CE8BF434B81868BAA73EDD9F581E4FB51453D582F`，Chinese projection 为 `CAEA96D9E89FF59AA8711E92784E9020B5B04267344D29AF5A34B04824C6CC18`。新入口只承接这个明确的无效前态；诊断再变、源再变或其他输入漂移都拒绝，不以失效数量阈值放行。

核验结果见 [targeted-tests.log](targeted-tests.log) 和 [test-summary.json](test-summary.json)：37 项通过，零失败、零错误。包括当前真实语料的恢复集成、旧 M0 层全部 15 项回归、M0 基础的三项变化规则、新继任的身份/锁/路径/缺文件/追加顺序/生命周期/未知 ID/源/失败集漂移拒绝，及输入指纹和 assemble 证据锁。assemble 证据锁测试执行候选函数的实际锁构造片段；不是虚报整阶段完整 dry-run。原 `_prepare_m2_repair_registry`、`_validate_m2_repair_scope_topology`、`validate_nomenclature`、snapshot 与 stale-prestate 验证、M1 QA 和 snapshot 文档构造的 AST 均与基态相同。另对可直接采用的新增测试文件独立执行，16 项全部通过，结果见 [portable-tests.log](portable-tests.log)、[portable-test-summary.json](portable-test-summary.json)。

隔离加载器同时模拟采用后的源码字节，并将新证据的声明路径映射到本 job 候选；其余正式文件只读。Python audit hook 拒绝所有 job 外写入、重命名、删除等变更。测试前后还核对原始物理文件 hash，包括 AGENTS、schema、两份源码、两份现有测试、registry/gate/patches、旧恢复文件、snapshot 和 entities。四份 patch 已在真实项目上执行 `git apply --check --ignore-space-change`，返回 0；没有执行 `git apply` 写入。

以下是测试基态下的受控采用方式，不是对更新后现行路线的采用许可：上表四份差异须用于相同 hash 的基态，新增测试和新增 incident 证据保留原始字节，再核对代码常量与证据 hash。新入口仍使用现有 `--accidental-prewrite-recovery-manifest` 参数，显式指向 `data/governance/incidents/M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003.json`。旧 manifest 继续保留，不覆盖、不自动回退、不移走历史 snapshot。新证据引用的 `build/cli-construction/root-m1-merge-20261003-a/merge-plan.json`、`formal-result.json` 和 `before/data/editorial/gate.json` 必须保持精确字节且可读取；若以后归档路径迁移，需要明确更新有界继任证据及其固定 hash，不能悄悄改名或忽略缺文件。主任务须按现行规则决定本稿的技术差异如何承接；本 job 不把路线迁移扩写成新的 M2 晋升功能。

复现本 job 的命令为 `python -B build_candidate.py`、`python -B run_tests.py`、`python -B run_portable_tests.py`；证据生成入口为 `capture_evidence.py`，源变诊断复现为 `compare_diagnostics.py`，各脚本只写自身目录。冻结后的这份提交不在原 job 重生成；复核应在独立审查 job 中以本稿锁定文件作输入。`freeze.json` 为本次冻结清单。

在本短任务指定的旧整阶段入口里，全 N0 范围、全部有效 N1 对象、真实独立 P/C/A、PROJECT 链、当前 snapshot、对象变化/合并/退出的原装配条件按原实现保留；完整新 scopes 集合及每 scope 三条新收据、严格 nomenclature、PROJECT 绑定、snapshot capture 与 gate 校验都没有在本补丁中删改。这是旧机制的技术事实，不能据此把已被新 AGENTS 取消的 N0 重审义务重新变成现行 M2 前置。现行 M2 依根文件完成输入处置和所需外部中文结论的独立审裁与受控接受；该路线迁移没有在本有限兼容稿中静默实现。这里没有 M2 局部晋升功能，也未把新 M1 收据计为 M2 有效。严格 termbase 的夜无忧首锚属于另项文学/装配；本稿未改字或移动锚点，也未声称全项目测试通过。完整 M2 assemble 当前尚不具备文学和装配前提，本 job 没有执行正式写入、`refresh_final_counter_ledgers` 或旧 `prepare_candidate`，没有重做 M1 文学审理，未启动 M3、M4、TP5 或翻译。
