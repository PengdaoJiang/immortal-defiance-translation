# 交接：仅合入已裁技术候选，文学范围仍待当前PROJECT

主阅读稿为[counter-review.md](counter-review.md)。本C身份为 `01a10583-3695-79f0-ab78-32f481afadbd`；原P为 `01a10560-0714-7b90-8869-510895ab6685`。本job没有正式写入权，也未签receipt。

## 可实施顺序

1. 根以原P及本C作技术裁定。补丁仅以31DF冻结版为before；与其他已裁改动合并时按实际hunk审阅，不覆盖他人代码。候选不含91来源行、121谱系或来源安装修正。
2. 应用candidate.patch的技术部分后，对当前草稿运行既有成员投影函数，按projection-deltas.json逐项断言106个before并换成after，再重锁当前dispositions和manifest.screening_evidence。reproject_candidate.py只在内存复现这份差分，不写主线，不另设装配通道。不要改旧锁或把106次哈希更新说成106个姓名已审。
3. 当前PROJECT生产者提出name-review-scope.tsv列出的106行现存中文结构或确有根据的修订；取name-local-windows.json为局部阅读起点。当前独立中文C实读后作具体判断，A审实际锁链。外源文化成果只承接相应现有C/A，本job不能代签这一中文审查。
4. 将其他已裁修正及必要中文修改合完，并在PROJECT P锁subject前准备最终manifest状态（inventory_frozen与chinese_research_complete的最终候选值也进入subject）。刷新筛选指纹及报告。此时报告仍可因没有PROJECT收据而invalid，subject计算函数可用；invalid报告不允许装配或晋升。
5. 真实PROJECT P交付并登记后，13个TP96 claim的evidence_receipt_id指向该P。真实PROJECT C交付并登记后，只把它实际核过的106行review_receipt_id指向该C。没有新receipt时不填占位符、不引用旧stale/superseded ID。原旧姓名receipt及失败审裁史保留于旧版本和本交接结构证据中，不变造历史P/C/A。
6. 当前PROJECT C/A沿既有group_reviews/group_adjudications覆盖所有要求的正向／身份组及真实负向抽查；106姓名需在可读C/A中明确审理，TP96八组需核完整输入及真实采用版本。仅继承旧文化C不代替姓名审查。新的真实第三任务A完成后，候选校验核当前唯一accepted PROJECT、同subject、确切row receipt以及整套组审裁。此时仍不等于阶段接受。
7. 其余实际问题解决且完整候选valid后，只走现有`m2-repair-assemble`、正式snapshot与gate验证。不要提前用assemble_m2_external_ledgers翻转manifest后再沿用旧P subject。M2真正独立接受后才谈M3。

## 数据差分的边界

- name-review-scope.tsv与name-local-windows.json是当前阅读定位材料，不是新增正式台账或逐行pass。未改106行structure/status/receipt，未作新姓名文学判断。
- claim挂接清单是ZHOR-019252—019263、ZHOR-019266，共13格。TP274的NOM-001154同时保019256辞书与019266李白；没有新建对象、改变宗教分类或撤外证。
- projection-deltas.json仅变106成员的治理元数据指纹；current P/C/A角色、纯附件、claim、来源、中文字段与限界均未改。重新序列化dispositions后的整体SHA取实际字节，不假定另一序列化器的空白相同。
- 三件0046附件继续保留在evidence。仅外层“直接采用”集合去掉通过内层验证的纯附件；任一未声明附件的直接引用、当前role引用、另一组直接引用仍触发原历史链拒绝。

## 复现

在本job执行 `python -B candidate_edits.py` 可打印精确补丁，`python -B reproject_candidate.py` 可打印106个指纹差分，`python -B test_linkage.py` 运行真实函数测试，均不写正式文件。inspect_dependencies.py与scan_chain_locks.py为只读结构定位工具；extract_name_windows.py为D758机械阅读辅助。test-results.json记录实跑边界，delivery-lock.json锁最终产物。

技术交付结束即停。主任务裁技术与后续PROJECT的真正中文审裁是不同动作；本交付不自动accepted，不进入M3或翻译。
