# 施工主任务续作入口

## 当前执行入口

本节是现行入口，就地维护；完成过程和证据留在既有领域记录与 Git，不新建状态页。以下是 2026-11-04 已核状态；后续以正式台账、有效责任收据和实际安装结果为准。

### 当前状态与待办

- 全书 2079 个单元、120697 个源段已有完整英文 draft，另有 23 条元数据；draft 不等于 accepted。实际状态见 `data/alignment/status.tsv` 和 `translation/en/units/`。M5 工作包 14/14 已完成 producer 登记；V12、V13 真实 producer 收据分别为 `RCP-20261104-4202`、`RCP-20261104-4201`，见 `data/governance/task-receipts.tsv` 和各卷领域档案。这不是全书 M5 accepted。
- M5 全书 PROJECT 已完成真实独立 P→C→A 并正式 accepted；准确收据为 RCP-20261104-4203/4204/4205，见 `data/editorial/full-draft-approval.json`、`data/editorial/delivery-gate.json` 及 `data/editorial/m5/project-20261104/`。阶段快照与有界核验见 `data/editorial/m5-full-draft-snapshot.json`；这不代表读者版已认证。按用户边界停在 M5，M6/M7 未授权。
- 三处未决字面源疑为 `SU-002073-P0029`、`SU-002073-P0034`、`SU-002074-P0001`：真实源 A 已同意在既有 M5 局部路径准确登记和处理，程序分类补充已正式留存于 `data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104/2073-A/procedural-classification-addendum.md` 和 `data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104/2074-A/procedural-addendum-m5-local.md`；具体解释、完整读者可见源注及其实际接收条件见 `data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074/local-source-issues.json` 与所指真实 P/C/A 原件。中文保持原貌，字面修复仍未决；不将猜测当修复或把局部处置扩大为全书接受。旧 M1/M2 重建候选未安装，不是当前 M5 的必做前置；若以后确有新证据或实际依赖冲突，按原责任链处理。

### 有效输入与责任

- 中文原生 critical SHA-256：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。用现有 `scripts/novel_pipeline.py` 和 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`、`source-units-8E0A7047DCB2.jsonl` 按 ID 读取 `zh_critical` 与实际段 patch；`source_line` 不是 JSONL 物理行。不得静改中文或使用既有英文版。
- 继承 M1–M4 与 TP 已有效结论及其范围、条件和真实责任；依据 `data/editorial/gate.json`、相关领域快照及 `data/governance/task-receipts.tsv` 定位原件。按 assigned scope 仅读本职必要的准确有效输入及局部 hold，历史仅在实际依赖时读取；`original_record_ref` 按准确 path/hash/bytes/pointer 和所指 Git 版本读取，勿以未搜到词头推断没有准件。不建别名表或旧任务树镜像。
- 文学工作仅用用户指定的 Astra；P、C、A 必须是真实独立身份，C 实读锁定 P，A 实读完整有效 P/C 链并逐项处分。原 P 必须实际消费有效新裁决。主任务仅核正式目标、首次作者确认字节、版本、实际变化及必要依赖，技术检查不能代替文学判断或代签。组件准入、同名词头和旧局部 A 不自动扩成新完整句或整章许可；旧拒件不能混作当前准件。
- 准确文学稿的字节与目标未变时继承有效确认、判断和 QA；不另设搬移后重复作者确认、同态全量 QA 或机械工具门。新内容、目标绑定变更或具体冲突回相应责任人；仅 hold 真正依赖该问题的稿。安装须核实际新增或改变内容及必要依赖，原子验证/回滚；候选或工具返回不明时先核正式目标、台账及实际结果，不盲重试。

### 唯一出口、恢复与暂停边界

- 实际 `/root` 是唯一派工、正式写入、组合/ID、Git 提交及授权私有 Drive 备份出口；其他角色不派工、不互相发消息、不写正式库。本机及原桌面主任务/助手保持用户指定的暂停，不擅自唤醒或恢复；本入口更新本身不是恢复授权。用户不承担编辑、核读或签核劳动。
- 备份沿用 `scripts/backup/m5_backup.py`、`archive_transport.py` 与 `backup-scope.json`，只保必要原件、独有差异及恢复边界；新增内容和必要依赖按现有流程核验，自然合成时实际验证恢复，未变旧史不重复证明。延续最多 8 个增量后自然合成、不加第 9 个的边界；以最近实际验证的恢复清单确定基点和顺序，不猜测或沿用过期基点。新 Git 包及 LFS 上传至私有目录 `1a0yH5HyG7viIzAQbOiTo6Mdoh8NQ0KjF`，必要 WIP 上传至 `1QkuvhgTOStd-xAhwcB4zrCYgjB2QrE5J`，恢复入口留在既有项目根；按 ID 读取，上传后读回核验。工具本身不上传，调用者须明确选择这些目录。项目相关存储目标低于 5 GiB，但存储优化已暂停；未完、独有、冲突及必要审裁材料继续保留，不主动清理或改 Drive 权限。
- 仅授权完成现有局部修订及 M5，之后停止。GitHub 推送、发布、共享权限变更、M6/M7 和效率研究均未授权；不因技术验证或入口整理启动这些工作。
