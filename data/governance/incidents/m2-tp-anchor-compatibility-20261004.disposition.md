# TP 用途锚兼容修正的技术处置

2026-10-04，主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。采用独立技术反审对实际映射的确认，并修正其 R1；这不是文学第三裁、PROJECT 接受或新审批层。

受审 P 为 `m2-tp-anchor-compatibility-20261004.producer.md`，锁 `E83D29771990B2BB9EDEC8EDD0ED9ECB17EDB74D61A2D39D094998970A1E0251`。独立 C 真实任务 `01a103d5-cdbf-7901-9aa3-cfcb58454c5f` 的完整报告已原字节归档于同目录 `m2-tp-anchor-compatibility-20261004.counter-review.md`，锁 `BC1F530700C847FBD2262BB921EB6CF2A2AF72E4660D54933C747B3641DBBBC9`。C 的原始探针和结果仍在其 job，不重写为修后通过。

C 确认固定 427 条的 382／33／12 包装兼容、45 条原先缺失的用途锚、3744 输入身份及全部记录 hash 保持，并独立重现 224 条投影对象与字节。共享接口、迁移限制与实际旧反审范围没有被删去。接受此机械核验，不等于本次重新文学核读全 TP 或正式装配已完成。

采纳 R1：代码改为按 `first_anchor`／`explicit_su_anchors` 键是否存在决定回退；键存在但值 null 必须拒绝。仅缺键才允许下一级已声明包装，仍不排序推断首见，不搜索小说。三个 null 反例均加入测试：null 首锚加正文、null 首锚加有效列表、null 列表加正文。缺字段可正常兼容的正例保持。

修后 `scripts/novel_pipeline.py` 锁为 `3DB91D5A904DC1CF00655EF8EC4A12D74A75C9B1FDF2D529A1626EB6DC8B0E71`；`tests/test_m2_tp_anchor_compatibility.py` 锁为 `4D373C1D6CA5506B2E54AF082A9DA77AE9DCC441366452DAFBBCA1655027C24F`。主任务在 06:35 左右复跑该模块及 external_route、external_foundation、bounded_review，57 项通过、0 错误／失败，5.276 秒；不报全库全绿。命令仍为加入 tests 搜索路径后运行这四个既有模块，未修改其他测试或输入。

修正没有改变固定 TP 实际数据（该池本来没有显式 null），没有动底本、patch、正式表、registry、gate、快照或 M0/M1 文学证据。C 已明确验证 M0 承接和 M1 2093 范围有效，无需另造 proof 或重新签收。代码变化使旧派生报告需按标准管线重建；不能把这种新鲜性要求写成 M1 文学接受失效。M2 正式去向仍待装配、M3 仍不放行；本件只关闭这处具体读取兼容问题。
