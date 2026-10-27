# M0 基础政策与路线修订裁定（v6）

dossier_id: DOS-M0-FOUNDATION-ADJUDICATION-V6-20260919
artifact_class: foundation-adjudication
attempt: v6
task_id: /root
role: adjudicator
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: full-context
producer_receipt_id: RCP-20260919-0001
producer_task_id: /root/route_audit_architecture
producer_output_sha256: AD5DEB18ABAA9E4C4EF8BCA5BEAD9F3B97CB01CBCA7FFCF4950B9D424989F4B6
counter_review_receipt_id: RCP-20260919-0002
counter_review_task_id: /root/m0_route_v6_counter
counter_review_output_sha256: 68E00258C7060B6E658469EEC013C962395FA587BC9920021A5AF894321711D9
disposition: accepted
observed_at: 2026-09-19T08:55:21Z

subject_sha256: 45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7

## 裁定及依据

接受本次 M0/PROJECT 的基础与治理政策。根任务完整读取两份最终锁定工件，重新核对上述输出字节及当前 subject；producer、无会话继承启动的 counter-reviewer、根裁三个真实 canonical task ID 互异。接受不是把反审建议直接改成批准：我另外核读了卷计划投影实现及新测试、milestones 合同、来源与治理边界，并亲自运行定向测试及本次中文 QA／doctor，核对哪些事实已成立、哪些仍未完成。

本次修订仍以全书文学英译和本地主母版为终点。M1/M2 共用阅读材料而各自全量验收，M3 在中文闸门后按关系簇推进，M4 验证真实声音与翻译方法，M5/M6 只在保存初稿证据的条件下安排工作重叠，M7 保留通本总校。风险决定深度而非覆盖，机器负责身份与连接而非词义与文学价值。不存在把工作交回用户、引入既有英译、改动中文基线或扩大传播授权的条款。

我采纳反审对差异继承的判断。三项 N1 错位足以否定“换新 hash 即完成新反审”的方法，却不足以否定全部历史阅读；路线要求全量分类、保留有效旧链并对真正变化重新核读，尺度合适。R1 优先队列不能当作补审总量的上限，本次也不为任何 N1 具体结论重新作文学接受。

卷表的 `zh_characters_reference` 本来就被 M0 subject 视为派生工作量，改成显式稳定投影纠正了重复字节锁。七个稳定覆盖字段、行顺序与真实政策仍受锁；当前字数仍须通过 corpus 比对。生产者与反审者独立重算均证明仅代回两份旧政策摘要即可复现 v5 subject，故这次 v6 的新接受针对真实政策变化，而不是借统计变化虚增一轮文学审读。

## 对反审发现的明确处置

1. **gate 过期说明：采纳，立即修正。** 本次登记只重锁 M0 的 milestones 合同，保留新的卷表显式投影，并把 notes 改为新 M0 已接受、M1 自身 QA 完整但聚合锁待恢复、M2 为可信反审修复。M2/M3/pilot/style 的 false 决定不改变，M1 旧聚合锁不顺带回填。
2. **旧 M0 生命周期：采纳，保留原责任。** `RCP-20260827-1700`、`1701`、`1702` 仅改 status 为 stale 并追加原因；原输入、输出、task、时间和三份 dossier 字节保持。新接受登记为 `RCP-20260919-0001` → `0002` → `0003`，不伪装成 v5 的续签。
3. **M2 continuation：采纳，作为下一恢复节点的硬前置。** gate 与 registry 的本轮合法变化使旧 prestate 不匹配。保留旧事故、continuation 和白名单；后继任务必须明确列举治理差异并建立继任恢复输入，不能换新 hash 后消除历史。旧 1734 行 registry 之外仅新增本次三行；不得按旧总量盲装配。
4. **卷级改译及局部锁：采纳限制。** 提前反审仅针对冻结文本和问题建议。卷级不可变 M5 快照、同卷 M6 开工条件及目标变更重放测试未补齐前，不放行受影响目标树的正式改译。M2 全局锁也不能直接删去，受控迁移须证明等价保护。
5. **测试与文学进度：明确不混用。** 本轮定向测试通过；新鲜中文 QA 为 2093/2093、182/182 批完整，0 errors。doctor 的名词账检查仍失败，全量测试还暴露旧 M1 报错断言、M2 snapshot 固定 hash 与 M1 gate 回锁问题。它们不否定本次 M0 政策，却必须在交接中如实保留，不能写成全项目检查通过。

## 生效范围与后续核验

本裁定仅接受已声明 subject 的 M0 基础合同。不宣布 M1 聚合锁恢复，不接受 M2 的 4943 条记录，不批准 M3/M4，不启动 M5，不授权任何上传、推送或发布。基线 SHA 仍为 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，补丁账和 M2 两份待修反审账本本轮均未变。

登记后须验证新三链及 gate、重建报告以确认 M0 accepted 而下游保持真实状态。完整结果及既有测试失败明细写入 `docs/workflow/continuation-20260919.md`，之后再把续作消息发送给用户指定的“施工主任务”。该交接是恢复工作入口，不是另一份文学批准。
