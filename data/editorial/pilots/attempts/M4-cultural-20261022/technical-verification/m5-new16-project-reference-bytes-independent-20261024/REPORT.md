# PROJECT 可选bytes引用：独立技术窄核

执行者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol / xhigh / ordinary，2026-10-24。仅技术核验，非文学裁定。

结论：未发现必修，可接入该精确两字段兼容；不是M2事务成功或完整QA。没有合入仍私有的新M3包补丁，正式脚本及接受状态未动。

## 版本与实际复现

基底 raw `86F0FDA4EF273B89346283294B95C06654C4433EAC7BD89A208ABE06CB143AFF`；补丁 `685393F95949B7E1457F86BD33C97759355D07C2BA339102DA58C8C77742E202`；候选 LF `C8944675FC1E33B9A654409DDF87F167B39FB417BCB848684F18243DCE4E4858`。

全文读作者报告、完整补丁、检查和结果，读原通用reader、NAME消费者及签定／源端点／reuse相关调用合同。96输入／5输出的hash和字节数核同，内存重建候选与冻结patch／LF同值。独立复跑26项，全过：原实际新P输入接口确实报两键错误；23535与5809 bytes两引用都准确，旧7631无bytes两引用仍通。真实7681—83与四份M1共15 selected outputs有效；新候选标准投影重算subject与P一致；24前态、10标准payload＋1screening、同源历史到7631及100个watched引用重核通过。

这里的实际新链与payload来自已冻结候选，不是制造的未来accepted fixture，也未写为正式captured snapshot。reader仍以抛异常哨兵停止在原source后验：只证明参数和派发，没有返回假proof或bindings。

另21项独立检查全部通过，详见 `independent-results.json`：

- null／list引用、缺path／hash、非字符串path、未知size别名、0或巨大但不等于实际长度的计数均拒绝。
- 两字段带／不带正确bytes归一化后均等于原path/hash，并出现在真实watched中；同长度但内容变化的二次读取由helper再次hash拒绝，归一化后后续漂移仍由原通用reader拒绝。临时读入故障全恢复，未改文件。
- 真调NAME消费者：仅将真实候选governed payload作为内存只读snapshot视图，保留准确正式路径和真实P/C/A检查，返回表与其已签candidate NAME逐行相等。两引用的未知键／坏bytes不再被忽略；错P作者或subject仍由原保护拒绝。此调用不是English-permission guard或正式snapshot安装。
- 旧7631完整 `_m2_signed_successor_inputs` 原／候选返回的24／10 payload逐字节相同，不只比较两引用字符串。
- AST精确计13个适配点／7原函数。将适配表达式逆还原后，六个原函数AST完全等于基底；NAME除两赋值表达式外逐statement相同。通用reader、其余全部原函数／class、真正source/M1/metadata后验、guard／proof／退出重核、assembler未改。

## 接入边界与保全

新增适配器只在已签PROJECT `input_manifest`、`candidate_output_locks` 的13个既有调用点使用。键集只容两键或加bytes；bytes必须实际 `int`（不含bool）、非负且长度／hash双核。它不替普通source ref宽容多键，不自动批准外源结论、身份、subject、NAME、源迁移或任何English结果。归一化后的hash仍绑定同一文件字节；P输出及原引用本身仍由真实收据／watched锁定。

实际失败记录 `F0B77FA795CB0A0D7AB1ACEFBEF885B7B56CBADB09471D7BF6B9CAF6C3ABEC16` 保持原样，记录内24 before/after同值；本轮仅另核7直接保护文件前后同hash，不冒称又完整重核了24现值。原21项及旧收据报错可能为级联，未据此新判文学欠账或保证后续全消失。

完整source/M1/metadata前检、fullQA／guard／assemble／capture均0次；无formal、Git、助手或文学写入。准确独立读域103件见 `input-locks.json`。根仍须沿原标准事务执行实际后验／安装；本报告不替代它。

复算：`[historical staging]/nlp-py313/Scripts/python.exe -B build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-new16-project-reference-bytes-independent-20261024/checks.py`。本轮一次完成，无测试或候选修正；冻结后安全停止。
