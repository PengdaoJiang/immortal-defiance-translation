# M2 NAME 视图边界技术交接

真实 task_id：`01a133e7-19bf-7671-9f21-44e1e0a08a83`，仅取本 job 首条 `thread.started`。本稿为技术候选，未安装、未签文学 P/C/A、未改变 M2/M3 接受状态。

## 原因及实际范围

基底 pipeline 为 `C1C084B7…`。旧 `_m2_external_inherited_member_projection` 将 NAME 全 schema（排除 review_receipt_id）写入旧投影；M3 的拼音、英文策略及 approved 状态会改变其哈希。另有 proposed→approved 使旧 reviewed/approved 成员集合变化。旧链因此整组失效，随后扩张 N1 检查及 claim/source 检查。

v4 共 772 条 NAME 改动：pinyin_form 270、recommended_strategy 378、status 772；其他 NAME 字段不变。原 5645 错误中有 106 条直接投影漂移、103 条成员资格漂移，涉及 209 个独立 disposition（两类分别 106/103，无重叠），并引发 N1/claim/source 下游错误。完整差分在 `candidate-error-delta.json`：修正后 5056 条，消除 589 条，新增 0 条；只按真实前后差分计数，不将其余错误归给本边界。

NOM-001632 / NAME-000886 的实值只变空拼音→Li Guang、reviewed→approved。恢复后投影的完整 payload 与原版相等，旧哈希精确为 `448CDCEBAB8F556CA195996A82C1720B24B5EDFA20BA12B3F23ECA5A3F522A25`；当前英文直接入旧合同则为 `344381A26A7AEE984ABB02A67BE7D3779CB38C22219D9C5482930C71BC9D95D6`。实 payload 见 `nom1632-restored-projection.json`，完整旧链机械检查实际通过。

## 最小方案与绑定

只增加 `_m2_external_accepted_name_view`，在 `validate_nomenclature` 既有路径供旧筛选使用；Chinese-only guard 同样读取该视图，完整 M3 验证继续使用实际英文表。旧投影函数、group/member hash 合同、继承链函数、M2 snapshot、真实 guard、复用证明及三身份均不变。

历史 NAME 直接复用原已接受 P 的不可变锁稿：`build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01/build/candidate-root/nomenclature/name-analysis.tsv`，SHA `45F174E8E84420EDCCA25273E6832E5B4EE2E6256E98C7219C59D3CD1B72A472`。绑定链为：当前真实有效 registry → 原 M2 PROJECT P/C/A 和 subject → 哈希锁定 P 输出（并核其中文 projection）→ P 已锁 candidate_output_locks → 唯一 NAME 表条目与准确字节。不是默认信任现行正式英文列；安装后也继续读原锁定稿。无需新增或补存 M2 NAME 见证，无需重新接受 M2。

历史稿与正式 NAME 的唯一差异为 106 个 review_receipt_id 的既有 PROJECT 转接，旧 projection 本来排除此字段。视图只恢复 pinyin_form/recommended_strategy/status；当前复核链接保留并仍受原 M2 校验。NAME 所有中文、构词、身份关系、limits/disclosure、notes 和 ID 均逐格与历史稿比较；集合须精确且无重复。只容许 proposed/reviewed→approved 或状态不变，拒绝退役、复活及降级。claim/source/anchor/limit/coverage 继续走原完整投影和继承链检查。实际英文状态、策略与拼音仍由 M3 subject/检查负责。

## 实际验证

48 项检查通过。原版真实正式 guard、候选代码对当前正式 M2 的真实 guard、NAME 安装 fixture 及全 v4 安装读取 fixture 的真实 guard 均零错；中文投影始终 `9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC`。全 v4 读取 fixture 使用全部现行候选表及来源，当前真实 registry，无新造 M3 收据。实际读集分别保存，原版观察 3749 个依赖，全 v4 安装观察 3759 个依赖；逐文件哈希收进 input-locks。独立的三列 English-only fixture 均保持 M2 视图与 M2 item subject，并使实际 M3 item subject 改变。

测试覆盖中文姓名结构/关系/notes 漂移、状态退役/复活/降级、成员缺失及重复、claim/source/锚/limits/coverage 漂移、历史字节错 hash、历史入口脱离原 P 锁，以及没有 accepted M2 A 的 fixture。实际安装 guard 也拒绝 NAME notes 改动；实际 true guard 拒绝 stale/unaccepted M2 fixture。负例 fixture 不造真实收据、不修改原档案；仅组件测试使用已验证 registry 字典的显式失败副本。没有 mock guard、伪造 reuse proof 或跨调用 acceptance cache。

完整候选仍不 valid：保留 394 空 NAME 策略、81 空拼音、273 条 ENPR 来源资格错误及未完成 M3 P/C/A 等原检查。该技术补丁不解决这些另案，也不宣称 M3 接受。测试路由明示于 `verify_boundary.py` 和两份 path-routing JSON：只改测试模块的输入路径 globals/defaults，guard/receipt/hash/文学检查函数未替换，原根用于真实档案可达性。fixture 文件全在本 job；未调用正式 assemble/install。

## 安装提案与边界

主任务可审核 `m2-name-view.patch`（SHA `36EB0E4478CE96FF341FF0F2A8B6BBAA66FC5D4CA9134775AB40FE55A43782CC`）或隔离 `candidate/scripts/novel_pipeline.py`，与另一 promotion 技术补丁合并后交独立准确版本核验。仅该 pipeline 小差分需安装；其他四份 scripts 是原字节依赖副本。没有新数据、ID、收据、门槛或文学字段。

本稿核验实际当前 v4 与已接受 M2 的边界；未核正式安装事务、完整最终 M3 接受链及另一 promotion 补丁的合并版本。新增读入口要求原已接受 P 锁稿继续可达；缺件或旧锁漂移会拒绝。NAME.review_receipt_id 属当前中文复核链接，未来若要改其含义须另有明确受控依据，本补丁不将其宽免。

在新的 job 副本中依次运行 `python verify_boundary.py`、`python verify_installed_full.py` 和 `python verify_english_fields.py` 可重复检查；须使用已交付 candidate 树及当前锁定输入，不重写本份冻结产物。`prepare_candidate.py` 仅负责原版复制，会覆盖草稿，不能代替应用已审 patch。`input-locks.json` 与 `output-locks.json` 锁定本稿准确输入和产物；宿主维护的 prompt/request/stdout/stderr/result 不作为本人的可写产物。
