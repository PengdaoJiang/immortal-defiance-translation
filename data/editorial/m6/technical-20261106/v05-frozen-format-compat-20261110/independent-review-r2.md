# V05 frozen-format r2 独立技术复核

审阅者：`/root/continue_m6_reading/review_v05_reader_compat`。

## 结论与可应用范围

**B1 已修复，r2 窄格式兼容改动技术审阅通过，可由唯一正式父任务应用指定 governance patch、加入永久窄回归测试，并以新身份保留指定 successor receiver。没有新增技术阻塞。**

本结论精确覆盖：

- `../v05-volume-format-compat-r2-20261110/candidate/scripts/pipeline_governance.py`，SHA256 `b9296ceba84bdf8f2d699cd485d0ee5bec267abe94e40b241d40c415e8c8e4a4`。
- 同目录 `candidate/tests/test_pipeline_governance_v05_selector.py`，SHA256 `52ea82cc8b6ffba27475b011dce368d0e5f2152e15fd915310e342ab305a4b95`。
- 同目录 `candidate/receive_takeover_volume_v05_successor_20261110.py`，SHA256 `d056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14`，与已审 r1 receiver 逐字节相同。

仅支持此次真实 V05 whole-volume P 冻结表示及既有读取契约，不扩大为其他 producer/范围的新格式许可；不构成文学接受、实际候选 prepare、正式 QA 或 install 通过。最终真实 C/A、外部 pins 和原有接收安装检查仍须按原流程完成。

## B1 修复核对

r1→r2 governance 实际唯一差异为第 146–167 行 selector，与交付 `r1-to-r2-selector.diff` 相同。原严格 V05 字段验证段、旧协议分支、共享 receipt 调用链均未改变。

- 通用 `author_confirmation`、`first_freeze`、`frozen_at_utc` 或单个 nested subject 名称不再独立抢占全局入口。
- 新入口使用特定冻结 status、完整 nested current/proposed 对与实际 V05 producer / scope / whole-volume 上下文的组合；精确作者首句自身指定此次实际 V05 producer，而非任意作者元数据。
- status、实际 producer、作者首句及 whole-volume role 从 raw pairs 检查；受控新形状一旦被识别，仍进入既有严格分支。重复 key、身份/范围不符、缺字段、冲突 alias、伪冻结或未知新字段不因 canonical 别名而成功。
- 原审阅 10 个差分输入逐例恢复为原 reader 结果，原 8 项误拒全部消失。没有仅排除几个具体测试值：新增永久测试同时覆盖五种旧 shape、22 类普通 metadata 组合，以及只有 V05 scope 的普通 canonical 输入。
- 完全去掉可识别的受控上下文后，按剩余旧协议判断是共享 parser 的既有边界，不据此推断已删除的历史。真实 receiver 仍要求 exact role、externally selected root hash、actual producer 和 BASE/FINAL pins，不能以 canonical 自报绕过这些检查。

## 测试与恢复性证据

核验并复用准确 r2 `focused-test-results.txt` 的 16/16：5 个新 selector 方法和 11 个 V05/receiver-helper 方法，包含真实 V01/V02/V03/V05 读取、V05 四件成员哈希、旧 metadata 兼容、新受控形状无回退及 raw 控制标记重复降级拒绝。`selector-regression-results.txt` 的 10/10 与原独立差分案例逐项一致。测试变化仅为补充 selector 覆盖、恢复无受控上下文 canonical 的旧契约和移除 H 路径假定，没有删掉受控 V05 的身份/冻结/alias 拒绝测试。

r2 `SHA256SUMS` 全部 24 项校验通过；r1 全部 28 项亦仍校验通过。复用已审 r1 原 39/39、候选 50/50 和 receiver 不变段的有效审阅，不把它们表述为 r2 新跑 50 项。本轮没有发现需要额外执行测试的新风险，因此未重跑同态测试、未 import 项目、未执行正式 QA。

永久测试直接置于 R `tests/` 后以其 repo 父目录定位冻结 domain inputs，不依赖 H、`latest-main` 名称、receiver 或旧代码镜像。外部 runner 的 repo/source/test/receiver 都显式传参。核查 runner 在项目 import 前要求 `-B` 与唯一不存在的外部 pycache_prefix，结束时再次检查不存在；两条已记录 prefix 当前均不存在。没有 cache 删除。

独立比较当前 R 原 source→r2 source 所得 unified diff，与交付 `pipeline-governance.patch` 完全相同；永久测试 `/dev/null`→目标路径 diff 与 `permanent-selector-test.patch` 完全相同。故截至本次核对，该 patch 的应用基线仍精确匹配，父任务不必以覆盖整份漂移 source 的方式应用。

## 原件与责任边界

本次从 R 对 `protected-sha256-after.txt` 的 10 件当前原件逐项重新校验，全部通过：R governance、两个旧测试、H 原 receiver、历史锁定 receiver、V05 原始五件。r2 before/after 保全记录相同；r1 全部候选、失败记录与旧审阅原文未修改。

未改变的 receiver 沿用原独立审阅结论：真实 P/C/A root 和 input pins、直接文件哈希、distinct identities、scope/time 对应、最终 A reader、实际 subject 重算、唯一一次正式 QA、manifest/guards 与原有安装回滚均仍保留。本次没有新造 C/A、receipt 或任何接受声明。

本轮仅新写本报告，未修改 R、旧报告、r1/r2 候选、锁、Git/index，未 prepare、QA、install、commit、push、upload 或 spawn。
