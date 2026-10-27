# M2 中文名物修复 PROJECT 最终裁定

dossier_id: DOS-M2-PROJECT-REPAIR-ADJUDICATION-20260826
artifact_class: m2-chinese-nomenclature-repair-project-adjudication
role: adjudicator
task_id: /root
stage: M2
scope_id: PROJECT
context_policy: full-context
adjudication_status: accepted
producer_receipt_id: RCP-20260826-0301
producer_output_sha256: 1230DEA2BA059DEEB0258FE5993DA68C6DB146FB86A1E2CA7FBE736102F7501C
counter_receipt_id: RCP-20260826-0302
counter_output_sha256: 78236B7E7B37A11025B0B80BF8D2432D0873EE44488C34F9E71A4976E983FAC6
subject_sha256: 9529A7A7C4CDBCDBD59D6E0AAD91E6F22FC70D50AD042E6C8FE8AF2427EB500B
adjudicated_at: 2026-08-26T08:46:03Z

## 裁定

`accepted`。我已直接检查 replacement producer、独立 counter-review、31 个批次的锁定 producer/counter/adjudication 链、1,526 个 active item 的中文投影及 2,093 个 N0 范围。反审发现并退回的七个 N0 状态矛盾已经过新的 producer 重锁、独立复审和再次裁决；最终不存在 `no-new-items` 范围携带 item IDs 的矛盾。

当前中文投影 SHA-256 为 `91CCCBC012C837906AE2A41F6ED816BFCE07DD1C53B4DD25D6001752F0AF988C`；按 M2 snapshot subject 合同复算为 `9529A7A7C4CDBCDBD59D6E0AAD91E6F22FC70D50AD042E6C8FE8AF2427EB500B`，与 producer 和 counter 一致。新投影含 1,526 个活动对象、77 个确定性 N1 批次、182 个 N0 批次，English precedent 与 rendering candidate 仍为零；本裁定不授权 N2-N4、试译或全文翻译。

## 历史与失效条件

被替换的先前 M2 快照 SHA-256 为 `B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490`，必须按原字节归档并锁定在 `data/editorial/history/m2-chinese-nomenclature-snapshot-B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490.json`。旧受影响批次链和旧 PROJECT 链只能整链转为 `superseded`，不得修改其 provenance 或历史输出。

任何 critical text、中文表、N0 owner 归属、中文投影或本 PROJECT 链变化都会使本裁定失效。未来英文命名只能从该修复后 M2 snapshot 开始，并须另建 distinct producer → counter-reviewer → adjudicator 链。
