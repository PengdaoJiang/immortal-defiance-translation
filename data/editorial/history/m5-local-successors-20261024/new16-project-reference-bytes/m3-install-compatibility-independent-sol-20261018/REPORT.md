# new16 PROJECT 引用可选 bytes：最小私有兼容

执行者 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。2026-10-24。无文学修改或正式安装。

## 实际首因

实际失败记录 `m5-new16-m2-standard-install-20261024.json` 的 SHA 为 `F0B77FA795CB0A0D7AB1ACEFBEF885B7B56CBADB09471D7BF6B9CAF6C3ABEC16`；记录内24正式文件 before/after相同。本轮真调原 `_m2_signed_successor_inputs` 复现 `M2 locked reference keys mismatch`，两个引用分别直调通用 reader 也同样拒绝。

新真实 P JSON `9658B70824790284A2F3BB926EA88FD5AA848AD2F59DF4582EAE9E525D1CA636` 已签 `input_manifest` 的完整 hash 76585596…0BCC3及23535 bytes、`candidate_output_locks` 的完整 hash 6D1383FE…B1EAD及5809 bytes。引用内容真实同值，只因原 reader 恰限两键而被提前拒绝。本件不把随后21项/旧收据问题当成已证明的独立文学欠账，也没有据此修改它们。

## 补丁范围

正式基底 raw `86F0FDA4EF273B89346283294B95C06654C4433EAC7BD89A208ABE06CB143AFF`；私有候选 LF `C8944675FC1E33B9A654409DDF87F167B39FB417BCB848684F18243DCE4E4858`。不并入此前仍私有的 M3 新包补丁。

仅新增私有 `_m2_project_reference`：键集只能恰为 path/sha256，或再加 bytes。先由原 `_m2_locked_reference` 核准确路径/hash；可选 bytes 必须 `type(...) is int` 且非负（bool/float/string/null不行），再读取实际字节核长度及同一 hash。核好后返回两键引用。退出 watched 用该已核两键，后续同 hash 也固定同字节长度；没有投影任意外源引用。

同一已签 PROJECT 两字段的13个调用点统一接此适配器，恰改七个既有函数：

| 函数 | 调用点 |
| --- | --- |
| `_m1_registered_source_inputs` | 当前 input_manifest；历史 endpoint input_manifest（2） |
| `_m2_external_name_witness` | input_manifest；candidate_output_locks（2）；不再静默忽略错误 bytes/未知键 |
| `_m2_source_evidence_endpoint` | input_manifest读取；两个字段的 watched（3） |
| `_m2_signed_successor_inputs` | input_manifest；candidate_output_locks（2） |
| `_m2_signed_source_transaction_context` | input_manifest（1） |
| `_m2_source_old_read_bindings` | input_manifest读取及 watched（2） |
| `_m2_accepted_successor_evidence` | 现成同次 reuse 分支 input_manifest（1） |

AST 明确验证：通用 `_m2_locked_reference` 完全未变；其余已有函数、源/M1/metadata实际后验、subject/root/24前态/候选绑定、三方责任校验和 assembler均未改。没有新持久状态、配置、CLI、权限或接受开关。只增加小 PROJECT JSON 引用的重复严格读取，不新增源/元数据重构。

## 本轮真结果

26项窄检查通过，详见 `results.json`：

- 新P两份带 bytes 引用，以及旧7631两份无 bytes 引用，均按准确路径/hash核通；新P完整24前态与10标准payload＋1 screening的原签定接口通过。
- 真正候选 registry 的7681/7682/7683三方 selected outputs及四M1实际12输出核验有效；由真实候选标准投影构造 governed payload，重算 subject 与P完全相同，不是伪造未来三方。该正常同源 endpoint 实际到达原7631及其自身24，并完成全部规范 watched 引用重核。
- 普通 M1 locator 用该实际 governed payload的内存只读视图返回原三引用；没有把它写成正式 snapshot 或正式接受状态。
- reader 真派发到原7631 `_m2_source_old_read_bindings`，哨兵核对原 current corpus/critical、endpoint原doc/root/24和真实历史receipt后抛异常停止。**没有返回假 source/M1 proof、bindings或完整结果。**
- 坏大小（bool、负数、float、string、null、差一字节）以及未知键、路径逃逸、错hash均拒；原 generic reader 对 bytes及普通source多键仍拒。将实际P的 output-lock bytes 增一后，原 signed-input 接口仍拒。
- 临时内存 reader恢复后准确引用仍通。七个直接保护文件（代码、registry、M2/M3、pilot/style、gate）前后同hash；根所报24现值核同事实不被本小检查冒称为再次完整重核24。

本轮完整 source/M1/metadata 前检 **0次**，fullQA/guard/assemble/capture **0次**。26是本次窄检查，不是安装成功或完整M2 QA；既有原后验仍须由根的正常事务执行。实际 failed记录保持原样，P/C/A、两引用、候选11文件、manifest、旧锁未改。

## 交接

96个实际直接输入见 `input-locks.json`；私有补丁、测试和结果见输出锁。交不同真实技术身份独立窄核后，仅由根决定正式接入与重试。未运行 Git，未改任何正式代码/表/接受状态，未新发文学责任。
