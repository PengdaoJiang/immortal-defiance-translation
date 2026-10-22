# Scholarly journal reference：来源元数据窄兼容候选

作者 `/root/m3_final_delivery_verification_sol`，实际 GPT-6.1 Sol/xhigh，普通速率。本次是必要技术候选生产与自测，**待另一真实 Sol 独立窄核；未正式应用，不作文学 A。**

## 最小范围与理由

现 `authoritative-reference` 只接 dictionary / critical-edition / institutional-reference。三条已裁出处的实际元数据为 journal-article / scholarly，未独立核 peer-review；不应为过校验改标 peer-reviewed-research，也不把 Benn 的书评冒充已读被评专著。

候选只为现有 `authoritative-reference + journal-article` 指定 `scholarly` authority 合同。其他 tier/kind 的原合同原样保留；institutional、primary、project-only 均不能借此配 journal-article。没有新增 tier、来源 ID 白名单、审美/质量门、字段、source-kind 转换或同名文化条目的自动接受。

生产脚本 before：`42CAAC45F6B21A05E69C908C765513B8342BF8333EEDB54F6BE57B09D5C28558`。
私有候选 `novel_pipeline.py`：`A1B9CDA33925A2D355154077A97B12AC9397BE6619C80F8179F3BBCBA459BCA4`。
测试 before：`7F14F2CF90EEFFD38748CE2C230105B3C31B9507513C173D1F587580E36E5E90`；候选 `test_nomenclature.py`：`CE26E04ED21CC561251D1BAFED4C5C7E59F4CEA241BC518740B6D8F6F1E5E01C`。

`patch-summary.json` 确认生产代码只有预期六行添加（两注释、四行条件/赋值），仅现有 validate_nomenclature 函数变化；原测试方法无一改写，只新增三方法。候选完整 raw、准确 before 与两补丁均保留。两份补丁分别实际 `git apply --check` exit 0，见 `patch-checks.json`；未应用。

## 实际三行与读域

只取工作中 `final-combination-20261022/new-source-records.jsonl` 的 Zikpi Nine Heavens、Yano 2016 accurate metadata、Benn 2016 book review 三条完整记录，准确快照见 `actual-source-cases.json`。该快照是技术用例，不把 working 组合冒称最终文学冻结稿；其整文件当时 hash 只是取样出处，不要求后续组合工作保持整文件不变。

核对两份原作者文件：P1 cultural-personal-names-six/sources.json，及 P2 astral-nine-20261018/source-proposals.jsonl。三条原作者对象逐字段一致；Yano/Benn 除预留 ID 映射外所有元数据相同；Zikpi 的标题、出版者、URL、访问日、支持范围及完整 read_scope/limit 均保留。证明见 `case-provenance-check.json`。没有新网页/PDF访问或 peer-review 核验，没有重签或重裁它们的有效文学链。

## 有界自测

最终 **3/3 来源段单测 + 7/7 选定 nomenclature fixture 通过**，完整结果/日志见 `targeted-results.json`、`targeted-tests.log`：

- 对三实际行运行准确来源解析段：旧代码恰报三条组合错误；候选恰消除此三错，解析后所有 11 个字段原值不变。
- 穷举现有 8 tier × 10 kind × 4 authority = **320** 种元数据组合：旧 16 种允许，候选 17 种允许；**仅新增 authoritative-reference / journal-article / scholarly，无移除**。
- 语言编码、真实日历日、source ID、标题、出版者、locator、allowed_use 必需约束仍拒坏值。既有 schema、中文 scripture-edition 的 primary 正例及错误搭配、英语来源不能支持 M2 的负例均通过；错 authority 和 primary/journal、reference/scripture 混搭均拒。
- 仅新增来源元数据不会完成中文研究或英文命名。故意宣称 complete 并给 verified ENPR / approved rendering、但缺真实链的 fixture 仍 invalid，明确保留 accepted M3 Codex dossier 错误。来源登记不决定结论适用性、attested 范围、原读域充分性或命名采用；这些仍由既有真正文学审核及普通检查处理。

来源段单测是从被审函数准确 AST 取原解析语句运行，不另写生产验证器。选定 fixture 用完整候选 validator，但只含测试小表，不是当前 3355 全库。候选编译时用名义项目脚本位置解析正常路径；fixture 写入 ROOT 被定向到本目录，读取的既有 issue ledger 原字节复制到私有工作区。既有 fixture 的范围/coverage 桩原样继承；没有调用真实当前 M2 guard，没有构造或伪造 M2 reuse proof。

初轮 fixture 缺私有 issue ledger，两个正例因此失败；原日志/结果保留为 initial-targeted-*。只补复制真实未变 issues.tsv，未改产品或断言；最终 10 项通过。旧来源许可、独立 P/C/A、语言和 ENPR 资格代码，以及禁止既有英译/平台来源的原分支未改；不声称本轮穷查全部历史 URL 或来源文学判断。

## 保护及停止

正式脚本、测试、sources、registry、新 M2 snapshot、M3 snapshot、gate、pilot/style 与两份既有 M5 草稿共 11 件前后 raw hash 全同。正式 M2 仍为本次已安装的 `2698C003…`，registry 仍为 `BD9ACB1A…`；未重新运行其事务或改任何前态。没有全历史测试、当前全库长 validate、guard、build、安装或正式写入。

只在本目录交候选、补丁和针对性证据，不新建装配平台或文学验收层。根安排真正独立窄核后才可应用；到此安全停止。
