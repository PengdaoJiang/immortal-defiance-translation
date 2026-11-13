# V10 whole scope literal：独立技术审查

实际 reviewer：`/root/resume_translation_work/review_v10_whole_scope`。2026-11-13 UTC。

## 结论

**ACCEPT，仅限此精确候选的 V10 白名单字面扩展。** 候选尚未激活；这不是 V10 文学接受、实际接收 PASS、整卷 QA 或将来接收合同的预签。必须等真实 whole A 完成，唯一正式出口才可选定实际冻结输入、当前基底及准确计数走原流程。

- base：141819 B；SHA256 `b7f190a1c33f6e50b5719094a21f2733add5ee0194bc3503a7331e861b17fe6b`。
- candidate：141826 B；SHA256 `4f276cf979094115e3c34038cf680c772d46a446d805f9cbc631b41045ebd94a`。
- 两文件唯一差异是第179行 `scope['volume_id']` tuple 增加 `'V10'`。去除此单一字面后逐字节相等，规范化 AST 亦相等。没有新增分支、特例计数、额外可写路径或豁免。
- 当前卷计划的 TR-V10 精确为 V10 / SU-001468–SU-001603 / 136 单元 / 8010 段，和委派范围一致。

## 保持的限制（实际静态读过的相关函数）

1. `configure`（161–258）仍要求精确 contract 字段、唯一 writer 和 HEAD、pipeline identity、连续唯一有序单元、计数边界、三个实际不同角色及准确 root/input 地址、UTC首冻后收据时间、实际上下文与明确 after 选择。新增 V10 只越过卷名白名单，不能单靠该谓词通过全合同。
2. `prepare`（1270–1359）仍核 P/C/A 根及全部声明交付身份、完整 whole P 表示、首冻时间、真实互异身份、共同有序 scope、当前/候选完整 subject。必须经原 combined A reader；该 reader 保持准确 final status、作者确认、直接输出和角色链验证。普通路径仍要求一个实际 whole P/C component。
3. 同处仍通过 authenticated `source.read` 读取准确 UNIT_IDS，检验卷属及段数；再与受控 volume plan 核起止、单元数、段数。因此 synthetic scope 谓词允许一份 V10 字典不意味着片段可冒整卷。
4. `unit_invariants`（683–707）及 `census`（298–332）保持完整题、注内容/存在性、source/TID/order/status 保护和精确 en-only 反演；V10 没有借用 V13 缺 unit.notes 特例。实际 136 个 unit.notes 是否都 present，仍由真实准备时检查，本审未读全卷 target。零差分无需造新改：changed_en 与 changed_unit_files 可同为零，但全部主体及留文责任仍要验证。
5. combined `_retained_scope`（331–348）仍要求准确当前 target bases、P自己的非空冻结留文判断及 C 直接选中它。`verify_retained_afters`（相关542–633）仍核各历史 delta 身份、唯一准确索引/地址、baseline after 相等、完整保留总数；若真有替代，须实际最终 A 自己可读处分及精确新 before/after，不接受未用豁免。此次字面不预先认证126项选择。
6. `apply`（1511–1609）保持 manifest/contract/script/code/HEAD/prestate/payload 精确绑定、已完成一次 QA 的 hash 和范围检查、当前 registry/subject/status、正式 writer 身份、源索引/范围漂移检查；安装后精确回读和原 writer 的 Exception 回滚路径不变。**原回滚只覆盖普通进程内 Exception，不因本审变成 crash-atomic 保证。**

上述为实际读器守卫的技术说明，不替代 P/C/A 文学判断或将来运行证据。旧 V08/V07 特例不因加 V10 自动适用；未增加 V09、V11、V12。

## 小测试及非执行边界

`TESTS.json` 记录23项通过：两个准确身份、唯一字节差异、AST一致、8个既有允许卷保持、V10唯一新增、5个其他卷仍拒绝、错误kind/scope_id/多字段/缺字段仍拒绝、V10受控卷计划一致。

测试仅编译并运行从 AST 精确抽取的无副作用 scope 布尔谓词，对 synthetic 字典求值；未导入或执行整个候选模块，未调用 configure/prepare/apply 或项目 QA。Python 以 `-B -X pycache_prefix` 的未建立外部新路径启动。

实际读取限 AGENTS、两份已指定 helper、小型卷计划、combined reader 与 mainline bridge 的有关代码行。本次没有读取真实全源、全卷译文、全历史或既有英文版；没有源扫描/散列/构建、native、cold admission、全库校验、prepare、QA、安装、commit、上传、派生或同行互投。只写本目录 REVIEW.md 和 TESTS.json；base/candidate、核心、文学原件、正式译稿、收据和计数未改。
