已完成并冻结本job的0078/0079/0080投影候选。当前M2入口核验通过；候选绑定B571及中文投影 `F0CA8E51…ACC434C`。

标准M2/M3 item subject、三包manifest与batch subject均复核通过；行差分与正式表before、候选表after逐行一致。24个输出哈希、源版本锁和输入锁均通过核对。

| 包 | 对象 | 精确绑定的selected REND | 待确认投影 |
|---|---:|---:|---|
| 0078 | 18 | 18 | 5条ENPR英文词头含中文；4处既有标题引用仍保留未决 |
| 0079 | 94 | 9 | 85条缺精确RENＤ行、5个来源ID缺正式来源行；383P77未决 |
| 0080 | 280 | 279 | NOM-001452缺精确RENＤ行；1594P35及吕子浩跨包接口保持未决 |

另有199条空owner记录保留，未补造身份或owner。详见[投影报告](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/projection.md)、[缺口清单](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/projection-gaps.json)、[源版本影响](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/source-version-impact.json)、[标准函数核验](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/standard-function-checks.json)和[交接锁](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/handoff-locks.json)。每包的`producer-candidate.json`与`row-diff.jsonl`分别位于[0078](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/packages/0078)、[0079](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/packages/0079)和[0080](./build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/packages/0080)。

这些仍是待真正P确认的候选，不含P/C/A签收或正式接受；未运行全3318对象的M3正式QA。