# M2 未选历史来源尾项裁定

2026-10-04。A 为 01a0b8cd-4168-7bb2-a7fd-afa33b150d85，P 为 01a1058f-9fc6-7b12-9a4f-eba24f0043fb，C 为 01a1059d-a97b-7ba0-97ab-6df06c3510a8。真实 thread.started 与 completed 已核，三个任务不同。根阅读完整 P、C、补丁及 assembler 映射，复核 C sha256.json 的全部 11 件锁，采用未改动的一处条件修正及精确 17 行候选来源排除；待统一实施，不代表 M2 接受。

P 位于 build/cli-construction/resume-m2-v2-unselected-source-tail-20261004-l/job-01：producer.md 锁 93324D5566B181D5D689A67DE7581B8919EBF85E16EC459186C782858CD0C5F7，assembler-mapping.md 锁 22A2B0AD1D30A0999719022AE463FF7AC805C2922FF9F8E7F24B33FFB1CC471F。C 位于 resume-m2-v2-unselected-source-tail-counter-20261004-l/job-01：counter-review.md 锁 85369F6398A200617AC9B6EFFB26453DCDF6A8A17A438CE3A195AC39917A1932；采用补丁锁 3D8F8DC9EA1897E5A767386323A917BFC2A1E75D2DD7640722A5A6E0451C26EC；精确 source-tail-projection.json 锁 5192D8811CE23EEAEFE28082E01692FB7A68BFE1324064187B0FACB2D46A0861。C 的 24 项复跑与 15 项独立测试均通过，无失败，63 件受保护输入不变。

当前 v2 只要求实际选用 claim 的 source_id 存在于当前来源表；未选历史 claim 保留原 source_id、状态、正文及证据收据，不能因此被重新采用，也不必把其来源作为当前追加源安装。非 v2 行为不变，当前 NOM 与 TP-only 来源缺失、未知来源、错误 PROJECT 绑定仍拒绝。不是对历史来源作可信度新判断，更不是删除研究史。

实际 -m 的 840 行来源中，74 行正式前缀保持完整。1667 条当前 NOM claims 与 210 条 TP 背景合计选用 750 个来源，其中 749 个为追加；另 17 个未选追加应从新候选排除。其 ID、原始行锁及历史关联以所锁 projection 为准：14 个旧恢复源、L499B-008/009 两个仅由已 superseded claim 引用的源、无引用的 L499A-040。只对原 -m 作此次纯删除是 823 行，锁 A46A8DC2DF960BAE0B2B5489B7635D7C08B78BB939F4488AD66639091E66258D；此单项 after 不是混合其他已裁差分后候选的预定锁。

根实施沿映射的最小落点：所有组确定后、来源元数据及成员指纹投影前，按当前实际 selected 引用计算追加区差集，核其恰为已裁 17 项并保留正式前缀和剩余顺序、字段。现有 OLD_SOURCES 的中间恢复不再报告成最终追加成果，不为此次引入长期历史白名单。90 行来源字段另沿其独立 A；3053 单点后继若改变当前所选来源，只按其将来的实际文学 P/C/A 明定差分，不能借本 A 自动排除更多来源。

组合验证须保留两项技术裁定的真实区别：本 C 在旧 31DF 基线上验证历史 evidence_receipt_id 变化影响 subject；已另采用的当前衔接修正明确将该治理 ID 从 v2 subject 排除以解除真实收据挂接循环。最终组合不沿用这一条旧基线期望；仍验证历史/当前正文、来源、状态与实际中文结构漂移改变 subject，治理收据靠现有真实角色、完整链及同 subject 检查，不能因此弱化文学内容锁。不得覆写已锁 C 测试结果。

本裁定不改旧 origins 或档案，不让历史支持状态成为当前接受，不增加负向全池复审。正式表、底本、patch、M1 与阶段状态均未改变。
