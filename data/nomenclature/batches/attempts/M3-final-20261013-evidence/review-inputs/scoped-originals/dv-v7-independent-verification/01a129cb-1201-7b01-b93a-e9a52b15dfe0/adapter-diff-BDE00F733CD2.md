# 隔离复现适配差异

原始 DV 复现入口 `build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01/reproduce_candidate.py`：88,056 bytes，SHA-256 `7637DED6CF7E805CFF6B0DA9147E4D5C02DFCD5217B4271871BAD8AB2DF29274`。

本 job 的副本 `reproduce_candidate.py`：88,181 bytes，SHA-256 `472DBB0D5F4709D46FD7EC40876D80639E029C914AB79FE0833D284C99CD0BAD`。与原件的精确代码差异只有以下三处：

```diff
-JOB = ROOT / "build/cli-construction/m3-current-adjudications-consolidation-20261011-dv/job-01"
+JOB = ROOT / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-01"

-    raise RuntimeError("No thread.started identity found in this job stdout.jsonl")
+    return {
+        "task_id": None,
+        "identity_source": "no thread.started available to this mechanical replay; unsigned",
+        "path": rel_root(path),
+        "line": None,
+    }

-    if identity["task_id"].lower() != "01a129a6-4f25-7d72-98c8-fc1f93767351":
-        raise RuntimeError(f"Unexpected current task identity: {identity['task_id']}")
+    if identity["identity_source"] == "stdout.jsonl thread.started" and not identity["task_id"]:
+        raise RuntimeError("The current thread.started record has no task ID")
```

执行时当前 job 的宿管 `stdout.jsonl` 已提供本次首条 `thread.started`，所以实际重放使用该真实 task ID；空身份分支没有被触发，不用 owner、旧 DV 身份或环境变量代签。第一次尝试因旧脚本硬编码 DV task ID 而停止。

## DM 子脚本适配

锁定 DM 原始 `prepare_candidate.py`：63,716 bytes，SHA-256 `CC8E56B080F0FCA3ED802CA6CE3E5114F83478FD75541084D546F6E28091F531`。成功重放的 job-local adapter：63,789 bytes，SHA-256 `31BCCF86800EFDD7737EF381199410FBDF53FB9C8DF546BAFCB6ED66E7507FA7`。精确差异为 job 根目录重定向和显式 V 输出根参数：

```diff
-JOB = Path(r".\build\cli-construction\m3-adjudicated-delivery-20261011-dm\job-01")
+JOB = Path(r".\build\cli-construction\m3-separated-chinese-english-materialization-20261011-ed\job-01")

-    vbase = JOB / "v-base"
+    vbase = V_BASE_OVERRIDE if V_BASE_OVERRIDE is not None else JOB / "v-base"
```

DM 的 `assemble_v_projection.py` 不改字节，仅通过 `--output-root` 定向到当前 job。当前 job 根目录副本和 `candidate-reproduction-v2/assemble_v_projection.py` 均为 61,458 bytes、SHA-256 `B23D9FA45ED3480DCA129C93824E726D6EF714F57E4E11C991FF8470337BB174`，与 DM 原件一致。

## 冻结输出元数据差异

成功重放 `candidate-delivery-independent02` 的 138 个输出中，125 个与 DV v7 原字节相同；另 9 个在统一 job 根、候选目录标签、当前 task ID 和生成时间后逐字节相同。剩余 4 个变化文件都是锁元数据：

- `delivery-base-handoff-locks.json`：新 output root、时间和五份 overlay manifest 因候选路径不同而产生的新哈希。
- `input-locks.json`：四项本地派生依赖换成当前重放的 DM base lock、V lock、两份 job-local adapter；其余 100 项锁定输入不变。
- `mechanical-checks.json`：当前真实 task ID/路径和新 DM base lock hash；29 个 check 值逐项相同。
- `source-locks.json`：冻结时间及当前 job-local `prepare_candidate.py` adapter 的新哈希；其余 199 项来源锁定依赖不变。

本 job 第一次 `independent01` 的身份护栏修正后，V projection 已在当前 job 生成，但 DM 子脚本因本地根目录缺少 assembler 副本而停止。随后复制了上述字节完全相同的 assembler，以新标签 `independent02` 完成复现。`independent01` 的部分输出与诊断日志留在本 job，但不属于成功复现或冻结验证输出。
