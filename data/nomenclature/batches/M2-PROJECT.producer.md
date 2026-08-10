# M2 中文名物全书投影生产档案

dossier_id: DOS-M2-PROJECT-PRODUCER-20260811
artifact_class: m2-chinese-nomenclature-project-production
role: producer
task_id: /root
stage: M2
scope_id: PROJECT
context_policy: full-context
producer_status: completed
produced_at: 2026-08-10T18:44:03Z

subject_sha256: 8AE5699BD57928C4124BD5037D191D276DE64505EF526C1D758454C5B5E97229

## 生产结论

本任务在 257 个受治理批次全部形成 producer → 独立 counter-reviewer → adjudicator 接受链后，重新读取正式中文名物表、全书 N0 覆盖账本、中文来源登记、姓名结构分析、批次档案与官方收据登记簿，并重跑当前 critical corpus 上的完整 nomenclature validator。结论是：M2 的中文专属 N0–N1 投影完整、有效、可复算，可以提交独立 PROJECT 反审；本档案本身不接受 M2，也不替代后续反审与裁定。

受治理投影为 1,498 个 active 中文对象、33 个受限中文表层关系、1,646 条中文来源或小说内用法主张、334 条姓名结构记录，以及 2,093/2,093 个全书范围终态。N0 由 182 个确定性有界批次组成，其中 875 个范围登记至少一个语义首见对象，1,218 个范围经六路回读后裁为 no-new-items。N1 由 75 个不超过 20 项的批次组成，1,498/1,498 项均经逐项构形、小说义、检索范围、中文上游、反例和剩余不确定性审理后获批。

全量 QA 结果为 `valid=true`、`chinese_research_complete=true`、`english_work_started=false`、`english_naming_complete=false`、errors=0、warnings=0。中文投影 SHA-256 为 `F7398261BC5622F18EC38F7C7FC4857249D2413ABD90695096D72C5D457F826D`；critical SHA-256 为 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`。上方 subject 是流水线对这两个哈希、2,093 个范围和 1,498 个对象构成的精确 snapshot 文档执行受治理 canonical projection 后所得；receipt IDs、capture 时间和 dossier 路径属于 subject-excluded 治理元数据，不会形成循环。

## 投影字节锁

- `data/nomenclature/items.tsv`: `A3FCA64CC7D96B4ECBF8B5D74B6B5EB295D9096E6E4B5A75E0EFF8F158587794`
- `data/nomenclature/forms.tsv`: `743E71CA0142CF340FF7E9C7D5F9A17D16704E29821861A42268C57A4BC8F7E6`
- `data/nomenclature/chinese-origins.tsv`: `9DB9ED208582B30DF2818F89FBFEC4B773B24E3D901BD92E6F2CCD524B4620FD`
- `data/nomenclature/name-analysis.tsv`: `01CB73F02C78612C3EA2179D3F356A668B6EF889BB5858D6C2C9691CA264FE6C`
- `data/nomenclature/n0-inventory-coverage.tsv`: `CC03DDBEB53C815E9CC2CCC2A3EC1DF3AAD210ECE05C438129496EB95D66E589`
- `data/nomenclature/dossiers.tsv`: `4AF244CB3594E29A4615F9958D26DD87B861A4967B063873D7699D73490D6757`
- `data/nomenclature/manifest.json`: `7141C19726E752D5A46EC6331072D4052FDCFA4D4BF317E719F33B706FAE07A2`
- `data/research/sources.tsv`: `D3DAB8C4ABF55EC4B3934795897B9792EF08B9904B2B29A760CD46F77B46E72F`

正式 M2 批次链已经登记为 `RCP-20260811-0001..0257`、`0300..0556`、`0600..0856`。登记后复跑的 coverage、item subject、来源 receipt、姓名结构和 batch exact artifacts 均为零错误。对 M1 不可唯一复原的中文表层只保留受限研究边界，不猜字、不授权静默替换；同形异义、前驱表层与 canonical 精确后见均保留分立证据。外部来源只用于中文语义、构件或谱系，不含既有《仙逆》英文版、平台目录或英文命名先例。

## 必须由反审挑战的事项

独立 counter-review 必须至少反查：全书唯一 scope ownership；N0 no-new-items 是否存在系统性漏召回；同形异义与受限 forms 是否被误当自由替换；姓名结构是否由书内关系而非字数猜测；A/B 深度是否具有合格中文上游或诚实有限检索；M1 source uncertainty 是否被错误抹平；English 表、拼音与 recommended strategy 是否仍保持空白。还必须独立重算本档案 subject，并检查 771 条批次收据与 514 份反审／裁定输出没有被 PROJECT 结论绕过。

## 范围限制

本结论只关闭中文 N0 全量盘点与 N1 中文内部溯源。它不批准拼音、英文对应、文学英文定名、试译、风格指南、全文翻译、双语终审或本地母版，也不授权上传、发布或分发。任何正式中文表、critical text、scope ownership 或中文投影哈希变化都会使本 PROJECT subject 与后续 snapshot 失效，并要求新 producer → counter-reviewer → adjudicator 链。
