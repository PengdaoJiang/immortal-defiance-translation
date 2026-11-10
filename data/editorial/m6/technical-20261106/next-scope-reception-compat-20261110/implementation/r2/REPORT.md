# V09 同一接收范围的两完整注 r2 候选

技术责任：`/root/continue_m6_reading/support_next_scope_reception`。
正式唯一出口仍为 `/root/continue_m6_reading`。本目录仅是待独立技术 review 的候选，
不构成真实新 P/C/A 的接受。旧 r1、正式树及现有 runtime receiver 均未改写。

## 内容身份与两行最小差分

- 基线为已独立接受的 r1 receiver：37213 bytes，SHA256
  `04c8e99f06e54b4b619237e6a69e2d9ce1f032d6e1d725c3ca3b75a9e4bfc6fb`。
- r2：`receive_title_aware_rolling_slices_20261110.py`，37398 bytes，SHA256
  `287bee8c9a801f9a9e2aefe5d9b90f0c7d49ef136d62a9e1b852f7a26a641cd0`。
- 完整相对 r1 差分：`receiver-r1-to-r2.patch`，只有两行替换。
- 两处均是原 V09 专属 `b.need`，分别在 `check_scope_input` 与 `census` 中；
  count 从 1 改 2，精确 selection 从 P39 改为固定顺序 P19、P39，并更新相应拒绝信息。

准确 selection 必须为：

    [{'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/18/notes'},
     {'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/38/notes'}]

必须 `notes_additions: 2`。不接受单 P39 旧候选、仅 P19、反向 selection 顺序、重复或第三注、
其他 path/pointer、V08 串注；V09 仍禁止 title_changes 字段及实际题名更动。
现有 typed add、presence、完整字符串 hash 与整单元逆向 census 原样使用，不扩任意 note。

除了这两条 V09 保护表达式与相应拒绝信息，整个源码逐行相同，包括原注释和 docstring。
测试回退两条 AST guard 后整模块 AST 与 r1 相同；不靠再次运行旧 14 或全 19 scopes
证明 V07/V08、其他 scope、计数算法、QA、prepare/rebind、pycache 启动保护及写入/rollback 保持。

## 真实 P 的只读核对

`FROZEN_P19_SCOPE_OBSERVATION.json` 记录新 P 根及其三份自身输出的 bytes/SHA256 核对，
并核对其指向的原 P 根和原 changes 文件；未修改、重签或替代任一实际角色原件。

- 新根：`data/editorial/m6/v09/revision-1141-p19-continuation-20261110/output-locks.json`，
  7303 bytes，SHA256 `c68cdb01f134edfecacd377c1bd0bcf8223081bb556fc94b5211a614b86ec827`。
- 新增只有 SU1141 P19 typed missing→present note；完整注 511 UTF-8 bytes。
  原完整 English 在 before/after/joint carrier 中相同，完整 note 及 inseparable 标记一致。
- 原 P 的 7 en 与 P39 note 原件保持；新 P 声明合计 7 en、2 notes、9 field operations。
  真实 C 的窄后继和同一 A 仍是正式出口后续链；本任务未冒称已经批准。

## 一次受影响合成测试

`test_v09_two_notes_reception.py` 使用显式路径加载未变的 r1 fixture support，
只定义/执行新 9 项测试，不运行其中旧 14 项测试或其他 scopes。
`test-v09-two-notes.log`：一次执行，9/9 通过，0.379 秒。

- 全 16 units、856 paragraphs 的虚构双组件 plan：原组件 7 en + P39，
  同一虚构 P/C 身份的窄后继组件新增 P19；原组件全部内存原件不改。
- 准确 7 en、849 unchanged English、2 notes、847 preserved missing、7 present，
  两个完整 unchanged-English joint carriers，source anchors 为 9 paragraph / 0 title。
- 旧单 P39 在 r1 下保持旧行为，在 r2 的 scope 与 census 两个边界均被拒绝。
- 每一注的 replace/remove、错误 presence、hash、partial/null/empty payload、遗漏或重复操作拒绝。
- 第三注、自洽迁移至其他 pointer、en/notes 计数混用、旧 missing count848 拒绝。
- 现有 complete notes 的 null/empty/string、unit notes、English carrier、title、source/TID、
  presentation、draft status 保持；原 QA 计数校验准确要求 9 source anchors。
- 整源两行差分及 AST 精确回退证明；没有真实 Git calls 或递归历史读取。

复现（每次先以 shell 验证一个新的绝对 /tmp prefix 不存在且非 symlink）：

    python -B -X pycache_prefix=<fresh-absolute-absent-prefix> <r2>/test_v09_two_notes_reception.py --repository <actual-checkout> --receiver <r2-candidate> --baseline <unchanged-r1-receiver> --r1-support <unchanged-r1-test_next_scope_reception.py>

测试前后的 prefix 均验证不存在。没有仅靠 -B、复用 cache 或改全局解释器设置。
此深层候选保持 r1 位置推导不变；运行时由正式出口选择既有正确 H runtime 位置，
本任务没有安装或直接执行深层候选 CLI。

## 单独报告给正式出口的现有 reader 兼容观察

新 P19 和旧 P39 原件均显式带 `before_sha256: null`，对应 typed add 的 `before: null`。
当前 `combined_adjudication.py`（SHA256 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`）
404–407 行的显式 hash 校验在该 hash 字段存在时要求 before 为字符串，静态看有真实准备时
拒绝该缺失值表示的兼容风险。已将准确发现交父任务；未尝试真实 prepare，未改该 module，
未将此独立 reader 问题混入本两行 receiver 差分，也不据本合成测试宣称实际链可完成准备。

## 边界与交接

交同一真实独立技术 reviewer 审后，正式出口才可选择使用。
本任务没有 formal prepare/QA/check/install、旧套件/全史重跑、Git/index/refs/commit、
upload、native、源码模块写入、helper 派生或 peer 联系。仅写本 r2 新目录。
`PINS.json` 固定候选、差分、测试、输入及保留的 r1 support 身份；不重签旧 r1。
