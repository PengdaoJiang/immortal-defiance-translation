# 冻结 v2 候选独立机械核验

状态：机械核验通过；该输入仍为 partial candidate，未签收、未安装，M3 未完成。

核验者 task ID：`01a12980-7838-7bb0-a3c2-5fb70b19375c`（取本 job `stdout.jsonl` 首条 `thread.started`）；与候选整理任务 `01a12964-d55d-7bc1-abac-cd18e6374d2a` 不同。未生成 P/C/A 收据。
受核 handoff：SHA-256 `02824AAC73657CF1705BE735B8180A53A98962864AB376799FEE4A37E8B7D2E4`；冻结时间 `2026-10-11T05:35:51.479965+00:00`。

## 核验结果

- source-lock：200/200 匹配；output-lock：100/100 匹配。冻结输入另有未列入 output-lock 的 `reproduction/__pycache__/prepare_candidate.cpython-313.pyc`，保留未改。
- 逐阶段、逐字段按 0078 → 0080 → REND-004264 → owner → retired → 东海 notes 重放：登记 `1309` 项，缺项 `0`、多项 `0`、before/after 错误 `0`；最终 12 张表逐行与候选一致。最终不同表行 1297，登记的顺序操作 1309；12 个重复行键是不同阶段/字段的顺序改动，逐项已重放。
- 0078 BK 的 ENPR-001725—001729 均来自 0078 差分；未归入 0080。BK 是机械再现，不声称恢复旧生成器（旧 hash `3E14DFB5FFE4806DF9B917B8828FE010906FBF031AACCCB72E89098875799AFD`）。
- 0080：280 项、487 条 selected use、553 条 coverage observation（其中 62 条带 inherited_candidate_id）；逐条锚、span、surface 和所带段哈希与 B571 manifest 对齐。161 个新增 owner 指针与实体逐项对应；另 10 项 0078 指针是既有值断言。REND-004264 按锁定差分新增；其记录保留 11 处全称锚和 D0184–D0192、D0194–D0198 共 14 条短称用法路由。
- 退役：30 个字段改动，覆盖 5 ENT 行、14 TERM 行及 6 ENPR 行；20 个 TERM/ENPR 对象各有去向，旧行保留。
- 0079 缺口仍排除：85 个 selected REND 缺口、5 个 source_id 缺口（N2E-DILA-KALPA, N2E-DILA-NIRVANA, N2E-ZHUQUE-VANGOETHEM, N2E-ZUO-DURRANT-WILLIAMS, N2E-ZUO-LEGGE）；candidate-row-changes 没有 0079 正式表改动。三路由只作为局部 sidecar。
- 东海只有 NOM-000544.notes 全字段替换；新值与 A 锁定 successor 的完整 UTF-8 字节一致。四项局部 sidecar 的有效范围按 A 锁确认：counterwalker 采用 CY producer successor／DA counter review，同时保留未改的 CK/CQ 前件；cultural 采用四个指定 overlay；other 采用 D001–D056 及精确 CY 路由修正；techniques 采用 33 个差分、九句和 R1/R2/R4/R5/R6 限定。四项均未扩成全包表格应用。另核 0079 三路由局部 sidecar，85+5 缺口保持排除。
- 源版本：patches `7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA`、B571 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`、D82B `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA` 文件锁吻合；F0CA `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C` 与 D82B 内声明的 projection 绑定一致，本次未重算全项目 projection。历史 D758 文本/段表也逐文件核符，三个变更段精确重锁。source-impact 明确记录 0080 F01–F05 的 P/C 源版是 D758、当前 B571 绑定仍待完成；它们不能由本次表格机械重放冒充已重新裁定。用户列明的局部源字、化灵草和苍龙源修尚未安装，本次未应用，任何后续源修须重锁受影响 subject。

## 继承与新核边界

DM/job-02（task `01a12964-d51d-7c00-bd8d-7d36dc399495`）的 36 项旧前件仍可复用，其 handoff 锁定的 `3` 个输出均复核匹配；其记录当时没有看到 job-01 冻结稿，因此不算本次 v2 独立核验。此次新核直接锁定 v2，并重放全部 1309 项顺序变化。
复现使用锁定 `assemble_v_projection.py` 与 `prepare_candidate.py` 的 job-local 副本，仅把 JOB 输出路径适配到本 job；均以 `python -B` 执行。V 的 `v-base-reproduced` 和额外 `v-base` 中 0080 row-diff 均为 B9A6…；成功候选 `mechanical-reproduction/candidate-delivery-reproduced-3` 的 handoff-locks SHA-256 为 `8E8E3FDD349B04544508AAF37454378CDE78D02300AD38451DDC8EC1E63805EB`。100 项输出中 91 项字节一致；其余 9 项只在路径、冻结时间或隔离脚本来源，行差分及 sidecar manifest 归一化后相等，候选 TSV 全部字节相同。

## 未解接口

候选说明只展示将 V 输出写入 `v-base-reproduced` 的两条命令；P 锁定 `prepare_candidate.py` 另在固定 `JOB/v-base` 读取 0080 的 producer-candidate 与 row-diff。空白独立 job 按说明直接复现会在该读取处因缺少 `v-base` 中止。为保持脚本检查不变，本次在本 job 另行以同一 `assemble_v_projection.py` 生成了 `v-base`；两个 V 输出的 0080 row-diff SHA 均为 `B9A6…`。建议根决定后续交付说明/脚本接口如何收敛；本核验未改 P 脚本。

完整逐项 hashes、身份事件、字段变化和差分记录见 `verification.json`。
本 job 交付文件及其字节锁见 `handoff-locks.json`；该文件不自锁。
