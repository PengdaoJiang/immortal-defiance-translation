# M2 中文名物全书投影独立反审档案

dossier_id: DOS-M2-PROJECT-COUNTER-20260811
artifact_class: m2-chinese-nomenclature-project-counter-review
role: counter-reviewer
task_id: /root/m2_integration_audit
stage: M2
scope_id: PROJECT
context_policy: isolated-context
counter_status: completed
producer_receipt_id: RCP-20260811-0900
producer_output_sha256: 6C199260BB3351412518CA45D9A9160E263AD3CB85C136839F141410E7B5DDFF

subject_sha256: 8AE5699BD57928C4124BD5037D191D276DE64505EF526C1D758454C5B5E97229

## 反审结论

我建议接受 `RCP-20260811-0900` 对当前 M2 中文专属投影的生产结论。此次反审没有把批次计数或 producer 自报当作文学完成证明，而是从当前 critical corpus、正式中文名物表、官方收据登记簿和 257 组已接受批次产物重新构造受治理投影。独立结果为 `valid=true`、`chinese_research_complete=true`、`english_work_started=false`、`english_naming_complete=false`，errors=0、warnings=0；中文投影 SHA-256 为 `F7398261BC5622F18EC38F7C7FC4857249D2413ABD90695096D72C5D457F826D`，critical SHA-256 为 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`。

我用流水线的 snapshot document 合同，把上述两个哈希、2,093 个范围和 1,498 个 active 对象重新组成中文专属快照投影，再按 governed subject 规则排除 receipt IDs、capture 时间和 dossier 路径等治理元数据。所得 subject 精确为 `8AE5699BD57928C4124BD5037D191D276DE64505EF526C1D758454C5B5E97229`，与 producer 档案一致；不存在用未来 `0901/0902` 收据自举 subject 的循环。

## 完整性与漏召回挑战

正式 N0 账本覆盖 2,093/2,093 个全书范围：875 个范围登记至少一个语义首见对象，1,218 个范围裁为 `no-new-items`。我反向检查了 no-new-items 是否只是空白占位，以及 inventoried 范围是否把章题、动作壳、数量壳、长词子串或既有 owner 复现误收为新项目；正式 coverage 的 scope ownership 与 1,498 个 active item 构成一一且全覆盖的首见归属，没有孤儿、重复 owner 或系统性空洞。

N1 的 75 个确定性批次覆盖 1,498/1,498 项，正式 dossiers 全为 `accepted`。对象层仍保留 33 个受限中文 form、1,646 条中文来源或小说内用法 claim、334 条姓名结构记录；form 只表达已裁定的别称、简称、称号表层或其他受限关系，不被提升为自由互换。人物／凶兽同形义、概念前驱与 canonical 逐字首见、`界律` 并入 `界律法则`、`蛟龙木雕` 重构和罗睺人物补项均维持独立 owner、锚点与可读理由，没有在 PROJECT 汇总时被压平。

## 771 条批次链挑战

我从官方 registry 独立解析出 771 条 M2 批次收据，严格等于 257 个 producer、257 个 counter-reviewer、257 个 accepted adjudicator。每一组都由三个不同 canonical Codex task ID 构成：`/root/m2_core_sources` → `/root/m2_integration_audit` → `/root/m2_formal_adjudication`；counter input 等于 producer output，adjudicator input 等于 counter output，scope/stage 不变，三份 output 都位于正式 `data/nomenclature/batches/` 而非 staging，且文件字节哈希逐一匹配。

因此 PROJECT producer 没有绕过 514 份反审／裁定产物，也没有用聚合布尔值替代逐 scope/item 的论证档案。官方 registry 当前整体有效；批次链先完成并物化 N0/N1 正式表，PROJECT 链只治理最终中文投影，不回写或改判先前批次文学结论。

## 来源边界与 M1 留疑挑战

全部 1,646 条中文 claim 的 source ID 均能解析到正式 sources ledger；小说内 claim 只证明本书用法，外部中文来源只证明受限的构件、形义或谱系，不证明最早词例、作者必然取源或同形身份相同。正式数据没有既有《仙逆》英文版、小说平台目录或英文命名先例。

三项 M1 不可唯一复原表层没有被 PROJECT 完成标志抹平：`NOM-000267`“黑色谭布长衫”继续绑定 `ISSUE-M1-FOR-U002`，`NOM-000703`“襦慕之情”继续绑定 `ISSUE-M1-FOR-F037C`，`NOM-000828`“森白苍芒”继续绑定 `ISSUE-M1-CAND-0021`。三项均保持 `source_status=unresolvable-source`，只拥有 local-critical 小说用法 claim；没有伪造外部 supported origin、静默猜字或反向生成 M1 补丁。M2 完成在这里表示中文研究边界已被治理，不表示所有底本疑问被虚构解决。

## English-empty 挑战

`english-precedents.tsv` 与 `rendering-candidates.tsv` 均为零行；334 条 name-analysis 的 `pinyin_form` 与 `recommended_strategy` 全部为空；manifest 明确 `english_naming_complete=false` 且 `external_novel_translations=excluded`。当前投影没有启动 N2–N4，也没有把姓名中文结构偷换成拼音、英文定名或翻译策略。

## 快照不可逆条件

现有 `data/editorial/m2-chinese-nomenclature-snapshot.json` 仍为严格的 `not-started` 空壳。它只能在新的 PROJECT adjudicator 以 `accepted` 完成 `0900 → 0901 → 0902` 三任务链后捕获；三份链产物必须全部离开 staging，并共同治理本档案重算出的 subject。capture 合同拒绝缺失／多重 accepted PROJECT adjudication，拒绝 subject 或正式投影漂移，也拒绝覆盖无效、stale 或已经捕获但无法重新验证的快照。

一旦捕获，critical text、正式中文表、scope ownership、中文投影哈希或 PROJECT receipt chain 的变化都会使快照失效并要求新的 producer → counter-reviewer → adjudicator 链。English-only 后续字段不属于这个中文 subject，但 N2–N4 仍不能在快照捕获前偷跑。故本反审只建议 adjudicator 接受当前中文 N0–N1 投影并授权随后的一次性 snapshot capture，不授权上传、发布、英文命名、试译或全文翻译。

## Recommendation

`accepted`。未发现 rework-required 或 unresolved 的 PROJECT 级异议；剩余不确定性已作为三项 M1 source boundary、有限中文上游断言和未来新见证触发重审的条件明确保留。
