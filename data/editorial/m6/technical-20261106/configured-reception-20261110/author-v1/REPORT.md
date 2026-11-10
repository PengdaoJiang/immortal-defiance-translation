# 小范围配置化接收候选

仅技术候选，交新的独立技术审查。未安装、未改正式库、正文、旧锁、Git/index/remote；不产生文学接受。唯一正式出口仍为父任务 `/root/advance_translation_m6`。当前文学五条、真实 P/C/A 的完成状态及其权限均不由配置认证。

## 精确候选

- 输入 `../advance-586-note-and-next-scopes-reception-20261110/receive_rolling_slices.py`：43,714B，SHA256 `b3902f100f815b161156d6f6fd4ec2400a8569b7bb3ff218cd918cb92568d4bd`。
- 本目录唯一完整候选 `receive_rolling_slices.py`：44,151B，SHA256 `22a64296c37a1c743b4b77b69f37afbdee21adfb647d356e4a8f1d91ea1d8ab4`。
- `SCOPE.patch`：13,285B，SHA256 `6dc80c9d89bbeacd4f23a38e313efc00828cad89ffec754703ebd7d02d17c3e5`。零上下文 patch 在内存按 exact baseline 重建候选字节成功。
- 源码净增 437B；76 行增加、44 行删除，净增 32 行。

## 改动与边界

只用现有 SLICES 每行的可选 `title_replacements`、`note_additions`、`note_replacements` 精确 path/pointer 列表，以及可选 `en_changes` 精确计数限制。列表长度就是该类的必须数量，缺列表即禁止该类；没有 `en_changes` 配置时，实际 en 数仍取外部明确 scope 合同并与真实最终 A 的 typed plan 和完整 payload census 相符，绝不由生产者预报硬填。没有新 schema、registry、服务、通用操作类型或接受层。

新增的两个小函数只核查选中配置的已知字段、明确范围/前界、标准准确地址、类型、唯一性、跨新增/替换重复和外部合同选择/数量；未知 scope、配置 key、类型、错址、重复或错数明确拒绝。check_scope_input/census 不再包含任何具体片名分支。QA 与记录本就按已支持操作类型计数，本次不改它们。

原有 34 个范围及基本映射全部保留。原 notes 新增地址、单整注替换地址和 V07 题地址不变。两个旧题分支此前只限 title 数量为 1，本次明确收紧为已接受技术 plan 的 SU531 与 SU912 `/chapter_title_en`。这不是所有旧异常输入逐字等价的主张；测试明确证明旧 helper 曾允许的非目标题地址现在拒绝。准确出处的 plan 身份及所提取 operation 元数据见 RESULTS.json；仅有界读取这两份既有 plan，未读正文或重放旧链。

仅继续支持 en/title replace、完整 missing-to-notes add、完整 present-to-notes replace。真正 bool presence、完整值双 SHA、非空新/替换注、逐操作逆恢复和完整 unit 比较保持。未选注/题、unit notes、source/TID、presentation、draft status 不得改变；en、题、注新增、注替换仍分账。累计 summary 的完整注新增与替换不混。

完整 preflight、install、validate_qa、checked_totals、外 pin/pycache、semantic-plan 等函数 AST 与输入完全相同：真实最终 A/真实角色、最新 HEAD、外 pin/代码/源/plan/准确 payload、未计数 scope 和前界、一次 scoped QA、install 追加 QA0，以及既有 evidence handoff/atomic writer 均未削弱。仍只保证普通 Exception 回滚，不宣称 KeyboardInterrupt/crash/断电多文件原子性；INTENT/RESULT 仍在事务外，不确定结果须先检查。

V06 602–617 不在最终 SLICES 中。两个 SU602 `/segments/32/notes` 与 `/segments/52/notes` 仅在隔离合成命名空间暂时配置，测试 en 为 0/2/5，结束后删除；没有读取真实新片、硬认约 13 en、注册候选或代填最终 A。未来实际范围和准确地址只由唯一父出口按真实冻结 A/plan 修改这张小配置及外部 scope 数据，不再改接收算法。

## 局部验证与成本

8 组合成/静态检查通过，详见 RESULTS.json：34 个旧配置的合成合法 scope 合同/census/proof 与精确旧 helper 一致；题地址收紧；15 类坏配置及未知范围；错数量/selection/合同字段；20 类 typed-plan、presence、双 hash、非空注及完整逆恢复破坏；未来双新增配置；en/注替换分账和一次 QA 计数。未重跑已有作者 50 项或独立 12 项全套。

实测这次测试显式输入只有 2 份源码，共 87,865B，函数检查耗时 0.118906 秒。另一次必要的两份既有 title-plan 地址检查输入共 77,506B。此为明确脚本输入计量，不冒充交互中反复查看源码/报告的累计 I/O。合成 unit 只在内存，没有文学文件镜像。纯函数执行期间文件 I/O 被禁止，未导入项目模块，真实 reader/prepare/QA/install/native/cold/Git 调用均为 0。

复现：在正式库目录，以 `python -B -X pycache_prefix=[historical staging path omitted]独有从未存在路径 ../configured-reception-20261110/test_configured_reception.py --baseline ../advance-586-note-and-next-scopes-reception-20261110/receive_rolling_slices.py --candidate ../configured-reception-20261110/receive_rolling_slices.py --output [historical staging path omitted]独有结果文件.json` 运行。此脚本不运行 helper main/preflight/install。父若正式留证，只需 patch、测试、结果和本报告；不要再把完整候选源码复制进域。独立审查通过仍不代替真实文学最终 A 和父的正式接收。
