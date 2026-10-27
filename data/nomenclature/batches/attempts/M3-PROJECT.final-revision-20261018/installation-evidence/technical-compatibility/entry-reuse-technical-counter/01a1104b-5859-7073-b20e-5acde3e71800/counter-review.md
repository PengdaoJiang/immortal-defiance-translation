# M3 同次校验复用接口：独立技术反审

日期：2026-10-06。推荐：**rework-required**。冻结候选存在三处阻断性缺口，不建议原样合入；这不改变既有 M1/M2 接受，不阻塞已就绪文学包。

本 C 的真实 task_id 为 `01a1104b-5859-7073-b20e-5acde3e71800`，取本 job `stdout.jsonl` 第一条 `thread.started.thread_id`。受审 P 为 `01a11025-f5c9-7822-9d33-82456f2e9875`，同样核过其第一条身份记录。本人未参与此候选生产；本件仅为技术审稿，不生成文学 receipts，也不是主任务的 A。

## 受审版本与锁

已读取根 `AGENTS.md`，当前执行入口使用宿主本次提供的现行原文，未重读该页或历史。完整读取 P 的说明、辅助模块、差分、测试以及本次所需实际调用链。

P 的 `handoff-locks.json` SHA-256 为 `5C632CBE59F34E56F7C39B76AF62036BDBF74CDD131FCC6FEA19AD268AF0CF19`。其声明的 10 个输入与 4 个输出逐项相符，包括：

| 受审对象 | SHA-256 |
|---|---|
| producer.md | D2B3E3F1E5CB6458A6B17103CBBAD63AD0E8FF06F42FB2F01F9473F16BFED94B |
| m3_m2_validation_reuse.py | 0017C572E3BECC7C97092A417D8D2468C7754658749379F76F370A94218B4AFE |
| m3-entry-reuse.patch | EED26EF70053F0A56C26818171C607839AB1FF9B9072EF7DD5B7CC7268220715 |
| test_m3_m2_validation_reuse.py | B3ED758B43A38742049913F67024F3721752FBC014830F1465250BB549097BFD |
| 根 scripts/novel_pipeline.py | E5162A5ABACFB8EA2B7CC0B9EDA42935030DD0651584B45ABF4CD18C0B6D156C |

本 C 的 [复现脚本](review_probe.py)、[实际运行结果](verification-bounded.json) 和 `handoff-locks.json` 构成可重现交接。下述代码行号指冻结 P 文件或根原版本；不将内存候选当成已安装文件。

## F1：公开铸造接口接受自报报告，证明没有绑定真实 guard

位置：P 辅助模块 `capture_m3_m2_acceptance_reuse` 第 77–119 行，特别是 `report = validate_current(snapshot_path)` 及返回带 `_PROOF_SEAL` 的对象；manifest 差分第 65–79 行。

工厂接受任意 `Callable`。调用者提供一个返回 `valid=True`、`chinese_research_complete=True`、现有 snapshot projection 的 lambda，便能取得带真实内部 seal 的 proof。再把该 proof 与原 scope 传给实际候选 manifest，即可得到 manifest hash，真实 `require_m2_external_acceptance_for_m3` 从未运行。这只使用新接口的正常参数，不需要反射、读取私有 seal、篡改模块或恶意代码注入。

复现为 `review_probe.py` 的检查 04：直接把普通字典冒充 proof 确实被拒；改成 `capture(lambda path: report_double, scope)` 后，实际候选 manifest 成功返回 `63648718ECC7502D24F048A57700820DEFEDA75E9C85408162C99166C296D268`，真实 guard 调用次数为 0。两种情况都由断言确认。P 的“字典不是证明”测试只覆盖前一种，未覆盖工厂把同一字典升级为 proof 的路径。

最小修复方向：把可铸造权收回实际 pipeline 内、固定调用真实 guard 的控制路径，不允许调用者通过普通回调参数将任意报告升级成可信证明。内部实现可以分层，但传到 manifest 的证明必须来自该次真实 guard 成功返回，不能靠调用方提供的 valid 字段证明其来历。无须构建抵御任意 Python 代码攻击的系统。

## F2：漂移见证未覆盖被省去的真实依赖，critical 值也从快照回填

位置：P 辅助模块第 77–119、122–154 行；差分第 27–53 行的 `m3_n2n4_m2_input_projection` 和第 75 行的 `critical_sha256=snapshot.get("source_critical_sha256", "")`。

实际 guard（根第 7495–7516 行）读取当前底本／配置／patch 并重建 corpus，执行中文命名校验、M2 snapshot 校验、gate decisions／artifact locks、M1 alignment，以及依赖真实 receipts 的 M0 继承校验。中文命名及 snapshot 又检查 manifest、screening 的输入和所引锁链、中文来源、M2 dossiers、PROJECT P/C/A 与其工件。快照字节不变并不意味着上述当前依赖不变。

新 proof 仅绑定 snapshot 文件、两个代码文件、调用方传入的 critical 字符串和四组表行的复制投影：

- 未绑定 gate、当前 receipt registry、来源登记、中文 manifest、M2 dossiers、screening／上游锁工件、M1 输入及相关实际代码依赖。
- 表行投影来自外层已加载的候选 `item_owners/tables`；真实 guard 则从正式路径重新加载。对同一份已加载对象再次做哈希，不能发现磁盘正式表已变化。`input_before/input_after` 对复制值复算，也不能证明 guard 所读版本与复制前的版本一致。
- manifest 消费 proof 时传入 snapshot 内的 critical hash，没有传当前语料值，也没有核当前底本／patch 等输入的版本。只要 snapshot 不变，这项比较会拿旧值与旧 proof 相比。

检查 05 用实际输入字节加内存读覆盖，逐个模拟 `gate.json`、`task-receipts.tsv`、`sources.tsv`、`patches.json`、`items.tsv`、中文 `manifest.json`、`dossiers.tsv` 在 capture 后变化。使用明确标注的“读取该依赖并拒绝变化”的 guard 替身：七次复用 manifest 均成功，七次默认严格 manifest 均传播拒绝。没有改任何磁盘资料；这证明候选复用路径漏查这些依赖，并不冒称运行了真实全库 guard。

检查 06 另在内存把现行 M2 dossier `DOS-003510` 的 `dossier_path` 改掉，投影哈希输入完全不变；也记录了实际 manifest 向 helper 传递的是快照定本锁 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。后者没有执行重建语料，不能声称模拟修改 patch 后已经计算出新的 critical hash。

最小修复方向：在真实 guard 的这一次同步调用内绑定它实际读取的必要依赖和当前语料版本，capture 前后及复用处核同一依赖边界；不能仅对旧表行副本或 snapshot 中的旧字段复算。复用仍限单次调用，不增加长期缓存。正式 M2 依赖与本次 M3 候选各有来源，不能简单把候选英文列、owner 晋升、英文来源新增与正式表整行强行相等；应沿现有中文阶段语义／正式依赖边界保留正常 M3 变化，完整候选仍交原 M3 校验。

这不是声称某个坏候选已经穿过整个正式事务；未修改的后续 checks 可能拒绝具体漂移。问题是本次替代被省去 guard 的证明本身不满足“当前依赖未变”的必要条件，不能依赖偶然后续检查补齐。

## F3：snapshot 变为非 v2 后跳过已有 proof 校验

位置：manifest 差分第 65 行。`require_or_reuse_m3_m2_acceptance` 仍放在 `if snapshot.get("schema_version") == 2` 之内。

检查 07 先针对当前 v2 snapshot 铸造测试 proof，再仅在内存将该文件的 `schema_version` 变为 1、保留 `captured`。实际候选 manifest 不检查 proof，不调用 guard，仍返回一个新的合法形状 hash `62B5207913A68A9FE82332F0FBBF75D5A6A471EFF6CE419E57F4D3AA87FA21EC`。直接调用 helper 则会拒绝同一文件，证明失效的是集成分支。该模拟文件未必是有效 v1 快照，这正是应该 fail-closed 的错误输入路径。

最小修复方向：只要传入复用证明，就无条件核其绑定路径、版本及状态；发现 v2 proof 对应文件变成其他 schema 必须拒绝。没有 proof 时的既有 v1 兼容行为可保留。虽然新 hash 通常还会触发既有 receipt input 不匹配，这不能替代明确要求的 proof 漂移拒绝，也未据此声称全事务会接受坏 snapshot。

## 已确认保留的行为与调用链

正常设计方向可保留。差分只改 manifest、batch artifact 校验、`validate_nomenclature` 三个现有函数，新增一个输入投影函数和 import；主体 subject 函数及正式 `assemble_m3_naming_system` 的 AST 完全不变。

实际调用关系静态核对如下：完整 `validate_nomenclature` 在 M3 包循环之前 capture，再把同一 `(proof, scope)` 传入 accepted 包的 artifact 校验，继而传入 manifest。guard 内再次调用 `validate_nomenclature(..., _chinese_only=True)`；该中文分支移除 M3 dossier，且新的 capture 条件排除 `_chinese_only`，未发现递归。报告中的 `valid`、`chinese_research_complete`、`chinese_projection_sha256` 与 helper 读取的键相符。artifact 函数新增参数与两级传递相符，没有凭报告字段名猜接口。

有界执行确认：

- 原样 7 个 patch hunks 在内存严格应用成功，完整候选模块编译并导入，读取现行 7 表、3338 项，无表头错误。
- 不传 proof 的实际候选 manifest 确实调用 guard；guard 抛错向外传播。同输入生成的 manifest 与原代码相同。
- 一个合成 guard 成功 capture 后，四次实际候选 manifest 不再调用 guard，且四个 hash 均与原协议相同。完整包循环未动态执行，循环外只 capture 一次及无递归来自上述实际源码审查。
- 直接伪装 proof、不同 scope、传入的现行表行变化、同为 v2 的快照内容变化以及失败 guard 均被拒绝。这些有效控制不足以消除 F1–F3。
- 在 capture 之前准备好英文 name-analysis、approved 状态与 owner 晋升，再在新 scope 内生成 manifest，未被复用控制误拒绝，且 hash 与原代码一致。这只覆盖该正常准备边界，不是完整候选的文学／自动 QA 接受。
- 正式 assemble 的真实 M2 前置入口、frozen 中文 projection 比较、完整包 receipt 集、完整英文／canonical promotion 检查、`_atomic_replace_file_set(..., verify=verify_formal_projection)` 与写后检查均未被本 patch 改写。直接 manifest 的严格路径也仍存在。

## 实际执行、限制与交付

在本 job 执行一次 `python -B review_probe.py`，退出码 0。9 组检查的断言通过；其中三组是在确认缺陷可复现，不能读作“候选 9 项质量检查通过”。脚本使用拒绝文件写入／变更的 audit hook。39 个明确列出的保护文件前后 SHA-256 均相同，包括底本、patch、正式表、gate、receipt、根 pipeline、所需支持模块及 P 锁稿。名单和实际值在 `verification-bounded.json`，不宣称全仓每个文件都做了前后哈希。

候选代码以完整模块在内存执行，`__file__` 保持根源码路径以保留真实常量解析，helper 从冻结 P 文件导入；因此本测试不是候选安装后的代码自锁验证。严格套用 patch 后 LF 规范化内存源码哈希为 `AC515AEDDE0E2517CE00CCCC7ACD17E534F9D55241BF3EFF5DFD7033F5BAF77A`，仅供重现，不能冒作最终根文件哈希。

没有重跑 P 的 12 项合成单测，已读其代码；没有执行真实全库 M2 guard、完整 `validate_nomenclature`、正式 m3-assemble、事务写入或文学 receipts。发现阻断问题后依本次短任务停止追加耗时真实入口。既有真实入口证据只继承 `data/governance/incidents/m2-m3-stage-view-20261006.adjudication.md`，锁 `70DAD889069C9F07128C67829F97BDCB628EA5EB1BC17FCF35599FDDF3FAA198`；它只证明旧根版本，不能证明此候选已跑通。

根可据此另作 A：不原样合入本 P；将 F1–F3 作为有限技术返修点交回生产，保留既有严格入口和正式事务。修订稿应以真实 guard 来源、完整必要依赖的普通漂移、非 v2 错误分支、正常 M3 英文变化及协议等价为验证重点；无阻断后再进行一次获准的真实只读入口／有限集成验证。本 C 未给出替代实现，也不转任该修订的 P。稿件及锁冻结后结束。
