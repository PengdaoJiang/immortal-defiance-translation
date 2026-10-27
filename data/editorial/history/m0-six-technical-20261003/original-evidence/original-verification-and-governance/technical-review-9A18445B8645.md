# M0 v6 有界操作性兼容：独立技术核查

2026-10-03。**结论：支持主任务受控采用指定的 `minimal-operational.patch` 与 `delivery/` 四文件；本份未发现需要追加程序修正的阻断问题。** 这只是本次确切操作性差异的技术承接，不重审 M0 文学基础，不新增文学准入层，不接受 M1/M2/M3。隔离报告中的 M0 `accepted` 表示继承原 v6 的已接受基础；候选自身的 `formal_acceptance=false` 不被改成文学接受。

技术生产任务的真实身份为 `01a1017f-e36b-7c82-a6ee-9a9871f963f4`。本核查身份仅由宿主本次 `thread.started.thread_id` 绑定；本文不使用 owner、继承环境 ID 或旧作者代签。已看上游结论，实际工作称独立技术核查，不称盲审。所有新增写入仅在本 job；主线、共享候选、技术生产目录、正式表、基线、原锁稿、收据及 gate 未改。没有派生任务或安装／全机配置变更。

## 确切受审版本与读取范围

已全文读取生产目录的 `compatibility.md`、`technical-basis.candidate.md`，完整审查最终补丁中两个程序的全部差异、交付固定 JSON 与 MD、`delivery-byte-locks.json`、18 项新增测试及 29 项既有测试的指定用例／相关合同。中间补丁及试验根不作为采用版本。

| 采用对象 | 本次复验 SHA-256 |
| --- | --- |
| `minimal-operational.patch` | `20E0724CE2A9E39DB7B359D6D090BDA6F20B08F816BF2DBFB6918FD36897F6D2` |
| `scripts/novel_pipeline.py` | `A1739282AB944BF41B952A364F7825D32D758F4E5F83B318055E503670E512D4` |
| `scripts/m2_recovery_successor.py` | `AC1BA9848D88F2E277675FA0A94A167764C28B5DB83ED4E3E398761286939BA7` |
| `data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json` | `6CA0201A92993A439F05ED3D4C4A776D82BD4EC770CBE08AC0B4B6F676FEF48D` |
| `docs/workflow/m0-operational-compatibility-20261003.md` | `33DA8D5216C249120418B1601986576B6B4FC33D1C4463FF25D3E7D0D603BFBA` |

补丁基底是共享候选的 pipeline `95E807282E1CAB1A308D339A1B4E96EC34500424ED293DEABFBB92D8477C3F27`。本 job 独立执行 `git -c core.autocrlf=false apply --check` 和实际 apply，均退出 0；四个结果逐字节匹配上表。此 Git 选项只作用于调用，没有改变配置。

另完整读取根 AGENTS、现行 schema／route、原 M0 v6 三份 dossier、原 successor 与 continuation、上游 M1 `technical-review.md` 和 `recovery-successor.proposal.json`，核读现行全文对齐合同及相关消费函数：M0 payload／解析、缓存、receipt scope 解析、M1 manifest 比较、M2 恢复前态和续作验证、M0–M3 判定、最终 gate。宿主已摘入现行入口，未重新读取 continuation 页面或其历史。上游两份技术输入锁仍为 `C7F63F922C364A17BC1A2BF01192DB797BDF80B5B869231C57DC9A572F8FB067`、`4B59B3E3D1D5DA44B8D292DDA473B9B3B66824661467C737461753953CC5FE60`；它们是冻结的技术出处，不是本次新增文学链。

## 有界承接与责任保全

普通 current-subject 解析仍先执行；只有其不通过才消费固定兼容路径和 raw SHA。固定 JSON 不是由调用者提交的一般映射表。它精确绑定当前 schema `1AE3ADCC…`、route `27A1C965…`、根 AGENTS `596530D7…` 和技术说明全文字节；原 incident／continuation／successor及原 M0 其余 locked files 仍按完整 SHA 核验。未知操作性变动、缺失文件、错路径／hash 或额外同 scope 的接受链都不能由此分支放行。

原 `RCP-20260919-0001 → 0002 → 0003` 的完整 13 列、三份输出锁、上下游边和三任务互异要求保留。subject 仍分明记录：原接受是 `45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7`，当前基础是 `EA9B798DD1FDF8255B6945F080F1BD1FEA99157CB3E7247FEBB5EFEB4482B9AC`；没有将旧输入／原作者换挂到当前 subject。返回的依据路径、SHA、原裁定 ID 和三个 false 标记清楚区分技术继承、新文学接受、旧字节恢复和收据重写。

`m0_foundation_payload()` 只是显露原 subject 构造载荷，原 canonical 哈希算法及字段保持。兼容同时比较完整 current payload、完整 current subject、排除 receipt-contract 摘要后的稳定投影 `2FE3CF1704B6DFBFFB0CBAA07187DFF18AD00DD3AE3ACC6AC49E413174B6A013`，以及摘要归因结果。真实基线、拓扑、语言、用途、来源政策、文学治理、里程碑或稳定卷合同的未知变化不属于这一例外。

旧 schema／route 原字节仍未证得，不能作精确历史正文 diff。将 schema 摘要代回旧声明能够复现原 subject，仅说明摘要归因。支持采用的依据是当前精确冻结文件、原 v6 档案的基础原则、本次真实授权及有限技术说明；不是宣称已恢复旧文件、已重造历史环境或已由原作者重审。当前 schema 的 UUID 精确语法／身份来源并未替换历史路径身份或三角色合同；离线语法检查仍不能证明 UUID 真实性。route 的职责收敛保留真实源疑、全范围 N0、全部应研究对象与独立审裁，不把范围外内部故事追查计为已完成。

## 恢复器与缓存

原 `restore_registry_bytes()` 全部保持，仍只允许原三条 lifecycle 与三条尾段 append 逆向；旧 successor 固定路径／SHA、registry／gate／snapshot 前态、五项 M1 源锁和原后续验证没有泛化。`composite_authority()` 只在原 schema／route 两锁漂移时调用同一固定兼容核验；合成结果仍仅替换原有 `current_governance_prestate`，不改变诊断、M1 authority、历史责任或 139／167 计划。

本份实际复算原 1,737→1,734 行逆向：838,209 bytes，SHA `5D6D8E30C737084B96F8631F0B9C49CFEC0EB34681C38F0539C4DA5745F77109`。原 42 个 stale、14 条 M1 链、2,190 条诊断的数目与具体排序摘要、五锁和源转换仍约束恢复；它们不能转作当前 M2 文学完成量。

独立记录有 build audit 输入时兼容函数实际读取的 17 个文件，与 `build_input_fingerprint()` 实际读取集合比较，缺口为空；helper 本身亦进入指纹。新增固定 JSON、说明、AGENTS、route 与三份历史事故文件均被覆盖。源、配置、用途、政策、原输出／gate 锁等由既有指纹路径继续覆盖。最小隔离输入与生产 delivery 的最终指纹一致：`3EA7B7927FB40322428DFC19E7C4A693CDC8E2EE1911EC512431EE19716D55BF`。固定 JSON 的 `technical_inputs` 保存历史出处的锁定引用，程序没有宣称对这些引用进行另一层实时文学批准。

## 实际验证与必要限制

唯一 corpus 根为本 job 的 `isolated/`；从共享候选选择必要的源、机器输入、receipt 输出和测试，未复制整个仓库或多个全库。没有运行共享 preparation。正式源对照只另外保存五份小输入，以只读内存 overlay 供同一隔离程序读取，未替换候选文件或新 build。初次 build 因本份最小复制遗漏直接 import 的 `m2_recall_projection.py` 而退出 1；补入既有模块后成功，这是本份夹具不足，未改生产代码。

| 实际运行／反例 | 结果 |
| --- | --- |
| 标准 `python -B scripts/novel_pipeline.py build` | 退出 0；13 卷、2,079 单元、120,697 段；新 critical `E8066FE8CEAB63F68418CFA6E1A2B81471E96A919ABB5B190F71E4FA793C214D` |
| 提供的 18 新测试＋29 既有回归 | 全部通过，0 failures／errors；43.165 秒 |
| 独立补充反审／裁定两行各 13 列漂移 | 26 个反例全部拒绝；生产行全部列已由提供测试覆盖 |
| 正式源完整恢复前态调用，含 audit=None 真实源读取 | 通过；旧 critical `AF04770D…`，1,737 行，`literary_acceptance=false`；原报告 invalid、1,979 items、2,190 errors、中文投影 `2623E2C3…`、排序错误摘要 `078F30C4…` 均精确一致 |
| 保持错误数而替换一个诊断／改变中文投影 | 均拒绝：`validation failure set has drifted` |
| 将原 42 stale 中一项复活 | 拒绝：`M1 stale lifecycle set has drifted` |
| 更源候选完整恢复前态调用，含 audit=None 真实源读取 | 拒绝：`M2 accidental-prewrite continuation critical transition has drifted` |
| 标准 `python -B scripts/novel_pipeline.py gate` | 退出 1，`NOT READY`，15 个真实 blocker 保留 |

47 项用例遵照原 runner，为既有 helper 单元调用复用本次真实 build audit；上表正式源及更源完整调用另外核了 audit=None 路径，未以缓存 audit 冒称完整执行。独立边界检查实际耗时 238.785 秒。正式源对照是当前正式源加本次兼容程序，不能称为原历史环境。

本次 build 的真实状态为 M0 继承 `accepted`、M1 `stale`、M2 `in_progress`、M3 及以后 `blocked`。M1 的 `ledger_valid`／`all_scopes_final` 为 false，五锁漂移；M2 名物账、完整盘点、中文研究、快照捕获和阶段决定不通过。其 snapshot `valid=true` 并不意味着 `complete=true`。strict termbase `valid=false`，虽 `foundation_valid=true` 可供 M0 基础职责使用，M3 和最终 gate 仍消费 strict 结果。

**必须保留的既有 M1 缺口：** 基底的 `validate_m1_alignment_batch_artifacts()` 仍只比较 producer manifest 与其收据，未比较重新计算的当前 manifest；本补丁没有改该函数，也没有兑现 182 批依赖迁移。此点已有上游技术核查说明，本份核读代码确认仍在。支持本次 M0 兼容不允许据此接受 M1：后续既有 M1 实施节点仍须落实 current-manifest guard、全部 182 批旧／前态／候选映射和独立承接，再按五锁及完整 QA 验收；不能只迁九个改文字批、换 hash 或用本份核查预签新包。这是原 M1 工作的真实限制，不是新增 M0 准入层，也不要求先做完 M1 才采用这份有限补丁。

证据在 [isolation-inputs.json](isolation-inputs.json)、[import-inputs.json](import-inputs.json)、[review-tests.json](review-tests.json)、[review-tests.log](review-tests.log)、[independent-boundaries.json](independent-boundaries.json) 与 `isolated/build/reports/`。可复用 [run_review_tests.py](run_review_tests.py)、[check_review_boundaries.py](check_review_boundaries.py) 的确切验证逻辑；它们用独占输出名，原结果不得覆盖。记录的主线／共享候选受保护输入末次 SHA 均与起始相等。

未跑全库测试，未重审七裁文学载荷，未实现 M1 尾段／182 包迁移或新源 M2 恢复入口，未办理正式晋升；这些不冒称本份完成。主任务仅采用上表确切四文件及指定补丁，不采用中间稿；实际版本不同则该固定分支失败，不能更新常量伪称等价。M1/M2 各自全量验收、M3 全对象命名与严格 termbase／gate 继续按原合同执行，无用户审稿或签核。本文交稿冻结后停止，M4／TP5、试译及翻译均未启动。
