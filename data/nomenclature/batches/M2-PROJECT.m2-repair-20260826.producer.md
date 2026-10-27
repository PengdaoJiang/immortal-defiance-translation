# M2 中文名物修复全书投影生产档案

dossier_id: DOS-M2-PROJECT-REPAIR-PRODUCER-20260826
artifact_class: m2-chinese-nomenclature-repair-project-production
role: producer
task_id: /root/m3_contract_audit
stage: M2
scope_id: PROJECT
context_policy: full-context
producer_status: completed
producer_receipt_id: RCP-20260826-0301
produced_at: 2026-08-26T08:41:17Z

subject_sha256: 9529A7A7C4CDBCDBD59D6E0AAD91E6F22FC70D50AD042E6C8FE8AF2427EB500B

## 生产结论

我已重新读取 `batch-chain-adjudication-report.json`、修复 receipt map、31 组正式 producer → counter-reviewer → adjudicator 完整链、batch-interim registry，以及 `assembly-candidate` 中的全部中文名物表、N0 coverage、manifest 和来源登记。流水线复算与逐链字节复算一致：当前 replacement M2 候选是完整、有效、尚未启动英文工作的中文 N0–N1 投影，可以提交独立 PROJECT counter-review。本档案只完成 PROJECT producer 职责，不接受该投影、不生成 counter 或 adjudication，也不执行正式 assembly。

当前投影包含 1,526 个 active 中文对象、59 条中文表层关系、1,945 条中文来源或小说内用法记录、401 条姓名结构记录和 1,784 条历史保全 dossier 行；其中恰有 1,526 条 active M2 dossier 已由批次链接受。N0 coverage 为 2,093/2,093 个范围：882 个 `inventoried`，1,211 个 `no-new-items`，不存在带 `item_ids` 的 `no-new-items` 行；确定性 N0 拓扑仍为 182 批。N1 现为 77 批并覆盖 1,526/1,526 项。完整 combined registry 中 active batch scopes 为 259 个，即 182 N0 + 77 N1，共 777 条 active batch receipt。

本次 replacement 子链严格等于 31 批：16 个 N0 repair 批和 15 个 N1 repair 批。N0 producer/counter/adjudication 三层逐 scope 覆盖 193 个范围，其中 97 个 `inventoried`、96 个 `no-new-items`；N1 三层逐 item 覆盖 286 项。31 批均由三个不同 canonical Codex task ID 完成：`/root/m3_contract_audit` → `/root/m3_pipeline_audit` → `/root`。对应 93 份正式工件和 93 条 interim receipts 的 task、role、stage、scope、receipt ID、input/output SHA、`review_of_receipt_id`、batch subject、scope/item subject、counter 上游锁和 adjudication review 锁全部相合；31 个顶层裁定及其逐 scope/item 处置均为 accepted。

## 复算证据

- critical SHA-256：`852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- Chinese projection SHA-256：`91CCCBC012C837906AE2A41F6ED816BFCE07DD1C53B4DD25D6001752F0AF988C`
- interim registry SHA-256：`40EAB508D3A63D61857F77A4E03231616B6C1AA57410F76CEE1E04686B1C466C`
- batch-chain adjudication report SHA-256：`6440449763566953F8989EAAC8492096198FE64CE44D8CECCC00F306EB210582`
- 93 份 repair 工件聚合 SHA-256（按相对路径排序，以 `path<TAB>actual-sha<LF>` 聚合）：`27C7D1A0CAFFE3B09B16554147A48F73889B13CA9BE48CD9A416EBD31D2A2BBB`
- producer 工件聚合 SHA-256：`1315E4ABAE359ACC663694B5035CFD897E5D7D386FF757E8D8758BDFF1822B8A`
- counter 工件聚合 SHA-256：`3CAB52E55FFD4AA89A38E3103CC9E7B960FCD7F30F16ED926358D48E2B8B4C9B`
- adjudication 工件聚合 SHA-256：`31EDA979AD7875A8868D7A07A2FF2745236EFB01D1BA83371DEC3742C4A1CB5E`

标准库 validator 的独立结果为 `valid=true`、`chinese_research_complete=true`、`english_work_started=false`、`english_naming_complete=false`、coverage `valid=true/complete=true`、errors=0、warnings=0。interim receipt registry 亦为 `valid=true`、1,419 行、errors=0、warnings=0。PROJECT subject 由流水线对 replacement snapshot document 执行 governed subject projection 得出；receipt IDs、dossier path 与 capture 时间属于 subject-excluded 治理元数据，不构成自举循环。

## Assembly candidate 字节锁

- `nomenclature/items.tsv`：`5AEF45E99B515B626ABA70D76B49310B726963C2BAC8016F7AE0C75727041B6A`
- `nomenclature/forms.tsv`：`C3455AAB52CDFC0913D3D7D492CA97E1097B0F69FC92E3FF588947DAAC39A694`
- `nomenclature/chinese-origins.tsv`：`58316C13EA5E97A0264D5F809214BC1388EA4F5CDBD15E23142901EB1569A9EC`
- `nomenclature/name-analysis.tsv`：`F9EB2E9F56997D50C39848F544288FD0F94F54C459944BADB91B04906963CA25`
- `nomenclature/n0-inventory-coverage.tsv`：`2623D9EC34E0869702E93F6D7D3DF7017529393905B0C722D5E8C85C7EE4F272`
- `nomenclature/dossiers.tsv`：`441AF166D49B57F9C5893C3DBFB81D143EBE383A56412C98D2EBD9B63ADEFBD9`
- `nomenclature/manifest.json`：`5962681250598E9831AE1BBA349DA5E5E16AFC1B1F7A5D96C1802D774053E0DE`
- `nomenclature/english-precedents.tsv`：`403977D70114193BD3842D2AE2AF75F6B6A0BB163D1F2B2A9C84F44E16D6A7DE`
- `nomenclature/rendering-candidates.tsv`：`F2D87A98B98F7AED66247ACF48832172E109D3676FEC474B97E4FC7E63D3C414`
- `research/sources.tsv`：`D3DAB8C4ABF55EC4B3934795897B9792EF08B9904B2B29A760CD46F77B46E72F`

English precedent 与 rendering candidate 两表均为零数据行；所有姓名结构的 `pinyin_form` 和 `recommended_strategy` 仍为空。新增 28 项的 `canonical_owner_id` 均为空，owner promotion 明确保留给 M3。外部既有《仙逆》英文译本、平台、小说站和 fan glossary 没有进入此中文投影。

## 历史保全与后续事务边界

interim registry 保留旧 M2 PROJECT 链作为生命周期前驱；它不能治理已经改变的中文投影。后续 replacement PROJECT counter 与 adjudicator 必须分别读取本 producer 的锁定字节，并以预留的 `RCP-20260826-0302`、`RCP-20260826-0303` 建立新链；原子 assembler 随后才可按正式生命周期规则 supersede 旧 PROJECT 链并追加新链。

当前正式 M2 snapshot 的 SHA-256 为 `B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490`。原子 replacement transaction 必须先把这些原字节归档到 `data/editorial/history/m2-chinese-nomenclature-snapshot-B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490.json`，再生成 replacement snapshot，并把当前锁与历史锁同时写入 gate。该历史路径目前尚不存在；本 producer 只记录强制迁移条件，不创建 archive、不写 snapshot、不改 gate。

## Counter 必须挑战的事项

独立 PROJECT counter 至少必须重新验证：31 批 exact set 及三任务身份分离；93 份工件与 interim receipts 的双向字节锁；6 个 coverage-status rework 批是否已使用修订后的 producer/counter/adjudication；2,093 个 scope 的唯一首见归属；1,526 项的完整 N1 覆盖；新增 28 项、26 条 forms 和 15 项既有义界修订是否保持历史 append/lifecycle 约束；同形 `主魂` 双 owner、`玄空`／`玄空兵界` family、三方界／三方香、焚天异写及其他 repair 重点是否未被 PROJECT 汇总压平；M1 不可唯一复原项是否继续保持 source uncertainty；English 字段是否仍为空；旧 snapshot 的归档路径与哈希是否精确。

## 范围限制

本结论只生产 replacement M2 中文 N0–N1 全书 subject。它不批准或执行正式表替换、receipt registry 合并、snapshot 捕获、gate 更新、M3 英文研究、拼音、文学英文定名、试译、全文翻译、发布或上传。任一 assembly candidate 字节、critical text、31 批链工件、interim registry 或中文投影哈希发生变化，都会使本档案 stale，并要求重新生产 PROJECT subject。

