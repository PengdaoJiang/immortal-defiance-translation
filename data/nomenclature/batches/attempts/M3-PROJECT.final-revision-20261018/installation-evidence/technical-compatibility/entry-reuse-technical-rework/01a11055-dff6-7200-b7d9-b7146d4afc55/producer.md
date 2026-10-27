# M3 同次入口复用返修技术P

日期：2026-10-06  
本次真实任务：`01a11055-dff6-7200-b7d9-b7146d4afc55`，取本job `stdout.jsonl` 首条 `thread.started.thread_id`。  
状态：技术候选已冻结，未安装、未合入、未接受。此任务不是文学P/C/A，不生成文学receipt。

## 任务边界与受审材料

只处理首轮A `data/governance/incidents/m3-entry-reuse-20261006.adjudication.md`（SHA-256 `E1EAF1C13554B29EF1D6823A224F0F71AE6CB1639A515D9BF8F6DB57DC8C0D8A`）和其锁定P/C所列F1–F3。完整读取原P说明、模块、差分、测试和锁，以及原C审稿、复现脚本、九组验证结果和锁；没有修改或回写其稿件。原P/C锁分别为 `5C632CBE59F34E56F7C39B76AF62036BDBF74CDD131FCC6FEA19AD268AF0CF19`、`F12A7764E54C19BCFEB6E0A2673F4CB801F8FB0BB74C80E341747EE0B779D434`。根pipeline在本任务核验时仍为 `E5162A5ABACFB8EA2B7CC0B9EDA42935030DD0651584B45ABF4CD18C0B6D156C`；未写根代码、正式表、配置或旧锁。

本候选是辅助模块 `m3_m2_validation_reuse.py` 加完整差分 `m3-entry-reuse.patch`。差分只改 M3 manifest、批次artifact参数传递和 `validate_nomenclature` 的同次调用；subject hash负载和 `assemble_m3_naming_system` AST保持原样。默认直接manifest仍直接调用真实 `require_m2_external_acceptance_for_m3`；只有完整M3校验里真实guard成功后，才在该次同步包循环内传递proof。

## 实际guard依赖边界

真实入口 `require_m2_external_acceptance_for_m3` 先核正式snapshot路径，再由 `_current_corpus_for_assembly` 读取当前配置、不可变底本和patch并重建中文语料；继而执行中文名词校验、当前M2 snapshot核验、gate decisions与artifact locks、完整M1 alignment及M0继承验证。可达调用还读取screening/input锁、所选M2 claim及dossier、task receipts及其输出附件、M1对齐材料、来源登记和M0/M1/M2的上游锁链。核查了pipeline、`pipeline_governance.py`、`m2_recovery_successor.py`、`m2_recall_projection.py`的实际调用与文件I/O；这些数据读取和存在性检查经 `pathlib.Path` 方法执行，recall projection另有浅层 `Path.glob("*.jsonl")`目录枚举。

因此proof不再重复散列旧内存表副本，也不把候选表整表绑定到正式M2。它在真实guard调用前后绑定snapshot原字节、中文projection、由当前M3语料流程得到的critical hash，以及pipeline/helper和三个可执行支持模块的代码SHA-256；同一次guard实际触及的路径由短生命周期read-set收集。read-set仅保存路径和文件/目录stat身份（设备、文件ID、类型/链接数、大小、mtime、ctime），并为每次目录glob保存完整浅层成员名集合；guard返回后立即复查，且每个manifest复用前再次比较stat与成员集合。它覆盖读取或存在性判断触及的文件及实际枚举成员，能发现通常写入、替换、删除和新增。

current critical hash来自完整M3验证当前生成的语料，不从snapshot回填；成功的真实guard已用其独立重建的当前语料证明正式M2 snapshot中的source-critical与projection仍相符。复用时同时要求传入的current critical仍等于proof和snapshot锁。formal M2候选和receipt依据沿实际guard读集绑定；每包的N2–N4 subject、英文候选、owner晋升和英文来源仍由原M3 subject/artifact/receipt/完整候选校验处理。候选M3路径不进入正式guard读集，也不要求它的整表等于正式M2表。

生产调用点没有接收validator/callback参数，也没有公开capture工厂：固定代码先在临时read-set内直接调用真实guard，成功返回且全部锁相符后才构造proof。普通字典不能作为proof。proof还绑定同一scope、snapshot绝对路径和完整字节hash；只要传入proof，schema、status、path或内容检查都会在原v2分支判断前运行，降级/漂移即拒绝。无proof时原v1兼容分支不变。此封装用于约束正常pipeline调用；它不是抵御任意Python代码执行的安全边界。

## 测试和核验

运行 `python -B -m unittest -v test_m3_m2_validation_reuse.py`：10项通过。测试把完整差分严格套入内存pipeline源码并编译、导入；所有文件及proof夹具都明确为合成替身，没有替换、猴补或运行真实formal M2 guard。覆盖：

- 不存在任意guard回调铸proof；真实guard调用位于proof构造之前；无proof的v2 manifest仍有直接真实guard调用。
- guard读集的文件读取、路径存在检查、目录glob及成员新增/修改漂移、capture期间漂移拒绝。
- proof类型、scope、current-critical、代码锁以及M2 snapshot schema/state/path漂移拒绝。
- 带正常合成M3 owner晋升、name-analysis英文方案及英文precedent变化的manifest可以生成；没有和正式M2表做整表相等比较。
- manifest最终subject payload AST相同，`assemble_m3_naming_system` AST相同。

仓库根目录运行 `git apply --check build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01/m3-entry-reuse.patch`，精确差分上下文通过；未应用差分。

## 限制与未执行事项

- 未运行真实全库 `require_m2_external_acceptance_for_m3`、完整`validate_nomenclature`、正式`m3-assemble`、事务写入或M3 receipts。未重复原P的长时间全库验证。原阶段视图的真实入口记录不是本候选实跑证明；按A留给独立C通过后的一次只读有限集成核验。
- read-set在真实guard运行期间临时包装标准库 `Path.open/exists/is_file/glob`，退出时在`finally`还原；仅当前同步线程计入读集。当前guard静态调用链的文件I/O走这些接口；若将来增加后台线程、直接`os.open`或其他未观测I/O，必须更新边界，不能继续声称覆盖完整。目录枚举绑定目录stat、完整浅层匹配成员集合及被访问条目的stat；本范围的实际调用为顶层glob，不宣称通用递归文件系统监视。
- 复用处对读集逐路径查stat，并重枚举少量浅层glob成员；不重复读/散列每份内容。它发现普通编辑、原子替换及成员新增/删除，但不抵御主动保留文件ID和时间戳的对抗式改写。当前guard可能读取多个上游receipt附件，stat成本会随实际读集大小增长；未做规模或性能基准。候选不在磁盘保存历史副本、缓存或索引。
- 完整候选模块在测试中以内存patch运行，`__file__`仍指向现行根pipeline；测试的pipeline代码锁因此不是已安装候选文件自锁核验。

本稿和交付文件只在本job。候选冻结即结束，需新独立技术C及根A后才能考虑合入。
