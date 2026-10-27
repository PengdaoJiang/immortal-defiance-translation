# M3 真正新增局部包：私有最小兼容

`/root/m3_install_compatibility_independent_sol` · GPT-6.1 Sol / xhigh / ordinary · 2026-10-24。

结论：现有后段已支持每个新/替包恰三行 incoming、完整声明包集合和未变旧链逐字段继承。唯一前置冲突是 `_prepare_m3_successor_registry` 对每个 incoming scope 无条件找旧 accepted 链。本候选仅将该两行改为10行：官方历史 M3 收据或官方 M3 DOS 曾声明过的 scope，仍原样要求准确旧 accepted 链；只有两处都从未出现者不关闭不存在的旧链。历史失败/已关闭 scope 不被重新解释成从未发行，不新增 scope 再利用政策。

正式基底 raw `86F0FDA4EF273B89346283294B95C06654C4433EAC7BD89A208ABE06CB143AFF`；候选 LF `C8E729BDD85E24D495751A4938FF26558C0E66D297ED67D53820576F5CDB756B`。精确内存重放补丁，AST 仅该原函数变化；调用者、真实 incoming 三方检查、19包成员全集、旧54责任逐字段检查和文学/内容 QA 均未改。

DOS 读取固定为 `NOMENCLATURE_DIR / dossiers.tsv`，不是 candidate DOS 或 candidate_bindings/current_view。正式调用处该常量仍指当前正式 DOS；若已正常安装新 M2，就是其保真的 after-M2 正式 DOS，不是拟新增第19包的候选表。读取原 schema 的完整 TSV，缺文件/坏头不回退。本补丁不增加参数、schema、gate、service 或新验收框架。

## 实际结果

- 原 `M3SuccessorTests` 十方法在候选代码上全过。只运行 registry lifecycle/control payload 的离线用例；未调用整套 assemble、capture、guard 或源/M1。
- 真实已成功八源替包原件重放：A56B官方 registry、8EC5候选 registry、90B4官方 DOS及 B445/A874/A711三份准确旧控制，`after_m2_successor=True`。原函数与候选返回文本、六实际incoming7641—46、两个scope完全相同。DOS 实读核为该准确历史 after-M2 前态，不伪称这些旧值仍是当前正式后态。
- 七个有界拒绝均用该真实已知 ARTIFACTS 范围作内存差分：全历史收据丢失但官方 DOS 尚存、残链、全部旧行 stale、当前真 P scope 损坏、DOS缺声明但历史残留、旧 provenance 篡改、只关部分旧链。均拒绝，实际首错见结果。
- 一个纯 registry-preparer 新分支 fixture 复用已有测试的 A/B scope：两官方来源都没有 A 时不索取旧链；其 incoming 仅供函数返回检查，不是生产分号、新P/C/A或未来19包 accepted 正例。fixture 也断言只读官方 DOS 路径。
- 当前实际18包/3355项/54责任行只做结构计数，不复审文学。八份正式保护输入前后同 hash。未读/改尚未到件的新 M3 canonical，也没有为它指定 scope。

总计十个旧方法＋九项窄检查通过。首次测试因选到同 scope 较早的 completed P、而非真实 accepted A→C→P 的当前 P，导致负例没打中当前链；更正测试选取后重跑通过，候选补丁未因该测试改动。未把此 harness 错误记作生产故障。

## 未做与后续边界

新 M2 PROJECT P虽已由根通知到件，正式 M2本次读取仍 FE219；真正新 M3 scope、canonical、P/C/A尚未形成。本次不声称真实19包/新三方正向或完整阶段 QA。它只解除“从未发行包必须有旧链”的机械矛盾；新包真正成员覆盖、67用途、16项独立责任及3355旧成员/54责任不变仍须既有完整标准流程。缺/残/漂移旧链不能借此放行。

无正式写入、Git、全QA、whole-M1/source、guard、assemble/capture；未复制完整源码、表或证据树。19个准确直接输入见 `input-locks.json`，私有测试与结果见输出锁。交不同技术身份窄核后，仍仅由根决定正式接入。
