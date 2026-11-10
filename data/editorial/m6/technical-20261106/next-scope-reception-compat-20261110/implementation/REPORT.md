# 下一片同一接收器的窄范围兼容候选

实际技术任务：`/root/continue_m6_reading/support_next_scope_reception`。
正式唯一写入出口仍为 `/root/continue_m6_reading`。本目录仅供真实独立技术 review；
不构成文学接受、正式准备、QA、安装或授权。没有修改正式项目树、派生 helper、
互发 helper、commit、upload、native 或远程写入。

## 候选与最小差分

- 完整候选：`receive_title_aware_rolling_slices_20261110.py`，37213 bytes。
- SHA256：`04c8e99f06e54b4b619237e6a69e2d9ce1f032d6e1d725c3ca3b75a9e4bfc6fb`。
- 完整最小源码差分：`receiver.patch`。
- 基线：项目内 `data/editorial/m6/technical-20261106/v08-joint-reception-compat-20261110/implementation/receive_title_aware_rolling_slices_20261110.py`，36125 bytes，SHA256 `6a71f2322c2a5f734653d5d891d6a630123f3e3ed9095789595aee25beb56d79`。
- 现有 H/H runtime receiver 已核对与该基线同字节。H 指 checkout 的父目录。
- 源码 AST 仅 `SLICES`、`check_scope_input`、`census` 三域改变。

没有新增框架、注册服务、持久化协调状态或项目 module 改动。候选保留原有位置推导；
当前位于 H/本目录时可正常解析 H/latest-main。深层正式保留件仍只作源码原件，
不得误将其直接执行位置当成 H runtime 位置。测试显式传入实际项目、候选及基线路径。

## 实际范围与严格限制

1. `v07-692-707`：16 单元，previous 691；scope contract 必须且只能有
   `title_changes: 1`、`notes_additions: 0`。逆向全字段 census 另外要求该题名操作
   只能是 `translation/en/units/SU-000704.json#/chapter_title_en`，不能迁到同片其他题名。
   37 en、1010 源段、973 retained 是实际已冻 P 的当前观察及合成测试形状；
   最终实际计数仍由正式出口从真实完整最终 A、authenticated plan、payload 和 scope input 绑定，
   本候选不凭 P 先行接受，也不把 P 数量硬编码为一个新的文学批准。
2. `v09-1131-1146`：16 单元，previous 1130；必须且只能有完整 note 新增 1，
   `accepted_note_additions` 必须精确等于
   `[{'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/38/notes'}]`。
   不接受 title_changes 字段，也不允许实际题名改动。7 en、856 源段、849 retained
   是当前 P 及合成形状。不得使用 V08 SU914 P54 的选择或任意其他注路径。
3. V09 注仍走原 typed `add`、missing→present、complete UTF-8 hash、全字段逆向 census、
   authenticated rebind 和现有原子 writer。注载体的整段 English 保持不变，完整新增注与之
   一起保留；不能借新增注丢失该整段、其他已有完整注、unit notes、source/TID、presentation 或 draft 状态。
4. V06/V08 原有题名合同、V08 SU914 P54 注合同、全部旧 en-only 合同及错误行为均保持。
   不将新范围的 SU704 或 SU1141 约束倒灌到旧范围。

## 已冻 P 的只读核对

`FROZEN_P_SCOPE_OBSERVATIONS.json` 记录原始根与其自身已声明输出的 bytes/SHA256 验证，
以及本任务所需的窄结构观察。未重签或改写任何 P/C/A 原件，未阅读或制造实际最终 A。

- V07 P 根 8469 bytes，SHA256 `868a903aac9c46020a8254afe929ac6159bbd21bd0aea6745b7a430d0b4b0d42`。
  37 en、独立 SU704 完整题名 1、notes 0。
- V09 P 根 15129 bytes，SHA256 `399d743aa8abb4486bafda22dc0db1aeeba7057aedb2266c24ec04b233f557da`。
  7 en、SU1141 P39 完整注新增 1、title 0；joint carrier 中完整 English 不变且完整注一致。

这些观察只确认技术接收地址与当前 P 形状，不决定 C/A 结论。

## 测试及边界

可移植测试：`test_next_scope_reception.py`。仅复用项目既有内存 Fixture，
不执行既有 test suites。所有 prose、source rows 和 P/C/A fixture 均为虚构测试数据。

14 个新测试全过，具体覆盖：

- 两个新片的完整 16-unit 合成 plan、全范围 census、typed note 和独立题名。
- V07 37 paragraph + 1 heading = 38 source anchors；V09 7 en + 1 note = 8 paragraph-operation anchors。
- 必需 title/note 不得丢失；错误 path/pointer、V08 串注、任意额外 title/note、重复操作、
  hash/presence/operation 错误、partial/null/empty 注和整段计数错误均拒绝。
- 完整 notes 的 missing/null/empty/string presence、unit notes、English joint carrier、
  source/TID、presentation、draft 状态保持；两片累计计数和 previous boundary 只推进一次。
- 全部 19 个旧 scope 用有界轻量合成输入逐一比较基线/候选的 scope、地址、成功结果及
  非法合同/非法 census 的拒绝结果和消息；V06/V08 旧合同不变。
- 全模块 AST 比较证明只有上述三域改变；启动/新 pycache 防护、preflight、QA 校验、
  rebind、保护对象、单次现有 evidence-handoff atomic install、rollback 边界均原样保持。
- 内存 reader 不跟随 MUST-NOT-READ 历史，没有 Git calls。

实际执行次数如实保留：

1. `test-next-scope-before-title-reader-fix.log`：14/14，0.467 秒。
   当时 HEAD `4df2b3c1cc13a466c99c43d413ecdbe7efa93820`，combined reader SHA256
   `3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0`。
2. `test-next-scope.log`：相同 14/14，0.539 秒。
   并行正式出口更新至 `4302c177fe42ad50fcbb0800380b095a6bb243ac` 后重跑一次，
   combined reader SHA256 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`。
   本候选源码从首轮起未变；未追加旧 39/100 或全史检查。
3. `test-cli-help.log`：一次直接 CLI --help smoke，确认新 scope 出现在原 parser choices。
   没有调用 preflight、prepare、QA 或 install。

每次项目 Python import 前，shell 均先验证一个新的从未存在的绝对 /tmp prefix，
再运行 `python -B -X pycache_prefix=...`；调用后再次确认 prefix 仍不存在。
日志记录真实 prefix；不复用 cache，也不修改解释器/全局状态。

复现方式（为每次调用自行选择新的、事先确认不存在且非 symlink 的 /tmp prefix）：

    python -B -X pycache_prefix=<fresh-absolute-absent-prefix> <this-directory>/test_next_scope_reception.py --repository <actual-checkout> --receiver <candidate-source> --baseline <pinned-baseline-source>

## 未执行与下一步

尚未独立技术接受；交给另一实际 task 身份 review 本候选、diff、测试和 PINS。
真实完整 C/A、正式 authenticated prepare/QA/check/install 仍属唯一正式出口的后续工作。
不宣称完成两片文学判断，不宣称 M6 接受、native 当前或多文件 crash/power-loss atomicity。
没有重复正式 QA、全库 admission、历史 replay、旧 test suites 或安装。

`PINS.json` 给出输入与本目录交付件的内容身份。候选所针对的正式 receiver 及旧 runtime receiver
仍保持本候选修改前字节；并行主线变化由正式出口负责，本 helper 未写入正式树。
