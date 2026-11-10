# V05 retained-format r2 独立窄复审

审阅者：`/root/continue_m6_reading/review_v05_retained_format`。

## 结论与准确应用身份

**B1 已修复。r2 技术审阅通过，可由唯一正式父任务以新身份保留并应用该接收器；未发现新增技术阻塞。**

- 审阅对象：H 下 `v05-retained-format-compat-20261110/r2/receive_volume.py`，67257 B，SHA256 `ceda2fe0e1b4b22217072ab1151894718d686194448bcf0497d71b14be5c98da`。
- r1→r2 最小 diff：`r2/r1-to-r2-selector.diff`，898 B，SHA256 `2664ec79d757162912e53e14b695969806a0221cf6ea7b020f6c62479ae8697e`。
- d056→r2 完整 diff：`r2/receiver-successor.diff`，15979 B，SHA256 `9dab2ac6c54f82cc968a5211b0fc274d65bb434c08ef3f2ec9857fda19ae3fb3`。

本结论仅为准确真实 V05 冻结表示的接收兼容技术通过，不是文学批准、实际 prepare、一次正式 QA 或 install 已通过。主合同四个完整 A excerpt 仍由唯一正式主写据原真实 A 核实和选定；P/C/A 不改、不重签。历史 d056 与 r1 均继续保留其各自身份。

## B1 修复及无回退边界

独立重新生成 r1→r2 diff，与交付最小 diff 逐字相同。唯一执行变化为 `verify_retained_afters` 的新方言选择：必须同时满足 `VOLUME_ID == 'V05'`、`role_input_index == 2`、准确 `/installed_delta_preservation_checks`，才选择 nested。它不读取或排除若干 `delta_file` 值作为判据。

受控上下文内，每行直接交原严格 nested parser；即使 `delta_file` 被删除、换成合法 flat 行或混入 flat alias，也不会转回旧 flat。其他上下文保留原 flat 接口，不会被额外同名 metadata 抢占。入口配置原有严格类型/字段验证亦未改。

复核 `r2/test_selector_r2.py` 及准确最终日志，复用此次实际 5 组、0 fail/0 error、0.308 s 的有效结果：

- 原独立审阅六例逐项匹配：两个真实旧 flat 控制以及四个 metadata/同身份 descriptor 变体，r2 全部恢复 d056 的通过、返回路径和验证次数；r1 仍复现原 B1。
- 18 个旧上下文边界覆盖三项条件分别不满足及六种任意 metadata 值，不是只排除原回归里的两个值。
- 13 个受控 nested 破损全部在 strict fields 处拒绝，且 delta verify 调用为零，证明没有 flat fallback。
- 8 项三维条件真值组合读取实际 r2 selector 表达式，只有三项同时准确才选择新分支；真实 V05 全 12 行仍进入与 r1 完全相同的严格 helper。

准确最终日志 `r2/test-results.txt` SHA256 为 `7ae01c1977c80ec8e8a63c39f75f4e85d263908d7d99daf44e760bd6046cb5e0`；结构化 `r2/selector-evidence.json` SHA256 为 `8c2f6633ea191f71e9a43e408fef0002c207fb94cd3cda84c3063b572b7d7f6a`。未把首次 harness override 污染的失败日志当成最终通过证据。

## 复用不变段与原件保全

逐函数源码字节比较确认，三个严格 helper 和全部其他既有函数未改；模块级 AST 亦未改。只有上述 selector 局部差异。因此继承原报告已核准的真实 V05 89＝85＋4、唯一地址、完整原 after、实际 accepted P 后继、四个完整 A 节、408P54 完整 en/730 B note 联合行及不算第 90 段的保护。独立 P/C/A、源身份、完整 subject、唯一正式 QA、payload/guards、apply 的原安装回滚保护保持不变。

原 19 组的准确代码、数据、有效日志和已审 d056 不变逻辑继续复用，没有重跑或冒称 r2 新跑了整套。此轮没有发现需要新增测试的未覆盖风险，未执行项目 import 或任何 QA。

r2 交付清单 8 项 bytes/SHA 全部重新核准；r1 原清单七件、历史 d056、原审阅报告及两份证据均仍是原 SHA。本轮再次核对 25 件冻结 P/C/A/旧 delta 原件和 V05 当前 67 单元，均保持原报告记录的字节身份。观察 HEAD 为 `37626566eb5b3749f6de4040041c848087d3a205`，scripts tree 仍为 `27bedb90f2e8f0338699c17183c6e5a59a96cc15`；其他卷推进未改变本次 V05 实测输入。

作者局部测试的唯一外部 prefix `[historical staging path omitted]` 当前仍不存在；日志与 runner 要求启动前不存在、`-B` 和结束未创建。复审未 import 项目，未触碰或清除项目缓存。

本轮只新写本报告。未修改 R、Git/index、r1/r2 候选、历史 d056、任何 P/C/A 或当前正文；未 prepare、正式 QA、install、commit、push、upload、spawn 或联系同行。
