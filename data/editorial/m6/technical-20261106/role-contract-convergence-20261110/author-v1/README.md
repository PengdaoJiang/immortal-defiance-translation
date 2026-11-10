# 只读首次冻结前契约收敛候选

候选位置：`role-contract-convergence-20261110/`。仅交父任务独立复核；未应用、未冻结文学件、未写 Git/index、未上传。文学继续并行。来源检查时 HEAD 已从派工所列4f314e67前进，最后观察31bb6682；并行文学提交不是本候选基底变更。正式 combined 保持61502B、SHA256 `90e46073f6108b5926245fe8a03cca72b81b5713c624423a260df9376c6dc157`。

## 交付与取舍

- `workflow.patch` 只向现有 `docs/workflow/combined-adjudication.md` 增补新件最小拼写和调用边界。未另建 schema、登记簿、接收层或新接收器。
- `scripts/optimized_translation/check_role_draft.py` 是标准库单文件工具，读根草案及最多3个立即自身子件。它不导入项目模块、不打开依赖指针；只校局部字段/类型、外选ID字符串相等、指针拼写和自身子件bytes/SHA。
- `scripts/optimized_translation/test_role_draft.py` 和 `result.json` 是微型合成验证及原始结果。工具自身没有输出文件参数，只输出stdout。
- 结构参考仅实际V09 P/C、V07 A的原件；未复制文学全文，也未执行真实reader/QA/native/cold。新派工用同一canonical字段，不回溯改写或重新签署已冻件。

没有再复制一份修改后完整workflow，也没有把代码重复打进patch。能省下的通用schema、递归收集器、兼容映射、真实链重验、常驻报告、历史镜像和自动填确认均已省掉。当前检查细节只覆盖这一小型局部表面，不把它推广为通用验证框架。

## 新角色如何调用

安装后从仓库根运行，尖括号内容替换为本次真实派工值，`UNIQUE_NEW_PATH` 每次取新的临时路径：

`python3 -B -X pycache_prefix=[historical staging path omitted] scripts/optimized_translation/check_role_draft.py --repository . --root <该角色域目录/output-locks.json> --role <producer|counter-reviewer|adjudicator> --task-id <该角色真实ID>`

P无pair；C加 `--pair <真实P_ID> <本C_ID>`；A按candidate.components次序加一或两组 `--pair <真实P_ID> <真实C_ID>`。未安装候选时，脚本参数仅换成本目录内脚本的准确路径，repository/root仍指实际所属checkout及本角色未冻域文件。运行不冻结、不填字段；本人必须继续完成实读、结论处置、全文读回和首次冻结。

适用：M6新段落en、完整notes add/replace/remove及零改保留的局部最小交付。注释内容只做string/null和操作/presence类型检查，不读源、不判断意义。A的既有单独title引用只核本地row/pointer形状；P若有4个必要子件则仅读根后返回 `applicable:false` / exit 2，不能据此删证据、拒绝合法title或扩大本工具读取。总领域输入最多4件。更多子件和其它既有专用协议继续其原流程，不加回溯门槛。

exit 1是已检查的局部结构问题；exit 0仅无已检查结构问题；exit 2是不适用，非文学拒绝。未完成status、非零待办、false作者声明的类型可以合法，所以exit 0绝不是“可冻结/接收/文学合格”。报告固定明确 `acceptance_checked:false`、`author_statements_verified:false`。ID语法不认证身份；指针实际外部边界、selected rows在P/C内的成员关系、Git/源/目标身份、作者实读和文学结论仍由实际角色及既有接收器承担。

## 实测

复跑命令：`python3 -B -X pycache_prefix=[historical staging path omitted] scripts/optimized_translation/test_role_draft.py`。本次27项全部成功，外部源/正文/P/C声明文件故意不存在。`Path.open`独立监测实际artifact内容打开，拒绝写模式，前后核自身文件未改变。覆盖3角色、双组件、零改、完整notes replace、既有title选择、别名/真实ID不等、bool计数/bytes、自指/外部子件、重复键、坏指针、字节不符、symlink和超限。

本次域输入最多4文件、3543B；检查函数最长0.001587秒。独立CLI实跑读3文件/1485B，函数0.000557秒，包含新解释器启动及退出的进程墙钟0.148944秒。解释器和标准库导入不计入artifact文件/字节指标。超限测试将同一LIMIT缩到2048B，仅生成2049B子件以测边界，不创建1MiB测试载荷。全套是合成结构实测，不是真实文学端到端接收或性能保证。文档patch的 `patch --dry-run -p1` 成功；正式combined SHA未变。

## 体积

- 待安装源码15027B、测试14655B、现有文档净增5671B，合计35353B。无需安装result/本说明到运行路径。
- 本候选全部5文件实际总计：46818 B（含文档patch、源码、测试、结果和本说明，无另存全文镜像）。
