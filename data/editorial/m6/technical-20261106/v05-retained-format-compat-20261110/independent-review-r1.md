# V05 retained-afters 表示兼容独立技术审阅

审阅者：`/root/continue_m6_reading/review_v05_retained_format`。

## 结论

**当前 SHA 暂缓应用：真实 V05 新形状的身份、89＝85＋4、完整四节和联合 en/note 保护核对通过，但新增方言 selector 有一项已证实的旧 flat 兼容回归 B1。** 修正 selector 后只需复核局部差异与该回归，不需重开文学 P/C/A、改动冻结原件或重跑整组同态 QA。

本审阅精确覆盖 H 下 `v05-retained-format-compat-20261110/receive_volume.py`，67355 B，SHA256 `1e488329e277bf8b338721adb0811edf409e3430be21785189a4f8295347193e`；对比 R 内历史留件 `data/editorial/m6/technical-20261106/v05-frozen-format-compat-20261110/receive_volume.py`，55004 B，SHA256 `d056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14`。历史 d056 身份及原件应继续保留，不覆盖。

这是技术读取审阅，不是文学批准、真实接收 prepare、正式 QA 或安装通过。唯一正式父任务仍负责实际主合同和后续接收安装。

## B1：新 selector 抢占原合法 flat 行

位置：候选第 547 行 `nested = type(row) is dict and 'delta_file' in row`；第 550–551 行随后要求固定 V05 上下文。

旧 flat reader 要求外层包含 path/bytes/sha256 及已支持的 count 或 array selector，并未把额外 `delta_file` 字段保留为全局方言标记。新实现仅凭此 key 的存在便改走 V05 分支；因而 V02/V03 的有效旧 flat 行即便仍带完整准确旧身份和原 selector，也会被无关元数据或相同身份的重复描述抢占并拒绝。

证据：同目录 `legacy-selector-differential.json`，3692 B，SHA256 `76ef8a261b7e722e292c969569526152cf3a349b5bb10470843f927b353443c2`。仅对源码 AST 中必要的纯 reader 函数执行六例差分，未 import 项目模块；delta 和 target bases 都读取原 manifest 明确 fixed_git_revision 的真实 Git 字节，变体仅存在内存中。

- V02 的真实 `read-057-063-20261106/job-01/changes.json` complete-count 行，原 4 项：不改行时 d056 和候选均通过；仅增加 `delta_file: "historical display label"` 时 d056 通过、候选拒绝；仅增加与 flat 三项身份完全一致的 nested descriptor 时同样发生通过→拒绝。
- V03 的真实 `read-126-131-20261106/job-01/changes.json` root-array 行，原选 4 项：上述三个结果逐项相同。
- 四个变体的新错误均为 `supported exact V05 retained manifest`。它们没有更改实际 delta 身份、before/after、地址、scope 或原 selector/count，也不是矛盾 alias。

**不声称现有未修改的 V02/V03 原件已失败。** 作者 19 组中的真实原件回归仍有效；本次两条原样控制也通过。问题是“旧 flat 不退化”的接口行为，原样实件通过不能证明没有 selector 碰撞。

建议将新方言识别限定在此次明确 V05、A 第 2 号输入及准确 `/installed_delta_preservation_checks` 上下文，避免无关上下文仅因同名 metadata 进入新分支。已识别真实新方言的字段缺失、未知字段、混入 flat alias 或 count/selector 矛盾仍须无回退地拒绝。不要通过收紧旧协议的 metadata 契约或修改旧冻结原件消除本回归。

## 真实 V05 定向核对

真实 A root：`data/editorial/m6/v05/volume-adjudication-20261110/output-locks.json`，9962 B，SHA256 `eb66f2601c260b89b99494c93b7b01736ed8736c740a9fed14589dc64280837d`。A input：同目录 `input-locks.json`，110449 B，SHA256 `d5aeb485f72b65d9f4cac34636031cf70af4f1980b69edd0a05c45cbc26f6235`。

1. 12 行实际嵌套 delta identity 与源码接收字段完全对应，仍由 `Snapshot.verify(identity)`（558 行）核对原 bytes/SHA；没有复制、规范化或重签 A。canonical `/changes/N`、严格整数 count、唯一 selector、完整互斥 retained/superseded 分区、逐项完整原 after 等于当前 baseline，以及唯一目标地址 census 均保留。根部三项计数再与冻结 A 声明交叉核对；unused 主合同 supersession 仍拒绝。
2. 四个真实后继分别是旧 420–427 `/changes/7,12,13` 对新 P `/changes/40,41,48`，以及旧 436–451 `/changes/12` 对新 P `/changes/64`。新 helper 绑定完整旧 after、新 P 完整 before/after、双方 UTF-8 SHA、TID/source/address、plan 的 delta_path/delta_pointer 和 A component 的 accepted pointer，并再次核对实际 P 文件身份。
3. 主合同 carrier 必须是实际 A 自有 readable output，不能选 input-locks；excerpt 必须与准确唯一 anchor 开始、下一 anchor 或二级标题前的完整连续节 `.strip()` 后逐字相等。独立读取实际 A 正文核对四段，均包含完整 anchor、源文、旧 after、新 after 和裁定。交付 `actual-a-successor-excerpts.json` 的四项字符串和长度/hash 全部吻合：s424p19 1855 B/cf335fd9…；s424p35 1500 B/134a4a64…；s427p22 1083 B/e78c07e3…；s449p14 1441 B/5e847f4a…。精确完整 SHA 与原引用地址见 `evidence.json`，未重新复制四段全文。
4. 408P54 独立联合行未算作第 90 个 changed-en。源码校验原 retain-en/add-note 的 operation/presence、完整英文、730 B 完整注及 SHA、TID/source/pointers、baseline/candidate 的 notes 成员存在与逐字相等；独立 joint_seen 必须恰为该地址，且不能与 89 地址交集。即使删除整个零 changed-en 联合行，最终 joint_seen 要求也会拒绝。不是仅靠逐行循环防遗漏。
5. 新 helper 的精确字段集合、原 `retained_address` 的 unambiguous alias 绑定和原 strict JSON reader 保留矛盾 alias、重复 key、错误 selector/count 的拒绝。本 B1 不否定上述新形状内的严格性。

## 不变接收保护与测试复用

独立重新生成 d056→候选 unified diff，与交付 `receiver-successor.diff` 逐字相同，16075 B，SHA256 `e8d5ebba29308d6e7b3cc7ce045fc9188954280ad64f82b3ff9b3edc1f22f401`。逐项 AST 比较确认：仅 `verify_retained_afters` 既有函数改变；只增加 `nested_retained_selection`、`verify_joint_retention`、`verify_nested_successor`；其余全部既有函数、类及模块级语句不变。

复用既审 d056 责任链与准确原审阅记录，不重做相同审阅：原外选 root/input pins、真实 distinct P/C/A、时间/scope、实际最终 A reader、source bootstrap、完整 subject 重算（832/834/843 行）、exact accepted candidate census、receipt 检查、唯一正式 QA（952 行）、apply 的 qa_calls/hash 复用及原 `_install_with_evidence_handoff`/异常回滚（1090 行）没有被新增 parser 绕过。仍只继承普通进程内 Exception 回滚，不宣称 crash-atomic 多文件事务。

作者最终 `test-results-final.txt`，4068 B，SHA256 `3f8809c0acde44e7217426cd49f31e6d54b713c5191642ebbaf5bb1053597db3`，准确绑定本 receiver SHA。19 组、0 fail/0 error、1.508 s 的实测有效并予复用，包含真实 V05、真实 V02 105 项/V03 86 项、原 receiver 实际阻塞复现、85/4 分区、完整 excerpt、joint 整行遗漏和广泛负例。未把历史失败或早版日志冒成本 SHA 证据；本次不重跑这 19 组或正式 QA。只有发现上述此前未测 selector 风险后，补做六例纯差分。

有效实测 snapshot 为 `def0024430c390576bc17c7c42bbb85d4d9910bc`，scripts tree 为 `27bedb90f2e8f0338699c17183c6e5a59a96cc15`，76 Python/3111377 B，source index SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。本轮观察 HEAD 与该实测 snapshot 相同。作者日志证明 source-authentication 在项目 import 前完成、只读取 V05 67 单元/4267 段，不进行全书 cold admission。

## 原件保全与本轮写入边界

交付清单七项 bytes/SHA 全部重新核准。独立读取的 25 件原 P/C/A role root/outputs 和旧 delta，以及 V05 当前 67 单元共 1319428 B，逐件等于上述实测 snapshot 的原始 Git 字节；读取末尾再次核对当前字节不变。详见 `evidence.json`，9839 B，SHA256 `7575e6ff399cdcca7d92e79597132b0f626ba7f1acaf6f8f63d2fa9362d84ebe`。

六例纯检查使用先确认不存在的唯一外部 prefix `[historical staging path omitted]`，以 `python -B -X pycache_prefix=该路径` 启动，结束确认仍未创建。没有项目 import、项目旧缓存读取或 cache 删除。作者最终记录的 prefix 当前亦仍不存在。

本轮仅在本审阅目录写本报告及两份小型证据。未修改 R、Git/index、候选、历史 d056、任何原 P/C/A 锁或当前正文；未 prepare、正式 QA、install、commit、push、upload、spawn 或联系同行。

下一步：由唯一正式父任务向实施者返回 B1，取得修正后的新 SHA 和局部回归记录，再仅复核 selector 增量。当前 SHA 的真实 V05 可读性通过不等于兼容要求全部通过，不应据本报告标为独立审阅通过后应用。
