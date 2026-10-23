# new16 同源历史源定位：独立窄核

执行者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol / xhigh / ordinary。仅技术核验，非文学裁定。2026-10-24。

结论：本次精确候选未发现必修，可接入既有两 reader 的历史定位兼容；不等于 new16 真实事务或未来 P/C/A 已通过。正式代码未改。

## 精确版本与实际检查

- 正式基底 raw `7DE6D8D8C2BB9BA40A0202DAF73C6D8E0F59F0CCDD782BEF0DB203F2618307B8`；候选 LF `6B08DA4C3D6893991691F139AAA4C35002E76D7E879948B8AC2C454931ABA86C`；补丁 `D72781E31DE0A1350FFF9C1C42913BBB1C433CF631C8A68CABD7FC43230AADCE`。
- 全文读报告、补丁、三个候选函数、检查及真实结果，并读 selected receipt reader、原签定24/候选读取、闭链及原 source endpoint 的相关实现。作者75输入／6输出逐字节核同；独立重建的差分和完整候选 LF 均与冻结值一致。完整模块 AST 仅两个原 reader 变化及新增一个私有 locator；原 source/M1/metadata 检查、guard、事务及接受合同未改。
- 独立复跑作者25项，全部通过；其派发哨兵只抛异常停止，未返回假源检查成功。实际7631及四M1的15份输出、24前态／11候选引用、三源引用核通；普通旧／新 M1 locator 返回相同三个原件，当前 B180 直接路不改。
- 另15项有限检查通过，完整记录在 `independent-results.json`。使用真实当前3665行 registry 和7631所签3647行旧 registry；两份 selected report 的 `by_id` 都保留原物理顺序与完整2241条 M1 **收据行**，只在比较时剥除解析派生字段。此数不是 M1 scope 数。
- 从候选 AST 原样提取 M1／闭链谓词，在已有真实7631前后态上核通12条旧 M2/M3/M4关闭行。M1顺序、缺行、notes变化，以及关闭行丢失、非终态、作者／输入hash／输出hash／链边变化均拒绝；额外确认未覆盖当前C输出不能借完整 `by_id` 过关。混用 stale/superseded 由未改的 selected validator 链边同终态检查拒绝。这是局部谓词与现有真实转移的测试，不是虚构 new16 已接受正例。

## 跳转边界判断

selected reader 保留全 `by_id` 不会截掉下一跳 M1。定位器一次固定当前完整 M1 header 行序，每跳对该 P 所签旧 registry 的全部 M1 行作精确列表相等，再只从这份旧 registry 重新验证实际 M2 三链；下一轮 `receipts` 和 `document` 同时退到同一代。关闭集合来自该代24前态内的四控制，而非按当前最新链猜测；旧行只被读取，不回写或恢复 live 状态。

到具备自身三项源声明的7631端点后，`history_registry` 与该代 `receipts` 同源，才从该旧 registry 补选准确四 M1 三链并重核输出，交给原完整 source endpoint。没有声明的跳转必须同源；canonical history 原字节、每跳真实 P/input/candidate 绑定、旧链关闭和 seen-hash 均保留。原三类生成源的准确旧hash映射、当前源／anchors、退出重核未放宽。M1 locator只返回引用，不颁发 reconstructor，也没有 M1/M2 递归。

## 明确未测与保全

尚无实际 new16 PROJECT P/C/A。没有运行其完整同源历史跳转正向，也没有把 M1／闭链谓词局部测试冒作整跳、循环拒绝或未来接受的真实运行。prepared manifest只核24前态／FE219／7E2F／B180形状；未伪贴7631的跨源声明。真实链到件后的标准事务仍须作本来就有的完整实际后验，不需另建门禁。

本次完整 source/M1/metadata 前检、guard、全QA、assemble、capture 均0次；无文学判断、formal/Git操作或助手派发。13保护文件前后hash相同，包含正式代码、registry、M1四账本、M2/M3/M4控制、gate和不可变基线。独立准确读域86件见 `input-locks.json`。

复算：`[historical staging]/nlp-py313/Scripts/python.exe -B build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-new16-inherited-source-independent-20261024/checks.py`。只生成本私域小结果，不执行安装；报告冻结后停止。
