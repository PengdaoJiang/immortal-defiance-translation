# 普通M1源见证定位：独立窄核

核验者：`/root/m3_final_delivery_verification_sol`，GPT‑6.1 Sol / xhigh / ordinary。

结论：本增量可接入“普通M1从真实已接受M2 PROJECT定位既有三引用并委托原完整前检”的范围；本轮无必修。它不实现或批准M2/M3跨源继承，不是源安装器。尚不存在的新M2 PROJECT真实正向未核、未伪造。

## 准确代码与读域

正式raw基底`CC39B78F6223A66421A1008DBFFD1208FC2834897F1F151B0B6746B2DD5F854C`，LF `5A26EC2E61986C60452BB27ACF7388790322DA8483692FD801E5393853C6E70B`；候选LF `25EF8C4BFCAF98AB9F8ED34D89101D4155FD002EB20223488AD839C930F5A8FE`。准确patch `B84AE574A8A4F86126EC5C4C2C799F090FE9196B4E5157DDEE9EC179CAFD9541`从基底重建，逐字节相等；作者10输出逐件核同。

完整读本次REPORT、5371字节patch、三个helper、loader和7方法测试，以及必要收据验证/当前M2原件。仅两个既有M1调用点AST改变，新增三个定位/委托helper；原完整源前检、封闭issuer及M2/M3既有函数/类AST不变。没有新CLI、接受层或免检开关。原9方法、29件物化、61部件及真实12行/27输出正向按原冻结范围继承，本次未重跑。

## 实际验证

- 独立复跑本次7方法，0失败/0错误：三准确引用可解析；缺项/重复/顺序错/错critical、非法或漂移hash、额外键和逃逸路径拒绝；默认/显式委托与异常传播；当前真实无声明路径；两个调用点及其余AST保全。
- 另补5种已声明坏`source_inputs`形状（null、字符串、对象、空数组、三个null），均抛错，不能按未声明返回None。
- 另补11个有界负向分支夹具：invalid收据结果、P收据input不符、P/C同身份、A未接受、P task/subject不符、manifest stage/scope/subject不符、中文projection或screening不符，均在源引用消费前明确拒绝。
- 当前真正M2 PROJECT7404–7406三个输出由既有selected reader定点校验有效；原锁定manifest确实没有`accepted_successor.source_inputs`。直接调用默认恢复返回None，普通M1不调用源前检，不臆造源授权。显式路径仍不先发现M2定位，而直接交原完整前检。

其中默认/显式“有定位后委托”是调用routing fixture；11个绑定反例是内存parser/收据字段负向分支夹具，未改原锁定字节、未制造新P/C/A。它们不是对不存在的新PROJECT的完整签定输入或真实接受链正向证明。5种坏引用形状和三引用路径/hash检查使用实际引用数据；原件具体结果见`review-results.json`。

## 约束与保留边界

定位源是snapshot所指M2 PROJECT真实P的hash锁定输入，不是任意caller提供的布尔凭据。存在声明时须核实际链、P身份/subject、收据input、manifest的stage/scope/subject/projection/screening及三引用；当前/旧critical关系必须精确。定位完成仍交已独立核过的完整四M1链、八行/五scope、标准新旧源重算及封闭凭据，不直接签发接受。坏声明和前检错误均向上保留，未发现静默免检。

“无定位声明保持旧路径”不等于自动通过发生源变化后的M1输入，也不改变M2同源guard、M3逐项/共享组/claim/source严格性。真实新M2 PROJECT及其source_inputs签定后，须按真实字节验证默认恢复；M2/M3跨源和两目标item的后继链仍由各自准确新载荷承担，本核验不预批。未重新研究文学、重译、审M5新稿或接触其输入。

复现：本目录`review_checks.py`，只写本目录结果。未运行全QA、guard、build、assemble、Git或正式写入；未新分ID、未制作第二最终组合。报告及准确输入/输出锁冻结后停止。
