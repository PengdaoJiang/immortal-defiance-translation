# M2 v2 入口替换独立技术反审

2026-10-04。反审真实任务：`01a1029d-848b-7b31-a4a1-69e414e894aa`，取自本 job `stdout.jsonl` 首行 `thread.started`。生产责任为 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。已看生产说明与确切锁稿，非盲审。

**结论：`verified-technical-only`，无技术阻塞，可由主任务受控采用本确切组合并机械追加本反审引用。** 本结论只核验入口替换，不接受 M2 文学成果，不开启 M3，不新建 M0 文学收据。失败原 P 的贡献与失败状态照存，本次仅审 root 接管冻结版。

受审锁如下；12 个文件逐一校验，已有文件的 `before/` 与未改主线逐字节相同，全部有效差分及两份测试文件已核读；`pipeline_governance.py` 无差分。

- 包：`build/cli-construction/root-m2-route-adoption-20261004-a/freeze.json`
- freeze SHA256：`327328B47DAFE42D1A3A13C4382B04C6CC8362E87F94DA71CF9650C6B08594ED`
- 12 文件组合 SHA256：`11E6D0C35149440581FB0C34947BC642C96D95028F0F946475618B394A0D457D`
- 技术 subject：`57436759759E0200BAC45BC239A1A0E7E2D32A5CCF7443E05477808F5C17FF1B`
- producer_output_sha256：`4CD62D1A565FA7912394058F7CA3515DAF6BE85C39499C21DB00B1EBD518B603`，对应生产绑定 JSON；其可读生产稿锁为 `6570032E81EA58E5D08FB032809BA32C20987CE2C6D0CC8063818F0E4F9E863C`。

组合哈希算法为对 `freeze.files` 原顺序数组执行 UTF-8 `json.dumps(..., ensure_ascii=False, sort_keys=True, separators=(',', ':'))` 后 SHA256。subject 按 proof 排除 `technical_evidence`、`notes` 后同法计算；追加 C 引用不得改变 subject。

| 核验点 | 判断与证据 |
| --- | --- |
| TP 源版本 | 实际只读研究快照及 TP4 设计均为 AF047；迁移说明锁接到当前 D758。错用旧 M2 852BFE 的反例被拒。未重审 TP 文学。 |
| 固定文字槽 | 处置摘要可空或省略；可读锁定论证、实际 PROJECT 独立审裁承担文学判断，结构键不代替论证。 |
| 有限研究结案 | 无正面外源 claim 的 `no-upstream-after-search` 可凭有效独立 N1 链结案；缺链、未接受、自审均拒。不是透明词自动免查。 |
| stale 历史与事务 | 旧快照须原字节归档、旧决定须重开；v2 实际执行事务测试通过，M1 改签反例被拒，旧 N0 不改记完成。 |
| 报告与反例 | 集合已转可序列化列表；成功与失败报告均可写出。遗漏、重复、未知输入、新增漏处置、伪造审裁覆盖、证据/当地锚/来源漂移，以及旧 v1 冒充 v2 等反例均拒。 |

冻结版本的 **36 项测试全过，0 失败、0 错误、0 跳过**。源测试字节未改；运行器仅跳过其外部硬编码临时目录的创建，随后将 scratch 指向本 job。测试夹具只证明程序合同，不冒充项目文学输入或真实身份。日志见本 job `36-tests.log`。

另以完整项目输入隔离实测：复制并逐字节核对 5,189 个正式输入文件，补齐两项固定 build 输入，仅叠加冻结 12 文件。标准 `nomenclature-qa` 成功生成报告并拒绝实际未齐 M2；producer-only proof 明确报缺独立技术证据。随后仅在隔离副本加入本真实任务的、明确标为探针的技术引用，标准 `python -B scripts/novel_pipeline.py build` 退出 0：**M0 accepted、M1 accepted、M2 in_progress、M3 blocked**，后续阶段均 blocked，当前定本为 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。实际输入 census 为 3,317 条目＋427 TP；空正式处置不是已完成文学工作归零，更不是 M2 完成。

隔离构建前后底本、补丁、gate、2,283 条收据、旧 M2 快照及 N0 表逐字节相同；M0 仍消费原文学链，`new_literary_acceptance`、`m1_re_signed`、`receipt_input_rewritten` 均为 false。证据见本 job `input-integrity.json`、`actual-before-binding.json`、`actual-activation-result.json`、`actual-build.log`。本次未修代码、未向主线或他人 job 写入。

正式归档本稿为 `data/governance/incidents/m2-external-route-20261004.counter-review.md`，本 job 的 `review-binding.json` 原字节归档为同前缀 `.counter-review.json`。主任务采用冻结 12 文件后，只需向 proof 的 `technical_evidence` 追加该 JSON 的真实任务 ID 与路径/哈希；保留原 producer ref 与 subject。隔离探针文件不归档。主线采用后须复验标准入口得到上述阶段状态。本技术通过不替代尚未齐备的 M2 文学审裁与挂接；本任务至此冻结收口。
