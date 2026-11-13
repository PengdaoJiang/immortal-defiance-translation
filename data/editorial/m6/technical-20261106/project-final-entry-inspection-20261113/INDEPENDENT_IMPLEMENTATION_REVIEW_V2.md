# M6 最终入口 V2：独立复核

2026-11-13 UTC；reviewer `/root/resume_translation_work/review_m6_final_reuse_design`。

## 结论

**V2 技术候选在本项目明确支持的有界继承路径上接受；V1 的 R1/R2 均已修复。** 可以交正式出口按受控安装流程处理；本报告本身不安装、不执行真实prepare/freeze/status，不授予M6 accepted或任何文学审批。必须等全部13卷/META和真实PROJECT流程所需证据就绪，才能实际走对应步骤。未批准的卷不能由本技术结论补齐。

这不是对所有任意Git输入、任意历史变体或并发环境的一般定理。V1独立报告中的明确历史准入、不可变源身份、whole QA选择、当前capture和真实文学链边界继续适用。对未知validator差异、错误证据与漂移保持fail-closed。

## 精确审查对象

- `candidate-v2/FROZEN_V2.json`：2542B，SHA256 `60674311f0997fdea7a9c8d4285aeec36b90d3d8dbf19810a9e74d04d059ffab`。
- `m6_final_reuse.py`：19680B，SHA256 `7ce671c3789f635af0b6d644820711bc66f944e2b81ebfd3be944e56d84a63c8`。
- 全部manifest成员长度/hash逐项核实，复核结束后再次核实V1/V2均未变。
- AST比较adapter仅 `_delivery` 改动；其余六个生产文件，包括完整pipeline、historical M5、kernel、capture、status和builder，与V1逐字节相等。未运行builder。

## 两缺口修复证据

### R1：当前M5真实锁不可忽略

V2在调用实际delivery validator前，登记当前gate、准确M5三锁集及各锁expected SHA；实际validator返回后，明确要求 `full_draft_accepted` decision和对应verified均为True。不可变历史M5 accepted不能替代当前已损坏的mutable artifact。

独立旧反例现在拒绝。额外测试直接破坏临时M5 archive字节，使用AST抽取的真实 `_validate_artifact_locks` / `validate_delivery_gate` 与真正ReadGuard，freeze/status均在写出M6产物前拒绝。另在新snapshot检查过程中才改变M5 archive，最终guard检测并回滚M6 ZIP/snapshot。

### R2：核锁与首次guard之间不能采用新基线

V2先以准确expected SHA登记所有声明的锁，再调用原validator，并立即verify。后续status对相同文件再add会保留最初签名/hash；末尾再次verify，不会把核锁后替换的snapshot当新基线。

独立旧反例（核锁后改变snapshot notes）现在拒绝。新增核锁过程中gate变化、status后期snapshot变化测试均拒绝。此保证沿用现有单写者/ReadGuard并发模型，不声称防御最终最后一次检查之后无限制的外部破坏。

## 双入口与事务回归

原61个隔离测试复跑全部通过。新增/迁移的 `independent_v2_test.py` 共12项通过，结果保存在 `INDEPENDENT_V2_TEST_RESULTS.txt`。

独立测试未import完整pipeline，未实际prepare；只在临时一单元合成目录运行真正adapter命令编排，使用抽取的原snapshot/row/锁验证函数和实际ReadGuard/output_transaction。PROJECT approval是明确toy输入，不冒真实收据或文学判断。

覆盖：
1. freeze前status不接受；freeze后snapshot complete但无PROJECT仍不接受。
2. 未接受时重复freeze ZIP确定性；toy真实阶段条件齐备才返回accepted；已接受拒绝重冻。
3. 写第二文件失败时恢复已有两文件；新ZIP原不存在则失败后清除。
4. 新归档损坏由原snapshot validator拒绝。
5. 当前target漂移触发失败与rollback。
6. 两个V1反例变成负例拒绝。
7. 真实临时M5锁文件损坏、M5晚期漂移、gate核验期间漂移、M6晚期锁漂移均被拦截。

V1报告中的固定provenance语义判断和whole/global/META/PROJECT结构审查在未改生产逻辑上沿用，不另跑历史或全目标语义测试。

## 适用范围与保留事项

- 当前准入源是明确不可变Git/source-index原件，不冒称任意脏source工作树已重新认证。
- 最终源/META/whole/status/package/issue/PROJECT事实仍需真实选择；这次不生成最终13卷manifest，不计算真实M5摘要，不新造机器PASS。
- 原M5 ZIP的锁字节完整性、最终2083目标capture和新ZIP成员验证属于必要完整性成本。没有增加中文重建或历史2083件质量重放。
- `_delivery` 对所有声明锁均按expected SHA守卫，属于保守拒绝：若有人保留非空但inactive的旧M6锁再要求重冻，或引入M7锁，它不会暗自忽略/解除这些锁。当前支持流程是M7未开始且锁空、首次/未接受重冻时M6未声明旧锁；另种控制形态需明确处理，不能宣称V2对任意门控配置完全同输出。当前实际范围无此阻断。
- 运行前应以本冻结身份安装并记录实际新Git版本，最终selection必须指向实际已安装代码的HEAD。不能直接把candidate目录的测试成功等同实际scripts已修复。
- 仍需真实PROJECT独立P/C/A、实际freeze结果、最终原row计算和原频率备份；本复核没有代做这些步骤。M6后停，M7/master/发布不在授权内。

无真实prepare/QA/freeze/status、全源扫描、全库语义重验、安装、提交、上传或正式控制变更。V1报告及冻结件保持原样，仅新增V2独立报告/测试/结果。
