# D9A4 M2 PROJECT 完成态后继生产稿

producer_task_id: 01a12b60-b16a-7931-a499-cb6aa888d2a4  
producer_receipt_id: RCP-20261011-5010  
created_at: 2026-10-11T14:49:28Z
subject_sha256: 3DCADEFA0372AD184C7FA153ABAE3DFEE19A4CD87DE363017E6453E6D1450168  
screening_sha256: F7ADD9219D9F1FABBC271EE8AF5FF5C7C93BA0596430DEEF1A1596BF76F983A6

## 交付处分

本 P 生产一个以 FI 锁定文学接受为前提的完成态候选。FI 的实际最终文学处分仍是 accepted，原 subject 为 291E；本稿不重做该文学裁定，也不增加研究结论。唯一影响 subject 的内容变化，是候选 manifest 的 chinese_research_complete 从 false 改为 true。此标记参加中文投影，故新 subject 为 3DCADE…0168；旧 subject 不能沿用。

候选中的英文完成标记仍为 false。该 manifest 值表达真实 P/C/A 终链成立后的完成态，不代表本 job 或 M2 已正式接受。标准 dry-run 仍因当前治理指针和新 subject 的接受链尚未装配而拒绝，详见下文。

当前真实身份只取本 job 宿主 stdout.jsonl 首事件 thread.started.thread_id：01a12b60-b16a-7931-a499-cb6aa888d2a4。首事件字节（不含换行）SHA-256 为 8EFC7EFDE9AE8331A3BEEA5F6CBCA7E887720FDA043C6A1839FA6B60AF4109FC。request.json 中 task_id 为空；没有使用 owner、环境继承值或旧任务身份。

## 锁定的有效链

本稿完整读取并承接以下锁定链及其适用控制字段；旧 JSON、Markdown、收据候选和附件均未改写：

- P5007，task_id 01a12b28-ee61-7bd1-b763-1275131576a8：producer JSON 6749D2CDAE9FD06694686EDEEB1570C83A7C2B90330414800F21DED1FE8193F6，正文 9232D16DA5B1A2EB95DC58BD5A2165AAE37C39F8869D92F929D4847647B347A4。
- C5008，task_id 01a12b3a-b2d6-7e10-91f2-55a6de61c42d：counter-review JSON C6F197FAE235483018103286FC0D739B500FF5CA03003BAC2DE41114DF573BF3，正文 C647563E68F71923B2C378BD5A2165AAE37C39F8869D92F929D4847647B347A4。
- A5009，task_id 01a12b4b-7fda-7302-bc03-4777d7f18e3b：adjudication JSON F790EF7FA7852DDCB1A8B33708119A1D2B3D9C76DA5076D0B58E4FA3C957AABE，正文 7DF717B5FE99B268BFAAC982D2C75FB2D121F490C55AAA798EB10CF3FDC00D80。

FI 明确接受了 P5007→C5008→A5009 的 subject 291E 文学值、119 行责任承接和各自实质限度；FI 同时明确 stage_accepted=false、formal_acceptance=false。当前候选把 5007—5009 的 registry status 统一转为 superseded，并注明 FI 文学接受继续有效、完成态后继另锁 subject。这是新 subject 的生命周期边界，不撤销 FI 的文学处分。5001—5003 及 5004—5006 的关闭状态原样保留；4001—4003 仍 stale。

## 候选副本和精确差分

唯一基底是 FF 的 68 文件候选，FF output-locks.json SHA-256 为 48806486DC6EA6A24C002BE4AB2A39F0EAB1A3ADA95F1CEF78170303A6195256，原候选树 SHA-256 为 2129F95C13D2BE549D1A0E0C21367D85F532B51B4B0E3E4BF6B1F0EFFFB19AEE。

本 job 已复制完整 68 文件到 build/candidate-root。新树 SHA-256 为 F01C8645AFCCC31916269D1DC456563D3FF28C97E62AF54DFF3B07593ED10F95。与 FF 相比，候选只有两个路径改变：

1. nomenclature/manifest.json：唯一非收据变化为 chinese_research_complete false→true。english_naming_complete 继续 false。manifest 从 SHA-256 FBB5114D8518B76C76680B382C420308D0B83D269AF9D803E1B3B144293374B2 变为 9A5063D3F84BE2666F3662BAB6652B5C9E142764D272C80690FF036BB4DCC206。
2. task-receipts.tsv：保留 FF 已有历史原字节；只将 5007—5009 的 status 改为 superseded 并写同一 lifecycle note，继而按真实 FH/FI receipt-candidate 追加 5008、5009。身份、时间、输入输出 hash、上游关系未改。该候选 registry 不含 P5010 行，也没有 C5011/A5012 行、身份或输出。P5010 只在本 job 的真实 receipt-candidate.json 单独交付。

小说与批判文本、screening、items、sources、origin/NAME 实值、各旧附件及其历史内容保持 FF 原字节。output-locks.json 对完整 68 文件逐项锁定；candidate-preparation-check 记录允许差分和逐行治理核验。

## FI 接受值及其适用边界

A5009 接受三句首锚修复，现值和限度按原裁定继承：

- NOM-003362：247P38 为四派联盟首次直接称名；250P27、250P34、259P6 仍保留各自后出地域、动员、战场用途。成员仅限明列四方；不把境内修士全算成员、不并五派联盟、不推成立时间。
- NOM-003381：655P19 是孙泰回述在东临星做吕家百年杂役的首个称名；P20—P22 接续。1472P28 才披露许、吕、刘为向家分支且仅少数老怪知晓；不倒写披露、不倒转分支、不并许家或东临家族。刘家完整组织称名仍在1472P26，655P22只是姓氏线索。
- NOM-003386：645P35 是孙雪山自报冉云星孙家族人的首锚；647P及650—651后续城池、本家和支系用途继续保留。不扩成所有孙姓或完整族史；公孙家保持另一完整复姓构成。

另完整承接 C03—C07 的既裁意见和限度：公孙家同指未证，既不证明相同也不证明不同；26条 notes、8条 proposed claim 及组内局部采用优先级维持 FI 实值，不把化灵草058或乾风N02的支持扩成全组裁定；DOS-008004 用 successor-03，FORM-000241 用 successor-04，保留 component-of 与整体洞府界层次；020262 的1603P71定位引文及2026-10-11读取日期与006049旧行、2026-08-28日期分开。四象辞书证据限于五份中文辞书的名称构件和并列意象：不声称直读古籍、最早出处或作者直接借用，不以辞书族名推族史、血缘、力量、方位或小说作者意图；白虎、老朱雀、青龙/苍龙、玄武的逐项边界和四族应用照 FI 原文。

其余每项实际适用值、来源、声源、条件、歧义、披露时点和用途，以 FI 锁定的完整 adjudication 正文及 JSON 为准；这些附件保持原字节可达，本 P 不另选词、不改值、不复核为新裁定。

## 119 行责任承接

FI 的 build/governance-119-adjudication.json（SHA-256 521132B28691118E23ABC816E1E463E465E0C99352168516C5D7537B26CA20FD）逐行锁定 13 条 supported origin 和106条 reviewed NAME 的准确实值、责任和限度。本 P 已将这119条完整当前行与该锁定附件逐字段比对，候选行零差分：

- 13条 ZHOR-019252—019263、019266，chinese-origins.tsv 第8877—8889行，evidence_receipt_id 仍为 RCP-20261007-4001。
- 106条 NAME 的完整实值、行号及实际限制见 FI 附件，name-analysis.tsv 对应原行保持不变，review_receipt_id 仍为 RCP-20261007-4002。
- 原来源、定位、访问日期、status、notes、作者和历史 P/C/A 签名均未改。P 承接 FI 已接受的这些当前实值，不声称重访全部外源或重读全部小说窗口。

C5011 独立确认后，根才可把这13个当前字段接到实际 P5010、106个当前字段接到实际 C5011；不复用5007/5008作新链。其余历史签名和来源字段不动。完整正式安装仍须真实 A5012、标准 dry-run、受控安装及最终 QA。

## 精确继承的审理范围和盲点

FI 控制组共1566项：1533项原有效裁定、30项 FE 限域支持和3项本轮首锚修复。FI 明确的实际 checked 范围为1549项正向/身份范围及另外17项实际 checked 组。这里是锁定范围继承，不表示本 P 对1566组重新研究；负向项只继承 FI 实际点检及明确盲点，不作穷尽复查。

外源采用仍保留各自声源与适用条件：题名互文与候选术图 owner 分开；画作对象李倩梅、原 CText 与后出另核来源分开；山水仅作梦境比较；浮生若梦辞书义与李白原序分载；业火背景不替小说论断；井月经文叙事层与小说实际抽魂不改作者意图；杉/衫、九/久不推出植物种属或无限寿命。NAME 行继续保留姓界、传闻/断言、角色知识/读者知识、拟授/许诺/履职、同形异主及当地阶位对照之间的差别。

不新增排除项 pass。X001 的676P12—16、X002/X003、原27项、茶境单项、B571两称号的有限检查及小规模外源发现盲点照 FI 实际范围继承；R004/R021/R036/R037/R042/R043/R044 的有界未决和声源条件继续存在。本 P 不重访外源、不扩负项点检、不恢复旧穷尽审查工作。

## 标准计算与缺链诊断

对完成态候选仅运行一次现有 scripts.novel_pipeline 的 assemble_m2_repair(candidate_root, dry_run=True)，调用标准 validate_nomenclature 一次，并由 m2_nomenclature_snapshot_subject_sha256 取得 subject：

- 中文 projection：9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC。
- 新 PROJECT subject：3DCADEFA0372AD184C7FA153ABAE3DFEE19A4CD87DE363017E6453E6D1450168。
- 批判文本：D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A；screening：F7ADD9219D9F1FABBC271EE8AF5FF5C7C93BA0596430DEEF1A1596BF76F983A6；input census：6391A8DD1B087F304B53799E20D975EABDFBD5E6719973BF14DAEA9E4D9E9B63。
- screening 保持 valid/complete：3802项输入、2156组、1457项 external-required 且均已满足。该数量沿同 hash 的锁定标准计算继承，不代表本 P 新做组研究。项目候选有3375项、3355项 active。
- 候选输入 manifest 标记为中文完成 true、英文完成 false；但当前 validate_nomenclature 因未完成治理链而报告 valid=false、计算 complete=false，共120项错误。

标准 m2-repair-assemble 按该实际结果拒绝且没有正式写入。返回诊断首先列出 8877 起的 supported-origin 行要求 receipt status 为 completed；完整已核范围为13条旧4001 pointers、106条旧4002 pointers（两者仍按原状态 stale 保留），以及缺少绑定新 subject 的 accepted PROJECT P→C→A 链。当前实际 P5010 已在本稿独立收据候选中；C5011/A5012 尚不存在，5007—5009 已生命周期关闭，不能代替新链。120项是已知治理依赖（119个行指针及1个 PROJECT 链），不是新研究缺陷或重开文学裁定。完整标准输出及前12条实际错误在本 job 的 standard-check.json。

本 job 只交候选与 P 收据候选，不正式写入项目、不安装、不接受 M2，也不启动 M3 英文选词、M4/TP5、试译或全文翻译。