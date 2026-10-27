# 已裁规则 AGENTS 后值：独立 M0 字节兼容核验

核验者 `/root/m3_final_delivery_verification_sol`，实际 GPT-6.1 Sol/xhigh。**本次窄技术核验通过；精确 68D 后值兼容，任意其他变更没有放行。** 没有安装规则，也不是文学 A 或真实 M2/M3/M4 后继装配验收。

## 版本、重建与差分

全文读 `handoff.md`（63896CCA…8EEBCC）、规则 v2 准确 delta（405B78AB…280D7）及真正 A（CA13B292…49EDC）；A 明确接受这份准确 18 操作，技术上仅核 AGENTS 两操作，不重裁其文学。全文核 DAADAEB2→CE88A25F 的代码窄 diff、16AD4472→F403D5BB 的测试 diff，以及实际完整 M0 分支所需接口。AST 确认仅 `_legacy_live_target_matches` 一函数变化，无函数新增/删除。

从仍为 F7BF 的准确历史见证，独立按 delta 中两条 AGENTS `before` 的唯一精确字节顺序替换，得到 11657 字节、SHA256 `68D65327F7B1600D34AFD80BA55469C57191C9C64DA4D8A28A92509F03A07E66`，与代码新认可值一致。旧 reviewed→dispatch 仍准确为 `94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1`。

当前模块 SHA256 `CE88A25F2D152378BD0BAA10FB7EDF6359A70E1FEFA35EA2A8BA56B9F187C6A9`，测试 SHA256 `F403D5BB24A44D6608EC01EBC25BB2FDF243093C204B77F7E4934A45AAD42A69`。本目录保存准确副本、两份 diff、重建摘要和 44 件直接技术输入/前态锁。原有登记及 M0 函数对哈希链依赖进行真实机器核验；运行记录包含其实际读路径，不另造历史管理台账，也不把机器读输出作全文文学阅读声明。

## 实际运行

运行时使用 `[historical staging]/nlp-py313/Scripts/python.exe`，禁写 bytecode。

- **6/6 窄选择回归通过**：`AuthorizedM4RouteTests` 和 `AuthorizedCulturalRulesTests`；完整记录在 `selected-regression.log/.json`。原三项 M4 断言没有改成新规则预期，只改读同 F7BF 哈希的历史见证。这在未来正式 AGENTS 换版后仍能检验原 M4 的准确字节，而不把新规则冒称旧 M4。现行 live 另由完整兼容调用验证，不以历史夹具取代。
- **7/7 本人独立检查通过**，见 `independent_checks.py`、`independent-tests.log` 与完整 `independent-results.json`。旧 reviewed、operational、dispatch、F7BF 在前后模块均兼容；改前模块拒绝新 68D，当前模块接受。额外换行、BOM、换行编码转换、扩大 M5 授权、削弱源文保护及去掉全局替换限制均拒；错路径和漂移前驱均拒。
- 真正执行完整 `m0_external_route_compatibility`：当前正式 F7BF 状态 valid；仅将准确正式 AGENTS 的 `Path.read_bytes` 在内存替换成 68D 时，新模块 valid；改前模块拒绝该视图；新模块拒绝多一换行的视图。未替代其他文件内容、收据、validator 返回或锁；同一真实 M0 audit 在本次调用内复用，没有伪造 M2 reuse proof。完整返回及拒绝信息全部保留。

两个成功的完整 M0 返回均为 `new_literary_acceptance=false`、`m1_re_signed=false`、`receipt_input_rewritten=false`。模拟只证明准确后值视图的接口行为，**不是已经安装或完成真实迁移**。

## 限制与安全停点

未运行安装、公开 guard、全 build、nomenclature QA 或完整旧恢复模块；根报告该旧模块改前 18 / 改后 21 项均 9 fail / 2 error 的限制保留，不声称全模块绿。`novel_pipeline.py` 仍 A4DC01…，既有独立 v2 结论不重复跑；不据此预签未来新候选。

运行前后 AGENTS、registry、M2/M3 snapshots、pilot、style、gate、novel_pipeline、m2_recovery_successor 九件哈希全同；正式 AGENTS 仍 `F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A`。没有修改正式文件、旧锁稿或收据，没有新派生或同行互投。到此冻结并安全停止；实际后继交付另按准确新实果核验，不推进 M5。
