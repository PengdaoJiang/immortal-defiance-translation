# M2有限中文版本绑定 PROJECT 生产记录

- P真实任务：`01a11408-846e-70b1-9e08-ac3888f8768a`（宿主 `thread.started`）
- 状态：P生产完成，等待独立C；候选未接受
- 完整输入清单：`data/nomenclature/discovery/m2-local-version-bind-20261007.inputs.json`（SHA-256 `3A0331BDB5082DA93D6B8B43A0847583453C840D0744B81ABCDD944DB3D26128`）
- 完整候选：`build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/candidate-root`
- Current critical：`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`
- 中文投影：`F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`；PROJECT subject：`4A1F772882D4D5C5844B26DF26FD3839AB34AD23051476BD87528C8D11EB297B`
- 完整筛查：3765/3765输入、2118组；1457项外部研究去向均有对应支持。筛查锁 `83ACC5C2193ED3A6F25DF305BA013CA8EBEB9FEBE67AAF61BA3EF12B07CC53D4`，输入普查锁 `650702AFA1682B46EDBE20E44194426B49D4EBC765F7672EE7AABF6624B7C6BB`。

## 本P实际判断

1. **八极魔君**：读 SU-000145-P0047，端木极在第一人称语境自称“我八极魔君”，故 FORM-000201 首锚移至该段。SU-000151-P0006“八极魔君端木极”仍是同位证据，没有丢弃。
2. **黑衣魔君**：SU-000136-P0032人物自称“我黑衣魔君”；新增 FORM-000552，挂 NOM-001836，关系为称号表层。SU-000136-P0037“黑衣魔君上官墨”提供局部共指。此处不新立人物。
3. **上官老魔**：不增加稳定形式。
4. **ZHOR-006643**：其局部原文引句同步为当前定本“从化神中期”。claim的义、状态、来源、限制及 ZHOR-007524 选择不变；M2-SCREEN-F388-0203 对应 SU-000289-P0026 锁更新为 `47D38C1331E4AEA8270CE6CFA380B82B307ABA2E9B260364862FF3947FD8A9E9`。
5. **版本迁移**：critical 由旧 D758… 变为 B571…；段落manifest由旧 8657… 更新到 4D696…。TP migration 的 fromCritical `AF04770D…` 保持；保原4项迁移证据，并附三条已接受 M1 三字批次真实P/C/A与安装凭证。没有声称重新阅读427份TP。
6. **必需的全文件锁更新**：443项 dispositions 的 `build/zh-critical.txt` SHA更新到 B571；同443项 `build/manifests/paragraphs.jsonl` 更新到 4D696…。仅更新精确文件SHA，未改这些组的判断、成员或 local anchor。
7. 13条 supported TP claim（ZHOR-019252–019263、019266）仅新增本P候选收据字段 `RCP-20261007-4001`；正文、状态、来源没变。

逐字段记录：`build/step-01-forms-diff.json`、`build/step-02-version-binding-diff.json`、`build/step-02a-critical-reference-rebind.json`、`build/step-02b-paragraph-manifest-ref-rebind.json`、`build/step-02c-p-receipt-claim-links.json`。

## 继承边界

旧M2 PROJECT链 `RCP-20261004-0001/0002/0003` 曾针对旧subject完成P/C/A；因已接受的M1三字修订改变critical，其本次候选生命周期为 stale，历史字节与任务身份均保留。此P继承旧PROJECT经独立审裁的3765输入／2118组去向及适用结论，不重做全M2、TP或旧N0。1458个未逐项重审的排除继续保留原限制与既有有限spot-check；它们不是本P新审完的项目。没有新外部文化结论。

TP迁移引用的M1三字链为 V03-04、V04-09、V04-10，各自有真实P/C/A收据和安装后B571定本。M3-N2N4-0078仅作为此任务指定的中文局部裁定依据：FORM-000201首锚、FORM-000552称号表层、上官老魔不新增稳定形式；不继承任何英语批准。

## QA与交接

已运行适用于无C/A阶段的标准只读 `validate_nomenclature(..., _chinese_only=True)` 候选检查，结果保存在 `build/pre-review-validation.json`：筛查 `valid=true`、`complete=true`，所有3765项均有去向；当时报告119条待治理错误，其中13条是本次已补入候选的P receipt绑定，另106条是name-analysis尚无真实独立中文C收据。该检查时间早于13条P receipt字段绑定，因此此处明确保留它的原始时点与119错误事实，不把它冒称为对最终receipt候选的复跑。最终候选中106条C字段仍待真实C。

未运行、也不能报告正式接受QA或 `m2-repair-assemble --dry-run`：真实C/A尚不存在，且正式数据归档由主任务执行。P候选收据为 `RCP-20261007-4001`，hash `0B6C7FE4DFB8ABF63FC4791704AA97A6020D245E914058D5A48F162CC124CFAB`；C `RCP-20261007-4002` 与A `RCP-20261007-4003` 仅预留ID，无伪造任务号、文件或收据行。当前M2 gate仍为false。

此处没有新增外部研究、英语命名、发布或正式写入。后续C请以本job完整候选和这些SHA为审阅对象；主任务唯一正式归档及合入。
