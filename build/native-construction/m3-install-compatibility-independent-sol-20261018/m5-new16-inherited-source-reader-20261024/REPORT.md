# new16：签定前驱源见证读取兼容（私有候选）

执行者：`/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。2026-10-24。仅技术读取兼容，不作文学裁定或安装。

## 结论与最小落点

现有 reader 不能直接承接同源新 PROJECT 保存的历史 D9 生成证据：它把**当前** PROJECT 的计数、screening 和 P 的24前态直接交跨源检查。八源7631确实具备 D9→B180 的三项源见证及 C70E 前态；new16 的前态则是 FE219 / 7E2F / B180，没有新的 M1 迁移，不能把7631的声明复制进去冒充本轮迁移。

另一个直接相邻消费者 `_m1_registered_source_inputs` 在当前 P 没有 `source_inputs` 时立即返回 None，会使未来普通无参 M1 校验丢失原八源重构依据。根明确准许这两处共用同一个严格定位器。

`candidate.patch` 只改上述 M1 locator 与 `_m2_screening_evidence_reader`，增加私有 `_m2_source_evidence_endpoint`。不改原 source/M1/metadata checker、任何 guard、事务或接受 schema。正式基底 raw `7DE6D8D8C2BB9BA40A0202DAF73C6D8E0F59F0CCDD782BEF0DB203F2618307B8`；候选 LF `6B08DA4C3D6893991691F139AAA4C35002E76D7E879948B8AC2C454931ABA86C`。补丁逐 hunk 在内存精确重放，完整 AST 仅上述两函数变化及新增定位器。未落正式。

定位器每跳检查实际 accepted M2 P/C/A、subject、P身份、完整签定24前态/候选引用、canonical history 路径与原字节、同源端点及真实旧注册表中的唯一链。只有 P 自己声明的三项源见证确切连上它自己旧源时，才成为原跨源端点。没有源见证的跳转必须保持同源；全部 M1 行须与当前读域相同，原链生命周期关闭及责任字段仍核对。循环、跨源无证明均拒绝。历史状态只在该 P 签定的旧 registry 读取，不恢复/合并到 live registry。

中间跳只验证三份 M2 输出；到源端点才补核其四份真实 M1 三方输出。定位器不运行全 M1 或元数据重构。M2 reader 仍将当前 corpus / critical 原样交原 `_m2_source_old_read_bindings`，只把 endpoint 的 document / registry / root / 自身24传入；完整源/M1和新旧 metadata 检查仍由原函数负责一次。三个受支持的 logical evidence 类别及精确旧 hash 匹配不变，当前源和 anchors 不重定向；所有本轮读过的前驱/输出引用纳入当前 reader 的退出重核，无持久 cache 或 skip。

M1 locator 仍只是找三项真实引用，不颁发 reconstructor：之后沿原 `_m1_source_successor_reconstructor` 真前检。无 M2 / 无历史 successor 的 normal 路径保留；7631 直接三引用路线不另加历史遍历。没有 M2/M3 guard 递归。

## 实际检查与未运行边界

`checks.py` 真调生产及候选函数，在内存加载候选，无完整源码副本或证据树复制。最终25项检查通过，具体错误/返回见 `results.json`：

- 实际当前7631 P/C/A和四份 M1 三方，共15个准确 selected outputs；真实24前态、11候选引用与三项源引用核通。原 `_m2_signed_successor_inputs` 返回的是10个标准表/控制 payload；第11件是另行 hash 锁定的 screening JSON，不谎记为11个函数返回值。
- 原/新普通 M1 locator 返回相同三个原件路径；live B180 critical 直接读取不走历史；无 M2 snapshot 的 normal locator 仍返回 None。
- 真实 reader 调用派发到7631原 source validator 的参数核对通过。这里使用**抛异常停止的哨兵**，没有返回假 bindings / acceptance / M1 结果；只证明定位和派发，不称完整源重构或 evidence 读取成功。
- 18个拒绝检查：非法 receipt report、错当前源、subject、未接受控制、错 P 身份、root 逃逸、漏/重复24前态、null/重复/缺源引用、M1 不得在缺真实源证明时静默 None、错源文件 hash/旧端点/历史路径、源见证漂移、路径逃逸及无关证据漂移。注入只作用于内存 decoded-object 或临时 reader，未改任何源/P/C/A字节；具体首个拒绝位置以结果中的真实消息为准。
- 全部临时注入恢复后真实7631定位仍通。13个保护文件前后同 hash，包括正式代码、registry、M1/M2/M3/M4控制、四账本和不可变基线；未动 status 或任何接受状态。
- 根新交的 prepared manifest `79845B24F873A7C6CA15A6BC0BDA7A75D64CC52D7D2B0EC0463DFF2F25D54524` 只作结构核对：24前态确为 FE219 / 7E2F，源仍 B180，未塞入假 `source_inputs`。它不是实际新 P，更不是新 P/C/A 正向证据。

本轮 source/M1/metadata 完整前检 **0次**，guard/fullQA/assemble/capture **0次**；不替代或重跑既有真实八源安装结果。checks 总运行3次：前两次因测试夹具误把10个函数返回值当11、以及把 subject-excluded `captured_at` 当必须相同而停止；均为测试断言错误，无正式写入。修正后25项过。随后仅修 stdout 的 Unicode JSON 转义并将基线名准确保存，未改测试逻辑或候选代码。

**仍未证明**：尚无真正 new16 PROJECT P/C/A，同源历史跳转分支、其 M1 行差异/闭链/循环拒绝及 endpoint 历史 selected-output 组合不能冒称已由真实新链运行。它们在候选中明确检查，须不同技术者审代码边界，并在真实新 P/C/A 到件后由正常事务补真正向。现25项不等于完整 M2 阶段 QA，既不授予 proposed claim 资格，也不修尚未定的 M3 新包接口。

## 交接

可送独立技术窄核本补丁及已完成边界；正式接入仅由根决定。唯一出口继续冻结真实新 PROJECT 的完整输入与 P/C/A 后，候选预检、写后检查及普通无参 M1 定位应各沿同一真实签定前驱达到7631，再运行原端点严格检查。若真实链不满足这些条件应闭合失败，不改旧锁/2156组/收据状态。

准确读域75件见 `input-locks.json`；不锁正在变化的正文线。所有私有输出见 `output-locks.json`。没有运行 Git、没有改正式文件，也没有生成新文学责任或接受。
