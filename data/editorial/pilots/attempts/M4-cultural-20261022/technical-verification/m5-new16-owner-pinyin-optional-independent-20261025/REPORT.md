# Owner pinyin非通用必填：独立技术窄核

执行者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol / xhigh / ordinary。2026-10-25。仅技术核验，非文学审裁。

结论：未发现必修，可接入此精确单行调整。owner的pinyin列保留，但不再是五表通用非空字段；所选拼音策略及文学责任仍由原NAME／REND／完整M3链约束。本结论不是完整候选或事务通过。

## 精确版本与实际检查

基底 raw `2799AB9A732A754378FE1B8BFDCEBF3AF1F143FADC5AAAC49FD1B645AC310EA2`；补丁 `2E9E514A7DA833BB4E4EC147114D53F33012C6438F78747016FE2267550ED8EA`；候选 LF `730EB8FC370427D63CCBC8A299A4D37DD305E349EA21413DB45F0A1C0F8377D0`。

全文读作者报告、完整补丁、检查和结果，读原五表校验、相关政策、所选NAME／REND生产分支和M3原调用契约。作者23输入／5输出hash及字节数核同。独立从原文第1805行精确重放patch；将候选唯一元组元素逆还原后，**整份模块AST**（含schema、常量、其余函数／调用者）与基底完全相同。

独立复跑作者19项全部通过。真实P `8DA42A88…752113` 的ENT-1564、TERM-1996—2002八个owner的空pinyin与候选行逐字段一致，当前NAME投影确为空数组。真实7691／7692／7693三方输出／身份／subject链用现有selected validator核通。源只用7单元295段构造小五表fixture：原校验恰报8个pinyin错误，候选8 owners零错；其它通用必填、pinyin列schema、既有非空音写行及原所选拼音分支保留。

另22项独立检查全部通过，详见 `independent-results.json`：

- entity与term各自的重复／坏ID、非法category／status、未知首见单元和不实中文源锚仍拒绝。
- alias、term-variant、relation三种错误外键仍拒绝；这些只是私域负例，不分配生产ID或宣称文学关系。每轮恢复后准确八行仍通过。
- 直接执行原生产分支：空白字符pinyin_form、NAME／REND策略冲突、0或2个approved NAME均拒绝；恢复后实际已选拼音正例通过。没有用未选候选证明许可，也没有发明owner到NAME的新跨层门禁。
- 精确patch与整模块AST边界检查通过；无其它源码／schema／P/C/A字节修改。本次复跑一次完成，无测试或候选修正。作者先前两次harness布局错误按其冻结报告保留，不冒作生产故障。

## 合同判断与限制

五表函数不持NAME／REND所选策略或文学接受链，不能在这里猜读音／补齐空值。原政策未要求每个owner无条件携带音写；原approved NAME仍须合法recommended_strategy，选pinyin仍须非空pinyin_form，approved rendering仍须策略与英文一致。完整M3调用者仍先校五表，再校命名内容、来源、subject、三方与canonical promotion，本补丁不跳过这些步骤。八个owner已签空值不应被机械填音后改变subject；也不能从本补丁推出任何未审空值的文学许可。

真实失败记录 `3758F52FE92C4CF410B4EAAA63FF53F5D3E213D46F557979BB2CEF61F4D478AF` 保持原样，其记录内21 before/after相同。本轮另核7直接正式保护输入前后hash相同，P／C／A字节未变；不冒称再次全面核了21现值或实际事务成功。

没有whole-source／M1前检、fullQA、guard、assemble／capture、formal或Git操作，没有助手。只核实际8行、小源域及有限原分支，不重裁文学。全部临时fixture在本私域创建并清理，未写作者冻结目录。独立读域30件见 `input-locks.json`。

复算：`[historical staging]/nlp-py313/Scripts/python.exe -B build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/m5-new16-owner-pinyin-optional-independent-20261025/checks.py`。根仍是唯一正式接入与标准重试者；冻结后安全停止。
