# V12 P61/A直接引用方言：独立技术复核 V2

Reviewer `/root/resume_translation_work/review_m6_final_reuse_design`，2026-11-13 UTC。

## 结论

**接受这组三件准确、协同的表示适配候选。** 新分支仅认证已明确选择的真实P61及固定六原件；没有把缺失旧boolean改成虚构签名，没有泛化successor角色或A确认语句。本结论不批准文学内容、不安装代码、不签真实接收/QA通过。

已把已知wrapper/receipt-governance/combined-reader三处方言边界及实际9文件/C→P引用映射作独立有限解析，另核准确61条delta的结构与baseline引用。未发现需靠逐次真实prepare才能定位的未解决表示问题。**不保证未来现场无漂移，也不把未执行的source/target字节验证说成成功**；正常真实接收仍必须完成原已有检查，遇到新方言/漂移仍应停下，而非自动放宽。

## 冻结身份

producer-v2/FROZEN.json：1769B，SHA256 `ce5bd89d8b5cd9b2c6bc6e5cccac5a321f39297df31717da65f527095dd65643`；全部成员实际长度/SHA核实。

- receive_volume.py：147242B，`70d296b2e47f904d4390c39367036fe4ad0cd2bfe427c0f26536fd5261cb5d7b`
- pipeline_governance.py：72505B，`38f1f9a58bb3f54c8b70406803e21b7037e40184afa4c138fb16d5cee88d06b2`
- combined_adjudication.py：80880B，`5cc4cfaf7f37ec3f95bc1bd4f1328e12a2aef6e3b218da0f26174585ac613f33`

先前REPORT.md是作者的旧blocked观察，IMPLEMENTATION.md是后续候选说明；不混淆两者。独立首个manifest脚本误按dict遍历而遇到实际list格式，未执行任何写入/prepare；随后按实际schema逐成员核实成功，测试中也固定此schema。

## 真实保证映射

### P身份、subject与实际阅读确认

固定整份P root的canonical SHA，严格拒绝duplicate/nonfinite JSON；内容、角色、任务、subject、confirmation任意变化不获此例外。允许JSON空白/键顺序变化不改变语义；真实接收仍另核原始root与children raw身份。expected producer指定时必须是实际P，None保持原subject读取函数的非强制作者调用约定，不替代receipt作者核验。

亲读固定原件的producer_confirmation：P明确继承本人先前锁定的完整207/11717阅读及不变字段责任，说明新prose/carriers/current base/composition/membership/subjects/locks亲自readback，不声称刚重新读了重复JSON字节。这可满足真实阅读责任连续性，而非必须伪造旧的“four files全部重读”布尔。wrapper返回原first_frozen时间和current/candidate subject；原时间先后、真实scope与角色锁验证仍执行。

### A最终判断与六原件

准确A path触发新分支，六件P/C/A root/input全部raw长度/SHA锁定，document还须对应同一原A内容。未知路径走原逻辑，不能靠同样role/status文本触发例外。

亲读原A author_confirmation：本人完整207单元11717段双语及另轮连续英文、标题/完整notes/20interface、P root四children与C root三children实际阅读，明确最终判断、纠正和1787joint supersession，且保留阅读范围限制。该原件是既有判断，不由技术parser制造。相应读完/实际裁决语义可由此**固定真实原件**承载，不能对任意prose作等价推断。

### A9文件、C→P manifest及207target引用

独立从六原件抽取实际_role/_counter_producer/_rows/_selected_edges和新_v12_final61_edges进行有限metadata图解析：
- A选择恰为P/C两root、P四children、C三children，准确九文件；
- C明确选中当前P input与P children；原C→P root/作者关系仍核；
- C固定dependency_scope明确完整target identities由最终P input选择，并已与C本人读过的base/interface snapshots作same-byte比较。由此展开准确P manifest的207target及interface引用，不冒充C读过全部P历史依赖；
- A与P的target/source/interface引用集合和身份完全对应，C source直接对应；重复/冲突引用仍由原_rows/_same/selected_edges拒绝。

这次测试对source/target仅比较原件中的引用与Git-ID声明，**没有读取source/target正文、也未重新认证那些内容字节**；运行时原Snapshot.verify/源range/current base checks仍负责实际内容一致性。测试不以no-op I/O假称完整runtime验证；Metadata测试类明确记录此边界。

### nonzero61 retained_scope

原A一个component准确接受/changes/0至60，retained_scope.target_bases_reference准确指A实际input的#/target_bases。新分支只是允许这个非零delta的构造说明，不给retained_paths加入任何“已留文”证明，也不走零delta retain-all。

另只读准确P change_file 111274B并核其原SHA；结构解析61条为60 EN+1现有完整segment-note，唯一note为SU001787 /segments/11/notes。所有记录的producer/base revision、文件bytes/hash/git_blob与P input对应，地址无重叠、均present→present替换，原normalizer无需变造字段。未作文学评读或源比对。

## 原路径与拒绝保证

源码diff/原作者AST检查复核确认只有三个既有函数的对应分支改变，其余已有函数不变；新增helper/table单独可见。原各角色读锁/输出/input/身份、source/delta base与锚点、before/after完整值检查、whole census、既有installed-after/supersession/joint规则、一次最终QA、receipt治理、安装guard/rollback不改。

旧方言未命中准确固定原件时走原条件，不靠新泛用alias逃过验证。新P helper拒绝伪造旧bool、错误作者/subject、重复键、NaN、任意top-level变化；固定六raw任一改字节拒绝。新edge mapper拒绝缺C→P manifest、错误target/source/interface、缺A child、错误C root。retained_scope不豁免旧保留/注释/完整after要求。

这三件应协同安装并重新取得真实pipeline代码pin；只装wrapper会重现治理层拒绝，不能通过monkeypatch隐藏receipt-time行为。无需改任何原签文学件。

## 测试及证据

- 原12项纯解析/合成测试独立复跑通过。
- 本review-v2/independent_tests.py七项通过，记录TEST_RESULTS.txt：准确冻结/六raw；真实有限metadata角色与edge映射；六类错边拒绝；真实wrapper/receipt subject一致且错作者拒绝；实际A nonzero61结构；准确61delta引用/操作结构；错误A路径不触发新分支。
- source/target内容读取0；真实prepare/apply/QA调用0。读六原metadata及明确选定P delta进行身份/结构核对，不扫历史/全库、不进行文学审读。

未发现本候选尚需修复的实质技术缺口。剩余真正现场字节、真实scope QA和正式接收结果不能由这些测试预授。原三卷精确范围及notes限制继续适用，PROJECT/M7无新增权限。

只写review-v2域；原件、作者候选、生产代码只读，无安装、提交、上传。结论及测试由review-v2/FROZEN.json固定。
