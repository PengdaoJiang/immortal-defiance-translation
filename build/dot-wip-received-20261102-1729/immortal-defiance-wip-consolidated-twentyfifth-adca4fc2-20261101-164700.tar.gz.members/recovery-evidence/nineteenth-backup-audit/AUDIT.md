# 第十九备份候选：独立技术窄核 PASS

**无已发现阻断；此 PASS 只覆盖准备，不是第十九真实备份完成。** 固定正式边界 `2ed2fe9c4c0dcf152d56b14e70e365c4804e1db1` / tree `66ca594dbcf725b1192ddadad454cb4838b13276`。仅按路径与钉住 source-unit 索引核 1520 draft / 89080 源段、10 produced；未重复正文或文学核读。M5 未完成，M6 全未启动。

## 本次独立实得

- 候选 `SHA256SUMS.json` 的 24 个精确 source/config/evidence 锁全部合；四运行源的**整个源文件**仅有 `eighteenth→nineteenth`（含大小写）与 `three→eight` 描述变更；transport 与旧输入保全 auditor 逐字等于第十八已审版本。没有新算法放宽。
- 观察原报告 36/36，并独立重跑同一有限合成套件 **36/36**：15 transport、21 Git/保全/部署；stderr 空。恰 32MiB 与大于 32MiB 均由 16MiB 有序片在无原整包的下载夹具目录重组成功；拒绝错 manifest 锁、错序/重复/缺片/坏片、覆盖和错误 logical ID。仅合成测试，不冒真实构建或恢复。
- `ROOT-ALLOWLIST.json` 恰 11 条精确紧凑证据；没有整个 prep 或 fixtures 扫描。另有原有 `BACKUP_SOURCE_NAMES` 恰 7 个必要工具源；两者合起来保留运行源、输入配置、差分、测试源/报告、scope 检查源/报告和锁，不需要保留大型夹具。
- 当前 actual snapshot 与候选参考副本在此次核验时逐字同为 31664 B / `fef9193cb75156edafc651ba81ade83db309ea2b3ba8f89bb40297ee6569f96f`。36 个 recovery roots、99 个 exact recovery files 全保留；三最新 roots 1516–23、1524–31、1532–39 的当时所有 regular files 均被选中。选择数从候选早先 8030 进至本次 **8051**，只是有界观察，绝非未来捕获界或全局原子瞬间。root 应在**当时最新 actual** 上加精确文件并重新钉 SHA，**不要部署覆盖候选参考副本**。
- 九输入恰为已核十八完整 standalone tar + 1052/1111/1123/1149/1238/1303/1331/1349 八 delta。配置 SHA `d6a2e25fe624e8a8571235c8bbb4d73d6bd5e5d5c5e3ee7639a6eaf7e47cc5d3`；长度、精确 Drive IDs/whole SHA 与本地 root 已核回执绑定，实际 `required_wip_base` / ordered deltas / `parent_archives` 关键字段相符。十八 completed transport manifest 1906 B / `9eaf87edff27e554d184b215a2c7fddaf20c9db9c53759772d5c813df8bb1da7` 锁相符，逻辑 ID `private-drive-4f45a2011ef84f5d2e` 不是任何 part ID。远端 raw 和旧整包/payload 已由 root 核，本窄核不重复它们。
- 独立 metadata 计划：9011 旧 member 实例 / 8953 路径 / 9011 path-hash 版本、58 个额外 prior destinations、0 碰撞、54 继承 Git refs。最终 1349 回执 1673 B / `8ec0f94f3308b53ad6c7c490ae719e823fed4838b6d86a5dc64b34636e030ad0` 合。本计划不替代新包生成后的独立权威旧字节审计。

## Root 执行门槛（尚未由本审计执行）

1. 保留最新 actual snapshot 的所有旧 roots/files，仅加候选 11 条和需要的本审计精确紧凑证据，然后钉实际 snapshot SHA。root 唯一正式写入/提交/上传出口；正式 HEAD 不得在捕获中前移。未提交 P/C/A 可推进，必须保留逐文件稳定读取区间、终末新增、漏读/消失/不稳定/捕获后变更记录；重要变化必要时用新唯一 stamp 重捕，不静默冒已保护。
2. 用新唯一 stamp 生成 target minus **最初 e237** 的一个 cumulative，以及新 standalone WIP。真实独立 Git 恢复必须在不存在的新空 bare **只导入原 full + 此 single cumulative**，通过 HEAD/tree/tag/content/history/LFS/fsck/无 alternates/无 hardlinks/无 active-object borrowing；不得用十八累计或旧小 Git 增量补洞。
3. 新独立空 WIP 目录只用新 standalone tar + 同一个已成功新 bare；`required_wip_base=None`、`required_wip_deltas=[]`，不得打开九旧包补缺。另行以精确九权威输入运行 `audit_wip_input_preservation.py`，确认每个旧 member 每个 byte version 均被新包保留；不能把此独立审计误称恢复依赖。
4. 任何档案 `>=33554432` B（恰 32MiB 也算）保留完整原档案，另制有序 16MiB parts。逐片远端 raw bytes 核后，填真实 IDs 到新 completed manifest、锁 bytes/SHA、上传并 raw 核真实返回的 manifest ID；manifest ID 不等于 part ID。只有下载 parts/manifest、没有原整包的新目录先按锁重组整档并核 whole SHA/长度，再做实际独立恢复；本地整包不能掩盖运输缺片。
5. 达八 delta，不再造第九；只有真实构建/独立恢复/旧权威保全/远端 raw 与 parts-only 恢复及准确回执齐全才切默认。上传中断先核是否成功再重试。保留旧包与失败残留，不覆盖/删除。无共享权限变更、无本机唤醒、无 M6/M7、无文学 accepted 或运行进程恢复宣称。

## 边界与文件

本审计只写此新 `nineteenth-backup-audit/`；没有项目或 `[historical staging path omitted]` 修改，没有真实建包/恢复/上传/提交/删除，没有子代理。现有回执的远端状态依 root 已提供的核验，不声称自己再次远端核过。全部合成夹具只在本目录 `synthetic-fixtures/`，**不要将其加入 snapshot**。

机器结果：`INDEPENDENT-RESULTS.json`；合成复跑：`INDEPENDENT-SYNTHETIC-REPORT.json`；审计源：`independent_audit.py`。`ROOT-ALLOWLIST.json` 给出本审计 6 条精确紧凑保留建议，`AUDIT-SHA256SUMS.json` 锁其余五条且不自哈。
