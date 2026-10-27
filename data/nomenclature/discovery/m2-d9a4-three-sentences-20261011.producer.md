# D9A4 中文 M2 三句首锚返修生产稿

producer_task_id: 01a12b28-ee61-7bd1-b763-1275131576a8  
producer_receipt_id: RCP-20261011-5007  
created_at: 2026-10-11T13:42:54Z  
subject_sha256: 291E221095F8F04350F65CE67F67350CB7B6232887DA11BF87A0D942ADB312B8

## 当前产物与身份

本稿只交付当前 job 的完整候选副本、可复现生成器和锁。真实生产身份来自本 job 宿主 stdout.jsonl 首条 thread.started；该行 SHA-256 为 81E7AB37D0BEFB4C82F8948B4FE27D34D53A56F94A57EDB225A2190EB5A0E194。本次没有用 owner、环境继承 ID 或旧任务身份代签。

P JSON：data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.json，SHA-256 6749D2CDAE9FD06694686EDEEB1570C83A7C2B90330414800F21DED1FE8193F6。  
输入锁：build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/input-locks.json，SHA-256 18BBBA75D473418F947FD106857AD8D349DA3C31DC76DC8129D03C7A3B12835F。  
候选输出锁：build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/output-locks.json，SHA-256 48806486DC6EA6A24C002BE4AB2A39F0EAB1A3ADA95F1CEF78170303A6195256。  
候选树：build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/candidate-root，68 文件，tree SHA-256 2129F95C13D2BE549D1A0E0C21367D85F532B51B4B0E3E4BF6B1F0EFFFB19AEE。

## 有效锁链和唯一返修

受审有效链为：

- P5004：01a12a9b-1680-7eb2-b05b-7d85aee9cdc5，producer JSON SHA-256 2394EB29A5408C1571F95DD26812D300B9ABE217810B058A10EFE9F98ECFCB5F，正文 SHA-256 7E23621085FC935F5BD53855B0A6295380F20C4B27610749206EA07615939ACC。
- C5005：01a12b00-7bbd-7ad0-87ed-79ed36ab96a9，反审 JSON SHA-256 2F3A86B4BAB6F76BB6B28CC8FD96EE2720F651536DA8943E3BC31A6766FBAE6A，正文 SHA-256 22024BE2A8912EE7927EE1EF1A849A9571C59DFAB38C0FF288B03363C600F3FA，full-context/completed，整体意见 rework-required。
- A5006：01a12b14-6829-7650-b224-0d1eba0bfa25，终裁 JSON SHA-256 78C59C71277393FBAC2A8C85C9B97E6F8BD04E05F7A383E31F434B980FD88C8A，正文 SHA-256 18FDB3B55EFAB86229AA5A00F25E4C275AAF6ABFA037D9A1BD487E180E240046，full-context/rework-required，关闭 5004→5005→5006 尝试，subject B7B7CED4B9AF57B5EDADB32C3BE922915A4F2C7BE9AA27737DE841B085FDA814。

三份正文均已完整读取。另已核 FC 的三项残留及锁定 119 行表，FE 的 C02 精确救济与 119 行裁定；所有内容及原 job 的 input/output/handoff 锁均在 input-locks.json 中逐字节锁定。旧链仍关闭，本稿不在 5004 或 5005 下分叉。

FE 认定唯一文学返修是 notes 后半段三句仍把旧锚说成“当前首个”。字段 context_anchor 与同条 notes 前段已经是 D9A4 实值。依裁定，本 P 在全量 68 文件副本中仅将下列三个句子各替换一次：

| 条目 | items.tsv 行 | 原句 | 冻结新句 |
| --- | ---: | --- | --- |
| NOM-003362 | 3343 | 当前首个字面称名锚为SU-000250-P0027。 | 当前首个字面称名锚为SU-000247-P0038。 |
| NOM-003381 | 3362 | 当前首个字面称名锚为SU-001472-P0024。 | 当前首个字面称名锚为SU-000655-P0019。 |
| NOM-003386 | 3367 | 当前首个字面称名锚为SU-000647-P0017。 | 当前首个字面称名锚为SU-000645-P0035。 |

## 中文判断与局部边界

我对 D9A4 批判文本逐段复核了三处首锚及必要后出用法。四派联盟在 SU-000247-P0038 的对话中已经直接称名；P0039 接续谈联盟内修士地位。SU-000250-P0027 的国境杀气、P0034 对境内修士动员并列水墨门、白云宗、青木崖、黑魂派，SU-000259-P0006 的四派战场，是后续组织／地域与行动用法，不改首次称名。成员范围仍以明列四方为限，不由国境用法扩成境内所有修士成员，不与五派联盟合并，也不推成立时间。

吕家在 SU-000655-P0019 首次出现为孙泰回述自己在东临星“做了吕家百年的杂役”；P0020 接述烙印，P0021 王林复问，P0022 只列许、吕、刘三姓。1472P24 的禁制描述和1474后见战事继续作为后出组织用法；1472P28 才披露三家为向家分支，且限于少数老怪知晓。保留吕家→向家的方向、披露时点与不确定范围；不把655P22扩成刘家完整称名，不将许家或东临家族并入。

孙家在 SU-000645-P0035 由孙雪山自报为冉云星孙家族人；647P17、647P19/P31及650—651的城池、本家与支系用法继续保留。首锚修复不将一处城池支系扩成所有孙姓家族或家族史。

候选的 anchor 字段和三条 notes 既有正确前半段保持不变。chinese-successors/field-diff.jsonl 第133、137、141行为受审历史 before/after，逐字继承，不追改；不删旧锚对应的后出用法，也不改刘家完整称名首锚。

## 119 行责任承接和未变有效裁定

我按 FE 的逐行实值与锁链承接 119 行，不改其内容、研究来源、日期、status、签名或字段指针：

- 13 条 supported origin：ZHOR-019252—019263、019266，chinese-origins.tsv 第8877—8889行，当前 evidence_receipt_id 仍为 RCP-20261007-4001。
- 106 条 reviewed NAME：以 FE 锁定附表的 ID/行号为准，当前 review_receipt_id 仍为 RCP-20261007-4002。
- FE 逐行候选实值清单摘要 SHA-256：4017DA4AAC026612E4EDD1F85ADFA50A2B1BA354B7B772AA87420E5BE9F5F0D5；C continuation SHA-256 CCC6852F30E186A6AC4517B79A6173107F285E772FB79C7CD80BB16D38CBF70A；A governance adjudication SHA-256 2F83EEC72F4E81AA1B9C13198DDEB9F4ECE517ED607C74B10F9E7876BD0A4BBE。

本 P 承接这些实值在当前版本的生产责任。原指针暂留；不把5004/5005指作新链，不预填 future A 或 receipt hash。只有实际新 P/C/A 链成立并完成所需 QA 后，根的唯一正式出口才可将13个字段指向实际后继 P、106个字段指向实际后继 C。旧研究来源、作者、访问日期和历史签名均保持。

其它六项修复及 C02 已正确部分完整继承 FE 限域支持。包括公孙家“同指未证、不自动合并”；26条现行 notes 与8条 proposed claim的适用范围；化灵草只将058移入单项组、原组其余10项不变；乾风只局部更新N02，另39项不外推；DOS-008004 successor-03与FORM-000241 successor-04分别保持；020262采用1603P71完整引文和本轮2026-10-11日期，006049旧行与2026-08-28不动；四象词族只作中文名称背景，保留辞书转引和小说声源、条件及局部限制。

有效控制记录共1566组：继承1533条未变有效裁定，承接本轮30条限域支持，三条实改组按本 P 新值交独立 C；不称1566组都在本轮重新研究。排除与负向处置只承接其真实有限点检及明示盲点，不声称全量复核。

## 候选差分与标准计算

EW 准确 68 文件候选 tree BA6BF9A2DB02CFA216334E9216BDF35DA1AB687DF48F60A3667930C9B0328522 已先与 P 锁逐文件核对。新候选只有以下两个文件字节变化：

- nomenclature/items.tsv
- task-receipts.tsv

items.tsv 中只有上述三条 notes 句变化；task-receipts.tsv 原有字节前缀未动，仅追加真实归档的5005/5006收据行及本次真实5007生产行。其余66个文件均与 EW 锁定副本字节相同，包含所有历史差分和旧生命周期／M0、M1、旧M3材料。新输出锁逐文件覆盖全部68文件。

按标准只读管道完成一次必要计算：批判文本 SHA-256 D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A，subject 291E221095F8F04350F65CE67F67350CB7B6232887DA11BF87A0D942ADB312B8，筛查 SHA-256 F7ADD9219D9F1FABBC271EE8AF5FF5C7C93BA0596430DEEF1A1596BF76F983A6。筛查 3802 输入／2156组，valid=True，complete=True，errors=0；候选 3375 项、3355 项active。项目 nomenclature valid=False、中文研究 complete=False、errors=120，其中119项对应仍指向stale 4001/4002的治理字段，另1项是当前尚无accepted M2/PROJECT裁定。状态和错误原样记录在 standard-check.json。另对本地候选收据注册表作定点校验；2项均因RCP-5007的canonical dossier尚未由根归档，分别是输出dossier缺失／漂移、subject_sha256无法从该canonical dossier核验。它们不改变本job锁定的P正文，也不构成接受。

这次计算用于锁 subject/screening 和核对当前输入覆盖，不是新M2标准QA或PROJECT接受。新A与根正式装配后的最终标准QA仍须按真实链完成。

## 下一交付边界

P产物、候选、生成器和锁已冻结在本job，供独立真实 C5008 读取和反审。RCP-20261011-5008 与 RCP-20261011-5009 仅是预留 receipt ID；没有创建未来 task 身份、输出或裁定。根未正式写入，M2未接受；没有新增英文研究、英语候选、英语选词、M4/TP5、试译或全文翻译。
