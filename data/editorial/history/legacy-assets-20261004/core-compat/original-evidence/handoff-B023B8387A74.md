# M0/M2 七差分技术兼容候选

状态：候选技术 P，待独立技术 C；不是正式写入、文学接受或 M2 接收。所有产物均在本 job 的 `candidate/` 下。

## 锁定差分

已按 A、B、H 三份完整裁定和其各自所锁 P/C 的对应段落，只消费七项修订。修订输入哈希为 A `01824C06749A98DBFE0F3B525459B3DE3FFF6DB42DE47257A77CF5BEEF0C61FA`、B `2696919C2244BE4FDF963DE696D6018E5FCDA142694EE23BCF28252C05BE7B3C`、H `A339B783E17C859DE313454449C483208677C21716B928CF1456A371C88E8EA1`；候选也锁住三份裁定和现有兼容证明。

| 文件 | before SHA-256 | 候选 after SHA-256 | 唯一消费的修订 |
|---|---|---|---|
| `AGENTS.md` | `628ABD831B83B236DC84E54F94244D55B75E656C85B1A5C4D3C3910DE49CBA48` | `8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5` | A01、A02 |
| `docs/editorial/codex-governance.md` | `6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242` | `449BA75277B684A09263BD1F4E24962170D8B163022FE56326A04D8D87253500` | B06、B07、B08 |
| `data/editorial/milestones.json` | `03DDB6FC687453802C1C2180253EAE58F3D26EB42C10B9DAA2B5B9CC2DC32E56` | `02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E` | H-02、H-03 |

`build_candidate.py` 从锁定 before 副本和三份 corrected-edits 原件重建 after 字节。候选验证器拒绝任何额外治理文本、M2以外字段／DAG变化、源文／receipt／gate 路径或错误技术证据锁。只允许 foundation 的 `codex_governance_sha256` 与 `milestone_contract_sha256` 随上述字节变化；其余旧 foundation 字段逐值相等。DAG、M1范围和接受、source/patch、receipt、gate、M2/M3未接受状态均不由候选重写。

## 继承与技术签署

兼容候选以 `data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json` 的原 SHA `6625A7810B50E6BB4AA2FECB789DC8826AA6B67D27A65BBBF30C8E6B9CA846A1` 为前驱；校验沿用其原 `policy_predecessor`、原技术 P/C、M0 accepted receipt 链及原 M0 操作证明。候选 `new_literary_acceptance` 固定为 `false`。原文件、receipt、旧 P/C 与其 task IDs 都不回写。

`compatibility-candidate.json` 的 `technical_evidence` 目前是空数组，验证结果为 pending。这里没有占位 task ID，也没有把未存在的 C 记作通过。待真实技术 P 与独立技术 C 产物存在后，用 `finalize_technical_review.py` 将它们的真实路径、SHA 和任务身份绑定到同一候选 subject；helper 会检查双方不同、C 明确审查锁定 P、readable evidence 锁一致，然后重跑完整候选验证。它只在本 job 的 `candidate/compatibility-finalized.json` 输出，不写 incident、receipt 或 gate。

候选技术 subject（去除 `technical_evidence` 与说明字段后 canonical SHA-256）为 `76F0600E05896DB0B697CE4E7B2DC6A255D9E7FE172C96B826B936FCBF434A5E`。

候选恢复脚本在现有 `m0_external_route_compatibility` 入口为新 incident 增加分支；主线尚未接入。正式接入时，该 incident 必须落在 `data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json`。另有一处确切调用依赖在并行活稿 `scripts/novel_pipeline.py`：`build_input_fingerprint` 约1471行的 pending evidence 列表目前只枚举20261003兼容记录，需追加新 incident 路径，使其引用的 P/C 与前后 witness 一并进入指纹。约11223行 gate 检查仍读取20261003记录的历史 `before_milestones` 锁，应保留该历史见证，不刷新 gate。当前任务未碰这份并行活稿。

候选文件冻结锁：原恢复脚本输入 `3D7CDFCCB8725CE4AB3C9D24EAE6BAC7D4B679BD6513005C2B963B596C1CC136`；候选恢复脚本 `657D44A2B1257B50BF54A124BA9F7D04E2AA1802A09C47B18278E94D54401849`；重建器 `B28ACF9E2FE3C26A385F4E2C5D5C9342AA14E9859C68FCBC47B160A122E5B2E5`；候选清单 `0BC550B5FA9E016DADCBD12D060E4C190F55D7B3E9AECA627B201DD6FD7214A1`；finalizer `B789959CBC64E5E34A6306DC8365DD192258DE92E53B477DEBBB21706D09A96B`；定向测试 `F7285200B469963B0CC65C8B7EBD4DE9C83F29C41F288EC4BE1D8DE7F516ECF5`。

## 验证记录

- 候选定向测试：8项通过，覆盖七差分继承、pending状态、额外规则、非M2字段、DAG、source/receipt越界、foundation字段与错误技术锁。成功链使用的 UUID 仅为临时测试夹具，不在候选或项目证据中。
- 现有 foundation 测试：7项通过。
- 现有 bounded-review 测试：12项通过。
- finalizer CLI `--help` 可运行；没有真实后续 P/C 文件，未执行 finalization。
- 额外运行的旧 `test_m2_recovery_successor.py` 受其固定 receipt 快照漂移阻断：测试期待 `task-receipts.tsv` 为 839,933 字节、SHA `6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB`；当前只读值为 1,146,761 字节、SHA `878894B9C11FE09E1465E2268CD3252CA0560E20B49CD81A71FC543386852E3A`。主线恢复脚本仍为原锁 `3D7CDFCC…C1CC136`。未通过回写 registry 或刷新快照处理该既有漂移。

候选没有运行正式 assembly。候选兼容校验成功只表示精确技术继承可验证；待独立 C 和主任务受控接收后，才能实施七项文档差分。
