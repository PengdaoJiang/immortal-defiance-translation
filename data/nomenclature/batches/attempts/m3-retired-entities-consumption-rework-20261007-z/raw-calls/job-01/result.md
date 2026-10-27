已完成并冻结本 job 的有界 P 候选；未修改根代码或正式表，也未写 receipt/subject、安装或宣布 accepted。

产物：

- [producer.md](./build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/producer.md)：返修理由、边界及投影影响
- [candidate.patch](./build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/candidate.patch)：validator 与报告的最小差分
- [candidate-entities.tsv](./build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/candidate-entities.tsv)：与原 P 五行字节一致
- [candidate-english-precedents.tsv](./build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/candidate-english-precedents.tsv)：三行仅将状态改为 `deprecated`
- [targeted-validation.json](./build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/targeted-validation.json) 与 [handoff-locks.json](./build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/handoff-locks.json)

定向验证复现了 B571 上 ENT-0348 的原锚点错误；候选 validator 严格通过。活动错锚及 ID、枚举、schema、未知首见和外键错误仍会失败，退役行仍可解析外键。六项退役投影为空，六个目标投影及七条相关 form 所属项投影未变。M2 subject hash 不变；三条 ENPR 对应的 M3 subject hash 按预期变化。

限制：B614 的 `_m2_external_english_permission` 探测返回 false，因此没有运行完整 `validate_nomenclature` 英文视图或全量 M3 QA；我未追查该 helper，也未改变宿主确认的 D82 接受状态。候选仍待独立 C 和适格 A 审裁。