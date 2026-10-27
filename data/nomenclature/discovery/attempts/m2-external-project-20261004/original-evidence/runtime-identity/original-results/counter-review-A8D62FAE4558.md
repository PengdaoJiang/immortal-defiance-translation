# CLI A 真实身份消费：限定技术纠正

2026-10-04。本人真实任务 ID：`01a10480-2564-7813-a066-6777aba94a2e`，实读本 job `stdout.jsonl` 首条 `thread.started.thread_id`。未用 owner 或继承环境 ID 代签。建议主任务 A 采用本候选的限域兼容；本稿不自签 accepted，不构成文学接受或 M2 接受。

已读根 AGENTS、宿主摘入的现行入口、指定新编号技术裁定、其锁定 C 报告／handoff、两份真实 fixture 及 receipt contract。没有重读 continuation 历史，没有新研究、TP/N0 重审、辅助派工或外查。先核真实宿主记录，再处理旧夹具缺字段；七项 mechanical-draft 未填 A 身份不等于实际 host 记录不存在。

## 发现与最小处理

原 validator 要求 A 正文包含 P、C、A 三个 task_id。三社会及七项 A 已在正文明确由宿主 `thread.started` 绑定自身身份；旧稿未预填本次 UUID，但宿主完成记录、精确输出和归档均存在。`data/governance/schema.md` 的 registry／runtime 合同不要求为此回写旧文学稿。

候选继续使用 `inherited_chain.schema_version=2`，仅允许 `adjudication` 增加可选 `runtime_evidence`，包含四个现有 `{path, sha256}` 引用：request、stdout、result、artifact。它们必须全部出现在当前组 `evidence`，并锁定原 job 的既存文件。身份只取已声明 A task_id 与 request.task_id、同 job stdout 首条 thread.started.thread_id 的严格相等，不使用 owner。

新 helper 核验同一真实 CLI job、原 invocation 的 `--cd`／`--output-last-message`、completed／整数 exit 0、唯一首条 thread.started 和完成 turn、request 对 result 的字节锁、result 与最终 agent message 一致、原 job artifact 与 data/docs 归档逐字节相合。还要求原 stdout 已完成且成功的命令输出含该 artifact 的完整 SHA256，并在该命令中指向其文件名；仅在命令输入中写一个 hash、后补文件或把旧 request 配给未来包装均不足。

此兼容只替代 A **自身** ID 必须写入正文的条件。P/C 在原 A 中的识别、C 锁 P、A 锁 C、两级正文哈希、明确采用摘文、三任务互异、旧 receipt 生命周期、范围和 token、来源资格、当前锚与全部限制、PROJECT 完整映射要求均保留。未提供 runtime evidence 时仍走原路线；提供了错误 evidence，即使正文已有 A ID 也拒绝。native 历史 canonical path 仍走原路线，不臆造 UUID。

机器交叉验证现有锁与实际记录，不能独立鉴真整套宿主记录或判定文学适用性。当前 PROJECT 仍须独立核实际身份来源与完整映射；四个新 evidence 锁和可选元数据进入既有 group/screening/subject 锁，旧 PROJECT 不能替换证据后继续有效。没有新增身份服务、登记系统、收据列、审批层或旧任务的未来签名。

## 实际宿主证据

四个 request 均为 completed／exit 0，task_id 与同 job stdout 首条一致，result_sha256 与现有 result.md 相合，原 job `adjudication.md` 与所列 data 归档完全同字节。完整路径和 request／stdout／result／artifact 锁见 [runtime-witnesses.json](runtime-witnesses.json)，所有已读输入锁见 [input-locks.json](input-locks.json)。

| 链 | 真实 A task_id | 原 job 与归档共同 A 锁 | 原 stdout 完成 hash 事件 |
| --- | --- | --- | --- |
| 三社会 | `01a1012c-710c-72e2-8fe3-efebbfe8ef65` | `2FEFABB459F03949807F653480AE70B449BA00F08DD2790551277D66B11777BF` | `item_34`，第67行 |
| 七项 | `01a1026b-4562-7352-ada4-fdc7ab67ba9c` | `66277DF463C0977EBEABD804F495D97D8D35E079BC1C56220FB66062E7542032` | `item_13`，第27行 |
| 十一项 | `01a10280-d839-70d2-bf1e-8dddb3b4b5b0` | `886CB3ED29B7E24988717D835F1D9D39E76E4C1E62FB6EA670E0C88E5145B4EF` | `item_12`，第25行 |
| TP 整体 | `01a102ca-35cb-7e82-af80-d7f31fb58ae7` | `6EB57910D4573507DF1331C8DD8BA7911BFA034919BE424C00FCA8993C0E57DF` | `item_32`，第63行 |

三社会原 job 为 `build/cli-construction/resume-astra-20261003-a/job-01/`；归档为 `data/nomenclature/discovery/r1-20261003-three-social-idioms.adjudication.md`。其 P/C 锁仍为 `2E43410D12A87F8641640654511C95F6C0A2BE534F693A131441DA7C6B416C91`／`44D65F3A72681FFF61E07F2480A3E98618ABBDD51075E8296C9E5F17AE9AECCF`，P/C 的真实历史路径 `/root/r1_n0_530_541_counter`、`/root/r1_n1_seven_counter` 原样保留。

七项原 job 为 `build/cli-construction/resume-m2-seven-new-idioms-adjudication-20261003-a/job-01/`；归档为 `data/nomenclature/discovery/r1-20261003-seven-new-idioms.adjudication.md`。P/C 锁仍为 `BCE147528B70C26ADF0A26EABEB1D805E7414D20EBEC8382FE0225FBB1C2A28E`／`E09859418AF60DC5F1E0BD9B17739ABAB732A510E10FB7C46FC25D39D9FD7A8E`。

两份旧 fixture 只读原字节。新增测试在内存中补真实 A task_id 和四份宿主 evidence，实际调用继承 validator 均返回零错误；原104中的无证据拒绝测试继续原断言通过。三社会仍是“近水楼台先得月”成员、七项仍是“人不犯我，我不犯人”成员的技术夹具，不将两例技术通过夸作21条全部分配／正式接收。七项 fixture 的稳定 ID 仍沿前 C 的测试配对，未重新分配正式编号。十一项与 TP 本次只验证真实身份／输出字节接口，不重审其文学结论，也不声称整池挂接完成。

## 代码范围与验证

基线确为主线 `AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E`，候选在本 job 复制后修改。生产差分 **85 行新增、2 行删除**：新增一个局部 helper，改既有 `_validate_m2_external_inherited_chain` 的可选键及 A 自身身份消费条件。其余205个顶层定义与非目标顶层 AST 完全一致。未改 token 兼容、M3、G 消费退出或 core fingerprint。主任务须按 [main-to-candidate.pipeline.diff](main-to-candidate.pipeline.diff) 合必要小段，不能用完整候选覆盖并行主线变更。

| 测试记录 | 实际结果 |
| --- | --- |
| `tests-01.log` | 原104＋新20，共124项通过，12.937秒。 |
| `tests-final.log` | 增加 native A 原路线及错误可选 evidence 不可被正文掩盖两项，并扩 malformed stdout 子例后，共126项通过，13.925秒。原104＋新22，0失败、0错误。生产代码未变。 |

新增用例覆盖两份真实合法宿主链、十一项／TP身份接口、无 evidence 原拒绝、owner 冒签、request/stdout 错任务、首条错位／多 thread、未完成 request／非零 exit／未完成 turn、四锁漂移／缺组内 evidence、跨 job／错 invocation、错产物／data归档不合、改后共同锁不能借旧 stdout、result/hash/message 不符、失败命令／仅输入有 hash／错文件／hash子串、同 ID、旧失败／stale／superseded receipt、前驱锁／明确采用、native 原路径和有限角色范围、畸形数据、完整当前 PROJECT 与证据变化失效。

执行使用 `[historical staging]/nlp-py313/Scripts/python.exe -B -X utf8`。本 job runner 显式加载候选，保留仓库依赖只读路径，将原 fixture 临时区重定向本 job/tmp；七份原测试源码及断言未改，启动和收尾均核原锁。tmp 收尾为空。详 [self-check.json](self-check.json) 与 [handoff.md](handoff.md)。

| 交付 | SHA256 |
| --- | --- |
| candidate/scripts/novel_pipeline.py | `BEF6D0C627210774F6572E0589376BD9F14C9BAB042DE62EFD465369F6684ADF` |
| main-to-candidate.pipeline.diff | `0261DDB1A2457BE75F765142E65F34039B4E61A598A5BA4A6650DE50AD6E3775` |
| candidate/tests/test_m2_runtime_identity.py | `15307D9EBF392D2027E062FCDB0AC1CC200D463D2E7F5B9B8C0B7E7069B83484` |
| candidate/tests/run_targeted.py | `41FAB9DD8C7F994FD9CCB6B5F506969EC90CE0F7D57DBFD56160CDE1C13F34FD` |
| runtime-witnesses.json | `1C3889C74F83A65FFABEBE5268D711F0FD5E7428F72EF4C027E257E3287DAB8E` |
| tests-final.log | `1ABC2C954D86D802B8584D35ADF22465F743EBADFC7E239DFFEBD8C50A4E7E63` |

收尾复核输入锁未变，主线仍为本基线。所有产物只写本 job。没有改原稿、旧 fixture、宿主管理文件、正式表、receipt、gate、baseline、patch、M1 定本或正式阶段；没有装配或签 PROJECT。本份技术候选交付后冻结，等待主任务第三裁受控采用。
