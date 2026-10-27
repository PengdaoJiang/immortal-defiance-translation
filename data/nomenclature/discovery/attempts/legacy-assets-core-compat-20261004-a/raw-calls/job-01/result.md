已完成本 job 的技术兼容候选，未实施主线改动，未运行正式 assembly。七项差分及前后字节哈希见[handoff.md](./build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/handoff.md)和[compatibility-candidate.json](./build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/compatibility-candidate.json)。

候选验证器可重算这七项差分，并拒绝额外治理规则、非 M2 或 DAG 变动、源文／receipt 越界及错误技术锁。[finalizer](./build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/finalize_technical_review.py)用于后续绑定真实、互异的技术 P/C；当前候选没有填入占位签署，仍是待独立 C 审核状态，`new_literary_acceptance` 为 `false`。

验证结果：候选定向测试 8 项、foundation 测试 7 项、bounded-review 测试 12 项均通过。额外运行的旧 recovery-successor 测试因其固定 receipt 快照（839,933 字节）与当前 registry（1,146,761 字节）不符而失败；未改写 registry 或刷新旧锁。主线恢复脚本及三份正式输入哈希均保持原值。