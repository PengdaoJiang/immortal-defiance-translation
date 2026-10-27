# M3入口复用接口技术P

日期：2026-10-06  
本次真实任务身份：`01a11025-f5c9-7822-9d33-82456f2e9875`，取本job `stdout.jsonl` 第一条 `thread.started`。  
状态：已冻结的技术候选；未合入、未接受。不是文学P/C/A，不生成文学receipt。

## 范围与输入

核查范围限于 `scripts/novel_pipeline.py` 中的 `m3_n2n4_batch_input_manifest_sha256`、`validate_m3_n2n4_batch_artifacts`、`validate_nomenclature`、`require_m2_external_acceptance_for_m3` 和 `assemble_m3_naming_system` 调用链，以及现有M3兼容/命名测试的相关写法。未递归阅读历史研究或全库。

根pipeline在本任务开始及冻结时均为 `E5162A5ABACFB8EA2B7CC0B9EDA42935030DD0651584B45ABF4CD18C0B6D156C`，未改写。继承的真实M0/M1/M2入口证据沿 [阶段视图技术裁定](../../../../data/governance/incidents/m2-m3-stage-view-20261006.adjudication.md)；其SHA-256为 `70DAD889069C9F07128C67829F97BDCB628EA5EB1BC17FCF35599FDDF3FAA198`。该既有验证证明的是当时实际M0/M1/M2入口和中文投影，不是本候选代码的运行结果。

精确输入与产物SHA-256见同目录 `handoff-locks.json`。锁定机械诊断与实际root pipeline版本均匹配宿主给定值。

## 候选接口

- `m3_m2_validation_reuse.py` 是拟新增到 `scripts/m3_m2_validation_reuse.py` 的完整标准库辅助模块；`m3-entry-reuse.patch` 是对 `scripts/novel_pipeline.py` 的最小整合差分。根若审理，可先按字节锁加入该模块，再应用差分。
- 普通直接manifest调用不传证明，仍同步调用 `require_m2_external_acceptance_for_m3`。同一次正常schema-v2完整M3验证中，在包循环前真实调用该入口一次；只有真实返回 `valid` 且 `chinese_research_complete` 的结果才铸造私有、仅本次调用传递的证明。外部字典或旧报告不是证明，失败调用不产生证明，不写磁盘缓存，也不跨独立调用复用。
- 证明绑定snapshot实际文件哈希及中文projection、当前critical-text哈希、当前M2表输入投影、pipeline与辅助模块代码哈希及本次调用scope。每包复用前重核这些锁；漂移即拒绝。项目正式gate、receipt、M2 snapshot及完整候选验证的原调用链没有被改写。
- 每个包仍生成原有 `m3_n2n4_batch_input_manifest_sha256` 规范负载，包括snapshot字节哈希、中文projection哈希和该包逐项M2 subject。未改hash协议。每个接受包仍通过 `validate_m3_n2n4_batch_artifacts`、receipt链、逐项subject及全量M3检查。
- `assemble_m3_naming_system` 未在差分中修改；它仍真实调用当前M2入口、检查冻结中文投影，并完整检查候选M3、receipt集合、事务写入和写后正式投影。重复的包级入口由单次 `validate_nomenclature` 内的受控证明消去；正式装配各自的M2复验边界仍保留。

## 测试与验证

运行：`python -B -m unittest -v test_m3_m2_validation_reuse.py`，12项通过。单元测试中的validator、snapshot和pipeline文件均为明确标注的合成替身；它们覆盖默认严格调用、同scope多包只验证一次、输入/critical/snapshot/代码变更拒绝、跨scope拒绝、伪造字典拒绝及失败验证不铸造证明。静态契约测试核对正式assemble保留真实M2调用与完整M3条件、manifest规范负载未变，以及候选差分只在包循环外捕获并向逐包校验传递证明。

在仓库根目录执行 `git apply --verbose --check build/cli-construction/m3-entry-reuse-technical-producer-20261006-k/job-01/m3-entry-reuse.patch` 通过，未实际应用差分。该检查只证明补丁上下文可应用，不等于执行候选pipeline。

## 限制与未执行事项

- 未在本候选上调用真实 `require_m2_external_acceptance_for_m3`，未重跑M0/M1/M2全库入口，未运行完整M3验证或正式 `m3-assemble`。已有真实入口证据按上述技术裁定继承；独立技术C后可安排一次真实有限验证，不应声称本任务新代码已经通过它。
- 未修改根pipeline、正式表、旧锁、其他任务稿或配置；未派helper。没有N2/N3/N4文学判断、译名或文学接受。候选不是自动accepted；需独立技术C和根A裁定后方可合入。
- 证明只在一次同步的 `validate_nomenclature` 包循环内存在。不同CLI调用不缓存，故默认严格路径始终可用。逐包重核会重复散列代码及M2输入投影；未做大包数性能基准。
