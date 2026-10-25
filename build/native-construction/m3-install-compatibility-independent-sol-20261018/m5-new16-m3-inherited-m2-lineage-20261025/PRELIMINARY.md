# 安全部分交接：补丁静态范围，真实guard仍运行

执行者 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary，2026-10-25。此件不含运行中guard/16manifest最终结果，不构成技术全通过、阶段QA或安装。

基底 raw `01E28051AE44EB6F5556AABFE0F45BF98F1448FA646CBD1DEB262EE8ECB18486`；私有候选 LF `AB08E787272D8C9E7CB87A32B0F5B9FA0616878D0A8A2C7FA5B54E6429A861F8`。补丁只改 `_m3_inherited_m2_input_sha256` 与 `_m3_locked_package_predecessor_context`，无新增函数/参数/持久状态。`edits.py` 验证完整AST仅这两函数变化；未改正式代码、候选或旧锁。

- 原manifest遍历0CE→FE同源后，遇到真实7631签定FE→2698/D9跨源，原同源条件直接拒绝。候选保留精确archive字节/captured要求；跨源时另须等于从当前accepted M2真实P链解析的source endpoint、该端点自己的24和真实历史M1 rows，再调用原 `_m2_accepted_successor_evidence`。原完整source/M1后验或同次真实guard proof仍必须成立，不是删source防线。
- current statement声明FE snapshot仍用logical formal路径，live已0CE而hash不同。候选只对该唯一logical M2路径，沿当前真实accepted M2 P的精确直接前态24取同hash原件；原函数继续核其manifest及snapshot，错hash/路径不搜索历史、不兜底、不重署作者。当前8处实际声明都是FE的同一情况，不新增任意多跳snapshot定位政策。

已完整迭代DDA856失败报告的3679错误：16旧manifest首因＋16hash跟随；8 carrier snapshot首因＋8作者跟随＋1conditional跟随；273 ENPR资格；3355 REND scope；2总体错误。只有新16包1/19接受，3371 approved REND；2625warnings保原记录，未另作文学裁定。

在启动guard前，已完成273条实际ENPR→对应旧包已签proper-name-pinyin-route及真实正字法source的精确映射；3355条实际REND→原包reviewer的现成role/scope验证均无错。这两类消费者只在包artifact成功后发布route/membership，因此现有报告与包失败级联一致；未改资格或责任规则。实际8 carrier及16manifest最终调用结果仍等下件，不能从此部分说明推出全通过。

根明确许可的**唯一一次**真实当前M2 guard于 `2026-10-25T06:36:20.991775Z` 启动，生产代码仍01E。后续仅在同一进程/作用域把实际不可伪造proof传16条manifest；不序列化复用proof、不重试guard、不跑完整M3/assemble。如真实guard失败，必须报告失败，不用哨兵或既存摘要冒正向。

原始生成脚本与补丁已固定。此部分锁只覆盖静态技术读域及该固定脚本；完整运行结果、准确新增读域和最终结论另行冻结，不回写本件。
