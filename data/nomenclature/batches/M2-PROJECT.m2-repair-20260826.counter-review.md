# M2 中文名物修复全书投影独立反审

dossier_id: DOS-M2-PROJECT-REPAIR-COUNTER-20260826
artifact_class: m2-chinese-nomenclature-repair-project-counter-review
role: counter-reviewer
task_id: /root/m3_pipeline_audit
stage: M2
scope_id: PROJECT
context_policy: full-context
counter_status: completed
recommendation: accepted
producer_receipt_id: RCP-20260826-0301
producer_output_sha256: 1230DEA2BA059DEEB0258FE5993DA68C6DB146FB86A1E2CA7FBE736102F7501C
counter_receipt_id: RCP-20260826-0302
subject_sha256: 9529A7A7C4CDBCDBD59D6E0AAD91E6F22FC70D50AD042E6C8FE8AF2427EB500B

## 反审结论

`accepted`。我没有把 producer 的汇总文字当作证明，而是重新读取 `assembly-candidate`、receipt map、interim registry、31 组正式批次工件和当前正式 M2 snapshot，逐项复算哈希、链路、中文投影与历史迁移前置条件。当前 replacement PROJECT subject 完整且仍为 Chinese-only，可以提交 distinct adjudicator；本结论只是反审建议，不是 PROJECT 裁定，也不授权正式 assembly、snapshot 捕获、gate 更新或 M3 英文工作。

## 批次链与工件挑战

我按 receipt map 的确定顺序复核 16 个 N0 repair 批和 15 个 N1 repair 批。每批 producer、counter-reviewer、adjudicator 的 canonical task ID 分别为 `/root/m3_contract_audit`、`/root/m3_pipeline_audit`、`/root`，三者互异。93 份工件逐字节读取后，counter 的 `producer_receipt_id`、`producer_output_sha256` 和 subject 均锁定实际 producer；adjudication 的 review receipt、review output SHA 和 subject 均锁定实际 counter；interim receipt 的 task、role、scope、input、output、`review_of_receipt_id` 与 status 反向指回同一工件。31 个顶层 adjudication 均为 `accepted`，没有部分链、交叉 scope 或悬空 review。

93 份工件按相对 POSIX 路径排序，以 `path<TAB>actual-sha<LF>` 聚合，SHA-256 为 `27C7D1A0CAFFE3B09B16554147A48F73889B13CA9BE48CD9A416EBD31D2A2BBB`。interim registry 共 1,419 行，SHA-256 为 `40EAB508D3A63D61857F77A4E03231616B6C1AA57410F76CEE1E04686B1C466C`；receipt validator 返回 errors=0、warnings=0。

我特别重读 6 个 coverage-status rework 批。`SU-001320` 的雷晶殿、`SU-001387` 的少帝试炼、`SU-001400` 的地方界／地方香、`SU-001403` 的天方香、`SU-001509` 的封界之尊玉佩、`SU-001533` 的七彩之枪和 `SU-001920` 的山海树灵，均已在新 producer、独立 counter、再次 adjudication 与 coverage ledger 中同步改为 `inventoried`；不存在仍以 `no-new-items` 承载 item IDs 的旧矛盾。

## 中文投影与词界挑战

我直接调用标准库 nomenclature validator 检验 assembly-candidate，而非复用 producer report。结果为 valid、Chinese research complete、English work not started，errors=0、warnings=0。投影含 1,526 个 active item、59 条 form、1,945 条中文来源／小说内用法、401 条姓名结构和 1,784 条历史 dossier；2,093 个 N0 scope 恰为 882 个 `inventoried` 与 1,211 个 `no-new-items`，后者没有任何非空 `item_ids`。N1 对 1,526 项完整覆盖。复算 Chinese projection SHA-256 为 `91CCCBC012C837906AE2A41F6ED816BFCE07DD1C53B4DD25D6001752F0AF988C`，进而复算 PROJECT subject 为 `9529A7A7C4CDBCDBD59D6E0AAD91E6F22FC70D50AD042E6C8FE8AF2427EB500B`，与锁定 producer 一致。

新增 28 项的 `canonical_owner_id` 仍为空，26 条新增 form 没有改写既有 form 历史。15 项既有义界修订通过追加 replacement dossier、claim 和必要 name-analysis 生命周期表达，不把旧 provenance 静默覆盖。我抽查并反压以下高风险关系：魂幡主魂与七彩道人三大主魂保持同形双 owner；基础神通玄空与白凡的玄空兵界保持 family 而非 alias；人方／地方／天方三界与三根对应香保持空间—器物分立；焚天为正文 canonical，梵天只作受限异写；封界之尊玉佩不与龟甲形制的封尊信物合并；山海树、山海树魂、山海树灵保持本体—死魂—衍生资源三层分立。这些关系没有在 PROJECT 汇总中被压平。

`english-precedents.tsv` 与 `rendering-candidates.tsv` 均为零数据行；全部姓名结构的 `pinyin_form` 和 `recommended_strategy` 为空。research sources 未引入既有英文译本、平台、小说站或 fan glossary。M1 不能唯一复原的文本问题仍通过现有 source/alignment uncertainty 保留，PROJECT 接受不把留疑反向补成确定文本。

## Supersede 与 snapshot 事务挑战

我把 interim registry 与当前正式 registry 的生命周期关系分开检查：31 个被替换 batch scope 各自只有一条新的三角色 active chain；旧受影响链只能以整链 `superseded`／既有 `stale` 状态留存，没有 provenance 重写。旧 M2 PROJECT 链在 replacement PROJECT 三角色链尚未完成前仍保持三条 active receipt，避免 producer 或 counter 单边提前接管 PROJECT。

当前正式 snapshot 的实际 SHA-256 是 `B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490`。强制归档目标必须精确为 `data/editorial/history/m2-chinese-nomenclature-snapshot-B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490.json`；该路径目前不存在，符合尚未执行 assembly 的状态。后续 assembler 必须先按原字节创建该 archive，再捕获 replacement snapshot，并同时更新 gate；任何提前创建、覆盖错误哈希路径或只改 snapshot 不保留历史的做法都不在本反审接受范围内。

## 接受边界

接受条件只覆盖当前 producer SHA、31 条 accepted batch chain、assembly-candidate 字节、interim registry、Chinese projection 与 PROJECT subject。任一 critical text、repair 工件、receipt、中文表、owner 关系或 source uncertainty 发生变化，本反审立即 stale。distinct adjudicator 仍须读取本工件及其实际 SHA 后才能裁定；本 counter 不写 adjudication、receipt registry、正式表、snapshot、archive、gate 或 PROJECT assembly。
