# 七处旧资产文案差分：独立技术反审

日期：2026-10-04。结论：**修改后采用技术候选；拒绝原 finalizer 直接接入。** 七处文案及其既有文学裁定原样继承，未新增文学判断或接受层。`new_literary_acceptance:false`。本稿及全部产物只属于当前 job；未做正式 assembly、主线写入、receipt 登记或 gate 刷锁，不表示 M2 accepted。

本次 C 的真实任务身份为 `01a1046e-a516-7373-bbcc-827c1be8b4e7`，取本 job `stdout.jsonl` 首条 `thread.started`。P 为 `01a10449-3ecb-7af0-97fb-ad0b15e74bad`，已核其宿主同类事件。主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 仍须作明确技术接收；本稿不代签该裁定。原 M0 三任务及 A/B/H 的既有 P/C/A 均保留原身份。

## 实读和锁核验

完整读取根 AGENTS、短任务所给现行入口、P `candidate/handoff.md`、`compatibility-candidate.json`、恢复脚本、重建器、finalizer、定向测试，以及 `data/governance/incidents/legacy-assets-{A,B,H}-20261004.adjudication.md` 三份完整裁定。读取并逐项核对三份冻结 corrected-edits 的本次七项、before/after 字节、相关 M0 验证函数与测试；未读取长续作史，未派辅助，未开展文学研究。

P handoff 锁 `B023B8387A740BB91156C8C0D5F2CDF5B6F687BE2313CC5497834ABCF88D249D`；清单锁 `0BC550B5FA9E016DADCBD12D060E4C190F55D7B3E9AECA627B201DD6FD7214A1`；P恢复脚本锁 `657D44A2B1257B50BF54A124BA9F7D04E2AA1802A09C47B18278E94D54401849` 均匹配。裁定及 corrected-edits 的全部实际锁见 [input-audit.json](test-results/input-audit.json)，与 P 清单一致。受审 subject 固定为 `76F0600E05896DB0B697CE4E7B2DC6A255D9E7FE172C96B826B936FCBF434A5E`。

| 对象 | 仅采用的差分 | 精确 after SHA-256 |
|---|---|---|
| AGENTS.md | A01、A02 | `8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5` |
| docs/editorial/codex-governance.md | B06、B07、B08 | `449BA75277B684A09263BD1F4E24962170D8B163022FE56326A04D8D87253500` |
| data/editorial/milestones.json | H-02、H-03 | `02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E` |

独立按冻结原文重建后三份 after 全字节相同。H 只删除 M2 的旧 N0 活跃交付槽并替换指定 exit criterion；其他字段、M1职责、M2/M3依赖和后续 DAG 全等。A/B 保留 M3 全 active 与实际用法范围、M1/M2分别通过前提、M3后停止及翻译禁入。本C不重新评价这些已裁文案的文学内容。

## 技术发现与纠正

1. **原 finalizer 无法消费已存在的 P 交稿。** 它把 `--producer` 当 JSON 读取，但冻结 P 只有 Markdown handoff 和 pending 清单；凭主任务补写一份自称 P 的未来 JSON 会倒署身份。原程序还会先写输出再验证，且可覆盖现有候选。替换为直接锁定原 P handoff/清单和真实 P `thread.started`；只让本 C 的独立 JSON manifest 绑定本报告、同一 subject 与已读最终代码。输出只允许当前 candidate 下尚不存在的文件，验证失败不留下 finalized 输出。未造 P 署名包装，未要求旧任务阅读未来版本。

2. **P 新兼容分支漏继承部分旧检查。** 原分支对 operational `current_files` 中非 AGENTS 见证及 predecessor/continuation/incident 的检查，未全部进入新分支。已补回逐锁检查和确切路径检查；旧 policy P/C、当前前驱 P/C、M0原始 P/C/A及全部原行责任继续核验，不给任意治理变化放行。

3. **P 返回值丢失原 M0 链元数据。** 原候选成功只返回 `valid` 等新字段，未保留调用方原用的 `errors`、`adjudication_receipt_id` 及 compatibility 路径/锁。现返回继承的真实 M0 resolver 结果并附技术兼容字段；没有创建新 M0 receipt。旧四个恢复函数的原分支经 AST 对照保持相同，新入口仅增加固定 incident 分派。

4. **补齐新证据的指纹入口。** [novel_pipeline.patch](candidate/novel_pipeline.patch) 只给 `build_input_fingerprint` 的 pending 列表追加新 incident。现有递归只识别 `{path,sha256}`，不会独自识别 `before_copy/candidate_copy`；因此本 C manifest 明列六份原 witness 与三份已读实施文件的锁，并由验证器要求该确切范围。这样沿新 incident 可追踪 P、C、报告及前后 witness 的实际字节，文件漂移/缺失均改变指纹。不改 gate 对旧 `before_milestones` 的历史哈希判断。

最终恢复脚本 [m2_recovery_successor.py](candidate/m2_recovery_successor.py) 锁 `FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81`；finalizer 锁 `67EDAA8D1FBEF9354C1FF9FA54B479D14C169DBF584F017C307097672A0BFCE1`。最小主线补丁分别为 [恢复脚本差分](candidate/m2_recovery_successor.patch) 与上述指纹差分。本报告冻结后只另写 manifest 与实际 finalization 结果，不回改报告补入自引用哈希。

## 独立验证与实际限制

- 原 P 定向测试 8/8 通过：在本 job 运行原测试副本，原 P 验证器保持冻结；覆盖七差分/pending、额外规则、非M2字段、DAG、source/receipt越界、foundation变化和错锁。[原始结果](test-results/p-targeted.txt)，[更新主线后的复验](test-results/p-targeted-current-main.txt)。
- 本 C 新增测试 11/11 通过，含多组反例：同身份、与宿主不符的身份、错 P/C 锁、未来 subject/见证路径、报告/代码漂移、越界源文/patch/receipt/gate、额外 foundation字段、M0原三任务责任变化、旧 operational/technical witness 漂移、输出覆盖/越界/失败残留，以及全链指纹漂移。[结果](test-results/c-targeted.txt)。
- 原 foundation 7项及 bounded-review 12项，共19/19通过；fixture写入全部重定向到本 job，原测试与项目输入未改。[结果](test-results/regression-test_m2_external_foundation-test_m2_bounded_review.txt)。
- 使用真实 baseline/audit/receipt/gate、仅在内存替换三份文案及新 incident，模拟正式接入：M0 resolver 有效且保原 adjudication；gate 的 verified 结果不变，M1仍有效。标准阶段计算得到 M0/M1 `accepted`、M2 `in_progress`、M3 `blocked`。这是受控读视图测试，未在主线装配。
- 两份最小补丁均已 `git apply --check` 通过；七文案独立字节重建及旧恢复函数保留检查通过。未运行会写正式产物的 assembly 或标准 build。
- 旧 `test_m2_recovery_successor.py` 15项执行完毕，原样报告 `failures=9, errors=2`（包含子测试失败）。其固定 receipt 期待839933字节／`6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB`，实际1146761字节／`878894B9C11FE09E1465E2268CD3252CA0560E20B49CD81A71FC543386852E3A`，提前触发 append/current-boundary 拒绝。未为通过倒改registry、更新旧快照或放松这些检查。[原样失败日志](test-results/regression-test_m2_recovery_successor.txt)。

上述相关通过测试计38项，不将旧失败套件计为通过。全部合成身份仅为临时测试夹具，未进入实际 technical manifest 或项目证据。测试脚本和输入审计工具属于复现附件；本包冻结后若需复测，使用独立未冻结复测位置，不覆盖本包。

初读主线 pipeline 确为任务指定 `8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951`。反审中主任务并行更新为 `AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E`，与 `resume-m2-new-id-inheritance-20261004-d/job-01/candidate/scripts/novel_pipeline.py` 逐字节相同。已只读核其实际代码差分，并在该当前版本重新跑8＋11＋19项；本包只有单处增量指纹补丁，不回退该新增ID兼容、既有直继承或E的旧N0退役实现，也不替该并行任务的新ID文学映射作接受。

当前receipt仍2283行，原M0三行与recovery原件完全一致；底本 `0C71420F…012D3`、patch `CCF45500…9B5ED`、D758定本 `D7587CC4…8D00`、M1审查表及gate均保原锁。完整值在 input-audit；本次没有更改这些对象。M2与M3未通过；停止于本次技术C交稿。

## 主任务正式接入步骤

1. 读取本报告及独立 `candidate/technical-review.json`、最终冻结清单和 finalizer 实际结果，作明确采用/拒绝裁定。技术链直接引用原 P handoff 和本 C manifest，不补写以 P task_id 署名的新 JSON；不新增文学收据。
2. 复核三文件仍为 P 声明的 before 锁、旧恢复脚本仍为 `3D7CDFCCB8725CE4AB3C9D24EAE6BAC7D4B679BD6513005C2B963B596C1CC136`，核全部原 P/C/A 及本 C 锁；保留这些既定 witness 路径与字节。若主线另有变化，逐处合差分，不能整包覆盖或令本 C 签未读改版。
3. 仅由主任务受控应用七处文案、恢复脚本补丁与单处指纹补丁，将实际验证后的 `candidate/compatibility-finalized.json` 原字节放到 `data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json`。保20261003前驱、原M0技术/文学锁、所有receipt与gate历史锁原样；不刷新 gate 中 milestones 的 `FD9C9CB1…8E02` 历史锁。
4. 沿现有标准管线复验 M0/M1及阶段依赖，再继续另行授权的 M2正式装配/接受；不得凭本候选或测试把 M2、M3提升为通过。M3仍以M1/M2分别通过为前提，完成M3后停止，不进入M4/TP5或翻译。

finalizer 的真实P/C绑定运行只产出 job 内候选，结果在报告冻结后另存 `test-results/real-finalization.json`；最终文件哈希由独立 `freeze-manifest.json` 记录，不与本报告形成自引用。
