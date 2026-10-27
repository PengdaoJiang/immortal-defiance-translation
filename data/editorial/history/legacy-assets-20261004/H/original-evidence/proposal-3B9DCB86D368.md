# H 组旧资产去冗余提案

本稿只审查 scope 锁定的四份 H 组文件，提议供独立审核；不修改正式 gate、milestones 或 manifest，也不改变任何接受状态。

## 锁定输入

| 路径 | snapshot SHA-256 |
|---|---|
| `data/editorial/gate.json` | `2220EE96D7A8264ACD22E02751E6D805179774E2F73974A7A1A2EE08A9EA86EF` |
| `data/editorial/milestones.json` | `03DDB6FC687453802C1C2180253EAE58F3D26EB42C10B9DAA2B5B9CC2DC32E56` |
| `data/nomenclature/manifest.json` | `681EC28D97B5B29183D6716CB7EC818AF0E5121AED55ACE5BA053FB984053BC0` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/manifest.json` | `966F68446D988E10446DFDF1B7842AE50CB3A77C30F9175D7E4707B2D27533D2` |

输入均按 scope 的 `snapshot_root` 相对路径读取，四个哈希逐一吻合。精确 old/new 与 JSON 路径见 `edits.json`。

## 建议差分

1. 将 `gate.json` 的 `$.notes` 清空。现有长注把 9 月旧路线的 M1 恢复要求、旧 M2 全范围反审措辞和旧关闭状态带入当前入口；这些既已被现行路线取代，又重复记录在受控历史中。该字段在管线只需为字符串，空字符串合法。保留 `schema_version`、全部 stage 布尔值和每个 artifact lock 原样，尤其不更改 M1 的 `true`、M2/M3 的 `false` 或 prior snapshot 锁。

2. 从 M2 的 `deliverables` 移除 `data/nomenclature/n0-inventory-coverage.tsv`。该 2,093 行 N0 coverage 是历史资产，不是现行外源筛选 M2 的输出条件；保留原文件及历史记录，不再把它列为新交付槽。只读核对 `scripts/novel_pipeline.py` 的 milestone 校验后，`deliverables` 仅要求为非空字符串数组，没有按这份旧表增加机器验收依赖。

3. 收窄 M2 的 PROJECT 审查准则：首筛仍覆盖全部既有与真实新增输入及 TP；独立反审覆盖所有拟采用外源结论、实质身份／词形／类别变化，并按风险对排除项有限抽查。PROJECT 链须如实绑定全输入和实际检查范围。这样保留三任务身份、漏输入／伪造／漂移／自审／必要外源缺失等有效阻断，同时解除“每条排除项都另有逐项反审”的旧式读法。无需额外外源仍只是有限结论，不声称穷尽。

4. 将旧候选 manifest 的 `$.notes` 改成明确的历史消费说明。保留 `schema_version: 1`、AF047 来源哈希和原有 true/false 字段；候选中 N0 omission scope 与 M2-N1-0012 的准备状态仅说明该历史候选，不得转成现行 M2 的附加前置或当前接受证据。当前 M2 仍按 D758 的 schema-v2 external-screening 路线及其独立 PROJECT 接受链完成。该差分只消除旧候选作为额外门槛的可能，不把历史文件改写成 v2。

## 明确保留

- M1 的 2,093 个中文审校 scope 是已接受 M1 自身的真实覆盖要求；不从 M1 删除，也不借此恢复旧 N0 全量复审。M1/M2 接受保持独立，M3 仍依赖两者。
- M2 继续对锁定既有条目、修复候选、真实新增和 427 条 TP 作完整需求分流；必要书外中文结论须有来源、访问日期、采用义和限制。旧 N0／恢复诊断只保留历史去向，不谎称旧义务已完成。
- 当前 `data/nomenclature/manifest.json` 不改：D758、schema/profile v2、input-dispositions 锁、`chinese_research_complete:false`、`english_naming_complete:false` 和 `inventory_frozen:false` 均保持。候选 manifest 的 schema-v1 及原布尔值也不变。
- gate 的 M2 锁中 prior snapshot 是真实版本沿革。只读代码显示 v2 装配锁定当前 snapshot 并附带精确 prior snapshot；保留这条来源链及所有输入／版本／哈希校验。
- M3 仍须在 M1、M2 各自通过后覆盖全部 active 对象及实际称名用法的 N2–N4，并完成跨词族一致性与独立接受。旧 77 批合成接受不是现行文学接受；其历史材料继续作为重审输入。已记录的五项错锚挑战及土遁 owner 回开问题保留为 M3 下游实质问题，不关闭、不改写成新的 77 批配额门槛。M3 原七条准则本提案不改。
- 不改 M4 及以后阶段、不启动翻译、不新增流程或辅助资产。提案无文学结论或英语命名。

## 审阅后实施提示

`edits.json` 的每个变更都绑定对应 snapshot SHA、准确 JSON 键路径及原值／建议值。M2 PROJECT 准则的改写需按实际独立审裁结果正式接收；本提案及机械校验本身不产生 gate 通过。历史源文件只保留，不删除、不覆盖。
