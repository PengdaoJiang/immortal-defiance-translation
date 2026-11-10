# 轻量角色契约独立技术复核

结论：当前精确候选暂不原样应用，只需修一个超限分流次序，再做受影响增量复核。其余已查字段与当前接收器吻合；不要求扩大工具、复验旧冻件或重跑作者全套。

## 唯一需修问题

候选check_role_draft.py第106–108行先执行rows(outputs)，后判断len>3。独立合成：合法身份/status的根有四项outputs，其中一项bytes为true，实际仅读根771B，但返回applicable:true、issues:["identity row types"]，CLI会是exit 1。要求的超限结果应为applicable:false、exit 2，不对该范围作局部pass或拒绝处置。普通四项列表则已正确仅读根769B并not_applicable。

最小修法：先确认outputs是list，随即按原始列表长度>3返回NotApplicable，再调用rows。无需改接收器、添加规则或改旧原件。补一条“超限且含损坏row仍只读根并not_applicable”的回归足够。本报告不修改候选。

## 静态契约对应

已读AGENTS、optimized-translation和combined-adjudication。当前combined_adjudication.py为61502B，SHA256 90e46073f6108b5926245fe8a03cca72b81b5713c624423a260df9376c6dc157，复核前后相同。

- P：producer_task_id/task_id、outputs、input-locks、changes、path/pointer、target_segment_id及source_paragraph_ids与_role/_id及第615–722行吻合。整notes的replace是既有typed操作，不设内容或片段限制；新值string及presence/实际before由现有接收流程核实。
- C：counter_reviewer_task_id/task_id及producer_task_id与_counter_lock_id相容；input_freeze_ref准确等于manifest.producer_output_lock，producer_children可由现有collect_rows选取，不引入递归依赖。
- A：format、两种最终status、作者字段、candidate.components与canonical direct_P_C_inputs对应prepare_combined_adjudication。零改retained_scope沿用原契约。普通工具允许未完成status、非零待办及false作者声明，明确不等于可冻结或接收。
- title保持_title_delta既有title-change.json、title_change_file及["/changes/0"]；四个必要P子件应走不适用分流，不能删证据或新造title规范。
- 结构参考仅V09 read/counter-1163-1178及V07 adjudication-724-739的根/输入清单。未递归打开其依赖、未打开正式translation/en正文或源文件、未改签旧件。未将这些历史件送入新检查器作回溯门槛。

## 实际验证与边界

运行probe.py：14个独立微型合成断言完成，未运行作者27项测试、项目reader、prepare、QA、native、cold或Git命令。仅import候选单文件，Python启动均使用-B及独有/tmp pycache_prefix。Path.open独立包装核查实际打开路径/读取字节，禁止写模式；前后比较合成输入原字节。候选静态所有artifact内容打开均使用该入口。

覆盖P整notes替换、C不存在的外部依赖、A未完成且false声明并带巨大外部指针、错误派工ID、别名、坏指针、bool计数/bytes、路径穿越、外部子件、symlink、普通超限及损坏row超限、缩至2048B的读取边界。

本次最多4件/2801B；P为4件1311B，C为3件1480B。单次真实CLI退出0，函数0.000716853s，进程墙钟0.132688927s。所有结果保留acceptance_checked:false及author_statements_verified:false。A的/changes/999999999可合法通过本地形状检查，证明外部成员关系/指针范围仍未核实，不是接收pass。

作者3543B及0.148944s是其记录的具体合成/单次CLI数字，本复核未重复该测试集或认证其完整执行。独立结果与其有界轻量行为相符，不是全平台性能承诺。

默认每件上限1MiB，实际最多四件：成功读取理论最多4194304B；第四件超限时最多4194305B后停止。3543B不是通用上限。超限测试仅缩小同一LIMIT，未生成完整1MiB载荷。read_files/read_bytes不含解释器/标准库/脚本读入、文件系统metadata检查或stdout；未做OS级syscall trace或并发TOCTOU防护测试。

未测：真实文学端到端接收，真实作者身份/实读，当前Git/源/目标字节，source/base anchors，selected row成员关系和外部pointer范围。局部类型通过也不保证op/presence语义或文学质量。既有接收器及一次适用scoped QA仍负责其原职责；不得以本检查器替代或重复它们。

## 精确身份和新增成本

候选五件共46818B，复核前后SHA相同：
- README.md 4711B 76b3f604109bd48790f6da965eb0d6c213f9375ecc36742b904642b5f2ce38e7
- workflow.patch 6103B f004e054f145ca392fa8d64d53a36fb7224d39372612fd8d64fe60713ee68d66
- result.json 6322B 7820d4b6d684bfda0ddac2274af3e54f81fd9533198dfcd573982f0d286a42fd
- scripts/optimized_translation/check_role_draft.py 15027B cccccb07d01e609690be31d0e5b193e39663c47193aaeb5072527f02bd77c658
- scripts/optimized_translation/test_role_draft.py 14655B e19aadb5f7f3115d0ceefd11aefff420bcbb49865cfd967a4f90eb3e5bb71184

源码+测试29682B，patch实际文档净增5671B，拟运行库净增35353B准确。patch --dry-run -p1成功，没有应用。候选README/result不必放运行路径。工具无持久输出文件或缓存接口，每次调用新增持久存证0B；stdout若由调用者另存需另计，不能每次累存全文副本。

本次独立存证只有本报告、probe.py与result.json三件；合成输入已随TemporaryDirectory清理，无完整链镜像。probe.py为7863B，SHA256 d99abf73c08281b66943e53a723ce504e41b741501c6138d841e4d9c9c6ec6f6；result.json为4097B，SHA256 432472971639132b6797c009f6dbd7884c440bd37db26be72dd86fc3155e6f1e。三件最终总量与报告身份随交付消息给出，均未进入正式库、候选或Git。
