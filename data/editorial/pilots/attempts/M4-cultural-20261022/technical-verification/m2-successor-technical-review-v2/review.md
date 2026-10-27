# M2 accepted-successor v2：独立复验

核验者 `/root/m3_final_delivery_verification_sol`，实际 GPT-6.1 Sol/xhigh。**本次有界独立技术复验通过，v1 两个实复现均修复；没有新增阻塞。** 这不是未来真实候选、文学链或正式装配接受。

## 版本及读域

完整阅读 `handoff-v2.md`（2541B222…69788A6）、准确 before-v2 6F9F9631→A4DC01E8 的全部代码窄 diff 及 CB7F7A47→CBC13EA7 测试 diff。AST 核对生产代码仅 `_m3_verify_unchanged_m2_dependencies` 一函数变化，无新增/删除函数。被审代码准确 SHA256：`A4DC01E845D35458AEE66C85E97E076DD131ABDCB8E1E987575D7DA3339BDCBF`；本目录保原字节副本、两份 diff 和定位。此前 v1 整体实现的已查范围直接继承，不重读未变全史。

v1 冻结 18 个输出逐件重核零差，原失败日志、夹具和报告没有覆盖。29 个本轮输入见 `input-locks.json`。未消费或认可未签定的计都 v2 全候选，新 P/C/A 仍须本人责任链和实际标准事务。

## 实际检查

- 独立重跑本轮 23 + 未变 M3 successor 18 项：**41/41 通过**，完整记录在 `candidate-regression.log/.json`。包含合成机械夹具中的签名绑定、全链关闭、NAME splice、前态漂移、原子失败回滚及 post-M2 M3 恢复；文学 validator 桩不是实际文学接受。
- v1 原 **8/8 独立真实形状检查通过**，脚本原样复用到新目录，见 `independent_checks.py`、`independent-results.json`、`independent-tests.log`。完整未变 ALLUSIONS 174 项不再误拒保留历史来源；真实共享 TP96-0042 另一成员 `NOM-002027 / ZHOR-019253` 的正文变化及附加测试源重指均被拒。当前 1299 NAME 的阶段保全、默认中文/notes 严格性和真实签名输入 checker 接入私有事务的检查仍通过。
- 另补 **3/3 独立边界测试，29 个子检查完成**，见 `boundary_checks.py` 与 `boundary-results.json`：实际共享另一成员 claim 的全部 11 个非治理 schema 字段逐一漂移均拒绝；来源全部 11 字段逐一漂移均拒绝；缺失 claim/source 均拒绝。仅 `evidence_receipt_id` 变化和行序变化允许。未选历史 `ZHOR-003990 / NOM-002121` 的正文、source_id、notes 三种变化仍改变普通完整 M2 item subject，没有以 helper 不采用历史来源掩盖内容变化。

代码按相关组完整 JSON 相等，解析整组 required claims、全部 inherited members 的 claim_ids/source_ids 和虚拟 external_claims 来源；所需旧/当前 claim 除治理 receipt 外逐 schema 比对，再严格核来源全字段。虚拟 claim 内容仍由组 JSON 全值相等保护。对应显式/虚拟来源负例由本次独立复跑的 41 项覆盖。没有引入来源白名单、全局忽略字段、历史作者替换或数量覆盖。

## 限制与安全停点

本次只读正式数据并写私有 build 产物；没有完整 nomenclature QA、public guard、build 或正式 assembly，也没有修改正式代码、表、控制、快照、gate、收据、旧锁或文学稿。两组独立检查的运行前后 registry、M2/M3 snapshots、pilot、style、gate 与被审 pipeline 七件哈希全同。

41 项中的合成事务和本人两个签名事务检查不等于真实完整候选安装。此前旧 M2 external-route 模块前后均有 2 fail / 3 error 的限制未被本次解决或重跑，不能报全 suite 通过。只对准确 A4DC 代码及上述实际检查负责，不预签新 M2/M3/M4 责任链，不启动 M5。

复现须使用本目录准确代码/测试版本，在私有临时目录运行 `python -B -X utf8 -m unittest tests.test_m2_accepted_successor tests.test_m3_successor`，再运行本目录 `independent_checks.py` 和 `boundary_checks.py`。两脚本保存完整结果；不能只看进程退出码。后续版本须新目录，不覆盖本次冻结结果。完成本次冻结后安全停止。
