# M6 有界最终入口设计：独立技术复核

2026-11-13 UTC。Reviewer：`/root/resume_translation_work/review_m6_final_reuse_design`。

**结论：设计方向有条件接受；不是实现等价性通过，不是 M5/M6 机器接受或文学批准。** 未见可运行的新 adapter，不能签发 runtime PASS。读 REPORT、DESIGN、有限原函数与明确历史小件，仅执行隔离纯函数 toy 测试。无全源、全 target 或历史遍历，无 QA/freeze/milestones/native/cold/安装/提交/上传。

## 1. M5 缺少旧机器报告，不等于摘要无法恢复

`_milestone_row` 的 `evidence_digest` 是其行字段（不含 digest 自身）的 canonical JSON SHA256。字段为 milestone/title/state、依赖的 **state**、profile、machine_checks/pass、decisions、lock_state/groups、progress、blockers。它不取依赖的 evidence_digest，不取旧报告路径、时间或随机量。当前与真实接受提交 `676cd0d2361d45efea7d6967ba5e46fd247fc569` 的 `_milestone_row`、`_stage_machine_facts` AST 完全一致；M5 所用 definition 字段一致。

所以，若每个输入事实有真实可继承原件，按原算法可精确重建必要 M5 row/digest，无须寻找原打印报告或重跑旧语义。**重建摘要不提供事实认证**：摘要只是已给定字段的确定性编码。不可把 snapshot 14:09 frozen 的五项 true 当 14:41 accepted 的全部七项，也不能使用 M4/native digest 代替。

M5 需要的输入：五个 full-draft 机器事实、full_draft_snapshot_valid、full_draft_approval_valid；依赖 M4 accepted；真实 full_draft_accepted decision；真实三锁 verified；2079/2079 `complete source-unit drafts` 进度。最后两个 valid 必须由真实 accepted 原件及有效继承证据支持，不能因准备拼 row 就硬编码 true。应明确是**继承认证事实**而不是冒充今天重放验证成功。建议将 DESIGN 中“必须找到旧 machine row/report pin”收窄为“必须能认证完整 row 输入事实；缺旧打印件本身并不阻断”。

有限 Git 对象比对确认当前 HEAD 与 676cd 中 project.json、baseline、patches、cleaning log、原 txt、M5 snapshot/ZIP/approval 对象相同。此检查只比较 Git 身份，没有读原 txt 或 ZIP；**不是工作树全文件无漂移证明**。真实工作树或最终候选还须绑定所选择的不可变版本，不能把 HEAD 身份悄悄当任意工作树身份。

## 2. 历史与当前语义差异需要具体处理，不必泛化为重扫

- `_stage_machine_facts`、row 构造相同；部分 source/metadata/issue 函数也相同，不能因此称整条链全相同。
- 当前 `validate_translation_units` 新增 presentation 检查。旧 segment 允许键不含 presentation，旧 validator 拒绝额外键，当前允许键仅增加该键。因此，**真正通过旧 validator 的原归档**不可能含 presentation；该新增分支对该归档为空适用集。可据原认证推出，无须全文重查字段。此论证不替代旧认证本身，也不自动涵盖其他依赖常量变化。
- `read_and_validate_baseline` 的 HAN 计数从 findall 长度改为 subn 次数；同一非空字符类两者均数不重叠匹配，有限 Unicode toy 例验证一致。不是原中文重扫。
- `apply_patches` 存在实现优化，不能标为 AST 相同，本次未证明其完整语义等价。可优先继承已认证**输出源身份与有效输入闭包**，而非要求重新运行补丁算法。若未来声称“等价于当前重放”，必须另证实际适用变化；若继承历史认证，须明确继承边界。

## 3. 分区复用何时可成立

DESIGN 的方向正确：以真正 whole reception 的 source + validator + exact payload + approved QA 绑定构成分区证据，而非用滚动草稿 QA 汇总出接受。

实现必须守住以下条件：
1. 显式最终2079个单元清单，分区无遗漏、重复、未知 unit；每个最终 payload 与所用 QA 输入准确相同。最后安装变更必须使对应旧证据失效或接续明确后继，不能只检查计数。
2. 所有13卷和 META 的真实 P/C/A、准确受治主体、适用状态与当前 package 链有效；draft scoped QA 的 `formal_entry_authorized=False` 不能替代 whole approved QA。
3. 当前全局文件名、unit/status 唯一性、来源章卷标记、source hash、精确字段集合、段序与覆盖、segment ID、状态、非空英文、题名及原时间格式谓词均保留。局部证明复用不免除**全局关系**检查，也不能无意强化或削弱原谓词。
4. source index 的 units/paras 身份不能代替 META、config、volume map 等有效输入闭包。已定位的 M5 META manifest/source_metadata 是可用原件，但应认证其 source_critical 与实际配置链；当前 M6 META 安装及独立链亦须绑定最终字节。
5. PROJECT 的全书实质审裁另行完成；9/13 whole 或2079滚动覆盖不能通过技术组合自授13/13或PROJECT accepted。
6. 最终 current capture、snapshot、三锁和真实 PROJECT P/C/A 之间必须防并发变化；新行的摘要不得在输入漂移后沿用。

这是一组必要证明义务，不是本复核已经核完13卷的声明。

## 4. 最小下一步与必要成本

A. 先对 M5 row 输入做小型认证映射：每项事实指向实际已接受原件/锁/原角色链及其不可变身份。复用现有真实证据，不为缺一份打印件新造 accepted 报告。若某项仍缺，逐项报告缺的事实与可获取原件，不能直接升级成全源重扫。

B. 实现纯 prepare/result adapter，并把复用证据显式传给现有 snapshot/milestone 调用链；不得只修改最终 flags，亦不得隐藏退回旧 heavy prepare。对 provenance 缺失、错误源、不同 validator、改一字节、缺/重单元、失效后继、META drift、锁 drift、并发修改做负例测试；独立 reviewer 再审可执行候选。当前没有该候选，因此未证明运行级等价。

C. 最终所选2083目标文件必须至少捕获一次准确当前字节，计算清单/树 digest，并用这些字节产生确定性新 ZIP。必须检查新 ZIP 的准确成员、内容/散列与 snapshot 对应关系。这是 O(最终目标字节数 + 新归档字节数) 的最终完整性成本，不是重新做中文语义准备或全目标文学/结构 QA。可复用已捕获字节，避免多次从可变工作树独立读取导致不一致；不能只检 ZIP 外层 hash 就声称成员验证完成。

D. 全局状态/package/issue 关系检查可依所捕获文件及受认证单元属性计算；实际谓词必须保真。无法继承的变更单元只重验受影响范围。现在没有证据证明任何一次全源重扫或历史全库语义重放不可避免，故本复核不授权此类运行。

## 5. 隔离测试及限制

`independent_toy_tests.py` 只 AST 提取 `_milestone_row`，不 import 管线；`INDEPENDENT_TOY_RESULTS.json` 记录21个断言通过：两个历史/当前函数 AST 一致、独立 toy canonical row 重建、machine/decision/lock/dependency/progress 改动改变 digest、必要状态拒绝、依赖 digest 非输入、旧新 segment 键差和旧 extra-key guard、五个合成 HAN 例。

Toy 使用 TOY/TOY_PARENT 与3个虚构条目；未计算或输出真实 M5 row/digest。这些测试证明特定纯函数结构与有限差异论证，**不是新 adapter PASS，不是原 M5 当前校验 PASS，不是文学审批**。本次只新增本报告及两件小测试文件，无正文/控制/旧锁/设计改写。
