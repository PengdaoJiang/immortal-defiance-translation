# 实际 4946 落点：仅新增差分复验

任务 `/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol／xhigh／ordinary。完成于2026-10-22T09:23:08Z。

**结论：新增落点通过，前轮唯一顺序兼容问题已解决。** 实际读取正式脚本 SHA 为 `4946CF6ECA18C65097FB166A4CC338B7FF5697F56C6074AC3F4AE304C88603A8`，不是仅复述建议。可交根继续既定标准 assemble；本报告不预称装配、完整QA、PROJECT或M4接受已成功。

- 对比作者原 `7C55DA17…2CC28`：新增判断 AST 精确等于已建议的 list／非空string成员／无重复／set相等，两组字段均检查。仅把这个新条件还原为原两项列表比较后，整份脚本 AST 完全相同；实际代码编译通过，未发现同处之外的新改动。
- 原36例沿冻结测试工具和case语句复用，只重新构建0079／NOM-000053、MATERIALS／NOM-000469两份实际小环境；其6个P/C/A输出仍为准确原hash。原来的两个顺序正例现在均通过：真实SHA解析的阅读记录四项反序；P/C同集合反序、真实原阅读记录不变。没有重写旧fixture、旧测试、旧结果或旧锁。
- **48例全部通过：原36例＋新增12例。** 新增反例分别覆盖 reading-scope 的 literary／route 两字段：null、object、bool、scalar string、含非string成员、重复成员；均保持拒绝。原缺项、错误C身份/P hash、错误证据hash、主体/指针、无效family、变化项伪继承、空理由以及A的理由/接受/REND等拒绝边界亦保持。

仅提取实际新增尾部作针对性测试，小fixture经原 `_m2_locked_reference` 真实hash读取；它们不是文学签署，也不被替换进完整接受流程。前轮372接口、原helpers、54链和原21作者测试结果直接沿[原独立报告](../review.md)与其不可变锁继承，**本轮未重跑这些检查**，更未运行public guard、标准assemble、整库QA、M2事务或Git。

旧install-ready锁中的A1B9及前轮窄核锁中的live B10E是各自真实形成时的执行代码身份；当前4946是根明确实施的代码后继。不改这些旧声明、不伪称旧123／147锁的live script零漂移。原完整源码只引用原path/hash，未复制；只在本新子目录生成新增结果和不足1KiB的小fixture。本人零正式写入，未改文学、正式表、registry、状态、M5或接受状态。交接即停止。
