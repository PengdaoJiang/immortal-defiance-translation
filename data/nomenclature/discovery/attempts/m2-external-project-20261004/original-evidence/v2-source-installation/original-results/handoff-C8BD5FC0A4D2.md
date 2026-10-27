# M2 v2 来源安装技术候选 handoff

## 状态

这是供独立技术反审的候选，不是 pipeline 修改或正式安装。当前冻结的 `scripts/novel_pipeline.py`、研究来源表、receipt、gate 与既有锁均未改；没有写 receipt 或改变接受状态。

## 核查结论

此处调用 route 错配已由代码确认：`_assemble_m2_external_repair` 是 v2 分支，但在 `validate_nomenclature` 验证当前候选前调用旧 `_validate_m2_repair_source_registry`。旧函数对任何新增来源加载 `_m2_recall_projection`，并以旧 source-addition projection 比对新增行；它的消费集合随后只读取 supported `chinese-origins`。这两条规则不能接收已由当前 v2 inherited chain 验证的 TP-only member `external_claims` 来源。

现有 v2 验证器已能提供所需链：`validate_m2_external_screening` 验证 P/C/A inherited chain、TP-only member、member `source_ids` 与 `external_claims`，并把有效 group 及 `inherited_group_ids` 放进 report。`validate_nomenclature` 随后验证候选来源表的 schema、ID 唯一性、来源质量、语言／平台限制、claim 选择和继承链。候选补丁在该完整 report 为 valid 后，只做来源安装范围选择：精确保留正式来源前缀，并把追加 ID 限定为当前 positive group 的 `required_claim_ids` 来源或当前 validated inherited member 的 `source_ids`。因此无链 TP source 和未被当前证据采用的来源仍会失败。

候选只替换 v2 分支误用的调用，并新增独立 v2 helper。旧 `_validate_m2_repair_source_registry` 本身及非 v2 调用不变。PROJECT 的独立链验证仍在其后由现有 `resolve_accepted_receipt_scope(... scope_id="PROJECT" ...)` 和 snapshot 验证执行；此 helper 不接受 PROJECT，也不写入任何正式文件。

## 候选与验证

- [candidate-source-registry-v2.patch](candidate-source-registry-v2.patch)：最小候选 diff。`git apply --check` 对当前冻结 pipeline 通过；未实际应用。
- [candidate-source-registry-v2-tests.py](candidate-source-registry-v2-tests.py)：可复跑的候选与现有函数测试；项目测试 fixture 的写入根重定向到本 job 的 `.candidate-v2-tests`。
- 执行结果：67 tests passed。7 个 job 内定向用例覆盖：当前 selected claim 来源正例、validated TP-only inherited 来源正例、未选来源负例、formal prefix 漂移负例、无效 report 负例、无 validated inherited group 的 TP 来源负例，以及旧 v1 projection 精确比对仍生效。其余现有 route／inherited 测试覆盖英语与平台来源拒绝、来源元数据锁、N1 与 PROJECT 独立接受。
- 候选函数正例将旧 projection loader 设为必抛异常，仍通过；说明新 v2 helper 未访问旧 projection。TP-only 正例由实际 `validate_nomenclature` 和 inherited-chain validator 先验证小夹具，再将其 report 交给候选函数。
- 本任务没有重跑 3765 全池安装；TP-only 后续路径由上述独立小夹具验证。该结果不声称全池 PROJECT 已通过，也不声称 M2 已接受。

## SHA-256

- 冻结输入 `scripts/novel_pipeline.py`：`31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`（任务前后相同）
- `candidate-source-registry-v2.patch`：`7F26E89731801B6FDD4FD6700083FAEC937FE2AC65F44C36DB6EF3565CAFEBA6`
- `candidate-source-registry-v2-tests.py`：`A0679BF41E485FEA55EEE2659F6DFD413EA3082E8606517C753648722DA0B6E3`

