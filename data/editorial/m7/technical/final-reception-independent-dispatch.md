# M7 本地事务与六项检查：独立技术审查

当前唯一正式写手是 01a0b8cd-4168-7bb2-a7fd-afa33b150d85，用户在原协调会话实际消息 01a1d7b7-c152-7a23-829a-a8206483cc95 恢复本机 M7 至本地母版即停。本件只审 data/editorial/m7/technical/final-reception/ 的有界技术，不替文学 P/C/A、正式写手或导出器的协调端。不得提交、正式写入、改任何别人的文件、发到外部、派生或互投。

M6 已接受；只继承其原13卷及META与冻结树，当前真实 M7 终裁仅改 SU920-T33 和 1761-T49 两个完整 en 值。旧卷裁不重签。已锁文学依据：data/editorial/m7/literary/{producer/output-locks.json,counter/job-01/output-locks.json,adjudication/output-locks.json}，sha 依次 0FC511C5C1083B0E879B6FA499CAF154B459D4EB3D486539C442C87069479A45、78C102B70227CBBC2CA716FC5A3A321F498479DBB8A52F923E5AC9139DC36B2D、DE772B0A9B5EC14667BC4C75BFFBE6B0769379FA7431294CFF27B17FE36B4658，真实三收据候选 data/editorial/m7/literary/reception/receipt-candidate.tsv（1874B 0F53051FB0EBB4EC9E865ECB5C072351A2253173B4EC77C6508AF2623A2FED07）。真实 M7 最终QA/MASTER/全书选注尚未就绪；不要试跑正式接收或全库历史准入。

请作为独立技术 reviewer，核 check_current.py、probe_successor.py、真实现有事务及正式 registry/治理协议、随后同目录具体写手文件。必要时给严格限域的临时/内存负测。先确认证据约束和回滚基础；若具体 writer 阶段尚未落盘，则先提交此时的有界结论，明确“writer 未审不放行”；可以随后由主任务派你复核真正冻结版本。**最优先是两改+三真实收据的atomic事务能否供根执行。** 是否绑定实际 HEAD/不可变登记旧字节、确切唯一输出路径及目标before、排除冒领/自审/重复ID、实读实际P/C/A、M6证据不改、漂移/安装失败可恢复，保持术语/段注/非目标字段是关键。并核 reader selection partial/漏项怎处置、两个不同控制的 subject/三角色、无现成MASTER偷用、证据冻结绑定实存的最终输出和真正六项复建检查。不要为强行进度降低判定，不要求文学重开或新增管理框架。未验证和实际审/实际跑严格分开；有具体 defect 或有效小修建议直接标行和条件。

只可写本 job 内 review.md、实测脚本若必要、output-locks.json，不写技术实现。全部证据使用项目相对路径和准确文件 SHA256；最终列审核文件各 SHA、本人真实 thread.started id、实测结果、哪些具体阶段可／不可使用。以 apply_patch 编辑，冻结后报告。
