# 四规划字段精确空串：独立技术复核

`/root/m3_final_delivery_verification_sol` · GPT-6.1 Sol / xhigh / ordinary · 2026-10-25。仅技术，不作文学评分或接受。

结论：未发现本补丁必修，可接入精确四谓词＋schema一段兼容。仅现有v2 external_route的精确空串可保留；不填D／low、不擦旧值，不产生研究豁免。**不是原19测试全绿，也不是实际新八项阶段正向。**

## 准确版本与核锁

- 生产raw `81634765813850C7223C2E324AB7BDD183EF89A9F971CEF8166C02CC4525436F`，候选LF `22BDEA7229F552C79F3CC19873B31C92B8B7AC55DFE2A1DC516800AA1EA0EBD5`；patch `836E664851FFDA8CDE3B29AD11EC43B52F1641A87DC1DAF077172FDC73C69657`。
- schema基底 `66285F31A15D89EF29B58ECF9555B90022CA97DE3DBAC02CA6B8E09A2AE06E1A`，候选LF `52645CF5830AAF41A3E743FE73BC58F36AABD9C96AC634B8699F8B9AB101E47A`。全文读报告／补丁／测试／85结果／真实八行结果及两类失败证据，精确重建双文件diff同hash；逆还原四谓词后整模块AST相同。
- 作者28输入／9输出有效版本核同：27个当前文件＋1项导航旧版本。导航由根已明确授权的唯一只读 `git show 059a656:docs/workflow/continuation-20260919.md` 核原字节 `BCCD7809…94ACB`，不回滚、不重冻当前入口。除此无Git操作。

## 独立消费者与版本检查

有限检索范围为scripts全体Python、相关schema／原测试，未遍历文学全史。生产读取点只有主pipeline：四列声明（617—620）、item subject（8369—8372）和中文投影（13985—13988）逐值保留；唯一四枚举判断在13213—13231。depth的N2/N3建议和非D提示（9662—9729、13917／13926）仍为原warnings，空不被转换为D／low；旧seed加载／depth义务（8273—8288、12881、13811）及历史完成条件（13828）不动，v2实际screening／required N1／来源／NAME／三方完成另在原13842之后判定；seed诊断与导出（14088、14235、14806—14816）不填分。研究脚本 `project_eighteen_known.py` 只含明确待审routing proposals，本轮只读定位，未运行或采用其提案。

独立重跑作者85条记录，全部成立，其中**包含一个17原小方法汇总**，不是85个原方法。另17项独立边界／对照检查成立，具体见 `independent-results.json`：

- 原route selector在8组schema/profile组合下基底与候选一致。v1即使带v2 profile、v2错误profile或尾空格profile的完整小型报告仍按旧规则拒4空格；每格单独空、其余有值时只在v2获本枚举许可，v1保持原报告／拒绝。
- tab、NBSP、零宽空格、BOM、尾空格和大小写误值不被当空串；这里直接执行准确生产谓词，不把控制字符写进TSV造异常布局。原非D警告AST对空depth仍提示，D则不提示。
- 原小回归及85记录中的缺列、required claim／N1、未接受链、身份、来源、源锚、姓名结构、旧分值擦除导致subject不符等保护复跑成立。M2／M3 subject仍区分空与有值，同输入投影没有填默认值。
- 当前3391行／13564有值格只做枚举一致性读取，不重评评分或文学；19正式代码／契约／命名／治理保护对象前后hash相同。

## 原失败与替代覆盖，不合并报绿

作者最初原19选测的GBK error、第二mode遗留snapshot fail只剩如实标注的工具输出转录，不能说原始中间JSON仍在；另一次seed夹具污染失败有 `first-failure.json` 原件。两者均保留，不归作生产回归。本复跑使用明确 `-X utf8 -B`，全部临时材料重定向本私域，不覆作者结果。

对原先排除的两个方法，我在**基底和候选**各原样实际运行一次（真实日志 `excluded-two-base.log`／`excluded-two-candidate.log`）：第一方法在UTF-8下通过；第二方法两边均在new-research subtest失败，0 error。原因确为复用第一次captured snapshot、清空其PROJECT receipts后原accepted NAME保护拒绝。未清snapshot、补receipt或改reader来过测。因此本次实际覆盖原19个不同方法时，18个通过、1个仍有同基底夹具失败；不是一次原19全通过。fresh-fixture N1／PROJECT正例提供合同替代覆盖，不冒原失败方法本身已通过；完整suite未运行。

## 真实八行与停止边界

`C4C8E3B2E569460ADCFD1EACF9FF7A1B406ED3A050E8DFC19B17A6E05642B9AD` 八行／32空格仅独立复跑原四谓词：旧v2 32错、候选v2 0错、候选v1 32错，字节未改。它缺完整source／origins／screening／exact责任链，不是完整validator或真实阶段positive。本修复不制造这批文学未作的评分，也不免其后完整源、研究与P/C/A校验。

没有全库QA、真实guard、whole source/M1、build／assemble／capture、正式代码／schema／表／收据／文学写入或助手；唯一Git读取例外见上。独立实际输入38文件＋1历史导航blob见 `input-locks.json`。本次有限复跑一次完成，无候选／测试体系修改。根仍是唯一正式接入者；冻结后安全停止。
