# M2 谱系未定与来源资格：独立技术反审

结论：建议采用 P 的原两处代码补丁；本 C 无新增代码更正。P 交接说明须按下述事实更正和限界理解。本件是供根任务裁定的技术 C，尚非 accepted、正式合并或 M2 接受。

## 身份、受审版本与范围

- P：`01a1053f-bce4-75e0-b741-29e2cc0ba029`。已核原 job 的 `request.json` 为 `completed`、`exit_code=0`，首条事件为相同 UUID 的 `thread.started`，仅有一次开始事件，末事件为 `turn.completed`，result 哈希与 request 相符。调用记录为 GPT-6 Luna/max。
- C：`01a10554-e3ff-7c60-aaad-b5a2fa2c080e`，取自本 job `stdout.jsonl` 首条 `thread.started`，调用记录为 GPT-6 Astra/xhigh；没有使用 owner 或环境继承 ID。机器证据见 [runtime-identity.json](runtime-identity.json)。本次运行完成状态由宿主在交稿后记录，本 C 不预签未来 completion。
- 只作这份技术反审；不派辅助、不外查、不研究文学或 M3，不写主线、正式表、receipt、gate、P 锁稿或其他 job。真实数据仅结构化核当前选择及对应元数据；未读旧英文候选，也未把未选历史正文输出为工作上下文。

| 输入 | SHA-256 |
| --- | --- |
| 冻结主线 `scripts/novel_pipeline.py` | `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294` |
| 冻结 `scripts/m2_recovery_successor.py` | `FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81` |
| P `handoff.md` | `7F3F219274674FE57589AE84E7A78DF8C7BB37E7AFE0AFD6ADECE4277004805A` |
| P `lineage-uncertain-qualified-inheritance.patch` | `4CE74F26FF4BB9B1809D19DB3393426C59A91DDCEA77DB06FBB967A98F97D828` |
| P `test_lineage_qualification_candidate.py` | `A21BC7E3F4E0E391BC49B1461B2A9889E7299FE949864B6A9B5FBCE7EDA5CDA5` |

上述五锁在测试前后均匹配；successor 没有生成修改候选。P 的 request/stdout/result、现行测试夹具和 j3/k2 观察输入的精确哈希见 [integrity-manifest.json](integrity-manifest.json)，不以路径名称代替版本。

## 两处混淆与前置验证

冻结主线第 8576 行用 `row["lineage"] != "uncertain"` 排除外源计数；第 8978 行又用 `claim["lineage"] == "uncertain"` 拒绝当前 required claim 的来源资格。二者均能在中文来源的 tier、authority、language 合格且独立继承已通过时，仅因谱系未定而否定有限词义。完整验证器的合成前后对照复现了这一点：同一份继承材料在冻结模块为 invalid、外源计数 0；候选模块为 valid、计数 1。

补丁保留谱系字段原值，只使已有、已验证继承成员中的确切当前 claim 获得这两处资格。第一处复用原 `inherited_claim`，它同时要求 external route、该 item 的 `inherited=True` 以及确切 claim ID 在成员清单内；第二处的 ID 集合只取自 `external_screening["inherited_membership"]`。同一 item 下未选中的 uncertain 兄弟主张未获得额外外源计数。

实际先后顺序已沿主线核实：

1. 第 7870 行先执行 `validate_m2_external_screening()`；组处理在第 7381 行调用 `_validate_m2_external_inherited_chain()`。
2. 继承函数检查 P/C/A 的 canonical UUID、三任务互异、输出路径互异、文件哈希及 evidence 声明、C 锁 P 与 A 锁 C 的字段和正文引用、A 的明确采用处置与身份。若已有相关 receipt，还检查其生命周期、职责、状态及前驱锁；提供 A runtime evidence 时，另核原 CLI completed/request/stdout/result 绑定。
3. 成员必须精确对应当前 item、input、selected claim、source 和有效中文称名集合；所选 claim 须为 supported。检查当地 anchor 与当前语料／组／条目挂接，原受审 P/C 或其原锁附件的行范围、范围哈希及成员标识，source locator 在旧链中的可定位性，以及当前 claim/source/name/anchor/解释和限制的 projection 哈希。
4. 第 7175 行附近，只要该继承函数有任何错误便返回空成员映射。外层在输入覆盖完整后才发布 `inherited_membership`；第 7931 行以后将已发布成员带入 `accepted_m2_membership`，再到两处受修正条件。

这些检查没有被替换成新的 predicate，也没有新增豁免表、注册机制或门禁。旧非 external N1 路径的 `inherited_claim` 始终不能开启此分支；TP-only `external_claims` 的既有 uncertain 限制未改。

技术检查的含义须准确：当前 projection 是对当前载荷的锁，不自动证明文字解释与旧 P/C/A 在意义上等价；canonical UUID 及锁定正文也不等于对每条历史 P/C runtime 的重新认证。已有真实链的内容、成员对应、小说适用和限界仍须由当前 PROJECT 对实际包装负责。本 C 没有新增文学结论，未把合成测试身份当成正式任务签名。

## 实跑与拒绝边界

本 job 中运行 `python -B review_tests.py`：P 锁定测试 14/14 通过，C 新增定向测试 18/18 通过，共 32 项，无 failure/error。P 测试源码未改；仅在内存中将其 job 全局路径指向本 job、PATCH 指向 P 锁稿。其原加载器复制冻结模块并应用确切补丁，测试中的临时文件均位于本 job。完整候选从该实际受测模块生成。

调用剖析记录了候选原函数的真实 code filename 及模块哈希：`validate_nomenclature` 33 次、`validate_m2_external_screening` 30 次、继承链验证 26 次、snapshot 验证 4 次、PROJECT artifacts 验证 4 次。夹具只替换路径和合成语料常量；没有 mock 文学资格或完整验证函数。另有 4 次冻结完整模块调用，用于 uncertain 前后差异、两种 lineage 的非 external 路径全报告相等，以及非 uncertain 继承全报告相等。

通过的反例覆盖：无链、旧 N1 uncertain、缺 C 或 A、重复身份、前驱哈希错误、原文件缺失、错受审 scope／scope 哈希、错 claim/source 成员、unsupported claim、改 anchor、失效 claim/source projection、低质／本地来源、英语、缺 source ID、缺来源 locator、缺 claim locator。补充构造了“继承链通过但来源为禁用平台”的纯合成案例，完整验证仍拒绝；未访问该平台。PROJECT 遗漏全部正向审核，或在两个正向组中只审一组，均不能 complete；补全实际两个组才通过合成测试。

个别格式／来源错误可以先产生中间计数，随后被标准错误集合阻断。例如缺 claim locator、伪装合格 tier 的 local-corpus source_kind、禁用平台都仍 invalid 且 `chinese_research_complete=false`。本 C 不把计数或继承局部通过误称为来源已经整体合格。

原始输出见 [test-output.txt](test-output.txt)，逐例完整错误及调用证据见 [test-results.json](test-results.json)。测试夹具中的英文仅为现有技术标识和合成控制文本，未引入任何英语命名候选。

## j3 观察的核实与更正

[structured-observation.json](structured-observation.json) 保存可复查的 121 条 metadata 映射；[check_structured_observation.py](check_structured_observation.py) 只选择 dispositions 的 required claim 及相应 source 元数据，不输出其文学正文。

- j3 的 1,907 组确实选择 1,617 个独立 claim ID，匹配 1,617 行。其中 121 条为 supported、lineage=uncertain，涉及 119 个独立组；其来源 tier、authority、language 和两种 locator 的非空条件均满足。当前成员清单含确切 claim/source，声明了三个不同 canonical UUID。
- j3 保存的 validation 中，119 组均出现在 `inherited_group_ids`；121 条来源资格错误的 ID 集合与上述 121 条完全相同。这是对既存报告和当前结构的复核，并非本 C 新做真实全池文学或完整 validator 运行。
- P handoff 的 “reports 12 missing TP inputs” 必须更正：报错仅列 `[:12]`。j3 assembly-summary 为 **3554/3765，实际缺 211**；k2 为 **3669/3765，实际缺 96**，两者均 `formal_installation=false`。
- 还须明确：j3 的 `external_screening.complete=false`，**发布的 `inherited_membership` 数量为 0**。局部 `inherited_group_ids` 有组，不等于这些 claim 已进入计数所用的成员映射。因此不能声称原补丁已使这 121 条在 j3 整池中获得资格或使 j3 通过。C 的缺输入合成反例已复现“组已局部通过、成员映射仍为空、uncertain 仍被拒”的行为。

故 j3 数量观察可保留；“只缺 12”不可继承，整体通过的推断亦不可继承。不通过扩展资格去绕过 incomplete，也不以 k2 充当阶段接受依据。

## 交付和裁定边界

本 C 无追加代码差分。[reviewed-candidate.patch](reviewed-candidate.patch) 与 P 原补丁逐字节相同，是对冻结主线的最小两处变更；[candidate/scripts/novel_pipeline.py](candidate/scripts/novel_pipeline.py) 是本 C 在本 job 生成和验证的完整候选，不倒署为 P 曾提交过的完整文件。P handoff 原字节保留，以上更正由本 C 单独承担。

| 交付 | SHA-256 |
| --- | --- |
| `reviewed-candidate.patch` | `4CE74F26FF4BB9B1809D19DB3393426C59A91DDCEA77DB06FBB967A98F97D828` |
| `candidate/scripts/novel_pipeline.py` | `C2C86849067CFED1A9C21BB8BBF0678FB78200FBC1D04185D7C76791FCAAE0E1` |
| `review_tests.py` | `1313BE062FE2C8D118A04EE075C7B1A6CE75FD48CEE51CEA64F9FBBD2841C2F5` |
| `test-output.txt` | `B4074295DCEA324023714E5AC19B923F0150046BC6CF043E45976EE3343E33EE` |
| `test-results.json` | `E351A21C2C7F9EF83EF6C254470168284EE00260C1FB1B68593467C167E649D6` |
| `structured-observation.json` | `205F28685709C31C1BDE07963DCDDCB53CBF7A1416E6748E29EEE45963D53A19` |
| `runtime-identity.json` | `3A852AC2B01F8AF365E05306CF6BAEEA9B18F48EC22A42926BB1A1F29834081E` |
| `integrity-manifest.json` | `92F277D4B6CEE6C6490790FBE92E2BD9DDB4DFB16583979F38196C40AFCC6192` |

复现测试须在本 job 的未冻结副本或另行授权工作副本执行，测试报告含耗时和临时路径，不要求重跑后报告字节相同；候选代码和所依输入锁必须相同。上列产物交根读取锁定 P/C 后裁定，最终合并由根单写。此处完成即停，既有 M0/M1、M2/M3 状态与全部主线锁均不改变。
