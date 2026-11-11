# V07 approved alignment physical-order candidate: independent technical review

结论：**PASS，仅限下列精确候选的五字节技术增量**。没有发现 exact membership、唯一性、计数、approved 状态或 V07 卷属约束被削弱。此结论不是文学 P/C/A 接受，也不是实际 prepare、QA 或 apply 成功证明；不授权另一正式 writer。

## 身份与精确对象

- 独立技术审任务：`/root/continue_m6_correction/review_v07_alignment_order`。
- 唯一正式 writer：`/root/continue_m6_correction`；由其独立核验精确 hash 后决定应用。
- 当前对象位于 checkout 父目录的 `volume-scope-candidate-20261110/receive_volume.py`。
- 原对象：106057 bytes，SHA-256 `3494b85f7955b863dc761d29bfeece0d6acc68166a2a5a1e291a96a413583b5e`。
- 内存应用候选：106062 bytes，SHA-256 `d40d8245db018d61631b1ce0618d950098e264b2a69d5f522b7892a7b20151e8`。
- `approved-alignment-order-candidate-20261111/receiver.patch` SHA-256：`13cf7f748af9c121b6e02c823548a5a8c92c76a6a921c39c7fb9dbaec6b57a13`。
- 同目录 `candidate.json` SHA-256：`48f7ae331ced14d3d9743fe96d6dec5e825324e850b697ff7d389da6c388b00c`。

已校验两份候选文件与当前 receiver：精确 unified diff 完全相符；AST 只改变 `prepare_narrow` 的 alignment equality 子表达式，把有序 list equality 改成 set equality。恢复该子表达式后整棵 AST 与原文件一致，长度净增五字节，未落地候选 receiver。

## 约束证明

1. `configure_narrow`（1138–1150、1209–1212）将 scope 固定为 `SU-000644` 至 `SU-000874` 的231个互异 ID，且 `COUNTS['units']` 精确为231。该前提不来自外部任意可变计数。
2. `prepare_narrow`（1512–1516）仍先按 `UNIT_IDS` 筛选；候选同时要求 selected 长度231及其 ID 集合精确等于那231个 ID。因此每个必要 ID 至少出现一次，而231总行数不允许任何必要 ID 重复。duplicate+missing 即使总数仍231也不能通过。这里不是单独的集合校验。
3. 每一 selected row 的 `translation_status == 'approved'` 和 `volume_id == VOLUME_ID` 原样保留。计数、卷属及状态都没有由 set 代替。
4. 实际 alignment 元数据只读核验：selected231、unique231，全部 approved/V07；物理首项 `SU-000652`，canonical首项 `SU-000644`。旧 predicate 因行序返回 false，候选返回 true。未读源小说正文，也未重算源 hash。
5. 历史 TSV 未重排或写入。AGENTS 的 Operational rules 明确把 legacy physical record order 作为兼容细节，不以此重建或重签有效文学工作。本修正符合该边界。

选中范围以外的 status 行仍由原有筛选忽略。这是原行为，不是本增量新增的豁免；本审不据此声称完成了全局 alignment 复验。

## 下游顺序与 SU874 QA

- AST 枚举 `prepare_narrow` 中 `selected_rows` 的所有 load：1514两处、1515一处、1546一处。前三处是同一个 gate；唯一后续消费是按 `CONTRACT['amendment']['source_unit_ids']` 再过滤成 affected status。没有 selected_rows 下标、zip、位置配对或 canonical-order 消费。
- `configure_narrow`（1191–1194）将 amendment 的 affected ID 固定为单项 `['SU-000874']`。对实际、canonical、reverse 三种排列，1546–1547的原 list comprehension 均精确得到同一条 SU874 行。set equality 不改变 selected_rows 的内容或顺序。
- `_tsv_rows_text`（`scripts/novel_pipeline.py:20522–20543`）按所给行写出；单条 affected row 没有多行顺序歧义。`validate_translation_units`（4067–4371）以 ID 映射取 unit/document，status循环通过 ID 校验、检测重复及缺失，没有把 status 物理行号与 corpus 位置配对。此处仅静态阅读代码，未执行该 QA 函数。
- 原 `narrow_qa`（1474–1481）仍要求一文件、一approved状态、exact affected ID及57/57段完整覆盖。纯 assertion 测试用合成元数据验证 exact SU874可通过、错误ID不可通过。它不代表真实 QA 已运行。
- 原 canonical target/source/paragraph 顺序检查未改变。此修正只删除 alignment 物理行序这一额外条件。
- `ALLOW` 在1209–1212仍仅含 SU874 target、CONTROL 和 REGISTRY；STATUS只做 guard及生成临时 selected status，不加入正式 payload。

## 最小测试与证据

命令（checkout root）：`python -B data/editorial/m6/technical-20261106/approved-alignment-order-review-20261111/test_predicate.py`。

最终 exit 0，详见 `test-results.json`：

- 11个 alignment predicate 案例：actual231非canonical、canonical231、reverse231、同数duplicate+missing、missing230、extra selected232、wrong membership、wrong volume、wrong status、empty，以及原本不选中的范围外行。
- 3个原 affected-status selector 案例：actual/canonical/reverse均仅 SU874。
- 2个原 `narrow_qa` assertion 案例：合成exact SU874通过，错误ID拒绝。
- 精确 bytes/SHA、完整 unified diff、一处 AST 变化、fixed unique231/count231、selected_rows全消费点检查均通过。

测试脚本首轮遇到 Python eval 推导式作用域缺少 `VOLUME_ID` 的 harness 错误；仅修正本审测试的 namespace 并补充纯 assertion 所需 builtin，重跑通过。这不是 receiver执行或真实QA失败。

## 实际边界

本审未 import receiver/pipeline，未运行实际 prepare、apply、QA、旧 suite、源读取/源重hash、cold admission或native pack；未读取或重签冻结 P/C/A，未修改现行code、候选、正文、历史锁、alignment或正式接收件，未 commit/push或访问 remote。只新写本审目录四件：本报告、`identity.json`、最小测试脚本、测试结果。真实 prepare0、真实QA0、正式写0。

因此 PASS 可支持唯一 writer 对上述 exact SHA 的独立应用决定，但不能把未运行的后续受控 prepare/QA或安装记为已通过。
