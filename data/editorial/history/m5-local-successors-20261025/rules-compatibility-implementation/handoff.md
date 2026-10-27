# 已裁文化转用规则的旧 M0 兼容修正

主任务 `/root` 只维护既有字节兼容函数，不作文学终裁。已裁规则尚未安装；当前 AGENTS 仍为 `F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A`。本修改等待独立技术核验，不表示真实 M2/M3/M4 后继已装配或接受。

## 准确范围

`scripts/m2_recovery_successor.py::_legacy_live_target_matches` 在既有准确 dispatch 前驱 `94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1` 下，保留原 M4 后值 F7BF…，另识别已裁规则的准确完整后值 `68D65327F7B1600D34AFD80BA55469C57191C9C64DA4D8A28A92509F03A07E66`。没有放开任意文字、其他目标文件或漂移前驱，也不改变旧规则 P/C/A。

规则准确依据：P `build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/rules-v2/rules-exact-deltas.json`，SHA `405B78ABE14AF8D2149DF670629DB45C58E1172219E6746EE010B05C1D1280D7`；真正 A `build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/rules-v2/rules-adjudication.md`，SHA `CA13B292F99605A31C31C0229BF8B772802EF8AC37C1709149A5FFB91C349EDC`。本次只处理其中 AGENTS 的两处准确变化。其他四文档、具体译名和最终风格实例仍按各自真实链处理。

`tests/test_m2_recovery_successor.py` 保留原三项 M4 断言，只把其历史 M4 输入固定为既存同字节见证 `build/native-construction/root-cultural-transfer-correction-20261018/before/AGENTS.md`，使后续规则安装不冒充原 M4 字节。新增三测试从锁定规则差分重建完整候选，核后值、额外换行、授权范围扩大、源文保护削弱、全局替换许可、错路径及漂移前驱。

## 版本与实际核验

- 修改前脚本：`before/m2_recovery_successor.py`，`DAADAEB2CDAFE0FE6A3112D713F6C8B1BA43FB26827C2D18251D996314B8B780`。
- 修改前测试：`before/test_m2_recovery_successor.py`，`16AD447278D0FEC7E776B17A2C9CEED052F1BAD83F63B0D9CDB5BE530B0D1849`。
- 当前脚本：`CE88A25F2D152378BD0BAA10FB7EDF6359A70E1FEFA35EA2A8BA56B9F187C6A9`。
- 当前测试：`F403D5BB24A44D6608EC01EBC25BB2FDF243093C204B77F7E4934A45AAD42A69`。

根实际运行 `AuthorizedM4RouteTests` 与 `AuthorizedCulturalRulesTests` 共6项通过；`test_m2_accepted_successor` 与 `test_m3_successor` 共41项通过；两修改文件 py_compile 通过。测试仅在内存生成 AGENTS 候选，没有安装规则。随后用准确备份脚本／备份测试与当前脚本／测试分别跑完整恢复模块：修改前18项、修改后21项，均为9失败／2错误；逐个失败／错误标识及末行诊断一致，新增三项通过。历史限制仍在登记时点边界（`task_receipts` 前态漂移／append boundary），没有放宽旧断言或把模块称为全绿。

请独立核验本窄差分、从真实锁重建后值、原版本兼容、必要正负边界及历史回归差异；可在内存替代 AGENTS 读取检查既有 M0 兼容，不改变正式文件。文学是否成立沿真实 A，不由技术核验重新裁。完成后在原技术审查目录冻结报告和准确输入输出锁，主任务再继续唯一正式写入。

根另实际调用当前正式登记验证与 `m0_external_route_compatibility`：两者均 valid；`new_literary_acceptance`、`m1_re_signed`、`receipt_input_rewritten` 均为 false。这只检查尚未安装新规则的当前正式状态，候选后值的独立完整兼容复核仍待执行。

根随后只在内存替代准确 AGENTS 的 `Path.read_bytes` 视图，调用完整同一兼容函数：旧脚本拒绝68D候选，当前脚本接受准确68D候选且 `new_literary_acceptance=false`，当前脚本拒绝多一换行的候选。未替代其他文件读取或文学验证；结束后正式AGENTS仍为F7BF…，没有写入。该检查是模拟后值视图，不是未来安装实果或独立技术复核。

## 安装次序

新规则不得抢先改变 M2 已签定24前态中的 guide/taste。先完成计都完整真实 M2 链及受控迁移，再完成实际 M3 后继装配；规则与最终 M4 指南／品味及受影响试译按已裁准确组合落地。此处没有新门禁、管理表、调度服务或未来自动执行。
