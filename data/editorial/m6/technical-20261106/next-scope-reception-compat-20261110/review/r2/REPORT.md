# V09 双完整注 r2：独立受影响范围技术审查

结论：**准确 r2 候选技术可批准；未发现本两行差分缺陷。**

审查身份仍为 `/root/continue_m6_reading/review_next_scope_reception`；唯一正式出口仍为 `/root/continue_m6_reading`。这不是文学接受，也不声明真实新 A 已完成或可跳过正式 prepare/QA/rebind。

## 准确内容身份

- 作者 r2：H/`next-scope-reception-compat-20261110/r2/receive_title_aware_rolling_slices_20261110.py`，37398 bytes，SHA256 `287bee8c9a801f9a9e2aefe5d9b90f0c7d49ef136d62a9e1b852f7a26a641cd0`。
- 作者 r2 PINS：4731 bytes，SHA256 `04db742d99d4ed9c76e50c6e7a8ebc86f0f34dd8db73ee345c3cf862edee06fc`。
- 继承的已审 r1：37213 bytes，SHA256 `04c8e99f06e54b4b619237e6a69e2d9ce1f032d6e1d725c3ca3b75a9e4bfc6fb`。
- 前次独立审查 `../REPORT.md` SHA256 `3c83cf019b0496aae77ed37f0fbf2b26ede0c353acd4720bc2fc3f06e1beba9c`；`../PINS.json` SHA256 `469b1ef1a8def37660e6fce4332e56d05e0c2a6709c202242acdb229d4f27953`，本次均核对原字节，未改写或重签。

r2 V09 必须 `notes_additions: 2`，准确且有序的选择只能是：

1. `translation/en/units/SU-001141.json#/segments/18/notes`，P19。
2. `translation/en/units/SU-001141.json#/segments/38/notes`，P39。

不许旧单 P39、仅 P19、第三注、重复/逆序白名单、错误 path/pointer 或 V08 串注；V09 仍不接收 title_changes 字段及实际题名修改。每注仍须完整 typed add、before missing/after present、准确完整 UTF-8 hash。

## 精确差分及继承关系

独立逐行比较确认，r1→r2 只有源第 **135、160** 两行替换；分别是 `check_scope_input`、`census` 的原 V09 guard，计数 1→2、白名单 P39→P19/P39 及对应拒绝信息。`REVIEWED_R1_R2_DIFF.patch` 保存完整实际差分。

把这两行准确还原后，整份源码 **bytes 与 r1 完全相等**，完整 AST 也相等。未还原时仅上述两个函数域 AST 改变，SLICES 及其余源码都不变。

所以前次已经有效的 V07 SU704 单题名、V06/V08 及全部 19 旧 scope 结论继续继承，**没有重跑旧 14 或 19-scope 差分**。原 source/base/P/C/A 绑定、QA validator、preflight/rebind、完整 payload 集、pycache guard、protected 集、atomic writer/rollback 等源码亦不变；本次没有把它们重新全面认证。

## 独立新执行：8/8，一次通过

2026-11-10 06:24:39–06:24:40 UTC，`INDEPENDENT_R2_TEST.log`：8 个新测试全部通过，0 failures/errors，0.459 秒。只执行这一次受影响测试，无失败重跑。

`independent_two_note_review.py` 从上一独立审查代码 AST 提取纯内存虚构 fixture 的定义，不执行其 imports、测试类、runner、旧模块加载或旧 14 项。实际仅导入 `mainline_bridge`，不导入 combined reader。

- 完整 16-unit/856-paragraph 合成对象，7 en + 2 notes = 9 操作，849 unchanged English，847 preserved missing + 7 present + 2 added = 856。两个 note carrier 的完整 English 都保持。
- 合同成功只接受 P19→P39 的准确列表。18 合同负例拒绝单注、反向列表、重复/第三注、错址、V08 串注、非 strict integer、title 字段等。
- 61 census 负例覆盖每注错误 op/presence/hash、partial/null/empty payload、原来已存在的 note、遗漏/重复操作、joint English 变化、自洽改址、第三注、旧 missing count848、en/notes 混计及完整既有 notes/source/TID/presentation/draft 变化。
- 既有 validator 只接收合成 QA 对象，确认 source anchors 必为9，8/10/bool 三个负例拒绝。没有运行真实 QA。
- 合成 changed-unit-files=8 仅属于本虚构分布，不是实际最终 A 的固定数量；实际 changed files 和全部计数仍由完整 authenticated plan/payload、scope contract 和 census 一致绑定。

每个项目 Python 调用前都由 shell 检查全新、绝对、非 symlink 的未存在 `[historical staging path omitted]` prefix，使用 `python -B -X pycache_prefix=...`；调用后 prefix 仍不存在。准确命令和 prefix 在日志，不复用 cache。

## P19 输入及本次边界

只核对指定 P19 根 7303 bytes / SHA256 `c68cdb01f134edfecacd377c1bd0bcf8223081bb556fc94b5211a614b86ec827`，并观察其 metadata 声明 combined 7 en / 2 notes / 9 operations 和 P19 exact pointer。没有重新阅读其文学输出、真实 C/A 或历史链；不据此文学批准。

当前 combined reader 的 role-group r2 变化以及显式 `before_sha256: null` 的兼容修正，是另一个任务的独立范围。本次没有导入、重测或因 HEAD 增长重新验证那些模块；不宣称上述实际 reader 问题已经解决。本 receiver 的技术批准不代表实际 prepare 成功。

## 交付与权限

本新 r2 子目录内交付完整独立脚本、一次日志、精确差分、`TEST_SUMMARY.json`、`INPUT_PINS.json`、本报告及 `PINS.json`。全部输入及交付物内容身份可追溯。

没有改 R、作者目录、r1 审查原件或任何冻结 P/C/A；没有真实 prepare/QA/install、文学接受、旧套件/全史、helper 派生/互发、commit/upload/native/remote 写入。正式出口仍须用最新完整实际 A 和当前合法 reader 完成其原有准确接收流程。
