# M4 路线技术兼容小补丁：独立核验

核验者：`/root/m3_final_delivery_verification_sol`，GPT‑6.1 Sol／xhigh，2026-10-18。

结果：该准确小补丁的独立技术核验通过。实际 M0 兼容已返回 valid=true；不代表完整命名 QA、标准装配、最终构建或总 M4 接受已经完成。

## 准确变更与授权边界

已读完整代码差分、三项新增测试及当前 AGENTS 原文。改前 `m2_recovery_successor.py` SHA256 `492507A2793DD322DAE475E8350B421056D253AD902A5910B4DC1DE73DB66CEB`；改后 `DAADAEB2CDAFE0FE6A3112D713F6C8B1BA43FB26827C2D18251D996314B8B780`。差分只在 `_legacy_live_target_matches`（含其说明）；移除此函数后，整模块 AST 完全相同。

新增分支只接受：由准确旧审稿生成的 dispatch 全字节 SHA `94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1`，对应当前用户授权 M4／TP5、M4 后停止的完整 AGENTS SHA `F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A`。不是任意非空／前缀／路由文本许可；其他路径不进入此新增分支，旧精确路径保持原行为。授权人类消息定位由主任务直接核实；本助手未另行访问或投递任何 chat。

未修改旧锁、技术证据、收据、snapshot 或命名表。M2 真 guard、同调用 reuse 的 seal／scope／依赖约束及 M3/M4 接受代码未变，不引入跨调用 proof。

## 独立实际检查

13 项内存局部检查全部通过：4 项为旧审稿、旧 operational、旧 dispatch、准确当前 M4 的正例；9 项负例覆盖错误主任务 ID、放开既有英译、削弱异人链、错误 TP5 阶段、BOM／换行字节漂移、错误路径、前件漂移及缺少原锚。与改前 matcher 对照，只有准确当前 M4 这个原拒绝点改变。

现行 `m0_external_route_compatibility` 经真实官方登记与现行 foundation 审计实际返回 valid=true，binding 为 `exact-seven-reviewed-legacy-asset-transition-and-three-M3-list-deletions`；`new_literary_acceptance`、`m1_re_signed`、`receipt_input_rewritten` 均 false。没有替换验证器或伪造成功返回。

主任务保存的补丁前完整实际命名报告有6条错误，与其入口诊断逐条相同，确为许可 false 后隐藏英文／M3 dossier 造成；该失败原件保留。本次未重算完整命名报告，未把旧成功报告当作本轮新实算。

## 完整测试模块的准确限制

已核主任务两份完整日志：改后18项中新增3项通过，旧15项为9 fail／2 errors；改前原模块的旧15项同为9 fail／2 errors，11个失败条目标识完全相同，均保留原恢复时点 registry 边界错误。不能报告“完整模块通过”。本助手没有重复执行该模块，也未改历史测试期望、正式 registry 或扩大修复范围。独立13项局部结果不替代这个限制。

官方仍3563行、valid、errors=[]，SHA `23283E984E3E74F6D0773BF7E8C2C5E264D84FDCB17D54240FAEBA8D8A82D9FF`；除明确补丁文件外，上份诊断的其他输入均无变化，两份此前冻结报告及全部输出仍原字节。本助手仅写本次 build 核验产物，未做文学重审或正式写入。

完整 diff、13项逐例结果、实际 M0 返回、两份测试失败列表及6条实际错误的准确源锁见 `m4-route-patch-verification.json`。技术结果交回主任务后，由其执行实际标准登记／构建；本次核验到此停止。
