# M2 中文名物全书投影最终裁定档案

dossier_id: DOS-M2-PROJECT-ADJUDICATION-20260811
artifact_class: m2-chinese-nomenclature-project-adjudication
role: adjudicator
task_id: /root/m2_anchor_counter_audit
stage: M2
scope_id: PROJECT
context_policy: full-context
adjudication_status: accepted
producer_receipt_id: RCP-20260811-0900
producer_output_sha256: 6C199260BB3351412518CA45D9A9160E263AD3CB85C136839F141410E7B5DDFF
counter_receipt_id: RCP-20260811-0901
counter_output_sha256: A70161C71B36FD746731EEB99305EA1A91E03A8FAD9DBF52E703B46F3849C6C3
subject_sha256: 8AE5699BD57928C4124BD5037D191D276DE64505EF526C1D758454C5B5E97229
adjudicated_at: 2026-08-10T18:54:50Z

## 裁定结论

`accepted`。我已直接检查 `RCP-20260811-0900` 的完整生产档案、`RCP-20260811-0901` 的独立反审档案、当前正式中文名物投影、257 组既有批次链及其字节锁，并独立复算 PROJECT subject。producer 的完成主张与 counter 的接受建议均由当前仓库证据支持；没有发现需要重开 producer → counter-reviewer → adjudicator 链的 PROJECT 级异议。

本裁定只接受《仙逆》当前 critical text 上的中文专属 N0 全书盘点与 N1 中文内部溯源投影。它不接受或授权 N2–N4 英文研究、拼音、文学英文定名、试译、全文翻译、双语终审、发布、上传或分发。

## 上游锁与 PROJECT subject

producer 文件的当前 SHA-256 精确为 `6C199260BB3351412518CA45D9A9160E263AD3CB85C136839F141410E7B5DDFF`；counter 文件的当前 SHA-256 精确为 `A70161C71B36FD746731EEB99305EA1A91E03A8FAD9DBF52E703B46F3849C6C3`。counter 明确识别并审查了 producer receipt，而不是只复述聚合计数。

当前 critical text 的 SHA-256 为 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`，中文投影 SHA-256 为 `F7398261BC5622F18EC38F7C7FC4857249D2413ABD90695096D72C5D457F826D`。以流水线的中文专属 snapshot document 合同，结合 2,093 个范围与 1,498 个 active 对象并排除 receipt IDs、dossier 路径和 capture 时间等治理元数据，重算所得 subject 精确为 `8AE5699BD57928C4124BD5037D191D276DE64505EF526C1D758454C5B5E97229`，与 producer、counter 共同声明一致，不存在未来收据自举。

producer 声明的八个正式投影字节锁逐一匹配当前文件：`items.tsv` 为 `A3FCA64CC7D96B4ECBF8B5D74B6B5EB295D9096E6E4B5A75E0EFF8F158587794`，`forms.tsv` 为 `743E71CA0142CF340FF7E9C7D5F9A17D16704E29821861A42268C57A4BC8F7E6`，`chinese-origins.tsv` 为 `9DB9ED208582B30DF2818F89FBFEC4B773B24E3D901BD92E6F2CCD524B4620FD`，`name-analysis.tsv` 为 `01CB73F02C78612C3EA2179D3F356A668B6EF889BB5858D6C2C9691CA264FE6C`，`n0-inventory-coverage.tsv` 为 `CC03DDBEB53C815E9CC2CCC2A3EC1DF3AAD210ECE05C438129496EB95D66E589`，`dossiers.tsv` 为 `4AF244CB3594E29A4615F9958D26DD87B861A4967B063873D7699D73490D6757`，`manifest.json` 为 `7141C19726E752D5A46EC6331072D4052FDCFA4D4BF317E719F33B706FAE07A2`，`sources.tsv` 为 `D3DAB8C4ABF55EC4B3934795897B9792EF08B9904B2B29A760CD46F77B46E72F`。

## N0、N1 与批次链核验

当前 validator 独立结果为 `valid=true`、errors=0、warnings=0、`chinese_research_complete=true`、`english_work_started=false`、`english_naming_complete=false`。N0 的 182 个确定性批次覆盖 2,093/2,093 个范围：875 个为 `inventoried`，1,218 个为 `no-new-items`；每个 active item 具有唯一首见归属。N1 的 75 个批次覆盖 1,498/1,498 个 active item，1,498 份 dossier 全为 `accepted`。正式投影另含 33 条受限中文 form、1,646 条中文来源或小说内用法 claim、334 条姓名结构记录。

我从官方 registry 独立取得严格属于 `M2-N0-*` 与 `M2-N1-*` 的 771 条收据，得到 257 个 scope、257 个 producer、257 个 counter-reviewer 与 257 个 accepted adjudicator。逐 scope 检查三任务 ID 互异、review 链接、input/output 哈希衔接、stage/scope 一致、非 staging 输出路径、文件存在性及当前字节哈希，错误数为零。182 个 N0 scope 与 75 个 N1 scope 均与确定性分区一致，因此 PROJECT 链没有绕过 514 份反审／裁定输出，也没有用汇总布尔值代替逐 scope、逐 item 的可读文学论证。

## 对 counter 挑战的裁定

我接受 counter 对漏召回、词界和同形异义的处理。独立全书锚点审计曾逐项反查 canonical 表层是否只是长专名、地名、组织名或普通短语的子串；当前投影已将“炼魂”“血魂”“祖城”“风妖”“火龙魂”等对象锁到独立词界与正确义项的可靠首见，将“界律”撤项并入唯一受证的“界律法则”，把误切的“蛟龙木”按完整中心语重构为器物“蛟龙木雕”，并将掌尊弟子罗睺与后出的凶兽罗睺分立为两个 owner。相关 notes 保留被排除的旧锚、正式首见、同形反证和发现路线，不允许子串或异义复现回流。

姓名结构记录以书内亲属、称谓与身份链为据，未用字数机械猜测。中文来源登记中的本书用法只证明本书词界和小说义；外部来源只承担其被限定的构件、形义或谱系主张。没有把既有《仙逆》英文版本、平台目录或英文命名先例带入中文阶段。

三项 M1 不可唯一复原边界被完整继承：`NOM-000267` 仍以 `unresolvable-source` 绑定 `ISSUE-M1-FOR-U002`，`NOM-000703` 仍绑定 `ISSUE-M1-FOR-F037C`，`NOM-000828` 仍绑定 `ISSUE-M1-CAND-0021`；三项都只以 `SRC-LOCAL-CRITICAL` 支持本书实际用法，没有猜字、伪造外部来源或宣称底本疑问已解决。

## English-empty 与快照条件

`english-precedents.tsv` 与 `rendering-candidates.tsv` 均为零数据行；334 条姓名结构记录的 `pinyin_form` 与 `recommended_strategy` 全部为空；manifest 保持 `english_naming_complete=false` 与 `external_novel_translations=excluded`。这证明当前 PROJECT subject 仍是中文专属投影，N2–N4 未偷跑。

`data/editorial/m2-chinese-nomenclature-snapshot.json` 在本裁定时仍为 `not-started` 空壳，本任务没有修改或捕获它。本裁定只使后续一次性 capture 的必要治理条件成立：必须先将 `0900 → 0901 → 0902` 精确三任务链合并进官方 registry，三份输出必须都位于正式 `data/nomenclature/batches/`，且 capture 当时须重算出同一 subject。捕获合同仍须拒绝缺失或多重 PROJECT accepted adjudication、staging 路径、正式投影漂移以及对无效、stale 或不可复验已捕获快照的覆盖。

## 最终 disposition 与失效条件

最终 disposition 为 `accepted`，没有未解决的 PROJECT 级 rework。剩余不确定性并未消失，而是被限定为三项 M1 source boundary、各 dossier 明示的有限中文上游断言，以及未来新见证可能触发的重审条件。

本裁定接受且仅接受 subject `8AE5699BD57928C4124BD5037D191D276DE64505EF526C1D758454C5B5E97229`。critical text、正式中文表、scope ownership、中文投影哈希或 PROJECT receipt chain 的任何变化都会使该接受链与随后快照失效，并要求新的 producer → counter-reviewer → adjudicator 链。
