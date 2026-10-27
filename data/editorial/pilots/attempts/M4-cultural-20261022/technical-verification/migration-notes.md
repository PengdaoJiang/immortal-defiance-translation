# 局部 M3/M4 后继：最小技术衔接建议（只读）

这是现行接口定位与建议，不是实现、接受或新迁移框架。依据主任务核实的新授权；M1/M2、旧稿／旧链和 TP5 原始实验保持原字节。

代码调查版本为主任务 `before/scripts/novel_pipeline.py`（`2526FE92FD5F579853DB60B540CE0DCE04670D93724D5871C09F9BC05D8796A1`）。收口时 live 施工代码已变化；以下行号与缺口均指该调查版本，不冒称已经审核后续新实现。

## 建议采用主任务提出的 successor-registry 分支

未见比该方案更小的现成公开 M3 后继入口。现行 `_prepare_m3_receipt_merge`（17723）只允许新增 ID；`assemble_m3_naming_system`（17940 附近）要求 incoming 恰为全部18包的54行。不能仅追加同 scope 新 accepted A，也不能为配合旧接口重办未变包。

可在现有 `m3-assemble` 增可选完整 `--successor-registry`，首次安装的 `--receipts` 原行为不变。直接借用 `_prepare_m2_repair_registry`（15663–15945）的既有约束，而非改写旧登记：

- 旧行 ID／顺序全部保留；除 status／notes 外元数据逐字段不变。未变行 notes 也不得改；终态不能复活。每个关闭对象必须是其现行有效的完整 P/C/A 三行，三行同一 stale 或 superseded 终态，并有准确新说明。
- 关闭范围限于实际待替换 M3 包、其旧 M3 PROJECT 和当前 M4 两控制所引用的链；不可借此关闭其他 scope、M0–M2、早期历史链或任意 stage。新增包链必须全新 ID、真实三任务、完整 accepted，恰好替换这些关闭的包，不夹 PROJECT 或别的行。
- successor 模式下，把“incoming=全18链”改成“incoming=被替换包的新完整链”。仍保留 combined 的全18包覆盖、唯一 accepted A、完整当前候选 QA，以及未变包原链／受治理投影和原附件字节不变的约束。只删掉全集断言会放过漏接。
- 不照搬 M2 helper 的“关闭 PROJECT 当场替换”条款：包事务关闭旧 PROJECT，新 PROJECT 仍须在实际正式投影产生后，沿现有 `m3-receipts-assemble` 的准确三行与 subject 校验追加。

## 安全失效与恢复必须同事务衔接

在既有 `_atomic_replace_file_set` 事务内，同时合并候选表与登记、原字节归档旧 M3 snapshot／pilot／style、使这三控制 status=stale，并置 M3 和两项 M4 门禁决定为 false；保留旧锁值作历史，不静默重锁旧 captured/approved/frozen。M0–M2 的决定、锁、snapshot、Chinese projection 和原文均不变。对读前状态、正式登记与各目标字节做并发前态检查；验证失败原子恢复，不能先关闭链后留半安装的有效控制。

当前 pilot 直接绑定的是 nomenclature **manifest raw hash**，不是每个英文表值或 M3 snapshot；manifest 未变不代表改名后旧试译仍有效。因此此次相关 M4 必须显式安全失效／归档，不能只依靠已有 raw 绑定自动传播。新 M3 完成后，再由真实文学链处理受影响试译／风格，未变部分准确继承，不重跑 TP5。

`capture_m3_naming_snapshot`（10656–10679）虽能验证 stale 状态，capture 本身拒绝任何非 not-started 的旧状态；已有 output_path 方式可准备全新候选，但不能直接接已安装的 stale 控制。主任务拟增显式 `--replace-stale` 是有界方案：只对确为 stale 的现行文件，在原字节历史归档已核实且不可覆写后，运行原当前报告／M2／新 PROJECT subject／完整链验证，原子安装新 captured。原有“有效 captured 幂等、不覆盖无效 captured”保持；不能把 captured 先改名为 not-started、允许任意覆写或更改旧 snapshot hash。

## 另一个需要带入局部测试的真实既有约束

`_m3_inherited_item_carrier_author`（6475）要求声明作者等于 **直接 prior P** 的作者，并核 item/REND、声明和条件承载精确相同。部分当前已接受 P 本身已经继承更早作者的 N4 声明，新一代若再原样承接当前 P，不能假定这个一次继承接口天然可传递。必要测试应使用真实现行 P 的该形状；若确需适配，只按精确已接受链及相同声明／条件传递，不改旧作者 ID、不扩作者白名单、不重做320接口。本段只定位风险，没有提出已验证的新递归实现。

## 规则与 M0 的最小边界

已确认 `m0_foundation_payload`（2870–2950）不含 termbase-policy 或 nomenclature-research。legacy live-target 仅检查 AGENTS、codex-governance、milestones；本轮若只修 AGENTS／命名政策／研究指南，不必为后两文再造 M0 接受层。AGENTS 改动会再次不等于当前获准 F7BF… 版本，应在既有 exact authorized successor 位置绑定准确前后全文及用户授权后继；不能接任意文本或改旧 M0 锁。codex-governance、milestones 无必要不动。

现行文学消费入口：`docs/workflow/continuation-20260919.md` 顶部“本轮统一纠偏”；`docs/editorial/termbase-policy.md`；`docs/workflow/nomenclature-research.md:85` 的 N2/N3/N4；guide:60、taste:31/51 的旧 Nie 取舍；实际 pilot 的 PILOT-003 及其当前 P/C/A。规则后继不是新译名接受。数据仍由唯一组合／ID出口产生，主任务唯一正式写入；本助手未运行 QA／guard／build、未实施任何修复。
