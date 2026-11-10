# V07旧字段只读兼容独立技术审阅

审阅者：`/root/continue_m6_reading/review_v07_anchor_format`。

结论：**通过本次有界reader兼容；未发现接收阻塞。** 这不是文学裁定、正式prepare、QA或install通过声明。唯一正式写入者仍为父任务。

审阅时R的HEAD为`5302ee70f92ea1d6197f595a1829610ad6d69d66`。原reader SHA256仍为`d79ef45600a4ce75aa57fd5d70ced6326b656c5a99792c87e27770ff67869001`。审阅对象为候选reader SHA256 **`2fd7424df0eb0eb66e8165cb8cf4a2e9ea8cc4f56203c533a9a7b758ae19369a`**。

## 已确认的安全边界

1. **unit旧义不是独立通行证。** `source_anchor_verified`只在单一、精确字段集合的`source_anchors`成功匹配实际段ID、整数source_line、段critical hash、patch_ids，以及当前target的base_file字节数/hash后成立。组入口还要求完整source/base字段和至少一个revision拼写；每个出现的`base_git_revision`、`base_commit`均须是完整commit且等于该delta root revision。仅随后才允许旧`source_critical_sha256`等于当前target的unit hash。target unit hash已先与认证source-unit核对。缺失anchor、错段锚、伪unit字段或矛盾别名不能互相补救。
2. **段意义没有被unit字段替代。** 原有段hash语义继续接受；实际中文文本来自固定认证source index的scoped reader，并校验critical文本hash。显式zh_critical和nested source文本/行/段hash/patch仍逐项核对。规范化返回值始终保留实际段hash，未改、重签或另造规范化P原件。
3. **当前target与文本身份仍严格。** 新检查的base_git_blob必须等于当前快照该path的Git blob；target_segment_ids必须准确为当前单一target。before_sha256、after_sha256与各自utf8别名分别核对实际UTF-8字符串，任何并存错误值都会拒绝。哈希即使配合篡改的before更新，底层操作仍要求before与当前en严格类型、内容相等。
4. **责任与接受边界未变。** 最小diff未改P/C/A身份、冻结输出、selected直接输入、独立三角色、A作者完整链确认、零pending/hold要求、全部accepted pointers、重叠检查、来源认证或HEAD稳定性检查。最终A仍须由父任务选择，reader没有新增文学批准，也没有读取旧Git对象来救济不一致的当前基底。
5. **组外边界需准确表述。** 孤立的base_commit不触发既有V04完整组，也不启用unit旧义或进入该组的provenance。本结论不声称任意非组历史格式的base_commit都获独立语义校验。完整组中的两个revision别名均逐项严格核对；本次44条全部属于该完整组。该边界不放宽本次兼容，不要求给无关旧标准格式新增一套门禁。

## 真实锁件事实与选链

交接口述“新1标准”已由父任务明确撤回，以实际原件为准：**43＋1共44条全部使用unit意义的source_critical_sha256、base_commit和before/after_sha256；段hash另在完整source_anchors。** SU663P42新1也如此，不是段hash标准拼写。该事实不构成文学返修，原锁件不改。

复用真实reader证据快照`e4ed578d0308f727caefa87b148e228bb21b1a7c`，其A原件SHA256为`eeb5d70c8972d8368854c297291cb960c55e139fde77e2c05c5a9f6a2d7cc037`，A路径为`data/editorial/m6/v07/adjudication-660-675-continuation-20261110/output-locks.json`。

- 选定原43 delta SHA256：`2e03b50b8254d4713750bdc53446b7c58c995ccd0773ba01476484f58bbc9a38`。
- 选定新1 delta SHA256：`c4fae95823e206bdf8d77dd6212f9464628c9ce309f4d9852408ad064064b4db`。
- 两component的真实P均为`/root/continue_m6_reading/produce_v07_660_675`，真实C均为`/root/continue_m6_reading/review_v07_660_675`，实际final A为`/root/continue_m6_reading/adjudicate_v07_660_675`；每component三者不同。
- 通过Git只读读取，独立核验A、A输出、P/C根及其输出、两个delta、target与interface等37个唯一条目的bytes/hash及适用blob身份，并确认它们在审阅HEAD仍与实测快照相同。确认A准确选取43＋1的全部指针，不替换实际链，不新增文学判断。
- 真实全入口候选reader证据SHA256为`a68072166c69af618631aae11065b397ac482cde416c140d442401f4545e53f4`。其已测范围是16 unit、940段、44个原P after、896保留、15个实际变更target，所有非en字段不变。审阅读过harness，未见绕开候选reader或伪造source admission的替代路径。未重复该同态实测。

## 测试证据与可恢复性

- 候选SHA256SUMS列出的20项文件均逐项通过。`evidence/unit-tests.stderr` SHA256为`2a1432046bb73fa69c935f50b1e960a70ac566718e40b279376f7d922baa8891`，含111个成功test方法，其中新增23个窄回归；subtests另含各拒绝分支。与reproduction.stderr除运行耗时外逐字相同，不将它们相加冒称222项，也未无谓重跑111项。
- 读过111项覆盖的新增/既有测试与调用范围，包含完整组、unit/段语义、各别名冲突、认证source、V03/V04、retention与既有single协议。新增测试复用repo内已有Fixture，candidate和永久测试均无H绝对路径或临时目录依赖。
- `reader-compat.patch` SHA256为`8dd19987ab1383e13205bd84db934600149094b1bdb7d432d2c4baa23059db71`，与原reader到候选的最小diff逐字相同。
- `candidate-with-tests.patch` SHA256为`3a7abb2a0198e6443708ac93a9d544c3722a96cd83737eece86e85d07e5aa7e3`。只含reader和永久新测试两项；从R基底在内存应用两个patch member，分别精确恢复候选reader和测试SHA256`723c1a738c3d233516188420581dc7697619b4843d89162ed4724ccd5d5f7668`。`git apply --check`成功，未实际应用。父任务把这两项纳入repo后，无需H支持程序便可运行永久窄回归。
- 初次113项调用的原始失败仍存在：误包含一个synthetic tree/QA测试，在import scripts时失败，尚未创建其synthetic Git/tree或进入QA；另一多选出的纯reader拒绝测试通过。不能把这次记为全113通过。后续有效111项选择不含该路线，报告对此诚实。

## 审阅实际执行与未测范围

本审阅只做静态代码/测试/harness阅读、原证据身份核验、Git只读选链核验、内存patch恢复及无应用的apply检查，没有执行项目import或追加项目回归。标准库审阅程序运行前均确认全新/tmp pycache_prefix不存在，并用python -B -X pycache_prefix；未清缓存。

审阅程序最初误将A内声明row与Snapshot扩展后的evidence整字典直接比较，因后者增加commit/blob键而断言停止；改为共同path/bytes/hash比较，同时另外严格验证实际Git blob后完成。该审阅harness问题不涉及候选reader，不把首次停止算作通过。

未重跑全量source admission、全文文学阅读、正式prepare、候选tree构造、正式QA、安装、回滚或GitHub同步。本次复用的真实逻辑测试也不覆盖上述正式阶段。父任务应用后仍须用届时最新认证快照完成原有必要接收检查；本审阅不替代它们，也不影响V04/V06已安装结果。

只写入本审阅目录。未修改R/code、P/C/A原件、候选字节、Git/index或refs，未spawn或联系同行。

小证据：`evidence/static-review.json` SHA256 `a104750c47146bc28dc5b81c3869de942a52d577791f296c52e3c17fa5d04c0d`，复核程序为同目录`static_review.py`。
