# v2 挂接审查结论

范围：按要求静态阅读 `nomenclature-research.md` 的 M2 收口节、指定校验与装配路径及两份测试；未运行测试或正式装配。

## 现行行为

- `no-additional-external` 不要求新 N1 dossier。`validate_m2_external_screening` 仍要求完整输入分区、非空锁定 evidence、有效本地锚点及 active item 挂接（`novel_pipeline.py:7195-7231, 7256-7297`）；但该 mode 不加入 `required_item_ids`。没有 N1 dossier 仍可完成，测试直接覆盖此路径（`test_m2_external_route.py:202-213`）。
- 但若 `dossiers.tsv` 已有 active、非 `superseded` 的 M2 行，`m2_n1_research_batches` 会把它纳入检查（`novel_pipeline.py:6204-6223, 7810-7869`）：收据链都要有效；`accepted` 行还须通过 N1 JSON、当前 item/table subject 与输入 manifest 校验（`6282-6364`）。所以“不需新 N1”成立；“无关旧 active dossier 即使失效也不阻塞”不成立。`dossier_required` 仅要求筛选选中的条目，并不要求全 active 集都有 dossier（`7792-7799`）。
- 正向 `reuse`／`new-research` 组至少需 `item_ids`、支持的 `required_claim_ids` 和合格中文来源；若无 claim，则当前路径要求已接受的 N1 no-upstream／unresolvable 结论（`7277-7287, 8739-8759`）。被要求的 item 必须有 accepted M2 dossier 行及其 producer/reviewer/adjudicator 链。链的 N1 JSON 必须带现行 projection subject；旧锁的 P/C/A 没有该签名时，不能诚实地伪装成这种包。测试分别验证正向包要求及无 claim 时的拒绝（`test_m2_external_route.py:215-227, 282-285`）。

当前 screening 组可用既有字段锁住文学稿，例如：

```json
{
  "group_id": "M2-SCREEN-0042",
  "input_ids": ["item:NOM-000042"],
  "mode": "reuse",
  "item_ids": ["NOM-000042"],
  "required_claim_ids": ["ZHOR-000042"],
  "evidence": [
    {"path": "docs/research/example.producer.md", "sha256": "<实际64位哈希>"},
    {"path": "docs/research/example.counter-review.md", "sha256": "<实际64位哈希>"},
    {"path": "docs/research/example.adjudication.md", "sha256": "<实际64位哈希>"}
  ],
  "local_anchors": [{"anchor": "SU-000042-P0001", "sha256": "<实际64位哈希>"}],
  "destination": null
}
```

这是现有 `dispositions` 结构（`novel_pipeline.py:7195-7231`），哈希引用本身只证明文件锁定；validator 当前不从这些引用验证文学稿对应的真实 P/C/A 收据链。PROJECT 另须绑定整个 screening；并且现有规则还要求 PROJECT reviewer/adjudicator 对每个 positive/identity 组逐输入覆盖（`7306-7355`；`test_m2_bounded_review.py:45-54`）。

## 必须保留与最小解耦

保留全输入 census/唯一去向、active 输入挂接、源文锚点及冲突拦截、supported claim 到条目和合格中文来源的对应、实际 P/C/A 的不同 task_id 与锁稿哈希、外源正向结论的独立审理，以及 PROJECT 对筛选整体和已查负向范围的真实记录。`_assemble_m2_external_repair` 现有 M0/M1、历史前驱、PROJECT 链和原子写入门禁也应保留（`7428-7517`）。

确有两处过度耦合：

1. `validate_nomenclature` 的 N1 循环无条件检查所有旧 active M2 dossier；完成判定又把所选正向 item 绑到重算的 N1 projection subject（`7810-7869, 8755-8766`）。v2 最小改法是仅对筛选实际采用、且尚无有效锁链的外源结论要求新 N1；对无需追加组不要求 dossier，也不因未被本次筛选引用的旧 active 包失效而阻塞。接受已有 P/C/A 时，用现有 `dossiers.tsv` 的链 ID／路径及 `dispositions.evidence` 的路径哈希，核对原收据 registry 中的真实 task_id、输出哈希、review/adjudication 链接和原锁稿；保留原 subject，不重签当前表格投影。`chinese-origins.evidence_receipt_id` 可继续指向真实 producer（`8321-8336`）。
2. 已验证原 P/C/A 后，`validate_m2_external_project_artifacts` 仍强制 PROJECT 再对 positive 组逐输入 review/adjudicate（`7327-7355`）。PROJECT 级整体接受与输入绑定保留；正向结论的实质反审/裁定应由上述真实原链满足，PROJECT 只核其映射和锁链，不再制造第二套逐组文学签认。负向抽查及身份变化仍按现行规则覆盖。

因此存在代码解耦需求，改动点是 v2 的 dossier/PROJECT 覆盖判定，不是 `_assemble_m2_external_repair` 的交易门禁。不要生成带未来 subject 的 N1 JSON 包或把旧 receipt 伪装成新签名。
