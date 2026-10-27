已完成来源验证 route 核查，并产出独立反审用候选；没有修改冻结 pipeline、正式表、receipt 或 gate。

v2 装配确实误调旧来源验证器：它会加载旧 recall projection，且只从 `chinese-origins` 识别来源。候选改为在当前 v2 report 验证通过后，按已选 claim 和 validated inherited member 的来源 ID 校验追加行；正式来源前缀仍须逐字保序。旧非 v2 验证器及后续 PROJECT 独立接受检查保持原样。

- [技术 handoff](./build/cli-construction/resume-m2-v2-source-installation-20261004-j/job-01/handoff.md)
- [最小候选 diff](./build/cli-construction/resume-m2-v2-source-installation-20261004-j/job-01/candidate-source-registry-v2.patch)
- [可复跑测试](./build/cli-construction/resume-m2-v2-source-installation-20261004-j/job-01/candidate-source-registry-v2-tests.py)

测试共 67 项通过，包含 TP-only inherited 来源正反夹具、英语与平台来源拒绝、旧 v1 projection 规则及 PROJECT 链检查；`git apply --check` 通过。冻结 pipeline hash 前后相同：`31DF739E…15480294`。完整 3765 全池装配未重跑，因此此候选不代表全池通过或 M2 accepted。