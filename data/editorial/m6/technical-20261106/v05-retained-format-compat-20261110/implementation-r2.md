# V05 retained-format r2：仅修正受控 selector

实施者：`/root/continue_m6_reading/support_v05_retained_format`。承认独立审阅 B1：r1 以任意 `delta_file` key 选择新方言，收紧了原合法 flat 元数据行为。此处已记录该错误及防止复发的边界：新方言按明确受控上下文选取，不用全局同名 key 或排除若干值作为协议判据。

状态：局部修复完成，待原独立审阅者复审；未应用、未 prepare/正式 QA/install。本次只写本 r2 子目录；r1、R、旧 d056、P/C/A、Git/index 均保持原字节。r1 交付清单七件及清单自身 SHA 已逐项复核，全部一致。

## 新身份与最小变更

- `receive_volume.py`：67257 B，SHA256 `ceda2fe0e1b4b22217072ab1151894718d686194448bcf0497d71b14be5c98da`。
- `r1-to-r2-selector.diff`：898 B，SHA256 `2664ec79d757162912e53e14b695969806a0221cf6ea7b020f6c62479ae8697e`。
- `receiver-successor.diff`：d056 到 r2 的完整 diff，15979 B，SHA256 `9dab2ac6c54f82cc968a5211b0fc274d65bb434c08ef3f2ec9857fda19ae3fb3`。
- 保留 r1：父目录 `receive_volume.py` 仍为67355 B／`1e488329e277bf8b338721adb0811edf409e3430be21785189a4f8295347193e`。历史 d056 仍为`d056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14`。

唯一执行差异是 `verify_retained_afters` 中的 selector：

- 仅 `VOLUME_ID == 'V05'`，且主合同 selection 恰为 `{role_input_index: 2, pointer: '/installed_delta_preservation_checks'}`，才走严格 nested 分支。
- 该受控上下文的每行都直接交既有严格 nested parser，不依赖行中是否尚存 `delta_file`，因此缺字段或混 flat alias 不会回退。
- 其他上下文继续原 flat 逻辑；任何 `delta_file` 附加说明值、空值或重复一致 identity 均不触发新方言。没有列举要排除的值，也没有收紧旧 flat 字段集合。
- 删除 r1 在错误分支触发之后才执行的冗余 V05 上下文 need。除此之外所有源码字节保持 r1 不变；测试同时验证精确字符串替换后与 r2 全文相等，并逐函数检查三个严格 helper、全部 source/PCA/QA/apply/atomic 代码原字节一致。

## 局部实测

`test_selector_r2.py`：15227 B，SHA256 `b0bd841bbe47aecdf7520cb74d2776ac727f030e949498f1f548f2b0d1957138`。

最终 `test-results.txt`：1450 B，SHA256 `7ae01c1977c80ec8e8a63c39f75f4e85d263908d7d99daf44e760bd6046cb5e0`。5组局部 unittest，0 fail／0 error，0.308 s。

结构化记录 `selector-evidence.json`：7858 B，SHA256 `8c2f6633ea191f71e9a43e408fef0002c207fb94cd3cda84c3063b572b7d7f6a`。

1. 原审阅六例逐项复现：真实 V02 count 行和 V03 root-array 行，各测原样、附普通说明 `delta_file`、附同身份 descriptor。d056 与 r2 六例均通过且返回 paths／验证次数相同；r1 仍准确复现原两控制通过、四变体拒绝的 B1。审阅证据原 SHA `76ef8a261b7e722e292c969569526152cf3a349b5bb10470843f927b353443c2` 已先核对。
2. 18个旧上下文边界：分别令 volume、role_input_index 或 pointer 不满足受控条件，在每种上下文使用六种任意 `delta_file` 值，d056 与 r2 全部同样通过。验证选择依据是三项上下文，不是附加值黑名单。
3. 13个受控 nested 破损：真实第一行分别删去八个字段；混入 flat identity/count；换成无 `delta_file` 的合法 flat 形状或带 descriptor／说明的 flat 形状。r2 均在 `exact frozen nested retained row fields` 处硬拒，进入任何 delta verify 前就停止，验证没有 fallback。
4. 8项三维上下文真值组合直接执行 r2 实际源码的 selector 表达式，只允许准确三项同时满足。真实 V05 全12行逐项严格 parser 的结果与 r1 相同。
5. 全文精确窄差异及所有其他函数原字节一致，故继承 r1 已通过并经独立复核的19组真实 V05/legacy/helper实测和保护结论。没有重跑这19组，没有把本局部测试冒称新的全套验收。

此次显式只读 Git 快照为 `37626566eb5b3749f6de4040041c848087d3a205`。旧 V02/V03 的 delta 与 target base 仍按各实际 manifest 明确 fixed_git_revision 读取，并核验 Git blob 内容 identity；A 根与输入仍为真实锁件，不构造替代 C/A。测试只在内存中替换选中 manifest 行与最小 helper 参数，不生成正式接收合同。

没有 import 项目模块、读取源语料或复做 source admission。仅 import 本外置候选的标准库源码；原19组的 authenticated `Snapshot/scoped_source` 和索引实测继续复用，索引原 SHA 再次核对。唯一新 prefix `[historical staging path omitted]` 启动前确认不存在，使用 `python -B -X pycache_prefix=该路径`，结束仍未创建；未读取项目旧字节码、未清缓存。

首次局部执行出现一项 harness 状态污染：前一破损案例的内存 manifest override 留在 test view 中，后续读取“完整12行”时取到1行；六例恢复及破损拒绝已通过。测试改为每次从已认证的原始 Git bytes 解析完整 V05 manifest，未再改 receiver；最终5组通过。首次日志、launch 和 evidence 以 `*-first.*` 留存，不冒称首次全过。

## 其他交付与下一步

四个真实 A 完整 excerpt、提取规则及逐段 SHA 均无需改变，继续使用 r1 父目录 `actual-a-successor-excerpts.json`（SHA256 `307058161a10c863539219eeeaaaf121812468730507993236cc65837e3e673f`）。主合同 schema 不变，仍由唯一正式主写分配和核实四项 superseded_afters。

请原独立审阅者仅复审本898 B selector diff和局部回归，确认后由主写决定接收及实际运行。本报告不替代该复审，不授权对旧锁件或正式仓库写入。
