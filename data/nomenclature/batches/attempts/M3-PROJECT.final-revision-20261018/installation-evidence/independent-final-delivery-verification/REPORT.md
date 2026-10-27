# use-association-v1 独立交付核验

结论：在本件明示的“顶层直接对象关联＋既有精确 routing＋106 个 culture 当前 head 字段投影”范围内，逐记录传递与字段比较无未声明差异。另有一条原数据明确声明的跨包 dependency：内容完整保留，但 v1 没有单列该依赖边，也未将该记录投到依赖目标包索引。这个区别不能被“所有跨包接口已闭合”覆盖。

本通道真实 canonical task ID：`/root/m3_final_delivery_verification_sol`。这是新独立交付核验，不冒用旧通道身份，不是文学 C/A、不选择译名、不分配正式 ID、不签接受层。只写本目录。M1/M2 已通过且不变；M3 未通过；M4/TP5、试译和全译未授权。

## 锁定输入与继承

- 本件 `use-association-v1/output-locks.json`：`01A6208DD84735C46101449A80F73C9BA1AA711B13BC9398C87F7349EEB97312`。完整 QA、实际关联脚本及其消费的声明锁均核读／复核；核验脚本不导入或运行出口脚本。
- FS01 原始聚合载荷：66,945,631 字节，`8983FFBD486381D039395C8778A690D4276BB86494D91D46A7830C0556AB3C27`。本件 raw 与 FS01、v2 的该件字节完全相同；raw routing 与 unrouted wrappers 也与 v2 字节完全相同。
- culture 106 精确投影差分：`24E1ED2266803B68FB8B0F0909FB3B41D42BEB19F55C435D358B2BE963DBD96F`；补充 bundle：`42C514F24727BC03A9D9E617C2E00982A1970B047369157ED3F98FDDA40FDEFE`。已读补充 P 全文、26 项精确选择／完整适用条件和生成投影的实际脚本；不代 P 判断这些选择。
- 继承旧通道 FS01 报告 `96D8ADDADE24560C862C043CC2E959825761A6D5CF62BB4C72E0F56186F5F531` 与其输出锁 `93189364BD11B2969EA16FAE282226A1811B691D3EB388BF80C2092619CE9D65`。旧 6,459 raw 保全、2,012 结构化 item 链接、4,447 包级／共享／排除等处分及 175 NIE、270 NAME、FN02、21 ENPR 核验仅按该报告边界继承，未重开文学判断。

## 本次实际核验

43,723 条聚合源记录逐条与 source-association index 对齐；完整 source tuple（route、精确源路径、源文件 SHA、原记录号）及其 source-key hash 唯一，未丢记录或按英文命中重建对象。37,264 条直接关联记录的完整 payload 与 28 个源文件的准确原记录逐条相同，源文件哈希一致。37,088 条在原结构中有对应的字面 NOM 值／键；一条组织总载体由已存在的一对一 local key 对象映射精确支持；175 条 NIE 记录保留原关联，并以完整 after-consumer record 和原结构化候选 ID 精确连接复核：after-consumer 主对象为 1389 的 98 条、1390 的 77 条，不以英文或中文 surface 猜 ID。39,019 个 associated-item／REND 位置均有正确对象归属，平行数组长度与类型正确；直接 REND 也属于其准确 item。

6,459 条既有 routing 与 raw wrapper 完整关联一致，原 disposition、binding evidence、cross-package item IDs 和 after-consumer 引用在新索引内逐字段相同。4,447 条无 item 链接记录未被改称“无用法”；本次没有重新穷查这些排除／边界判断。19 个包索引（18 个 active 包加 shared）的记录、顺序与完整索引内容逐条一致；47 条 shared 记录原路保留，不发明对象链接。所有链接 ID 都在准确的 3,355 active membership 中，存在的 payload.package 与实际去向相符。

106 个差分均以原始行 hash、精确 route／record number、精确 before 和 JSON pointer 连接，实装在 current 载荷的 53 条 EN03 记录中，涉及 26 个对象。`selected_english_main` 归属准确 item；`associated_english_mains` 的对应数组位置归属准确关联 item；after 与 P 明确选择及 v2 当前选择相同。全部 current 与“仅实施这 106 个字段”的独立重建结果一致，无其他字段变化；关联数组仍为数组，不是错误 JSON 数组字符串。43,723 条历史 payload、锚、条件和 P/C/A 证词完整不改。四个被移出英语 head 的中文说明，已在 v2 selection.conditional_limit 与所选 REND.notes 保持原值并逐字追加 P 的完整 retained_condition；不是只删尾注。本件只物化当前 head 投影，不声称改写历史用法内容或完成将来最终文学载荷。

## 明确 dependency 的精确接口

对本件全部 43,723 条原记录，只机械扫描键名完全等于 `cross_package_dependencies` 的结构：共 2,000 处，1,999 个空数组，一处非空数组。唯一边已写入 `dependency-edges.jsonl`：

- 聚合行 37337；源 tuple 为 `EN04`、`build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-04/build/candidate-delivery/candidate/effective-use-after/0078/effective-uses.jsonl`、`4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA`、record 325。
- source-key SHA：`8EBE8B5BB282F764C8DF235233D26A9D8DD6570F542033F735D333BEAFA6EAEE`；精确 pointer：`/payload/cross_package_dependencies/0`；dependency target：`NOM-002005`，目标包 `titles`。
- 本记录直接对象仍是 `NOM-000356`，owner 包仍是 `0078`；“司马掌门”的 `Sect Master` 分支及其依赖称号自身 M3 方案／复核的条件完整保在 raw/current。v1 当前 index 仅列直接对象与 `0078`，没有单列 dependency edge；titles 包索引也没有本记录。依赖不是目标 item 的直接命名使用，更不是 owner 更换。后继可显式保这条依赖边，但不得把它混入 direct item 使用计数或改 raw。

## 未核边界与复现

43723 是聚合源记录／source tuple 数，不是 unique 原文 use；1373 是有结构关联的 item 数，不等于 3355 成员的全量文学用法已闭合。未重读全书或重做全部旧 P/C/A、NAME／ENPR 判断；未扩大为第二轮全池否定审查。culture final-candidate-check 锁 `C66457B858766C699A7A9F31366FA0B8D931226B557B2165BE97F855195EE0C8`、species 对应锁 `696DF73C15CCDE6D8B1327525AFD0B875B9BD2005F393EB5B1EE7CC5AD38B120` 未被 v1 消费，也未由本报告预先认证。九完整分号句、671、669、248／41、209 owner、14 strategy、9 旧 REND 后继边界及 3125 等后继改动，应收到实际冻结后继再做准确差分核验，不将它们误诊为本件已承诺而遗漏。285／208 是各组 owner 差异数量，不是 NOM 编号。

复现：运行本目录 `verify_delivery.py`。`mechanical-checks.json` 为重算结果，`input-locks.json` 列实际消费文件，`dependency-edges.jsonl` 保上述准确边，`output-locks.json` 锁本通道产物。锁后重跑只验证相同字节，不替换冻结结果。本报告的机械通过不构成 M3 文学 accepted。
