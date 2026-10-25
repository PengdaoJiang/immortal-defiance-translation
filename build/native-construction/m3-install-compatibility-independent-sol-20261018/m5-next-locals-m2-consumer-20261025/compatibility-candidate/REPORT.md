# 三处消费者兼容：私域最小候选

`/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol / xhigh / ordinary。完整读原作者澄清 `84C665F76A4C455AF5D43E55075F81AB9B7F63A7BE025968A239E99D23F387D1`；其锁为21输入/2输出，98FDD9…、91B96B…，不是3输出。继承上层已冻三类诊断，不改旧P/C/A、11候选、subject、附件、token或NAME状态，不再重复研究。

## 准确候选

- 正式 raw base：`45570D78B3BCAFADBC0532CFB8F4D1B0A795745710EFA99C34D98F60B56E24B4`。
- base LF：`22BDEA7229F552C79F3CC19873B31C92B8B7AC55DFE2A1DC516800AA1EA0EBD5`。
- candidate LF：`7D428028D3646EAED441D9566F56A4451E0BDA86B0D45609607203F304FC5254`。
- patch：`DA5350A5D292E82BB4DAB17E282004EADFA31BAE359A0811918F5AC8239B1714`，57增/2删，与 `edits.diff()` 精确同。

只在 `_validate_m2_external_inherited_chain` 内改三块，无新顶层函数/参数/字段/状态/CLI/缓存；全模块其余AST相同。不覆盖另一条线的 governance/测试。当前实际测试依赖 `scripts/pipeline_governance.py` 是根已声明的 `02E9D7FDF5AE60B1FB090219F3CA8939879BD50AEEE991210E9DAC3B18F3E853` 后继；上层原89输入锁中的旧governance保为形成时前态，**不冒当前89零漂移**。上层7份冻输出本身全未改。

## 三块边界

1. **AP附件可达性**：保所有旧attachment结构、hash、evidence、父件存在及父文本直接锁hash的校验。额外仅在已验P/C后代的JSON原producer输出锁里查 `outputs` 的唯一**精确path+hash**记录，且输出锁实际producer identity必须等于真实旧P；才把同一已声明A附件视为亦有真实P/C锁路径。无文件搜索、无泛化A scope、无任意hash匹配、无扫描外证树。当前C→5101539→EBDF严格成立，未动作者所填A→EBDF。
2. **CJK字面导航**：只有 `original_member_token` 含CJK时做精确连续字面包含；没有繁简转换、规范化、模糊前缀补全或referent判断。ASCII/旧键仍用原边界。scope path、行段hash、实际添加映射、来源/claim投影与真实当前PROJECT C/A record绑定原样。不得把此字面导航解释为词界/同一性批准，更不把TP022或E27冒称名称。
3. **NAME旧关系导航**：原reviewed/approved必需集合不减；额外声明必须是同item现有proposed ID、排序唯一、不能漏原必需成员。只对此窄分支，从**真实当前正式**snapshot/registry选其三份实际PROJECT输出，再调用现成 `_m2_external_name_witness`。准确旧见证中必须有相同NAME、未superseded，且除M3-owned的pinyin/strategy/status三格以外，所有列（含item/结构/限制/notes及review责任号）全值相同。没有把任意proposed升级，无恢复已关闭旧registry，亦不复签原NAME。当前preflight用20F/0CE，不用候选84E中已superseded旧7684—86。

NAME验证始终在当次读域完成、失败闭合；没有public skip、缓存或布尔替代。当前签定记录、M3的stage-owned splice及所有来源资格/身份/subject逻辑不改。未来实装后的普通读域会指向真实新formal snapshot/chain；本件未执行该未来安装，必须保留标准写后验证，不能以此小测冒写后已通过。

## 真实测试与局限

最终私域 `python -X utf8 -B .../compatibility-candidate/checks.py`，2026-10-25 13:18:42—13:19:11 UTC，exit0，**43条检查/0最终失败**：

- 八个真实inherited-chain组均返回准确成员、零错；003416无chain，不假调也不伪称已验证该组完整M2。
- AP A-only可达性、错作者、声明附件/行hash漂移拒绝；实际新fallback AST对正确输出记录通过，错producer/path/hash、重复path和不可达manifest拒绝。后者是隔离形状反例，不是捏造一套获接受的P/C/A。
- 寂灭精确字面/原scope通过；错字、错行/hash、外scope拒绝。ASCII E27/E270边界仍拒前缀，繁简不同字面不做等价化。
- **明确的能力边界**：短CJK序列“寂灭”在原行确实也被包含，纯helper字面导航可能通过，不能据此推出它是“寂灭界”的相同对象。测试把这种改token的未签group重新算投影后，原未改PROJECT record guard的实际AST分支对当前真实C、A的旧record hash均拒；未改group则两者通过。仅此精确record分支隔离测试，不冒整个PROJECT validator成功。若一个新的真实C/A将来批准另一词界，程序也不替文学重判。没有任何“匹配字串=接受”分支。
- NAME中文notes、item、review责任号、superseded状态漂移，重复成员，新proposed NAME无旧签定见证，及见证失败均拒。5次实际选择都是当前正式registry中的旧7684—86三个输出，各自valid且覆盖恰3；测试只观察真实返回，不替换为伪造valid。唯一哨兵是故意令见证失败，证明拒绝而不是宣正向。
- 正式24文件+代码前后同hash，上层原7冻输出全不变。没有修改任何当前候选表/文学责任。

保留真实调试失败：`failed-checks.json` 是首稿新增变量 `ids` 遮蔽原member input IDs，199因此出现未覆盖输入；已用独立 `current_project_ids` 修复，不是生产或文学缺件。`failed-checks-131733065826.json` 是随后所有目标用例通过后，测试记录Windows反斜杠与POSIX字符串比较失败；修为as_posix，未改生产reader。最终上述43条是修后真实重跑，不隐去早期失败。

## 未做与交接

未调用完整validate_nomenclature、全M2/M3/源M1 guard、QA、build、assembler、capture或Git；未写正式代码/表/控制/收据。未声称完整阶段通过、全部错误已消失或真实安装节省时间。只交此精确增量给不同真实Sol窄核，独立通过后由根唯一安装并真实重试既有标准事务。原诊断、作者澄清、旧失败和所有原锁稿保留。
