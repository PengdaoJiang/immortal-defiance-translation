# FN02 独立机械核验报告

状态：局部技术核验完成；准备稿未安装、未接受。本文不构成文学生产、反审、裁定或正式收据，也不改变任何词项选择。

## 结论

39 个范围对象的候选物化与其锁定载体和已引用的有效 P/A 版本相符。核验到 30 条差分、9 个对象级不变对照；未发现漏项、错载体、错接对象或会要求新增文学判断的技术未决。报告可交组合出口参考，不能单独作为接受或安装依据。

## 范围与载体核验

- 从输入实算范围：24 条 owner-field hold、7 条 P 单字段 hold、10 组共 20 个共享 P 行对象；按 item ID 去重后为 39 个对象。
- after 文件有 30 个唯一 item ID；其余 9 个与锁定的 no-change 集合完全一致：NOM-000689、000713、000883、001673、002036、002565、003079、003083、003290。
- 30 个 before 值逐项回到精确 carrier：26 条 `english-main-selections.tsv` 记录及 4 条 P-hold 记录。原 selection 表 carrier 中有 23 个既有 REND ID、3 条本就无 REND 的空主选记录；不分配、不重排 ID。所有记录仍标为 prepared/not-installed/not-accepted。
- 10 组共享行的 20 个位置逐一按 P 行顺序、中文 item ID、对象位置、REND key 及该对象的 `p_form_by_row_position` 对齐。9 个不变对象保留各自正确形式；没有把共享行里某个字符串的出现当成该对象采用。62 个 basis 引用均能回到锁定 source key、path/hash 与相应 locator。
- 用户给定的 FN02 输入/输出锁、所列输入和来源哈希、两项输出哈希、复用的 FD 报告哈希均匹配。FB 基底锁和 FD 独立报告按既有锁复用，没有重放 FD 的 676 输入/549 外层/544 候选全树核验。Title A 的有效 item-adjudication 行另经其冻结 handoff lock 核对。

## 关键差分及条件

- 六处共享行错接修正为对应对象位置的 P 形式：NOM-003078 `Wood Yao Commandery`、003081 `the fourth immortal abode`、003084 `Cloud Yao Tower`、002566 `the Earth Trial`、003289 `Mount Su Temple`、001674 `Luotian's Southern Region`。成对对象 NOM-000883、003079、003083、002565、003290、001673 的原值保留。对象映射来自结构化位置与 item key，不由相同英文串推断。
- NOM-003297 的 carrier 原始字符串误带 NOM-003296 的 Wu 形式；按孙国自身锁定的 P/A 关系保留空主字段，after 只列有条件的 `Sun` / `the state of Sun`。NOM-003296 仍为空主字段并保留 Wu 两种条件形式；两项没有合并，也没有挑选唯一主名。
- NOM-003004 使用较新的 item-specific local A：主字段 `Counterwalker bead`；保留冠词、复数、必要解释及已识别单珠的条件；旧 artifact 值只作 before，不回退 `Defier's bead`，也不把 `Counterwalker's bead` 加成可用变体。
- NOM-003034 的 after 与锁定的较新 D03 / `TITLE_AFTER:index 48` 一致，为 `Grand Diviner`，保留姓名/会名结构及推衍、筹谋、军事指挥、说话者与死亡状态的限制；不恢复旧 `Grand Intendant`。核对的是已裁 after 的传递，不是本通道重新选择职衔。
- NOM-002869 保持主值 `4876`；`No. 4876` 仅限原文明确编号，裸数字用于相应自报/追责，逐位读法限原文明示发音；不自动加 No.、逗号或身份推断。此项与 title A 的 number-as-name 处分及锁定 P 一致。
- NOM-001996 主字段保持空；`master` 关系述语、`Master` 呼语、为师/家师/先师的第一/第二人称和已知状态条件分别保留。NOM-002732 也留空主字段，只保留随已披露身份而变的两种 envoy 结构。
- 七个 P 单字段多式项目（NOM-000030、000322、001996、000175、001327、003296、003297）及 NOM-002732 共八项均没有伪造单一主名。其条件分支保留在 after 记录中。
- 24 项 owner-field hold 按逐项锁定输入处理；本报告没有把“字段暂留”泛化为“未研究”，也没有复查无关历史。

## 边界

只核本任务的 39 项范围、30 条差分、9 项对照及其直接锁定来源；不做全项目 QA、不运行 assembly、不重审 FD 全树，也不重裁文学 P/C/A。未写正式表、pipeline、M2/N0 投影、接收状态或其他 job 文件。真实 task_id 由宿主从 `thread.started` 写入 stdout；本文不代签、不编造。
