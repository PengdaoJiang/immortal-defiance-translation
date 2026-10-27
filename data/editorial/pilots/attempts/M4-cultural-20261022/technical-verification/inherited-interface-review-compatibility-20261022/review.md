# 当前 C 处分格式兼容候选（2026-10-22）

实际技术身份：`/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol / xhigh / ordinary。本件是私有源码候选和有界技术重放，不是独立复审自己候选、文学 A、完整 N2–N4 QA 或安装回执。正式写入仍仅由主任务处理。

## 实际原因与完整小清单

以现行源码 `B10E9EC58FB69001788E4318DD661B70FA661CC805F8BB24D5DC8E4EDB1255B1` 为准确基线，继承读取尾部无条件要求当前 C/A 每行有 `reason`。当前真实 C 已用逐项 `recommendation`、`review_basis` 和签定包级说明分别表达未变继承与当前消费审读；它没有把这些说明复制进每行 `reason`。A 每行仍有自己的明确理由。

按现行 helper 的实际资格条件，18 条有效包链共有 372 个继承接口：99 个 N4 表示载体、0080 的 273 个 N2 拼音来源应用。实际原作者、准确历史 P 及收据见证、载体/所选 REND 相等、条件载体/附件、声明证据、来源应用和这 372 项的当前 M3 subject 均通过现有函数。54 个当前输出另经现行 selected receipt validator 校验，18 条当前 P/C/A 角色、独立身份、scope、边及输入输出 hash 相接。

从原函数准确提取继承接口尾部重放，完整得到 99 条 C reason 错误，不是首轮 CLI 显示的 16 条：0079=1、ALLUSIONS=5、ARTIFACTS=1、CULTURE=24、FORMATIONS=7、MATERIALS=4、MEASURES=1、OTHER=9、PLACES=40、TECHNIQUES=7。273 条 N2 原已有逐项理由，无此错误。完整项号、P/C/A 文件和项指针、原作者、subject、原错误逐条见 `interface-replay.json`。这不是对 assembler 其他所有诊断类别的断言。

其中只有 **98 项属于未变继承**。MATERIALS 的 NOM-000469 是准确变化项：C 行为 `current-successor-consumption-reviewed`，并有 `/item_records/33` 和 `bounded-proper-names-sixteen`；不得让它使用未变继承说明。其真实 C 可读稿第 9 节明确包含 469，实际 reading-scope 的 `confirmed_package_scope[6]` 绑定该确认 P 及变化项，`inherited_prior_actual_reading[7]` 给完整词族原 P/C/A。这里只核已有声明和绑定，不评价其文学取舍。第一份继承专用候选正确保留了该项错误，原结果留在 `first-inheritance-only-*`，不覆写成通过。

## 最小候选及拒绝边界

`candidate.patch` 仅改原继承尾部一处读取，未改任何存储读者、M2 guard、subject、链、source、promotion、当前载体判定或收据合同。完整前后源码均附；候选 SHA：`7C55DA17FDAD49FC439CAFBA6B1ADCDA51932E7A3F45975D12085552AAC2CC28`。

- 保留逐项 `reason` 原路径及 A 的逐项理由要求。
- C 缺逐项理由时，未变路径必须是 accepted + 精确 unchanged 标签，明确在当前 P 的 inherited 列表，且不在 P/C 任一文学/路由变化集合；P/C 两组变化集合必须相合，列表形状/重复严格检查。读取的是真实 C `review_scope.inherited_review`，不是拿标签当理由。
- 当前消费路径单独处理：明确 current 标签、P/C 变化集合相合、非 inherited 成员、准确 P 项指针、有效 family，以及真实 hash 锁定可读 C 和 reading-scope；reading-scope 的 C 身份、确认 P hash 与准确变化集合也必须相接，才读签定 `current_review`。不允许变化项冒作未变继承，也不填造新的理由。
- 原函数的当前主体、实际 P/C/A 注册表/锁字节、真实独立身份、原作者、精确载体和 REND 校验全部继续生效。新分支不返回任何伪造逐项字段，也不修改旧稿。

## 实测与限制

`check_inherited_review.py` 是本件私有针对性测试，不是装配工具。它仅重放原函数准确 AST 尾部、调用原接口 helper 和 scoped receipt validator；没有调用全量 validate_nomenclature、public M2 guard、完整 N2–N4 validator、assemble 或 build，没有创建 reuse proof。

21 项测试通过：372 个实际接口由原尾部 99 错变为 0；空理由/仅标签、非 accepted C、P/C 任一变化集合、变化项伪继承、缺显式继承成员、坏列表/重复、主体/指针漂移、错误当前阅读记录作者/P hash/变化集、坏证据 hash、A 缺理由/非接受/错 REND、错原作者/载体/REND、缺当前确认/假旧收据见证、坏当前输出 hash、同身份/错链/scope/input hash 均保拒。AST 比对证明除该尾部外整份代码 AST 不变；候选可编译。补丁 hunk 计数和上下文检查、内存应用等于候选文本均通过，未操作 Git。

只实读当前规则、准确 install-ready 交接、完整当前可读 C 及此窄接口必要锁定字段/引用；没有重读 3355 项文学、旧整树、M3/M4/TP5 或 M5 正文。123 件实际读域逐一列于 `input-locks.json`，结束时重核无漂移。正式脚本仍与 before 原字节相同；正式表、文学稿、registry、gate、快照及 M5 均未写入。须由另一真实独立技术角色审查该候选，之后主任务决定是否应用并运行标准事务；本件不预称完整安装能通过。
