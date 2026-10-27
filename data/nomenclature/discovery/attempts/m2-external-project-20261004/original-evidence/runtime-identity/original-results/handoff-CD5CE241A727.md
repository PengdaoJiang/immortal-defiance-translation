# 最小接入与复现

本包只交技术候选。实际任务 `01a10480-2564-7813-a066-6777aba94a2e` 来自本 job 的 thread.started；不自签 accepted。候选基线 `AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E`，候选锁 `BEF6D0C627210774F6572E0589376BD9F14C9BAB042DE62EFD465369F6684ADF`。

主任务 A 后只合 [main-to-candidate.pipeline.diff](main-to-candidate.pipeline.diff) 的85增／2删及新增测试；其他205个定义和顶层代码不变。并行 G 消费退出／core fingerprint 修改不在本候选中，勿整文件覆盖主线。无需修改 schema.md、正式 receipt 或旧文学锁稿。

既有 `inherited_chain.adjudication` 的全部原字段保持，只有自身 task_id 未在旧 A 正文出现且有真实宿主证据时，增加以下结构：

```json
{
  "task_id": "从原job首条thread.started读取并与request.task_id严格相合的真实UUID",
  "artifact": {"path": "data/原归档A.md", "sha256": "原A字节锁"},
  "locks_counter_review_sha256": "原C字节锁",
  "disposition": "adopted-with-limits",
  "disposition_excerpt": "原A明确采用原句",
  "runtime_evidence": {
    "request": {"path": "build/cli-construction/原run/job-01/request.json", "sha256": "实际锁"},
    "stdout": {"path": "build/cli-construction/原run/job-01/stdout.jsonl", "sha256": "实际锁"},
    "result": {"path": "build/cli-construction/原run/job-01/result.md", "sha256": "实际锁"},
    "artifact": {"path": "build/cli-construction/原run/job-01/adjudication.md", "sha256": "与原归档A相同的实际锁"}
  }
}
```

此代码块仅说明形状，不是可直接使用的载荷。四套真实引用已锁于 [runtime-witnesses.json](runtime-witnesses.json)：三社会、七项、十一项、TP。消费时复制该 witness 的 `task_id`／`runtime_evidence` 到对应原 adjudication，核其 `artifact` 等于既有原 A；`name`、`hash_events` 只是本 job 的可读检查信息，不放进 inherited_chain。将四份 runtime refs 同时列入当前组 `evidence`。不用任意 UUID、owner 或从 native path 猜测的新 UUID。

所有原 P/C/A、成员范围、token、claim/source/limit 与明确差分继续精确继承。两份原 fixture 必须保留其历史缺字段／拒绝状态；本次新增测试只在内存副本补实际证据。不得将本 runtime witness 文件本身当作来源认证、旧 A 的新签名或当前 PROJECT。

新 helper 要求 request 与同 job 首条 thread.started 同 ID、completed/exit0、原 invocation 目录/result路径一致、request 对 result 的锁、最终消息与 result 相同、原 job artifact 和 data/docs 原 A 归档同字节。已有 stdout 的成功完成命令必须已输出该文件的完整 hash；未来包装或旧任务结束后才出现的新字节不能借该 runtime。当前已实核四例都具备这一记录，没有要求旧任务补交任何新文件。

无 runtime metadata 的旧路线保持，native A 仍可用原 canonical path；有错误 metadata 则直接拒绝，不因正文包含 ID 放行。本次只补 A 自身 ID 的正文缺口，不放宽 P/C 或其他字段。当前 PROJECT 须核整个实际映射及所用原宿主记录；新 evidence 改变当前 group／screening／subject，旧 PROJECT 不可沿用。

在本 job 复现：

```powershell
& '[historical staging]/nlp-py313/Scripts/python.exe' -B -X utf8 candidate/tests/run_targeted.py
```

runner 只加载本候选，校验七份原测试锁、读取原真实 fixture 和宿主锁，并将临时写入限制于本 job/tmp。最终126项全部通过，原104源码／断言完整保留，新22。不要把复跑输出覆盖本冻结包的既有 log；后继复核应写自己的 job。`prepare_candidate.py` 是一次性基线捕获记录，已有 candidate 时会拒绝，交稿后不再运行。`check_candidate.py` 记录差分与 AST/输入检查，同样不要在冻结包内重跑覆盖输出。

`tests-final.log` 为全测试记录，`input-locks.json` 为实际已读输入锁，`self-check.json` 为205个非目标定义保持及原输入复核，`freeze-manifest.json` 列本包锁。没有执行正式 m2-repair-assemble、刷新 receipt/gate 或改变文学接受状态。
