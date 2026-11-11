# 元数据后继读域

实际角色与原 A 相同：`/root/resume_m6_and_backup/adjudicate_v12_1841_1856`，同一上下文，无新文学角色或模型切换声明。

## 本次新增工作

1. 读取 AGENTS 和当前 continuation 的有效入口／当前父任务接续边界；不将历史暂停误作当前授权。
2. 认证原 A 四件准确 bytes/SHA，读取其 root 与 input 元数据，并只读现行 `scripts/optimized_translation/combined_adjudication.py` 的必要 reader 契约，确认 flat-chain／canonical 的语法冲突。未调用该 reader，也未跑 checker、prepare 或 QA。
3. 新 input 保留所有原字段值，仅移除顶层冗余 `complete_locked_P_C_chain`；用原 A 四件身份和原 input 指针继承链说明。独立 16 个 BASE、source／接口和 single-component direct 边不变。不读取原始源容器、source index、正文候选、P/C 全文或其他文学原件以重新做一轮裁决。
4. 写完新 adjudication.md、reading-scope.md、input-locks.json 后，由本人逐件全文回读，之后才首冻新 output-locks.json。原四件不回写。

## 精确继承而非本次重做

原完整文学读域以 `data/editorial/m6/v12/adjudication-1841-1856-resumed-20261111/reading-scope.md` 为准：8552 B，SHA256 `2af5d2d6d8a96430e4d3b4fb170a0fa1363db93835e0ebed543494265380822c`。原文学报告 20051 B，SHA256 `1b63db526f8d88d1b266aa18a8c30c69630534c72fe896bd0894234489002f34`。两者与原 input／root 的准确身份统一列于本后继 input；不在此复制报告或整链。

原实际完整读域仍为 SU1841–1856 的 896 critical 中文／准确候选英语双语全文、另轮 896 最终英语连续读、16 标题与全部完整 unit.notes、26 完整段注／870 缺键，以及 SU1840P41–57 与 SU1857P1–8 共 25 双语接口；两根六子与必要领域原件的真实范围、历史责任和未读边界全部原样继承。原 fixed read revision 为 `6a7bde8de519ee7ac1e4193932804b12cbe240ad`，独立正文 BASE 为 `50611ebf93ee341fd4c9c792ca7cbb7f1e813370`，不是后继写入时的当前 Git 版本。

本后继 input 中 source_admission、domain_reading_reference、additional_domain_inputs、candidate_reconstruction_reference 和 coverage 等保留文本均描述原 A 已完成的行为；本次只继承认证元数据，不宣称重新 source-aware 读取、重新重构候选或重新核遍文学原件。源 index 身份及 guard、全部完整注／源疑／文化损失／时序与声源限定不变。

首次 formal prepare 的 QA 前拒绝及输出目录 0／QA 0／正文 0 来自父任务的直接报告，非本任务运行结果；这不构成 QA 通过。本任务 prepare 0、QA 0、源新读 0、全源散列 0、正文改动 0、工程测试 0，未执行 Git／远端操作。新后继尚未安装，完成 M6 后停止，不启 M7。
