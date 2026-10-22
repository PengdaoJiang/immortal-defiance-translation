# 计都＋632安装前态阻断：窄诊断与候选修补

作者 `/root/m3_final_delivery_verification_sol`，实际 GPT-6.1 Sol/xhigh，普通速率。本次本人是**技术候选生产者**，以下为自测，不冒称该补丁已获独立接受；由根交另一真实 Sol 窄核后才可正式应用。

## 实际根因

当前 AGENTS 精确 SHA256 为 `BA0C2ADEC5B97B7E117DE69FF13FD537B9F92A804ED4C5DFE3153928B8BDD930`，包含用户明确授权的 2026-10-22 复工/M5 路线与可移植性约定。既有 `_legacy_live_target_matches` 仍只允许旧 F7BF/68D 后值；独立只读复现：当前真实 registry 有效，完整 M0 调用却报 `legacy asset live target differs from the exact reviewed successor: AGENTS.md`。准确 dispatch 前驱仍为 `94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1`。

`validate_gate_artifact_locks` 对旧 milestones 锁已有受控兼容分支，必须调用该完整 M0 函数；其异常被收敛为 local_source_structure_policy_accepted=false。`_m2_external_english_permission` 又要求这个 gate 成立，因此行政字节拒绝导致英文许可 false。根的长诊断报告了继发的英语候选禁止、3355 M3 dossier 缺失及完成度异常；该诊断未存文件且列表截断，本人没有重跑长调用或声称逐项重读。现有 M2/M3 真实接受链没有因此被重新裁为文学失效。

## milestones 不是新漂移

已核旧 FD9 原件及当前 4317 准确 raw hash，全文看实际 diff，保存于 `milestones-existing-transition.diff`。顶层字段不变；M2 变化仅旧外源路线已迁移的 title/profile/progress/deliverables/exit_criteria，M3 仅移除三项旧 termbase 交付路径。核读既有清单技术裁定及 M0 外源证明，当前完整 M0 候选实算也严格走完原证明链。DAG、其他里程碑和现有历史前态锁不能静默刷新。修补不改 milestones 或 FD9 锁。

## 最小候选

`m0-exact-route.patch` 只在既存准确 dispatch 前驱保护下的完整后值集合中增加 BA0；保留 F7BF、68D 和全部旧路径检查。另两行注释说明当次授权及不得恢复旧 AGENTS。没有通配、casefold、结构字段忽略或文学豁免。

- 正式代码准确 before：`CE88A25F2D152378BD0BAA10FB7EDF6359A70E1FEFA35EA2A8BA56B9F187C6A9`。
- 私有候选 `m2_recovery_successor.py`：`9FD1396A78CE179C7462ED61DB953AF452F804AFDB20C057550472F8B01D92AA`。

`patch-summary.json` 核原区域 CRLF 字节，确认只有预期三行添加，原混合行尾其余字节未变。原 AGENTS、接受锁、文学文件及正式代码未写入。候选不倒退为旧 F7BF/68D，不要求修改既有 P/C/A 或再签未变文学。

## 有界自测实果

`targeted_checks.py` 实际 **4/4 通过**，完整日志和返回见 `targeted-tests.log`、`targeted-results.json`：

1. 当前 BA0 在改前 matcher 被拒、候选被接；旧 reviewed/operational/dispatch/F7BF/68D 均继续有效。
2. 单字节、额外换行、BOM、削弱源文保护、扩大后续阶段授权等非准确改动，以及错路径/漂移前驱均拒。
3. 用真实正式文件和真实 registry：改前完整 M0 精确拒 AGENTS；候选完整 M0 valid=true，new_literary_acceptance、m1_re_signed、receipt_input_rewritten 均 false。
4. 仅在私有进程内将标准导入绑定到候选模块，不改任何 validator 返回：标准 gate 的 local_structure 从 false 恢复 true，既有 M2/M3/M4 锁继续 true，真实 `_m2_external_english_permission` 从 false 恢复 true。没有模拟 AGENTS 内容，读取的是当前正式 BA0。

没有运行 nomenclature 长报告、安装、assemble/public guard、build 或历史全套测试；这不宣称新的标准事务已成功。完整安装及其后可能发现的其他真实问题仍由标准实际流程判断。

## 保护与交接

12 件保护对象运行前后 raw hash 全同，包含正式代码、AGENTS、registry、gate、M2/M3 snapshots、pilot/style、milestones 和 M5 的 SU-000002/000003 两份草稿；两行 M5 draft 状态也逐字段相同。未锁整份并行更新的 M5 status 表作为文学依赖，其他单元可由根正常推进。本目录只含私有候选、补丁、针对性检查与证据，不是装配平台或正式输入替代。

交根安排独立窄核后安全停止；不修改正式内容，不恢复暂停的效率研究，不重开文学审裁。后续仍按 2026-10-22 授权完成修订与 M5，再停止于 M6/M7 之前。
